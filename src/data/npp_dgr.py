"""NPP Daily Generation Report provenance and URL construction.

This module intentionally does not infer technology values from XLS files until the
report schema has been audited across the full sample.
"""
from __future__ import annotations
from datetime import date


def report_url(report_number: int, report_date: date, extension: str = "xls") -> str:
    if extension not in {"xls", "pdf"}:
        raise ValueError("extension must be xls or pdf")
    return ("https://npp.gov.in/public-reports/cea/daily/dgr/"
            f"{report_date:%d-%m-%Y}/dgr{report_number}-{report_date:%Y-%m-%d}.{extension}")
