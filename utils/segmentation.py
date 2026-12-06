"""
====================================================
DecisionAI Smart Segmentation & NL Filter Engine
====================================================

Provides K-Means customer/record clustering and safe
natural-language dataframe filtering.
"""

import json
import re
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

_ID_HINTS = ("id", "code", "zip", "postal", "phone", "year", "lat", "lon")
_ALLOWED_OPS = {"==", "!=", ">", ">=", "<", "<=", "contains"}


def get_segment_features(df: pd.DataFrame) -> List[str]:
    """Return numeric columns suitable for clustering."""
    if df is None or df.empty:
        return []
    cols = []
    for col in df.select_dtypes(include=np.number).columns:
        lower = col.lower().strip()
        if any(lower == h or lower.endswith(f"_{h}") or lower.startswith(f"{h}_") for h in _ID_HINTS):
            continue
        series = df[col].dropna()
        if len(series) >= 10 and series.std() > 0:
            cols.append(col)
    return cols


def run_kmeans_segmentation(
    df: pd.DataFrame,
    feature_cols: List[str],
    n_clusters: int = 3,
) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame], Optional[str]]:
    """
    Cluster records into tiers using StandardScaler + KMeans.
    Returns (segmented_df, profile_df, error_message).
    """
    if df is None or df.empty:
        return None, None, "Dataset is empty."

    valid_cols = [c for c in feature_cols if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]
    if len(valid_cols) < 2:
        return None, None, "Please select at least 2 numeric columns for segmentation."

    if len(df) < max(15, n_clusters * 3):
        return None, None, f"At least {max(15, n_clusters * 3)} rows are required for reliable {n_clusters}-tier clustering."

    work = df.copy()
    feat_matrix = work[valid_cols].copy()
    for col in valid_cols:
        feat_matrix[col] = feat_matrix[col].fillna(feat_matrix[col].median())

    scaler = StandardScaler()
    scaled = scaler.fit_transform(feat_matrix)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    raw_labels = model.fit_predict(scaled)

    # Order clusters from lowest to highest composite standardized score
    centroid_scores = model.cluster_centers_.mean(axis=1)
    rank_order = np.argsort(centroid_scores)

    tier_presets = {
        2: ["Low Tier", "High Tier"],
        3: ["At-Risk / Low", "Core / Mid-Tier", "High-Value"],
        4: ["At-Risk / Low", "Developing", "Core / Mid-Tier", "High-Value"],
        5: ["At-Risk", "Low Tier", "Developing", "Core", "VIP / High-Value"],
    }
    labels = tier_presets.get(n_clusters, [f"Tier {i + 1}" for i in range(n_clusters)])
    label_map = {int(cluster_idx): labels[rank] for rank, cluster_idx in enumerate(rank_order)}

    work["Segment"] = [label_map[int(lbl)] for lbl in raw_labels]

    profile = (
        work.groupby("Segment", as_index=False)[valid_cols]
        .mean()
        .round(2)
    )
    counts = work["Segment"].value_counts().rename_axis("Segment").reset_index(name="Records")
    counts["Share %"] = (counts["Records"] / len(work) * 100).round(1)
    profile = counts.merge(profile, on="Segment", how="left")

    # Keep ordered from highest to lowest tier
    ordered = list(reversed(labels))
    profile["Segment"] = pd.Categorical(profile["Segment"], categories=ordered, ordered=True)
    profile = profile.sort_values("Segment").reset_index(drop=True)
    profile["Segment"] = profile["Segment"].astype(str)

    return work, profile, None


def _column_lookup(df: pd.DataFrame) -> dict:
    mapping = {}
    for col in df.columns:
        mapping[col.lower().strip()] = col
        mapping[col.lower().strip().replace("_", " ")] = col
    return mapping


def build_nl_filter_prompt(df: pd.DataFrame, query: str) -> str:
    """Build a strict JSON filter spec prompt for Gemini."""
    col_info = {col: str(df[col].dtype) for col in df.columns}
    sample_cats = {
        col: df[col].dropna().astype(str).unique()[:6].tolist()
        for col in df.select_dtypes(include=["object", "category"]).columns[:8]
    }
    return f"""
You are a Data Query Planner.
Convert the user's filter request into a safe JSON filter specification using ONLY the exact column names below.

Columns and dtypes: {col_info}
Sample categorical values: {sample_cats}

User Filter Request:
"{query}"

Return ONLY a valid JSON object:
{{
  "logic": "and" | "or",
  "conditions": [
    {{
      "column": "<exact column name>",
      "op": "==" | "!=" | ">" | ">=" | "<" | "<=" | "contains",
      "value": <number or string>
    }}
  ],
  "summary": "<short description of filter>"
}}
"""


