"""
====================================================
DecisionAI Natural-Language Chart Builder
====================================================

Converts natural-language chart requests into validated
Plotly visualizations (via Gemini JSON spec or offline fallback).
"""

import json
import re
from typing import Optional, Tuple

import numpy as np
import pandas as pd
import plotly.express as px

_CHART_KEYWORDS = (
    "chart",
    "plot",
    "graph",
    "visualize",
    "visualise",
    "visualization",
    "bar ",
    "line ",
    "pie ",
    "scatter",
    "histogram",
    "trend",
    "top ",
    "breakdown",
    "distribution",
    "compare",
)

_ALLOWED_TYPES = {"bar", "line", "pie", "scatter", "histogram"}
_ALLOWED_AGGS = {"sum", "mean", "median", "count", "none"}


def is_chart_request(question: str) -> bool:
    """Return True if the user prompt looks like a chart/visualization request."""
    q = (question or "").lower()
    return any(kw in q for kw in _CHART_KEYWORDS)


def _column_lookup(df: pd.DataFrame) -> dict:
    mapping = {}
    for col in df.columns:
        mapping[col.lower().strip()] = col
        mapping[col.lower().strip().replace("_", " ")] = col
    return mapping


def _resolve_col(name: Optional[str], lookup: dict) -> Optional[str]:
    if not name or not isinstance(name, str):
        return None
    key = name.lower().strip()
    return lookup.get(key) or lookup.get(key.replace("_", " "))


def build_chart_spec_prompt(df: pd.DataFrame, question: str) -> str:
    """Build a strict JSON-spec prompt for Gemini."""
    num_cols = df.select_dtypes(include=np.number).columns.tolist()
    date_cols = df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns.tolist()
    cat_cols = [c for c in df.columns if c not in num_cols and c not in date_cols]

    return f"""
You are a Business Intelligence Chart Planner.
Convert the user's request into a single JSON chart specification using ONLY the exact column names listed below.

Available Columns:
- Numeric columns: {num_cols}
- Categorical / Text columns: {cat_cols}
- Date columns: {date_cols}

User Request:
"{question}"

Return ONLY a valid JSON object (no extra commentary outside JSON) with these exact keys:
{{
  "chart_type": "bar" | "line" | "pie" | "scatter" | "histogram",
  "x": "<exact column name>",
  "y": "<exact numeric column name or null for histogram/count>",
  "aggregation": "sum" | "mean" | "median" | "count" | "none",
  "color": "<exact column name or null>",
  "top_n": 10,
  "title": "<short descriptive chart title>",
  "insight": "<one sentence describing what the chart shows>"
}}
"""


def parse_chart_spec(raw_text: str, df: pd.DataFrame) -> Optional[dict]:
    """Extract and validate a chart spec dict from LLM output."""
    if not raw_text:
        return None

    match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
    if not match:
        return None

    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    lookup = _column_lookup(df)
    chart_type = str(data.get("chart_type", "bar")).lower().strip()
    if chart_type not in _ALLOWED_TYPES:
        chart_type = "bar"

    x_col = _resolve_col(data.get("x"), lookup)
    y_col = _resolve_col(data.get("y"), lookup)
    color_col = _resolve_col(data.get("color"), lookup)

    if not x_col:
        return None

    if y_col is not None and not pd.api.types.is_numeric_dtype(df[y_col]):
        y_col = None

    agg = str(data.get("aggregation", "sum")).lower().strip()
    if agg not in _ALLOWED_AGGS:
        agg = "sum"
    if chart_type in {"scatter", "histogram"}:
        agg = "none"
    elif y_col is None:
        agg = "count"

    try:
        top_n = max(1, min(25, int(data.get("top_n", 10))))
    except (TypeError, ValueError):
        top_n = 10

    return {
        "chart_type": chart_type,
        "x": x_col,
        "y": y_col,
        "aggregation": agg,
        "color": color_col if color_col != x_col else None,
        "top_n": top_n,
        "title": str(data.get("title") or f"{y_col or 'Count'} by {x_col}"),
        "insight": str(data.get("insight") or ""),
    }


