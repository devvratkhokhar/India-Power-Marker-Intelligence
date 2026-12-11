"""Public IEX DAM retrieval without undocumented APIs."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from html import unescape
from pathlib import Path
import hashlib
import json
import re
import time
from urllib.request import Request, urlopen

import pandas as pd

BASE_URL = "https://www.iexindia.com/market-data/day-ahead-market/market-snapshot"
USER_AGENT = "IndiaPowerMarketResearch/0.1 (public research; contact: local-project)"


@dataclass(frozen=True)
class Retrieval:
    report_start: date
    report_end: date
    url: str
    path: Path
    sha256: str


def _clean_html(value: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", value))).strip()


def parse_snapshot_html(html: str) -> pd.DataFrame:
    """Parse the rendered IEX daily table and reject unexpected schemas."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        cells = [_clean_html(cell) for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)]
        if cells:
            rows.append(cells)
    header_idx = next((i for i, row in enumerate(rows) if row and row[0] == "Date" and "Weighted MCP (Rs/MWh)" in row), None)
    if header_idx is None:
        raise ValueError("IEX daily table header was not found; source schema may have changed")
    header = rows[header_idx]
    data = [row for row in rows[header_idx + 1 :] if len(row) == len(header) and re.fullmatch(r"\d{2}-\d{2}-\d{4}", row[0])]
    frame = pd.DataFrame(data, columns=header)
    expected = {"Date", "MCP (Rs/MWh) *", "Weighted MCP (Rs/MWh)"}
    if not expected.issubset(frame.columns):
        raise ValueError(f"Unexpected IEX columns: {frame.columns.tolist()}")
    frame = frame.rename(columns={
        "Date": "delivery_date",
        "Purchase Bid (MWh)": "dam_purchase_bid_mwh",
        "Sell Bid (MWh)": "dam_sell_bid_mwh",
        "MCV (MWh)": "dam_mcv_mwh",
        "Final Scheduled Volume (MWh)": "dam_final_scheduled_volume_mwh",
        "MCP (Rs/MWh) *": "dam_mcp_inr_per_mwh",
        "Weighted MCP (Rs/MWh)": "dam_weighted_mcp_inr_per_mwh",
    })
    frame["delivery_date"] = pd.to_datetime(frame["delivery_date"], format="%d-%m-%Y")
    for col in frame.columns.drop("delivery_date"):
        frame[col] = pd.to_numeric(frame[col].str.replace(",", "", regex=False).replace("-", None), errors="coerce")
    return frame.sort_values("delivery_date").reset_index(drop=True)


def snapshot_url(start: date, end: date) -> str:
    return (f"{BASE_URL}?dp=SELECT_RANGE&fromDate={start:%d-%m-%Y}"
            f"&interval=DAILY&showGraph=false&toDate={end:%d-%m-%Y}")


def retrieve_range(start: date, end: date, raw_dir: Path, metadata_dir: Path) -> Retrieval:
    """Fetch one bounded date range and preserve immutable raw HTML plus manifest."""
    url = snapshot_url(start, end)
    request = Request(url, headers={"User-Agent": USER_AGENT})
    payload = urlopen(request, timeout=60).read()
    if b"Weighted MCP" not in payload:
        raise ValueError("IEX response did not include the daily weighted MCP table")
    digest = hashlib.sha256(payload).hexdigest()
    raw_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)
    path = raw_dir / f"iex_dam_daily_{start:%Y%m%d}_{end:%Y%m%d}_{digest[:12]}.html"
    if not path.exists():
        path.write_bytes(payload)
    manifest = {
        "source": "IEX DAM Market Snapshot", "url": url, "report_start": start.isoformat(),
        "report_end": end.isoformat(), "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "filename": path.name, "sha256": digest, "frequency": "daily", "units": "INR/MWh and MWh",
        "publication_time": "not established; output is market-clearing result",
    }
    (metadata_dir / f"{path.stem}.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return Retrieval(start, end, url, path, digest)


def collect_monthly(start: date, end: date, raw_dir: Path, metadata_dir: Path, pause_seconds: float = 1.0) -> pd.DataFrame:
    """Retrieve bounded monthly ranges, enabling resumable and polite collection."""
    periods = pd.period_range(start, end, freq="M")
    frames = []
    for period in periods:
        left = max(start, period.start_time.date())
        right = min(end, period.end_time.date())
        receipt = retrieve_range(left, right, raw_dir, metadata_dir)
        frames.append(parse_snapshot_html(receipt.path.read_text(encoding="utf-8")))
        time.sleep(pause_seconds)
    panel = pd.concat(frames, ignore_index=True).drop_duplicates("delivery_date", keep="last")
    return panel[(panel.delivery_date.dt.date >= start) & (panel.delivery_date.dt.date <= end)].sort_values("delivery_date")


def consolidate_raw_daily(raw_dir: Path) -> tuple[pd.DataFrame, dict]:
    """Build one daily panel from raw HTML and reject unsafe overlaps."""
    paths = sorted(raw_dir.glob("*.html"))
    if not paths:
        raise FileNotFoundError(f"no IEX HTML files found in {raw_dir}")

    frames = []
    file_reports = []
    expected_columns = None
    for path in paths:
        frame = parse_snapshot_html(path.read_text(encoding="utf-8"))
        if expected_columns is None:
            expected_columns = tuple(frame.columns)
        if tuple(frame.columns) != expected_columns:
            raise ValueError(f"schema drift in {path.name}: {frame.columns.tolist()}")
        file_reports.append({
            "filename": path.name,
            "rows": len(frame),
            "earliest_date": frame["delivery_date"].min().date().isoformat(),
            "latest_date": frame["delivery_date"].max().date().isoformat(),
            "duplicate_dates": int(frame["delivery_date"].duplicated().sum()),
            "missing_values": {column: int(frame[column].isna().sum()) for column in frame.columns},
        })
        frame["source_file"] = path.name
        frames.append(frame)

    combined = pd.concat(frames, ignore_index=True)
    value_columns = [column for column in expected_columns if column != "delivery_date"]
    duplicate_dates = combined["delivery_date"].duplicated(keep=False)
    conflict_dates = []
    for delivery_date, group in combined.loc[duplicate_dates].groupby("delivery_date"):
        if group[value_columns].drop_duplicates().shape[0] > 1:
            conflict_dates.append(delivery_date.date().isoformat())
    if conflict_dates:
        raise ValueError(f"conflicting overlapping IEX rows for {conflict_dates[:10]}")
    if combined["dam_weighted_mcp_inr_per_mwh"].isna().any():
        raise ValueError("missing weighted MCP in raw IEX panel")

    combined = combined.sort_values(["delivery_date", "source_file"])
    panel = combined.drop_duplicates("delivery_date", keep="first").drop(columns="source_file")
    panel = panel.reset_index(drop=True)
    dates = pd.DatetimeIndex(panel["delivery_date"].dt.normalize())
    expected_dates = pd.date_range(dates.min(), dates.max(), freq="D")
    missing_dates = expected_dates.difference(dates)
    audit = {
        "source_files": len(paths),
        "raw_rows": len(combined),
        "unique_rows": len(panel),
        "duplicate_rows": int(len(combined) - len(panel)),
        "earliest_date": dates.min().date().isoformat(),
        "latest_date": dates.max().date().isoformat(),
        "expected_rows": len(expected_dates),
        "missing_dates": [value.date().isoformat() for value in missing_dates[:25]],
        "file_reports": file_reports,
    }
    return panel, audit