def parse_filter_spec(raw_text: str, df: pd.DataFrame) -> Optional[dict]:
    """Validate LLM-generated filter spec against actual DataFrame columns."""
    if not raw_text:
        return None
    match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
    if not match:
        return None

    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict) or not isinstance(data.get("conditions"), list):
        return None

    lookup = _column_lookup(df)
    valid_conditions = []

    for cond in data["conditions"]:
        if not isinstance(cond, dict):
            continue
        raw_col = str(cond.get("column", "")).lower().strip()
        col = lookup.get(raw_col) or lookup.get(raw_col.replace("_", " "))
        op = str(cond.get("op", "")).strip()
        val = cond.get("value")
        if col and op in _ALLOWED_OPS and val is not None:
            valid_conditions.append({"column": col, "op": op, "value": val})

    if not valid_conditions:
        return None

    logic = "or" if str(data.get("logic", "and")).lower().strip() == "or" else "and"
    return {
        "logic": logic,
        "conditions": valid_conditions,
        "summary": str(data.get("summary") or "Custom filter applied"),
    }


def fallback_filter_spec(df: pd.DataFrame, query: str) -> Optional[dict]:
    """Offline fallback parser for simple comparisons like 'Profit < 0' or 'Region = West'."""
    if df is None or df.empty or not query:
        return None

    conditions = []
    q = query.strip()

    for col in sorted(df.columns, key=len, reverse=True):
        variants = [re.escape(col), re.escape(col.replace("_", " "))]
        col_pattern = "(?:" + "|".join(variants) + ")"
        pattern = rf"\b{col_pattern}\b\s*(>=|<=|!=|==|=|>|<|contains)\s*['\"]?([A-Za-z0-9_.\-]+)['\"]?"
        for match in re.finditer(pattern, q, flags=re.IGNORECASE):
            op = match.group(1).lower()
            if op == "=":
                op = "=="
            raw_val = match.group(2)
            if pd.api.types.is_numeric_dtype(df[col]):
                try:
                    val = float(raw_val)
                except ValueError:
                    continue
            else:
                val = raw_val
            conditions.append({"column": col, "op": op, "value": val})

    if not conditions:
        return None

    logic = "or" if re.search(r"\bor\b", q, flags=re.IGNORECASE) else "and"
    return {
        "logic": logic,
        "conditions": conditions,
        "summary": f"Matched {len(conditions)} condition(s)",
    }


def apply_filter_spec(df: pd.DataFrame, spec: dict) -> pd.DataFrame:
    """Safely apply validated filter conditions to a DataFrame."""
    if df is None or df.empty or not spec or not spec.get("conditions"):
        return df

    masks = []
    for cond in spec["conditions"]:
        col = cond["column"]
        op = cond["op"]
        val = cond["value"]

        series = df[col]
        if pd.api.types.is_numeric_dtype(series) and op != "contains":
            try:
                num_val = float(val)
            except (TypeError, ValueError):
                continue
            if op == "==":
                masks.append(series == num_val)
            elif op == "!=":
                masks.append(series != num_val)
            elif op == ">":
                masks.append(series > num_val)
            elif op == ">=":
                masks.append(series >= num_val)
            elif op == "<":
                masks.append(series < num_val)
            elif op == "<=":
                masks.append(series <= num_val)
        else:
            s_str = series.astype(str).str.strip()
            v_str = str(val).strip()
            if op == "==":
                masks.append(s_str.str.lower() == v_str.lower())
            elif op == "!=":
                masks.append(s_str.str.lower() != v_str.lower())
            elif op == "contains":
                masks.append(s_str.str.contains(v_str, case=False, na=False))

    if not masks:
        return df

    combined = masks[0]
    for m in masks[1:]:
        combined = (combined | m) if spec.get("logic") == "or" else (combined & m)

    return df[combined].copy()
