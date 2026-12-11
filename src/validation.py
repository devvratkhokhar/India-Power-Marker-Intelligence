from __future__ import annotations
import pandas as pd


def daily_completeness(frame: pd.DataFrame, date_column: str, start: str | None = None, end: str | None = None) -> dict:
    dates = pd.to_datetime(frame[date_column]).dropna().dt.normalize()
    left = pd.Timestamp(start) if start else dates.min()
    right = pd.Timestamp(end) if end else dates.max()
    expected = pd.date_range(left, right, freq="D")
    observed = pd.DatetimeIndex(dates.unique())
    missing = expected.difference(observed)
    return {"earliest_date": left.date().isoformat(), "latest_date": right.date().isoformat(),
            "expected_observations": len(expected), "observed_rows": len(frame),
            "unique_observations": len(observed), "duplicate_rows": int(dates.duplicated().sum()),
            "missing_observations": len(missing), "coverage_pct": round(100 * (len(expected)-len(missing))/len(expected), 2),
            "major_gaps": [d.date().isoformat() for d in missing[:25]]}
