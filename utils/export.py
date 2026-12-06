"""
====================================================
DecisionAI Export Utilities
====================================================

Handles exporting data, reports, and AI outputs.

Part A
-------
✓ CSV Export
✓ Excel Export
✓ Text Export
✓ JSON Export
"""

import html
import json
from datetime import datetime
from io import BytesIO

import pandas as pd


# ====================================================
# Export DataFrame as CSV
# ====================================================

def export_csv(df):
    """
    Returns CSV bytes for download.
    """

    return df.to_csv(index=False).encode("utf-8")


# ====================================================
# Export DataFrame as Excel
# ====================================================

def export_excel(df, sheet_name="DecisionAI"):
    """
    Returns an Excel workbook as bytes.
    """

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

    output.seek(0)

    return output.getvalue()


# ====================================================
# Export Text Report
# ====================================================

def export_text(text):
    """
    Returns UTF-8 encoded text.
    """

    if text is None:
        text = ""

    return text.encode("utf-8")


# ====================================================
# Export Dictionary as JSON
# ====================================================

def export_json(data):
    """
    Returns formatted JSON bytes.
    """

    json_data = json.dumps(
        data,
        indent=4,
        default=str
    )

    return json_data.encode("utf-8")
# ====================================================
# Imports
# ====================================================

from .analytics import calculate_kpis
from .business_recommendations_v2 import (
    generate_business_recommendations
)


# ====================================================
# Export KPI Report
# ====================================================

def export_kpi_report(df):
    """
    Export KPIs as JSON bytes.
    """

    kpis = calculate_kpis(df)

    return export_json(kpis)


# ====================================================
# Export AI Report
# ====================================================

def export_ai_report(
    executive_summary="",
    recommendations="",
    chat_history=""
):
    """
    Combines AI outputs into one report.
    """

    report = f"""
===============================
DecisionAI Report
===============================

EXECUTIVE SUMMARY

{executive_summary}


===============================
BUSINESS RECOMMENDATIONS
===============================

{recommendations}


===============================
AI CHAT
===============================

{chat_history}
"""

    return export_text(report)


# ====================================================
# Export Recommendation Report
# ====================================================

def export_recommendation_report(df):
    """
    Export recommendations as JSON.
    """

    recommendations = generate_business_recommendations(df)

    return export_json(recommendations)


# ====================================================
# Export Complete Excel Workbook
# ====================================================

def export_complete_workbook(
    cleaned_df,
    sheet_name="Cleaned Data"
):
    """
    Creates a multi-sheet Excel workbook.

    Sheets
    ------
    1. Cleaned Data
    2. KPIs
    3. Recommendations
    """

    output = BytesIO()

    kpis = calculate_kpis(cleaned_df)

    recommendations = generate_business_recommendations(
        cleaned_df
    )

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        # ---------------------------
        # Cleaned Data
        # ---------------------------

        cleaned_df.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

        # ---------------------------
        # KPI Sheet
        # ---------------------------

        pd.DataFrame(
            list(kpis.items()),
            columns=["KPI", "Value"]
        ).to_excel(
            writer,
            sheet_name="KPIs",
            index=False
        )

        # ---------------------------
        # Recommendation Sheet
        # ---------------------------

        pd.DataFrame({
            "Recommendation":
            recommendations
        }).to_excel(
            writer,
            sheet_name="Recommendations",
            index=False
        )

    output.seek(0)

    return output.getvalue()


# ====================================================
# Export Everything
# ====================================================

def export_everything(
    cleaned_df,
    executive_summary="",
    recommendations="",
    chat_history=""
):
    """
    Returns all downloadable exports.
    """

    return {

        "csv":
            export_csv(cleaned_df),

        "excel":
            export_complete_workbook(cleaned_df),

        "json":
            export_json(
                calculate_kpis(cleaned_df)
            ),

        "report":
            export_ai_report(
                executive_summary,
                recommendations,
                chat_history
            )

    }


# ====================================================
# Export Shareable HTML Executive Brief
# ====================================================