def fallback_chart_spec(df: pd.DataFrame, question: str) -> Optional[dict]:
    """
    Deterministic offline NL-to-chart spec builder when Gemini is unavailable
    or returns an unparseable response.
    """
    if df is None or df.empty:
        return None

    q = (question or "").lower()
    num_cols = df.select_dtypes(include=np.number).columns.tolist()
    date_cols = df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns.tolist()
    cat_cols = [c for c in df.columns if c not in num_cols and c not in date_cols]

    # Match columns mentioned in the question (longest names first)
    mentioned = []
    for col in sorted(df.columns, key=lambda c: len(c), reverse=True):
        variants = {col.lower().strip(), col.lower().strip().replace("_", " ")}
        if any(re.search(rf"\b{re.escape(v)}\b", q) for v in variants if v):
            mentioned.append(col)

    mentioned_nums = [c for c in mentioned if c in num_cols]
    mentioned_cats = [c for c in mentioned if c in cat_cols]
    mentioned_dates = [c for c in mentioned if c in date_cols]

    # Chart type detection
    if "pie" in q or "share" in q:
        chart_type = "pie"
    elif "scatter" in q or "correlation" in q or " vs " in q:
        chart_type = "scatter"
    elif "histogram" in q or "distribution" in q:
        chart_type = "histogram"
    elif "line" in q or "trend" in q or "over time" in q or "monthly" in q:
        chart_type = "line"
    else:
        chart_type = "bar"

    # Aggregation detection
    if "average" in q or "avg" in q or "mean" in q:
        agg = "mean"
    elif "median" in q:
        agg = "median"
    elif "count" in q or "how many" in q:
        agg = "count"
    else:
        agg = "sum"

    # Top N detection
    top_match = re.search(r"\btop\s+(\d+)\b", q)
    top_n = max(1, min(25, int(top_match.group(1)))) if top_match else 10

    x_col = y_col = None

    if chart_type == "histogram":
        x_col = mentioned_nums[0] if mentioned_nums else (num_cols[0] if num_cols else df.columns[0])
        agg = "none"
    elif chart_type == "scatter" and len(num_cols) >= 2:
        x_col = mentioned_nums[0] if len(mentioned_nums) >= 1 else num_cols[0]
        y_col = mentioned_nums[1] if len(mentioned_nums) >= 2 else next((c for c in num_cols if c != x_col), None)
        agg = "none"
    elif chart_type == "line":
        x_col = mentioned_dates[0] if mentioned_dates else (date_cols[0] if date_cols else (mentioned_cats[0] if mentioned_cats else df.columns[0]))
        y_col = mentioned_nums[0] if mentioned_nums else (num_cols[0] if num_cols else None)
    else:
        x_col = mentioned_cats[0] if mentioned_cats else (cat_cols[0] if cat_cols else df.columns[0])
        y_col = mentioned_nums[0] if mentioned_nums else (num_cols[0] if num_cols else None)

    if y_col is None and chart_type not in {"histogram"}:
        agg = "count"

    title_metric = "Count" if agg == "count" else (y_col or x_col)
    return {
        "chart_type": chart_type,
        "x": x_col,
        "y": y_col,
        "aggregation": agg,
        "color": None,
        "top_n": top_n,
        "title": f"{title_metric} by {x_col}" if chart_type != "histogram" else f"Distribution of {x_col}",
        "insight": f"Generated {chart_type} chart showing {title_metric} across {x_col}.",
    }


def build_figure_from_spec(df: pd.DataFrame, spec: dict) -> Tuple[Optional[object], Optional[pd.DataFrame]]:
    """Build a Plotly figure and underlying plotted DataFrame from a validated spec."""
    if df is None or df.empty or not spec:
        return None, None

    chart_type = spec["chart_type"]
    x_col = spec["x"]
    y_col = spec.get("y")
    agg = spec.get("aggregation", "sum")
    top_n = spec.get("top_n", 10)
    title = spec.get("title") or "Custom Chart"

    if x_col not in df.columns:
        return None, None

    if chart_type == "histogram":
        plot_df = df[[x_col]].dropna()
        fig = px.histogram(plot_df, x=x_col, title=title, template="plotly_dark")
        return fig, plot_df.head(100)

    if chart_type == "scatter" and y_col and y_col in df.columns:
        cols = [x_col, y_col]
        color_col = spec.get("color")
        if color_col and color_col in df.columns:
            cols.append(color_col)
        plot_df = df[cols].dropna().head(1000)
        fig = px.scatter(
            plot_df,
            x=x_col,
            y=y_col,
            color=color_col if color_col in cols else None,
            title=title,
            template="plotly_dark",
        )
        return fig, plot_df.head(50)

    # Aggregated charts (bar, line, pie)
    if agg == "count" or not y_col or y_col not in df.columns:
        plot_df = (
            df.groupby(x_col, dropna=True)
            .size()
            .reset_index(name="Count")
        )
        metric_col = "Count"
    else:
        grouped = df.groupby(x_col, dropna=True)[y_col]
        if agg == "mean":
            plot_df = grouped.mean().reset_index()
        elif agg == "median":
            plot_df = grouped.median().reset_index()
        else:
            plot_df = grouped.sum().reset_index()
        metric_col = y_col

    if chart_type == "line":
        plot_df = plot_df.sort_values(x_col)
        fig = px.line(plot_df, x=x_col, y=metric_col, markers=True, title=title, template="plotly_dark")
        return fig, plot_df

    plot_df = plot_df.sort_values(metric_col, ascending=False).head(top_n)

    if chart_type == "pie":
        fig = px.pie(plot_df, names=x_col, values=metric_col, title=title, template="plotly_dark")
    else:
        fig = px.bar(plot_df, x=x_col, y=metric_col, color=x_col, title=title, template="plotly_dark")
        fig.update_layout(showlegend=False)

    return fig, plot_df
