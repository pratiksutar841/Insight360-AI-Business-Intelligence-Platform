"""
====================================================
DecisionAI Export Page
====================================================

Export datasets, KPIs and AI reports.
"""

import streamlit as st
import streamlit.components.v1 as components

from utils.analytics import calculate_kpis
from utils.anomaly_detector import detect_anomalies
from utils.dataset_detector import detect_dataset_type
from utils.domain_router import get_domain_kpis
from utils.dynamic_recommendation import generate_recommendations

from utils.export import (
    export_csv,
    export_complete_workbook,
    export_json,
    export_ai_report,
    export_html_brief,
    export_presentation_slides
)


def render_export(clean_df):
    """
    Render Export page.

    Parameters
    ----------
    clean_df : pandas.DataFrame
        Cleaned dataset.
    """

    st.header("📥 Export Center")

    st.write(
        "Download your cleaned dataset, KPI reports, "
        "and AI-generated reports."
    )

    # ====================================================
    # Dataset Export
    # ====================================================

    st.subheader("📁 Dataset")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(

            label="⬇ Download CSV",

            data=export_csv(clean_df),

            file_name="decisionai_dataset.csv",

            mime="text/csv",

            use_container_width=True

        )

    with col2:

        st.download_button(

            label="⬇ Download Excel",

            data=export_complete_workbook(clean_df),

            file_name="decisionai_workbook.xlsx",

            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),

            use_container_width=True

        )

    st.divider()

    # ====================================================
    # KPI Export
    # ====================================================

    st.subheader("📊 KPI Report")

    st.download_button(

        label="⬇ Download KPI JSON",

        data=export_json(
            calculate_kpis(clean_df)
        ),

        file_name="decisionai_kpis.json",

        mime="application/json",

        use_container_width=True

    )

    st.divider()



    # ====================================================
    # AI Report
    # ====================================================

    st.subheader("🤖 AI Report")

    history = st.session_state.get("chat_history", [])

    formatted_chat = ""

    for msg in history:
        role = "User" if msg["role"] == "user" else "DecisionAI"

        formatted_chat += (
            f"{role}:\n"
            f"{msg['content']}\n\n"
        )

    report = export_ai_report(

        executive_summary=st.session_state.get(
            "executive_summary",
            ""
        ),

        recommendations=st.session_state.get(
            "ai_recommendations",
            ""
        ),

        chat_history=formatted_chat

    )

    st.download_button(
        label="⬇ Download AI Report",
        data=report,
        file_name="decisionai_ai_report.txt",
        mime="text/plain",
        width="stretch"
    )

    st.divider()

    # ====================================================
    # Shareable HTML Executive Brief
    # ====================================================

    st.subheader("🌐 Shareable HTML Executive Brief")
    st.caption("Self-contained executive report you can open in any browser or save as PDF.")

    detected = detect_dataset_type(clean_df)
    domain = detected.get("domain", "Generic")
    kpis = get_domain_kpis(clean_df, domain)
    anomalies = detect_anomalies(clean_df)
    recs = generate_recommendations(clean_df, domain)
    summary_text = st.session_state.get("executive_summary", "")

    html_brief = export_html_brief(
        clean_df,
        domain=domain,
        kpis=kpis,
        executive_summary=summary_text,
        recommendations=recs,
        anomalies=anomalies,
    )

    st.download_button(
        label="⬇ Download HTML Executive Brief",
        data=html_brief,
        file_name="decisionai_executive_brief.html",
        mime="text/html",
        use_container_width=True
    )

    st.divider()

    # ====================================================
    # Interactive Presentation Slide Deck
    # ====================================================

    st.subheader("📽️ One-Click Presentation Slide Deck")
    st.caption("5-slide interactive presentation with arrow-key navigation and fullscreen mode.")

    slides_bytes = export_presentation_slides(
        clean_df,
        domain=domain,
        kpis=kpis,
        executive_summary=summary_text,
        recommendations=recs,
        anomalies=anomalies,
    )

    st.download_button(
        label="⬇ Download Interactive Slide Deck (HTML)",
        data=slides_bytes,
        file_name="decisionai_presentation.html",
        mime="text/html",
        use_container_width=True,
    )

    if st.checkbox("👀 Preview Slides Here"):
        components.html(slides_bytes.decode("utf-8"), height=520, scrolling=False)