def export_html_brief(
    df,
    domain="Generic",
    kpis=None,
    executive_summary="",
    recommendations=None,
    anomalies=None,
):
    """
    Generate a self-contained, shareable HTML executive brief.
    """
    kpis = kpis if isinstance(kpis, dict) else calculate_kpis(df)
    recommendations = recommendations or []
    anomalies = anomalies or []

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows, cols = df.shape
    missing_pct = round(float(df.isna().sum().sum()) / max(rows * max(cols, 1), 1) * 100, 2)

    kpi_cards = "".join(
        f"""
        <div class="card">
            <div class="card-label">{html.escape(str(k))}</div>
            <div class="card-value">{html.escape(str(v))}</div>
        </div>
        """
        for k, v in list(kpis.items())[:12]
    )

    if anomalies:
        anomaly_items = "".join(
            f"""
            <li>
                <span class="badge badge-{html.escape(str(a.get('severity', 'Info')).lower())}">
                    {html.escape(str(a.get('severity', 'Info')))}
                </span>
                <strong>{html.escape(str(a.get('title', 'Anomaly')))}:</strong>
                {html.escape(str(a.get('detail', '')))}
            </li>
            """
            for a in anomalies[:6]
        )
    else:
        anomaly_items = "<li>No major statistical anomalies detected.</li>"

    if isinstance(recommendations, dict):
        rec_list = recommendations.get("insights", [])
    elif isinstance(recommendations, list):
        rec_list = recommendations
    elif isinstance(recommendations, str) and recommendations.strip():
        rec_list = [line.strip("-• ") for line in recommendations.splitlines() if line.strip()]
    else:
        rec_list = []

    rec_items = "".join(
        f"<li>{html.escape(str(r))}</li>" for r in rec_list[:10]
    ) or "<li>Upload a dataset and generate recommendations in Overview or Reports.</li>"

    summary_html = html.escape(str(executive_summary or "No AI executive summary generated yet.")).replace("\n", "<br>")

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>DecisionAI Executive Brief — {html.escape(str(domain))}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #0f172a; color: #e2e8f0; line-height: 1.6; }}
  .container {{ max-width: 980px; margin: 32px auto; padding: 32px; background: #1e293b; border-radius: 16px; box-shadow: 0 20px 40px rgba(0,0,0,0.35); }}
  .header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 1px solid #334155; padding-bottom: 16px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 26px; color: #f8fafc; }}
  h2 {{ font-size: 18px; color: #38bdf8; margin-top: 28px; border-left: 4px solid #38bdf8; padding-left: 10px; }}
  .meta {{ color: #94a3b8; font-size: 13px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 14px; margin-top: 12px; }}
  .card {{ background: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 14px; }}
  .card-label {{ font-size: 12px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.04em; }}
  .card-value {{ font-size: 20px; font-weight: 700; color: #f8fafc; margin-top: 6px; }}
  .box {{ background: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 16px; }}
  ul {{ margin: 8px 0 0 18px; padding: 0; }}
  li {{ margin-bottom: 8px; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; margin-right: 6px; }}
  .badge-high {{ background: #7f1d1d; color: #fecaca; }}
  .badge-medium {{ background: #78350f; color: #fde68a; }}
  .badge-info {{ background: #1e3a8a; color: #bfdbfe; }}
  .footer {{ margin-top: 32px; font-size: 12px; color: #64748b; text-align: center; border-top: 1px solid #334155; padding-top: 14px; }}
  @media print {{ body {{ background: #fff; color: #111; }} .container {{ box-shadow: none; background: #fff; }} .card, .box {{ background: #f8fafc; border-color: #cbd5e1; }} .card-value, h1 {{ color: #0f172a; }} }}
</style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1>DecisionAI Executive Brief</h1>
        <div class="meta">Domain: {html.escape(str(domain))} · Rows: {rows:,} · Columns: {cols} · Missing: {missing_pct}%</div>
      </div>
      <div class="meta">Generated {html.escape(generated_at)}</div>
    </div>

    <h2>Key Performance Indicators</h2>
    <div class="grid">{kpi_cards or '<div class="card"><div class="card-label">Status</div><div class="card-value">No KPIs detected</div></div>'}</div>

    <h2>Executive Summary</h2>
    <div class="box">{summary_html}</div>

    <h2>Proactive Anomaly Radar</h2>
    <div class="box"><ul>{anomaly_items}</ul></div>

    <h2>Strategic Recommendations</h2>
    <div class="box"><ul>{rec_items}</ul></div>

    <div class="footer">Generated by DecisionAI · Shareable HTML Brief (use browser Print → Save as PDF for PDF copy)</div>
  </div>
</body>
</html>
"""
    return doc.encode("utf-8")


# ====================================================
# Export Interactive Presentation Slide Deck
# ====================================================

def export_presentation_slides(
    df,
    domain="Generic",
    kpis=None,
    executive_summary="",
    recommendations=None,
    anomalies=None,
):
    """
    Generate a self-contained 5-slide interactive HTML presentation deck.
    """
    kpis = kpis if isinstance(kpis, dict) else calculate_kpis(df)
    anomalies = anomalies or []
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows, cols = df.shape
    completeness = round(
        (1.0 - float(df.isna().sum().sum()) / max(rows * max(cols, 1), 1)) * 100,
        1,
    )

    if isinstance(recommendations, dict):
        rec_list = recommendations.get("insights", [])
    elif isinstance(recommendations, list):
        rec_list = recommendations
    elif isinstance(recommendations, str) and recommendations.strip():
        rec_list = [line.strip("-• ") for line in recommendations.splitlines() if line.strip()]
    else:
        rec_list = []

    kpi_grid = "".join(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{html.escape(str(k))}</div>
            <div class="kpi-val">{html.escape(str(v))}</div>
        </div>
        """
        for k, v in list(kpis.items())[:8]
    ) or '<div class="kpi-card"><div class="kpi-label">Dataset</div><div class="kpi-val">Ready</div></div>'

    anomaly_cards = "".join(
        f"""
        <div class="item-card">
            <span class="tag tag-{html.escape(str(a.get('severity', 'Info')).lower())}">{html.escape(str(a.get('severity', 'Info')))}</span>
            <strong>{html.escape(str(a.get('title', 'Anomaly')))}</strong>
            <p>{html.escape(str(a.get('detail', '')))}</p>
        </div>
        """
        for a in anomalies[:4]
    ) or '<div class="item-card"><strong>All Clear</strong><p>No major statistical anomalies detected.</p></div>'

    rec_items = "".join(
        f"<li>{html.escape(str(r))}</li>" for r in rec_list[:6]
    ) or "<li>Explore KPIs and run What-If scenarios to benchmark targets.</li>"

    summary_clean = html.escape(
        str(executive_summary or "Automated executive analysis complete across dataset KPIs and patterns.")
    ).replace("\n", "<br>")

    slides_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>DecisionAI Deck — {html.escape(str(domain))}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #020617; color: #f8fafc; }}
  .deck {{ width: 100vw; height: 100vh; display: flex; flex-direction: column; justify-content: space-between; padding: 28px 44px; background: radial-gradient(circle at top right, #1e293b, #020617 70%); }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; color: #94a3b8; font-size: 13px; }}
  .slide {{ display: none; flex: 1; padding: 24px 0; overflow-y: auto; }}
  .slide.active {{ display: flex; flex-direction: column; justify-content: center; animation: fadeIn 0.25s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  h1 {{ font-size: 40px; margin: 0 0 12px 0; background: linear-gradient(90deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
  h2 {{ font-size: 28px; margin: 0 0 20px 0; color: #38bdf8; }}
  .subtitle {{ font-size: 18px; color: #cbd5e1; max-width: 720px; }}
  .stats-row {{ display: flex; gap: 18px; margin-top: 28px; flex-wrap: wrap; }}
  .stat-pill {{ background: rgba(15,23,42,0.85); border: 1px solid #334155; padding: 14px 22px; border-radius: 12px; }}
  .stat-pill span {{ display: block; font-size: 12px; color: #94a3b8; text-transform: uppercase; }}
  .stat-pill strong {{ font-size: 22px; color: #f8fafc; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }}
  .kpi-card, .item-card {{ background: rgba(15,23,42,0.85); border: 1px solid #334155; border-radius: 12px; padding: 16px; }}
  .kpi-label {{ font-size: 12px; color: #94a3b8; text-transform: uppercase; }}
  .kpi-val {{ font-size: 24px; font-weight: 700; margin-top: 8px; color: #f8fafc; }}
  .item-card {{ margin-bottom: 12px; }}
  .item-card p {{ margin: 6px 0 0 0; color: #cbd5e1; font-size: 14px; }}
  .tag {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; margin-right: 8px; }}
  .tag-high {{ background: #7f1d1d; color: #fecaca; }}
  .tag-medium {{ background: #78350f; color: #fde68a; }}
  .tag-info {{ background: #1e3a8a; color: #bfdbfe; }}
  .summary-box {{ background: rgba(15,23,42,0.85); border: 1px solid #334155; border-radius: 12px; padding: 20px; font-size: 16px; line-height: 1.65; color: #e2e8f0; }}
  ul {{ font-size: 17px; line-height: 1.7; padding-left: 22px; }}
  li {{ margin-bottom: 10px; }}
  .controls {{ display: flex; justify-content: space-between; align-items: center; border-top: 1px solid #1e293b; padding-top: 14px; }}
  button {{ background: #1e293b; color: #f8fafc; border: 1px solid #334155; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 14px; }}
  button:hover {{ background: #38bdf8; color: #020617; border-color: #38bdf8; }}
</style>
</head>
<body>
  <div class="deck">
    <div class="topbar">
      <span>📊 DecisionAI Executive Deck · {html.escape(str(domain))}</span>
      <span>{html.escape(generated_at)}</span>
    </div>

    <div class="slide active">
      <h1>DecisionAI Business Intelligence Brief</h1>
      <p class="subtitle">Automated executive summary, verified KPIs, anomaly detection, and strategic action items for the <strong>{html.escape(str(domain))}</strong> dataset.</p>
      <div class="stats-row">
        <div class="stat-pill"><span>Domain</span><strong>{html.escape(str(domain))}</strong></div>
        <div class="stat-pill"><span>Total Rows</span><strong>{rows:,}</strong></div>
        <div class="stat-pill"><span>Columns</span><strong>{cols}</strong></div>
        <div class="stat-pill"><span>Completeness</span><strong>{completeness}%</strong></div>
      </div>
    </div>

    <div class="slide">
      <h2>Key Performance Indicators</h2>
      <div class="kpi-grid">{kpi_grid}</div>
    </div>

    <div class="slide">
      <h2>Proactive Anomaly &amp; Risk Radar</h2>
      {anomaly_cards}
    </div>

    <div class="slide">
      <h2>Executive Summary</h2>
      <div class="summary-box">{summary_clean}</div>
    </div>

    <div class="slide">
      <h2>Recommended Actions &amp; Next Steps</h2>
      <div class="summary-box"><ul>{rec_items}</ul></div>
    </div>

    <div class="controls">
      <div>
        <button onclick="moveSlide(-1)">← Previous</button>
        <button onclick="moveSlide(1)">Next →</button>
      </div>
      <span id="counter" style="color:#94a3b8;font-size:14px;">Slide 1 / 5</span>
      <button onclick="toggleFull()">⛶ Fullscreen</button>
    </div>
  </div>

<script>
  let idx = 0;
  const slides = document.querySelectorAll('.slide');
  const counter = document.getElementById('counter');
  function showSlide(n) {{
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle('active', i === idx));
    counter.textContent = `Slide ${{idx + 1}} / ${{slides.length}}`;
  }}
  function moveSlide(delta) {{ showSlide(idx + delta); }}
  function toggleFull() {{
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  }}
  document.addEventListener('keydown', (e) => {{
    if (e.key === 'ArrowRight' || e.key === ' ') moveSlide(1);
    if (e.key === 'ArrowLeft') moveSlide(-1);
  }});
</script>
</body>
</html>
"""
    return slides_html.encode("utf-8")