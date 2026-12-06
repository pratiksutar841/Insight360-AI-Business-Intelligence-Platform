"""
====================================================
DecisionAI Proactive Anomaly & Outlier Radar
====================================================

Detects statistical outliers, category concentration risks,
and period-over-period spikes/drops automatically.
"""

import numpy as np
import pandas as pd

_ID_HINTS = ("id", "code", "zip", "postal", "phone", "year", "lat", "lon")


def _is_id_like(col_name: str, series: pd.Series) -> bool:
    lower = col_name.lower().strip()
    if any(lower == hint or lower.endswith(f"_{hint}") or lower.startswith(f"{hint}_") for hint in _ID_HINTS):
        return True
    if len(series) > 20 and series.nunique(dropna=True) == len(series):
        return True
    return False


def _detect_numeric_outliers(df: pd.DataFrame) -> list:
    findings = []
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 10 or _is_id_like(col, series):
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr <= 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outliers = series[(series < lower_bound) | (series > upper_bound)]

        if outliers.empty:
            continue

        outlier_pct = round(len(outliers) / len(series) * 100, 1)
        if outlier_pct < 1.0:
            continue

        severity = "High" if outlier_pct >= 8.0 else "Medium"
        findings.append({
            "title": f"Outliers in {col}",
            "column": col,
            "severity": severity,
            "metric_value": f"{len(outliers):,} rows ({outlier_pct}%)",
            "detail": (
                f"{len(outliers):,} values ({outlier_pct}%) fall outside the normal IQR range "
                f"[{lower_bound:,.2f}, {upper_bound:,.2f}]. "
                f"Median is {series.median():,.2f}, peak is {series.max():,.2f}."
            ),
            "type": "outlier",
        })

    return findings


def _detect_concentration_risks(df: pd.DataFrame) -> list:
    findings = []
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    for col in cat_cols:
        series = df[col].dropna().astype(str).str.strip()
        series = series[series != ""]
        if len(series) < 15 or _is_id_like(col, series):
            continue

        nunique = series.nunique()
        if nunique < 3 or nunique > 50:
            continue

        counts = series.value_counts(normalize=True)
        top_label = counts.index[0]
        top_share = round(float(counts.iloc[0]) * 100, 1)

        if top_share >= 60.0:
            severity = "High" if top_share >= 75.0 else "Medium"
            findings.append({
                "title": f"Heavy concentration in {col}",
                "column": col,
                "severity": severity,
                "metric_value": f"{top_share}% in '{top_label}'",
                "detail": (
                    f"'{top_label}' represents {top_share}% of all records across {nunique} categories in '{col}', "
                    f"indicating potential dependency or segment imbalance."
                ),
                "type": "concentration",
            })

    return findings


def _detect_time_spikes(df: pd.DataFrame) -> list:
    findings = []
    date_cols = df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns.tolist()

    if not date_cols:
        for col in df.select_dtypes(include=["object"]).columns:
            if any(k in col.lower() for k in ("date", "time", "month", "day")):
                parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
                if parsed.notna().sum() >= max(10, int(len(df) * 0.5)):
                    df = df.copy()
                    df[col] = parsed
                    date_cols.append(col)
                    break

    if not date_cols:
        return findings

    date_col = date_cols[0]
    numeric_cols = [
        c for c in df.select_dtypes(include=np.number).columns
        if not _is_id_like(c, df[c].dropna())
    ]
    if not numeric_cols:
        return findings

    metric_col = numeric_cols[0]
    temp = df[[date_col, metric_col]].dropna().sort_values(date_col)
    if len(temp) < 10:
        return findings

    span_days = (temp[date_col].max() - temp[date_col].min()).days
    freq = "ME" if span_days >= 60 else "W"
    grouped = temp.set_index(date_col)[metric_col].resample(freq).sum()
    grouped = grouped[grouped != 0]

    if len(grouped) < 3:
        return findings

    pct_changes = grouped.pct_change().dropna()
    if pct_changes.empty:
        return findings

    worst_idx = pct_changes.abs().idxmax()
    change_val = float(pct_changes.loc[worst_idx]) * 100

    if abs(change_val) >= 35.0:
        direction = "spike" if change_val > 0 else "drop"
        severity = "High" if abs(change_val) >= 60.0 else "Medium"
        findings.append({
            "title": f"Sharp {direction} in {metric_col}",
            "column": metric_col,
            "severity": severity,
            "metric_value": f"{change_val:+.1f}%",
            "detail": (
                f"{metric_col} experienced a {change_val:+.1f}% period-over-period {direction} "
                f"around {worst_idx.strftime('%Y-%m-%d')}."
            ),
            "type": "trend_shift",
        })

    return findings


def detect_anomalies(df: pd.DataFrame, max_items: int = 6) -> list:
    """
    Scan dataset and return prioritized list of anomalies.
    """
    if df is None or df.empty:
        return []

    findings = []
    findings.extend(_detect_time_spikes(df))
    findings.extend(_detect_numeric_outliers(df))
    findings.extend(_detect_concentration_risks(df))

    severity_order = {"High": 0, "Medium": 1, "Info": 2}
    findings.sort(key=lambda item: severity_order.get(item.get("severity", "Info"), 2))
    return findings[:max_items]


def build_anomaly_prompt(anomaly: dict, domain: str) -> str:
    """
    Build a focused Gemini prompt to explain an anomaly.
    """
    return f"""
You are a senior Business Intelligence Analyst reviewing a {domain} dataset.

An automated anomaly radar flagged the following issue:
- Title: {anomaly.get("title")}
- Column: {anomaly.get("column")}
- Severity: {anomaly.get("severity")}
- Observed Metric: {anomaly.get("metric_value")}
- Details: {anomaly.get("detail")}

Provide a concise response (under 150 words) with:
1. Likely business or data reasons this occurred
2. Potential business impact
3. One concrete action to investigate or address it
"""
