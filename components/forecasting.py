"""
====================================================
DecisionAI Forecasting Page
====================================================
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.dataset_detector import detect_dataset_type
from utils.forecasting import (
    detect_date_columns,
    detect_forecast_metrics,
    run_forecast,
)
from utils.gpt_engine import ask_llm


def render_forecasting(df: pd.DataFrame):
    """Render AI Forecasting & Time-Series Predictor page."""
    st.header("🔮 AI Forecasting & Trend Predictor")
    st.caption(
        "Statistical time-series forecasting with 95% confidence bounds and AI commentary."
    )

    if df is None or df.empty:
        st.warning("No dataset loaded.")
        return

    date_cols = detect_date_columns(df)
    metric_cols = detect_forecast_metrics(df)

    if not date_cols:
        st.info(
            "📅 No date/time column detected in this dataset. "
            "Time-series forecasting requires a date column (e.g., Order Date, Month, Timestamp). "
            "Try **retail.csv**, **transactions.csv**, or **Fashion_Retail_Sales.csv** from Sample Datasets."
        )
        return

    if not metric_cols:
        st.info("No suitable numeric metric columns found for forecasting.")
        return

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        date_col = st.selectbox("Date Column", date_cols)
    with col2:
        metric_col = st.selectbox("Metric to Forecast", metric_cols)
    with col3:
        freq_label = st.selectbox("Frequency", ["Monthly", "Weekly", "Daily"], index=0)
    with col4:
        horizon = st.slider("Forecast Horizon", 3, 12, 6)

    freq_map = {"Monthly": "ME", "Weekly": "W", "Daily": "D"}
    agg_mode = st.radio("Period Aggregation", ["sum", "mean"], horizontal=True)

    result_df, summary, err = run_forecast(
        df,
        date_col=date_col,
        metric_col=metric_col,
        freq=freq_map[freq_label],
        horizon=horizon,
        agg=agg_mode,
    )

    if err:
        st.warning(err)
        return

    # KPI Summary Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Model Used", summary["model"])
    m2.metric("Last Actual", f"{summary['last_actual']:,.2f}")
    m3.metric(
        f"Next {freq_label[:-2] if freq_label.endswith('ly') else 'Period'} Forecast",
        f"{summary['next_forecast']:,.2f}",
        delta=f"{summary['next_forecast'] - summary['last_actual']:+,.2f}",
    )
    m4.metric(
        f"Projected {horizon}-Period Total",
        f"{summary['projected_total']:,.2f}",
        delta=f"{summary['growth_pct']:+.1f}% vs last",
    )

    # Interactive Plotly Forecast Chart with Confidence Band
    fig = go.Figure()

    hist = result_df.dropna(subset=["Actual"])
    fc = result_df.dropna(subset=["Forecast"])

    fig.add_trace(
        go.Scatter(
            x=hist["Date"],
            y=hist["Actual"],
            mode="lines+markers",
            name="Historical Actual",
            line=dict(color="#38bdf8", width=2.5),
        )
    )

    if not fc.empty:
        # Connect last actual point visually to first forecast point
        bridge_x = pd.concat([hist["Date"].iloc[-1:], fc["Date"]])
        bridge_y = pd.concat([hist["Actual"].iloc[-1:], fc["Forecast"]])

        fig.add_trace(
            go.Scatter(
                x=fc["Date"],
                y=fc["Upper"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=fc["Date"],
                y=fc["Lower"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(245, 158, 11, 0.18)",
                name="95% Confidence Range",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=bridge_x,
                y=bridge_y,
                mode="lines+markers",
                name="Forecast",
                line=dict(color="#f59e0b", width=2.5, dash="dash"),
            )
        )

    fig.update_layout(
        title=f"{metric_col} Forecast ({freq_label} · {horizon} Periods)",
        template="plotly_dark",
        height=430,
        margin=dict(l=20, r=20, t=55, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 View Forecast Table"):
        display_fc = fc[["Date", "Forecast", "Lower", "Upper"]].copy()
        display_fc["Date"] = pd.to_datetime(display_fc["Date"]).dt.strftime("%Y-%m-%d")
        st.dataframe(display_fc.round(2), use_container_width=True, hide_index=True)

    st.divider()
    if st.button("🤖 Explain Forecast with AI", use_container_width=True):
        domain = detect_dataset_type(df).get("domain", "Generic")
        prompt = f"""
You are a Senior Business Forecasting Analyst reviewing a {domain} dataset.

Metric Forecasted: {metric_col} ({freq_label}, {agg_mode})
Model: {summary['model']} based on {summary['periods_used']} historical periods
Last Actual Value: {summary['last_actual']}
Next Period Forecast: {summary['next_forecast']}
End of Horizon ({horizon} periods) Forecast: {summary['end_forecast']} ({summary['growth_pct']:+.1f}% vs last actual)
Historical Period Average: {summary['avg_historical']}
Forecast Period Average: {summary['avg_forecast']}

In under 170 words, summarize:
1. What the trajectory implies for the business
2. Key seasonality or volatility risks to account for
3. One actionable recommendation to prepare for this forecast
"""
        with st.spinner("Generating forecast commentary..."):
            st.session_state["forecast_ai_commentary"] = ask_llm(prompt)

    if st.session_state.get("forecast_ai_commentary"):
        st.markdown("### 🧠 AI Forecast Commentary")
        st.markdown(st.session_state["forecast_ai_commentary"])
