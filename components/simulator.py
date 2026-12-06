"""
====================================================
DecisionAI "What-If" Decision Simulator
====================================================

Interactive scenario modeling across business levers
with optional Gemini feasibility & risk evaluation.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.analytics import find_column, get_numeric_columns
from utils.dataset_detector import detect_dataset_type
from utils.gpt_engine import ask_llm

_ID_HINTS = ("id", "code", "zip", "postal", "phone", "year", "lat", "lon")


def _non_id_numeric_cols(df: pd.DataFrame) -> list:
    cols = []
    for col in get_numeric_columns(df):
        lower = col.lower().strip()
        if any(lower == h or lower.endswith(f"_{h}") or lower.startswith(f"{h}_") for h in _ID_HINTS):
            continue
        if df[col].dropna().nunique() > 1:
            cols.append(col)
    return cols


def _render_comparison_chart(labels: list, baseline: list, simulated: list, title: str):
    fig = go.Figure(
        data=[
            go.Bar(name="Baseline", x=labels, y=baseline, marker_color="#64748b"),
            go.Bar(name="Simulated", x=labels, y=simulated, marker_color="#38bdf8"),
        ]
    )
    fig.update_layout(
        title=title,
        barmode="group",
        template="plotly_dark",
        height=380,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_simulator(df: pd.DataFrame):
    """
    Render the interactive What-If Decision Simulator.
    """
    st.header("🎯 What-If Decision Simulator")
    st.caption("Adjust key business levers to project KPI impact before making decisions.")

    if df is None or df.empty:
        st.warning("No dataset loaded.")
        return

    domain = detect_dataset_type(df).get("domain", "Generic")

    sales_col = find_column(df, ["sales", "revenue", "total_sales", "total revenue", "amount", "purchase amount"])
    profit_col = find_column(df, ["profit", "net_profit", "margin_amount"])
    cost_col = find_column(df, ["cost", "expense", "expenses", "cogs"])
    qty_col = find_column(df, ["quantity", "qty", "units", "units_sold"])
    discount_col = find_column(df, ["discount"])

    scenario_summary = []

    if sales_col is not None and pd.api.types.is_numeric_dtype(df[sales_col]):
        st.subheader("🎛️ Revenue & Cost Levers")

        c1, c2, c3 = st.columns(3)
        with c1:
            price_pct = st.slider("Price / Ticket Size (%)", -40, 40, 5, step=1)
        with c2:
            volume_pct = st.slider("Volume / Demand (%)", -40, 40, 10, step=1)
        with c3:
            cost_pct = st.slider("Operating / Unit Cost (%)", -40, 40, 0, step=1)

        discount_shift = 0.0
        if discount_col is not None and pd.api.types.is_numeric_dtype(df[discount_col]):
            discount_shift = st.slider(
                "Discount Rate Adjustment (% points)",
                -10.0,
                10.0,
                0.0,
                step=0.5,
            )

        base_sales = float(df[sales_col].fillna(0).sum())
        effective_price_factor = (1 + price_pct / 100.0) * max(0.1, 1 - discount_shift / 100.0)
        sim_sales = base_sales * effective_price_factor * (1 + volume_pct / 100.0)

        labels = [sales_col]
        baseline_vals = [base_sales]
        simulated_vals = [sim_sales]

        scenario_summary.append({
            "Metric": sales_col,
            "Baseline": round(base_sales, 2),
            "Simulated": round(sim_sales, 2),
            "Change %": round((sim_sales - base_sales) / base_sales * 100, 2) if base_sales else 0.0,
        })

        sim_profit = None
        base_profit = None
        if profit_col is not None and pd.api.types.is_numeric_dtype(df[profit_col]):
            base_profit = float(df[profit_col].fillna(0).sum())
            implied_cost = base_sales - base_profit
            sim_cost = implied_cost * (1 + volume_pct / 100.0) * (1 + cost_pct / 100.0)
            sim_profit = sim_sales - sim_cost
        elif cost_col is not None and pd.api.types.is_numeric_dtype(df[cost_col]):
            base_cost = float(df[cost_col].fillna(0).sum())
            base_profit = base_sales - base_cost
            sim_cost = base_cost * (1 + volume_pct / 100.0) * (1 + cost_pct / 100.0)
            sim_profit = sim_sales - sim_cost

        if base_profit is not None and sim_profit is not None:
            labels.append("Profit")
            baseline_vals.append(base_profit)
            simulated_vals.append(sim_profit)
            scenario_summary.append({
                "Metric": "Profit",
                "Baseline": round(base_profit, 2),
                "Simulated": round(sim_profit, 2),
                "Change %": round((sim_profit - base_profit) / abs(base_profit) * 100, 2) if base_profit else 0.0,
            })

        base_qty = sim_qty = None
        if qty_col is not None and pd.api.types.is_numeric_dtype(df[qty_col]):
            base_qty = float(df[qty_col].fillna(0).sum())
            sim_qty = base_qty * (1 + volume_pct / 100.0)
            scenario_summary.append({
                "Metric": qty_col,
                "Baseline": round(base_qty, 2),
                "Simulated": round(sim_qty, 2),
                "Change %": round(float(volume_pct), 2),
            })

        st.divider()
        st.subheader("📊 Projected Impact")

        mcols = st.columns(3 if base_profit is not None else 2)
        sales_delta = sim_sales - base_sales
        sales_delta_pct = (sales_delta / base_sales * 100) if base_sales else 0.0
        mcols[0].metric(
            f"Projected {sales_col}",
            f"{sim_sales:,.2f}",
            delta=f"{sales_delta:+,.2f} ({sales_delta_pct:+.1f}%)",
        )

        if base_profit is not None and sim_profit is not None:
            profit_delta = sim_profit - base_profit
            profit_delta_pct = (profit_delta / abs(base_profit) * 100) if base_profit else 0.0
            mcols[1].metric(
                "Projected Profit",
                f"{sim_profit:,.2f}",
                delta=f"{profit_delta:+,.2f} ({profit_delta_pct:+.1f}%)",
            )
            base_margin = (base_profit / base_sales * 100) if base_sales else 0.0
            sim_margin = (sim_profit / sim_sales * 100) if sim_sales else 0.0
            mcols[2].metric(
                "Projected Margin",
                f"{sim_margin:.1f}%",
                delta=f"{sim_margin - base_margin:+.1f} pts",
            )
        elif base_qty is not None and sim_qty is not None:
            mcols[1].metric(
                f"Projected {qty_col}",
                f"{sim_qty:,.0f}",
                delta=f"{sim_qty - base_qty:+,.0f} ({volume_pct:+.1f}%)",
            )

        _render_comparison_chart(labels, baseline_vals, simulated_vals, "Baseline vs. Simulated Impact")

        levers_desc = (
            f"Price {price_pct:+}%, Volume {volume_pct:+}%, "
            f"Cost {cost_pct:+}%, Discount shift {discount_shift:+.1f} pts"
        )

    else:
        num_cols = _non_id_numeric_cols(df)[:3]
        if not num_cols:
            st.info("This dataset has no suitable numeric columns for What-If simulation.")
            return

        st.subheader("🎛️ Numeric Metric Levers")
        agg_mode = st.radio("Comparison Basis", ["Total (Sum)", "Average (Mean)"], horizontal=True)
        use_mean = agg_mode == "Average (Mean)"

        slider_cols = st.columns(len(num_cols))
        adjustments = {}
        for col_ui, col_name in zip(slider_cols, num_cols):
            with col_ui:
                adjustments[col_name] = st.slider(
                    f"{col_name} (%)",
                    -50,
                    50,
                    10,
                    step=1,
                    key=f"sim_slider_{col_name}",
                )

        labels, baseline_vals, simulated_vals = [], [], []
        st.divider()
        st.subheader("📊 Projected Impact")
        metric_cols = st.columns(len(num_cols))

        for mcol, col_name in zip(metric_cols, num_cols):
            pct = adjustments[col_name]
            base_val = float(df[col_name].mean() if use_mean else df[col_name].sum())
            sim_val = base_val * (1 + pct / 100.0)
            delta = sim_val - base_val

            mcol.metric(
                col_name,
                f"{sim_val:,.2f}",
                delta=f"{delta:+,.2f} ({pct:+.1f}%)",
            )
            labels.append(col_name)
            baseline_vals.append(base_val)
            simulated_vals.append(sim_val)
            scenario_summary.append({
                "Metric": col_name,
                "Baseline": round(base_val, 2),
                "Simulated": round(sim_val, 2),
                "Change %": float(pct),
            })

        _render_comparison_chart(labels, baseline_vals, simulated_vals, f"Baseline vs. Simulated ({agg_mode})")
        levers_desc = ", ".join(f"{k}: {v:+}%" for k, v in adjustments.items())

    st.dataframe(pd.DataFrame(scenario_summary), use_container_width=True, hide_index=True)

    # --------------------------------------------------
    # Optional AI Scenario Evaluation
    # --------------------------------------------------
    st.divider()
    if st.button("🤖 Evaluate Scenario with AI", use_container_width=True):
        prompt = f"""
You are a Strategic Business Advisor evaluating a What-If simulation for a {domain} dataset.

Levers applied: {levers_desc}

Projected Metrics:
{pd.DataFrame(scenario_summary).to_string(index=False)}

In under 180 words, provide:
1. Feasibility assessment (are these changes realistic together?)
2. Biggest upside opportunity
3. Key operational or margin risk to watch
"""
        with st.spinner("Evaluating scenario..."):
            evaluation = ask_llm(prompt)
        st.session_state["simulator_ai_eval"] = evaluation

    if st.session_state.get("simulator_ai_eval"):
        st.markdown("### 🧠 AI Scenario Assessment")
        st.markdown(st.session_state["simulator_ai_eval"])
