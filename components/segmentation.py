"""
====================================================
DecisionAI Smart Segments & NL Filter Page
====================================================
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.dataset_detector import detect_dataset_type
from utils.gpt_engine import ask_llm, is_gemini_configured
from utils.segmentation import (
    apply_filter_spec,
    build_nl_filter_prompt,
    fallback_filter_spec,
    get_segment_features,
    parse_filter_spec,
    run_kmeans_segmentation,
)


def render_segmentation(df: pd.DataFrame):
    """Render Smart Segmentation & Natural-Language Filter page."""
    st.header("🧩 Smart Segments & AI Filter")
    st.caption(
        "Auto-cluster records into business tiers and slice your dataset using plain English."
    )

    if df is None or df.empty:
        st.warning("No dataset loaded.")
        return

    tab_seg, tab_filter = st.tabs(["🎯 Auto-Segmentation (K-Means)", "🔍 Natural-Language Filter"])

    # --------------------------------------------------
    # Tab 1: Auto-Segmentation
    # --------------------------------------------------
    with tab_seg:
        features = get_segment_features(df)
        if len(features) < 2:
            st.info("At least 2 non-ID numeric columns with variance are needed for smart segmentation.")
        else:
            c1, c2 = st.columns([3, 1])
            with c1:
                selected_features = st.multiselect(
                    "Clustering Features",
                    options=features,
                    default=features[: min(3, len(features))],
                )
            with c2:
                n_clusters = st.slider("Segments (Tiers)", 2, 5, 3)

            seg_df, profile_df, err = run_kmeans_segmentation(
                df,
                feature_cols=selected_features,
                n_clusters=n_clusters,
            )

            if err:
                st.warning(err)
            else:
                st.subheader("📊 Segment Profile")
                st.dataframe(profile_df, use_container_width=True, hide_index=True)

                col_a, col_b = st.columns(2)
                with col_a:
                    bar_fig = px.bar(
                        profile_df,
                        x="Segment",
                        y="Records",
                        color="Segment",
                        text="Share %",
                        title="Records per Segment",
                        template="plotly_dark",
                    )
                    bar_fig.update_layout(showlegend=False)
                    st.plotly_chart(bar_fig, use_container_width=True)

                with col_b:
                    scatter_df = seg_df.head(1500)
                    scatter_fig = px.scatter(
                        scatter_df,
                        x=selected_features[0],
                        y=selected_features[1],
                        color="Segment",
                        title=f"{selected_features[0]} vs {selected_features[1]} by Segment",
                        template="plotly_dark",
                    )
                    st.plotly_chart(scatter_fig, use_container_width=True)

                st.download_button(
                    "⬇ Download Segmented Dataset (CSV)",
                    data=seg_df.to_csv(index=False).encode("utf-8"),
                    file_name="decisionai_segmented.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

                st.divider()
                if st.button("🤖 Generate Segment Action Plan", use_container_width=True):
                    domain = detect_dataset_type(df).get("domain", "Generic")
                    prompt = f"""
You are a Growth & Customer Strategy Consultant analyzing a {domain} dataset.

K-Means Segmentation Profile:
{profile_df.to_string(index=False)}

In under 180 words, recommend one concrete business action for each segment (especially High-Value vs At-Risk/Low).
"""
                    with st.spinner("Generating segment strategy..."):
                        st.session_state["segment_ai_playbook"] = ask_llm(prompt)

                if st.session_state.get("segment_ai_playbook"):
                    st.markdown("### 🧠 AI Segment Playbook")
                    st.markdown(st.session_state["segment_ai_playbook"])

    # --------------------------------------------------
    # Tab 2: Natural-Language Filter
    # --------------------------------------------------
    with tab_filter:
        st.subheader("🔍 Filter Data Using Plain English")
        st.caption("Examples: 'Show rows where Profit < 0' · 'Region = West and Sales > 500'")

        nl_query = st.text_input(
            "Filter Request",
            placeholder="e.g., Profit < 0 or Sales > 1000",
            key="nl_filter_query",
        )

        if st.button("⚡ Apply AI Filter", use_container_width=True) and nl_query.strip():
            spec = None
            if is_gemini_configured():
                raw = ask_llm(build_nl_filter_prompt(df, nl_query))
                spec = parse_filter_spec(raw, df)
            if spec is None:
                spec = fallback_filter_spec(df, nl_query)

            if spec is None:
                st.warning(
                    "Could not map that request to dataset columns. "
                    "Try mentioning exact column names like `Profit < 0` or `Region = West`."
                )
            else:
                st.session_state["nl_filter_spec"] = spec

        active_spec = st.session_state.get("nl_filter_spec")
        if active_spec:
            filtered_df = apply_filter_spec(df, active_spec)
            c_left, c_right = st.columns([3, 1])
            with c_left:
                st.success(
                    f"Filter: **{active_spec.get('summary', '')}** · "
                    f"Matched **{len(filtered_df):,}** of **{len(df):,}** rows."
                )
            with c_right:
                if st.button("✖ Clear Filter", use_container_width=True):
                    st.session_state.pop("nl_filter_spec", None)
                    st.rerun()

            st.dataframe(filtered_df.head(200), use_container_width=True, hide_index=True)
            st.download_button(
                "⬇ Download Filtered Rows (CSV)",
                data=filtered_df.to_csv(index=False).encode("utf-8"),
                file_name="decisionai_filtered.csv",
                mime="text/csv",
                use_container_width=True,
            )
