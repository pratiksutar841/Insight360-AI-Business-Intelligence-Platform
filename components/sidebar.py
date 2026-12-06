"""
====================================================
DecisionAI Sidebar
====================================================

Reusable Streamlit sidebar.
"""

from pathlib import Path

import streamlit as st

from utils.gpt_engine import is_gemini_configured

DATASETS_DIR = Path(__file__).resolve().parent.parent / "datasets"


def _get_sample_datasets():
    """Return sorted sample dataset filenames from datasets/."""
    if not DATASETS_DIR.exists():
        return []
    return sorted(p.name for p in DATASETS_DIR.glob("*.csv"))


def render_sidebar():
    """
    Render the application sidebar.

    Returns
    -------
    uploaded_file : UploadedFile
    page : str
    """

    with st.sidebar:

        st.title("📊 DecisionAI")

        st.caption("AI-Powered Business Intelligence")

        st.divider()

        # ------------------------------------
        # Dataset Upload & Sample Switcher
        # ------------------------------------

        st.subheader("📁 Dataset")

        uploaded_file = st.file_uploader(
            "Upload CSV Dataset",
            type=["csv", "xlsx", "xls"],
            help="Upload a business dataset in CSV or Excel format."
        )

        sample_files = _get_sample_datasets()
        if sample_files:
            with st.expander("⚡ Sample Datasets", expanded=False):
                selected_sample = st.selectbox(
                    "Choose a Sample Dataset",
                    options=sample_files,
                    index=sample_files.index("retail.csv") if "retail.csv" in sample_files else 0,
                    key="sample_dataset_choice",
                )
                if st.button("⚡ Load Sample Dataset", use_container_width=True):
                    st.session_state["sample_dataset_to_load"] = str(DATASETS_DIR / selected_sample)

        st.divider()

        # ------------------------------------
        # AI Status
        # ------------------------------------

        st.subheader("🤖 AI")

        if is_gemini_configured():
            st.success("✅ Gemini Connected")
            st.caption("Model: Gemini 3.5 Flash Lite")
        else:
            st.warning("⚠️ Gemini Key Not Set")
            st.caption("Analytics, Charts & Simulator work offline. Add GEMINI_API_KEY in .env for AI chat/reports.")

        st.divider()

        # ------------------------------------
        # Navigation
        # ------------------------------------

        st.subheader("🧭 Navigation")

        page = st.radio(
            "Select Page",
            [
                "Overview",
                "Dashboard",
                "Forecasting",
                "What-If Simulator",
                "Smart Segments",
                "AI Assistant",
                "Reports",
                "Export"
            ]
        )

        st.divider()

        # ------------------------------------
        # Footer
        # ------------------------------------

        st.caption("DecisionAI v1.1")
        st.caption("Built with ❤️ using Streamlit + Gemini")

    return uploaded_file, page