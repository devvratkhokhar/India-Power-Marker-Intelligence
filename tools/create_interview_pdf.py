from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs"
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#102A43")
BLUE = colors.HexColor("#1877B9")
TEAL = colors.HexColor("#0E7490")
GREEN = colors.HexColor("#15803D")
RED = colors.HexColor("#B42318")
PALE = colors.HexColor("#EAF2F8")
INK = colors.HexColor("#243B53")
MUTED = colors.HexColor("#627D98")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Title2", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=27,
                          leading=32, textColor=NAVY, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="Sub", parent=styles["Normal"], fontName="Helvetica", fontSize=11,
                          leading=16, textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18,
                          leading=23, textColor=NAVY, spaceBefore=7, spaceAfter=9))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12,
                          leading=16, textColor=BLUE, spaceBefore=9, spaceAfter=5))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2,
                          leading=13.2, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.8,
                          leading=10, textColor=INK))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=10,
                          leading=14, textColor=NAVY, leftIndent=8, rightIndent=8, spaceAfter=3))
styles.add(ParagraphStyle(name="Q", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9.2,
                          leading=13, textColor=NAVY, spaceBefore=6, spaceAfter=2))
styles.add(ParagraphStyle(name="A", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.9,
                          leading=12.7, textColor=INK, leftIndent=7, spaceAfter=4))

def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])

def section(title):
    return [Spacer(1, 4), P(title, "H1x")]

def table(rows, widths, header=True, font=7.6):
    converted = [[P(str(cell), "Smallx") for cell in row] for row in rows]
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), .28, colors.HexColor("#CBD5E1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("FONTSIZE", (0, 0), (-1, -1), font),
    ]
    if header:
        commands += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    for i in range(1 if header else 0, len(rows)):
        if i % 2 == 0:
            commands.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8FAFC")))
    t.setStyle(TableStyle(commands))
    return t

