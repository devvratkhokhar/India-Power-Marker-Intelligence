from __future__ import annotations
import argparse
import json
from datetime import date
from pathlib import Path
import pandas as pd

from src.data.iex_dam import collect_monthly
from src.models import baseline_forecasts, score_baselines
from src.validation import daily_completeness


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2022-04-01")
    parser.add_argument("--end", default=date.today().isoformat())
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    raw, metadata, processed = root / "data/raw", root / "data/metadata", root / "data/processed"
    processed.mkdir(parents=True, exist_ok=True)
    target = processed / "iex_dam_daily.csv"
    if args.fetch:
        frame = collect_monthly(pd.Timestamp(args.start).date(), pd.Timestamp(args.end).date(), raw, metadata)
        frame.to_csv(target, index=False)
    else:
        frame = pd.read_csv(target, parse_dates=["delivery_date"])
    audit = daily_completeness(frame, "delivery_date", args.start, args.end)
    (processed / "iex_dam_daily_completeness.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    scores = score_baselines(baseline_forecasts(frame, "dam_weighted_mcp_inr_per_mwh"), "dam_weighted_mcp_inr_per_mwh")
    scores.to_csv(processed / "baseline_leaderboard.csv", index=False)
    print(json.dumps(audit, indent=2))
    print(scores.to_string(index=False))


if __name__ == "__main__":
    main()
