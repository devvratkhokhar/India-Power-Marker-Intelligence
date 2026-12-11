import pandas as pd
from src.data.iex_dam import parse_snapshot_html
from src.data.iex_dam import consolidate_raw_daily
from src.validation import daily_completeness


def test_completeness_finds_missing_day():
    frame = pd.DataFrame({"date": pd.to_datetime(["2024-01-01", "2024-01-03"])})
    result = daily_completeness(frame, "date")
    assert result["missing_observations"] == 1
    assert result["coverage_pct"] == 66.67


def test_iex_parser_reads_daily_row():
    html = """<table><tr><th>Date</th><th>Purchase Bid (MWh)</th><th>Sell Bid (MWh)</th><th>MCV (MWh)</th><th>Final Scheduled Volume (MWh)</th><th>MCP (Rs/MWh) *</th><th>Weighted MCP (Rs/MWh)</th></tr><tr><td>01-04-2023</td><td>1</td><td>2</td><td>3</td><td>4</td><td>5000</td><td>4900</td></tr></table>"""
    result = parse_snapshot_html(html)
    assert result.loc[0, "dam_weighted_mcp_inr_per_mwh"] == 4900


def test_raw_consolidation_deduplicates_identical_overlap(tmp_path):
    html = """<table><tr><th>Date</th><th>Purchase Bid (MWh)</th><th>Sell Bid (MWh)</th><th>MCV (MWh)</th><th>Final Scheduled Volume (MWh)</th><th>MCP (Rs/MWh) *</th><th>Weighted MCP (Rs/MWh)</th></tr><tr><td>01-04-2023</td><td>1</td><td>2</td><td>3</td><td>4</td><td>5000</td><td>4900</td></tr></table>"""
    (tmp_path / "a.html").write_text(html, encoding="utf-8")
    (tmp_path / "b.html").write_text(html, encoding="utf-8")
    panel, audit = consolidate_raw_daily(tmp_path)
    assert len(panel) == 1
    assert audit["duplicate_rows"] == 1
    assert audit["missing_dates"] == []