def callout(text, color=PALE):
    t = Table([[P(text, "Callout")]], colWidths=[17.0 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("BOX", (0, 0), (-1, -1), .5, BLUE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CBD5E1")); canvas.line(1.55*cm, 1.25*cm, 19.45*cm, 1.25*cm)
    canvas.setFont("Helvetica", 7.5); canvas.setFillColor(MUTED)
    canvas.drawString(1.55*cm, .8*cm, "India Power Market Intelligence | Interview Brief")
    canvas.drawRightString(19.45*cm, .8*cm, f"Page {doc.page}")
    canvas.restoreState()

def chart(scores):
    order = scores.sort_values("mae", ascending=False)
    labels = order["model"].str.replace("_", " ").str.title()
    fig, ax = plt.subplots(figsize=(7.1, 3.0))
    bars = ax.barh(labels, order["mae"], color=["#9CC3D5", "#9CC3D5", "#D4A72C", "#1877B9", "#0E7490"])
    for b, v in zip(bars, order["mae"]): ax.text(v + 15, b.get_y()+b.get_height()/2, f"{v:.0f}", va="center", fontsize=9)
    ax.set_xlabel("MAE (INR/MWh) - lower is better"); ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=.2); ax.set_axisbelow(True); ax.set_xlim(0, order["mae"].max()*1.17)
    fig.tight_layout(); path = TMP / "forecast_mae.png"; fig.savefig(path, dpi=180, transparent=False); plt.close(fig)
    return path

scores = pd.read_csv(ROOT / "data/processed/forecast_scores.csv")
quality = json.loads((ROOT / "data/processed/market_quality_report.json").read_text())
chart_path = chart(scores)

story = []
story += [Spacer(1, 1.7*cm), P("INDIA POWER MARKET", "Title2"), P("INTELLIGENCE", "Title2"),
          Spacer(1, .35*cm), P("Interview-ready project explanation and technical deep dive", "Sub"), Spacer(1, 1.3*cm)]
story.append(callout("<b>One-line pitch:</b> I built an evidence-first research and forecasting platform for India’s IEX day-ahead electricity market. It turns raw market snapshots into an auditable daily panel, monitors unusual price conditions, and tests short-term forecasts without leaking future information."))
story += [Spacer(1, .65*cm), P("What makes this project credible", "H2x")]
story.append(table([
    ["Design choice", "Why an interviewer should care"],
    ["Auditable raw-data pipeline", "Raw IEX HTML is preserved with retrieval metadata and SHA-256 checksums, so outputs can be traced back to a source file."],
    ["No fake precision", "The project uses the daily frequency supported by aligned data rather than inventing 15-minute fundamentals."],
    ["Leakage-controlled forecasting", "Only information available before the delivery day enters the operational model; validation follows time order."],
    ["Honest scope", "Demand, solar, wind and residual-demand conclusions are intentionally held back until the source series are validated."],
], [4.5*cm, 12.5*cm]))
story += [Spacer(1, .7*cm), P("How to use this brief", "H2x"), P("Start with the 60-second answer, then use the architecture, indicators and interview Q&A as depth when the interviewer asks follow-up questions. The strongest message is not that every hypothesis was proved; it is that the research framework prevents unsupported claims.", "Bodyx"), PageBreak()]

story += section("1. The 60-second interview answer")
story.append(callout("I built a daily intelligence platform for the Indian IEX Day-Ahead Market. The core problem is that power prices react to changing market conditions, but market research often mixes data with different release times or overstates what the data proves. My pipeline collects and preserves official IEX daily snapshots, validates and consolidates them into a no-gap market panel, derives market-shape indicators, and runs expanding-window forecasts using only past information. In the current validated market-only build, Ridge regression reduced MAE to <b>403 INR/MWh</b> versus <b>468 INR/MWh</b> for a one-day naive benchmark. I also designed the system to test renewable output and residual demand, but I deliberately do not claim those results until matched demand, solar and wind data are source-audited. That separation of evidence, causality, and operational prediction is the project’s main strength."))
story += [P("What business/research problem does it solve?", "H2x"), P("It provides a reproducible way to understand and monitor short-term DAM price behavior, benchmark day-ahead price expectations, identify unusual observed market outcomes, and create a disciplined foundation for later analysis of renewables, residual demand and price stress.", "Bodyx"),
          P("Current capability versus future capability", "H2x")]
story.append(table([
    ["Available now", "Designed for once fundamental data is validated"],
    ["IEX daily market ingestion, data-quality audit, price/volume monitoring, stress proxy, time-respecting forecasts, dashboard.", "Ex-post price formation with demand and generation; renewable integration; residual-demand testing; transparent fundamental scenarios."],
], [8.5*cm, 8.5*cm]))
story += [P("Important interview wording", "H2x"), P("Say <b>“market-history benchmark”</b>, not “full electricity-price forecast.” Say <b>“observable market-stress proxy”</b>, not “physical scarcity index.” Say <b>“hypothesis designed for testing”</b>, not “residual demand causes price changes.”", "Bodyx"), PageBreak()]

story += section("2. Market context: why IEX DAM matters")
story += [P("The target is the IEX Day-Ahead Market weighted Market Clearing Price (weighted MCP), measured in INR/MWh. The day-ahead market is where buyers and sellers submit bids for electricity delivery on the next day. The cleared price and volume summarize the interaction of demand, supply offers and market conditions for the exchange - but not every physical or bilateral electricity transaction in India.", "Bodyx"),
          P("Why the weighted MCP?", "H2x"), P("It is the project’s target because it represents the market’s weighted cleared-price outcome in the official IEX snapshot. The ordinary MCP is retained separately, not silently substituted, so the price spread can be monitored as a market-shape diagnostic.", "Bodyx"),
          P("Why daily frequency?", "H2x"), P("The repository has a validated daily IEX history and does not yet have a matched, reliable 15-minute demand-and-generation history. A daily panel preserves alignment and auditability. Converting daily fundamentals into 15-minute values would create false precision and potentially introduce leakage.", "Bodyx"),
          P("Key dataset facts", "H2x")]
story.append(table([
    ["Measure", "Current validated value"],
    ["Coverage", f"{quality['start']} to {quality['end']}"],
    ["Unique daily observations", f"{quality['rows']:,}; no calendar gaps or duplicate delivery dates"],
    ["Weighted MCP median / 90th percentile", f"{quality['price_summary']['50%']:,.0f} / {quality['price_summary']['90%']:,.0f} INR/MWh"],
    ["Target", "Daily IEX DAM weighted MCP (INR/MWh)"],
], [7.5*cm, 9.5*cm]))
story += [P("Market caveat", "H2x"), callout("IEX DAM is a valuable market signal, but it is not a complete physical system model. All-India daily aggregation cannot reveal regional congestion, outages, bid-stack changes, intraday ramps, or the actual renewable resource available at each time.", colors.HexColor("#FEF3C7")), PageBreak()]

story += section("3. Architecture and data engineering")
story += [P("The project is structured as a reproducible research product, not a notebook that only works once.", "Bodyx")]
story.append(table([
    ["Layer", "What it does", "Why it matters"],
    ["Raw", "Bounded monthly IEX HTML snapshots are saved unchanged.", "Preserves source evidence and allows re-parsing."],
    ["Metadata", "Stores source URL, date range, retrieval timestamp, frequency, units and SHA-256 checksum.", "Supports provenance and detects accidental file changes."],
    ["Validation + consolidation", "Parses expected schema, rejects schema drift/conflicting overlap, deduplicates identical date overlaps, checks weighted MCP and calendar completeness.", "Prevents silent data corruption from flowing into a model."],
    ["Research panel", "Creates price, volume, bid, calendar and market-shape fields.", "Turns raw records into interpretable indicators."],
    ["Forecast + monitor", "Runs walk-forward benchmark comparison and displays the daily monitor in Streamlit.", "Makes the evidence usable while retaining model guardrails."],
], [3.2*cm, 7.1*cm, 6.7*cm]))
story += [P("Data flow", "H2x"), callout("IEX market snapshot -> immutable raw HTML + manifest -> parser/schema validation -> consolidated daily panel -> engineered indicators -> walk-forward forecasts + stress monitor -> Streamlit dashboard"),
          P("A strong technical point", "H2x"), P("When historical retrievals overlap, the consolidation step compares all value columns by delivery date. Identical rows are deduplicated; conflicting values cause a failure rather than an arbitrary choice. That is a meaningful data-governance control for a market-data system.", "Bodyx"),
          P("Tech stack", "H2x")]
story.append(table([
    ["Technology", "Use in project", "Why it was chosen"],
    ["Python", "Pipeline and research code", "Readable, strong data ecosystem, straightforward automation."],
    ["pandas / NumPy", "Parsing, panel transformations, metrics", "Reliable tabular/time-series manipulation."],
    ["scikit-learn", "Ridge and gradient-boosting models", "Reproducible baseline modelling with standard preprocessing."],
    ["pytest", "Parser, completeness, consolidation and feature tests", "Protects critical data and leakage rules from regressions."],
    ["Streamlit", "Interactive market monitor", "Fast way to expose validated outputs to a non-technical user."],
    ["PyYAML + JSON", "Versioned configuration and audit artifacts", "Human-readable governance and machine-readable outputs."],
], [3.2*cm, 6.0*cm, 7.8*cm]))
story += [PageBreak()]

story += section("4. Indicators: what they mean and why they are used")
story += [P("An indicator is included only when it has a clear interpretation and a clear boundary on what it can prove.", "Bodyx")]
story.append(table([
    ["Indicator", "Definition", "Why it is useful", "Caveat"],
    ["Weighted MCP", "Official weighted cleared DAM price.", "Forecast target; direct market outcome.", "Not a full-system price or causal measure."],
    ["MCP spread", "Weighted MCP minus MCP.", "Flags days where these two price statistics diverge unusually; part of the monitoring proxy.", "Does not identify why divergence occurred."],
    ["MCV", "Market clearing volume (MWh).", "Describes cleared exchange activity and market scale.", "Same-day outcome; excluded from operational forecast features."],
    ["Purchase / sell bids", "Submitted bid volumes.", "Supports ex-post market-shape analysis and bid/sell ratio.", "Not treated as available pre-delivery without timestamp evidence."],
    ["Bid-sell ratio", "Sell bid MWh divided by purchase bid MWh.", "Compact signal of bid-side balance in the cleared-market record.", "Not a physical supply-demand ratio."],
    ["7-day volatility", "Std. dev. of prior 7 daily prices.", "Captures recent instability without using today’s price.", "Short window; not a measure of fundamental risk."],
    ["Calendar fields", "Weekday, weekend flag, month.", "Captures recurring scheduling/seasonal pattern cheaply and transparently.", "Associative; cannot explain mechanism."],
], [3.1*cm, 4.3*cm, 5.4*cm, 4.2*cm]))
story += [P("Market stress proxy", "H2x"), P("A day is flagged when either: (1) weighted MCP is at or above its historical 90th percentile, or (2) the absolute weighted-MCP/MCP spread is at or above its 90th percentile. It flags unusual <i>observed market outcomes</i>. It does not claim a physical shortage, because demand, outages, congestion and generation availability are absent from the current data.", "Bodyx"),
          P("How to explain the indicator choice", "H2x"), callout("I chose price level and price-statistic spread because both are directly observable in the validated IEX record. I did not call it scarcity because price outcomes alone cannot distinguish demand pressure from congestion, bidding behavior, an outage, or another mechanism.", colors.HexColor("#ECFDF5")), PageBreak()]

story += section("5. Forecasting design and results")
story += [P("Forecast task: predict the next day’s weighted MCP using market history and calendar information that precedes the delivery date.", "Bodyx"), P("Features used", "H2x")]
story.append(table([
    ["Feature", "Construction", "Reason"],
    ["Price lag 1", "Previous delivery day weighted MCP.", "Strong recent-market baseline; always past information."],
    ["Price lag 7", "Weighted MCP seven days earlier.", "Tests weekly recurrence."],
    ["7-day mean", "Mean of the seven prices ending yesterday.", "Smooths noise and represents recent level."],
    ["Weekday / weekend / month", "Derived from delivery date.", "Captures stable calendar structure without looking ahead."],
], [4.0*cm, 6.2*cm, 6.8*cm]))
story += [P("How leakage is prevented", "H2x"), P("For every forecast date, the model trains only on earlier eligible dates. Price features use explicit shifts of one or seven days. Same-day prices, volumes and bids are excluded from the operational feature set. The evaluation uses an expanding window, never a random train/test split, because random splits would allow future regimes to influence the past.", "Bodyx"),
          P("Model comparison", "H2x")]
from reportlab.platypus import Image
story.append(Image(str(chart_path), width=16.8*cm, height=7.1*cm))
story += [P("Interpretation", "H2x"), P("Ridge is selected because it had the lowest walk-forward MAE: <b>403.41 INR/MWh</b>, compared with <b>468.15 INR/MWh</b> for the one-day naive benchmark. Gradient boosting was worse, so the project avoids assuming a more complex model is better. This is a good interview point: model selection follows out-of-sample evidence, not sophistication.", "Bodyx"), PageBreak()]

story += section("6. The residual-demand and renewable story")
story += [P("This is the project’s most important future research question - and its most important current limitation.", "Bodyx"), P("Residual demand definition", "H2x"), callout("Residual demand = demand energy - variable renewable generation (solar + wind). It approximates the net load that dispatchable resources must serve. If it rises, the marginal supply stack may become more expensive; however, that is a testable economic hypothesis, not an assumption."),
          P("Why residual demand can matter", "H2x"), P("Total demand alone does not describe the dispatchable requirement when solar and wind vary. Two days with the same demand can require very different thermal/hydro response if renewable output differs. Residual demand, changes in residual demand, renewable share and thermal share can therefore be tested as complementary explanatory variables.", "Bodyx"),
          P("Why it is not yet claimed", "H2x"), P("The repository has no matched historical demand series, no audited solar/wind series, and no validated NPP/CEA workbook ingestion. Building a residual-demand feature now would require guessing, interpolation or an ungoverned proxy. The code keeps it as an explicit ex-post formula and returns an unsupported scenario rather than fabricating a price impact.", "Bodyx"),
          P("Planned test once data is available", "H2x")]
story.append(table([
    ["Step", "Research control"],
    ["1. Validate sources", "Audit schema, units, category mapping, revisions, historical coverage and publication timestamps."],
    ["2. Build a matched daily panel", "Join IEX prices, demand and technology-level generation only over mutually valid dates."],
    ["3. Compare nested models", "Compare total demand, renewable output/share, residual demand, ramps and combinations."],
    ["4. Test out of sample", "Use the same time-respecting walk-forward framework; require incremental performance and stable economics."],
    ["5. Separate explanation from operations", "Realised values may explain history but enter a forecast only if release time precedes the DAM auction cutoff."],
], [4.5*cm, 12.5*cm]))
story += [PageBreak()]

story += section("7. Interview Q&A: polished answers")
qas = [
    ("Why did you choose Ridge regression?", "It is a strong regularized linear baseline for correlated lag features. Standardization plus Ridge controls coefficient instability, is easy to explain, and won the walk-forward MAE comparison. I used gradient boosting too, but it performed worse, so I selected the simpler model based on evidence."),
    ("Why not use a random split?", "Time series have order. A random split lets the model learn from future price regimes when predicting earlier periods, which overstates performance. I use an expanding window: for each forecast date, training data contains only earlier observations."),
    ("What is data leakage in this project?", "Leakage would be using any information unavailable at the forecast decision time: same-day cleared prices, same-day volumes, realised demand/generation, or later revisions. I prevent it through lagged features, time-respecting backtests, and a separate ex-post versus operational design."),
    ("Why is daily data acceptable?", "It is appropriate for the data that is validated. The goal is trustworthy inference at the frequency the sources genuinely support. I would only move to 15-minute modelling after validating aligned 15-minute demand, generation and publication-time data."),
    ("What does the stress proxy tell us?", "It tells us that the market outcome is unusual relative to its own history - a high weighted price or unusually wide difference between price statistics. It is a monitoring label, not proof of physical scarcity."),
    ("What would you improve next?", "First, ingest and audit authoritative NPP/CEA and solar/wind sources. Then build a versioned matched panel, enforce an availability ledger, test residual-demand models out of sample, and add regional/intraday data only when source alignment supports it."),
    ("How would you productionize it?", "I would schedule source retrieval with retries and alerts, persist versioned raw and processed tables, add data contracts and drift tests, store every forecast with feature timestamp lineage, monitor error by regime, and expose read-only dashboard/API views."),
]
for q, a in qas:
    story += [P("Q: " + q, "Q"), P("A: " + a, "A")]
story += [PageBreak()]

story += section("8. Strengths, limitations, and closing statement")
story += [P("What I would emphasize as strengths", "H2x")]
story.append(table([
    ["Strength", "Evidence"],
    ["Reproducibility", "Immutable raw snapshots, manifests, checksums, deterministic parsing and tests."],
    ["Methodological discipline", "Time-ordered evaluation; no same-day market outcome as an operational input."],
    ["Appropriate model selection", "Complex gradient boosting is rejected because it underperformed the Ridge baseline."],
    ["Honest evidence boundary", "No renewable or residual-demand conclusion is manufactured without matched data."],
    ["Practical delivery", "A Streamlit monitor turns curated research outputs into an inspectable interface."],
], [5.2*cm, 11.8*cm]))
story += [P("Known limitations", "H2x")]
story.append(table([
    ["Limitation", "How I would state it in an interview"],
    ["No fundamentals in current panel", "The present model is predictive from market history, not explanatory of physical price formation."],
    ["Daily all-India aggregation", "It can miss intraday ramps, regional constraints and local renewable conditions."],
    ["IEX is not the full electricity system", "It represents exchange-cleared activity rather than every bilateral or regulated transaction."],
    ["Publication timing not established for all sources", "I do not assume a realised value was available before the forecast decision."],
], [6.0*cm, 11.0*cm]))
story += [P("Strong closing statement", "H2x"), callout("The project is intentionally evidence-first. I did not optimize for the most impressive-looking model; I optimized for a research pipeline where every result can be traced to a source, every forecast respects information timing, and every unanswered market question is clearly labeled as unanswered. That makes the current result useful and the next phase scientifically credible.", colors.HexColor("#ECFDF5")),
          Spacer(1, .4*cm), P("Project facts used in this brief: repository documentation and processed IEX outputs, audited through 13 September 2026. Metrics are conditional on the validated IEX-only daily sample.", "Smallx")]

doc = SimpleDocTemplate(str(OUT / "India_Power_Market_Intelligence_Interview_Brief.pdf"), pagesize=A4,
                        rightMargin=1.55*cm, leftMargin=1.55*cm, topMargin=1.45*cm, bottomMargin=1.65*cm,
                        title="India Power Market Intelligence - Interview Brief", author="Project Team")
doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(OUT / "India_Power_Market_Intelligence_Interview_Brief.pdf")
