"""
====================================================
DecisionAI Forecasting Engine
====================================================

Time-series detection and statistical forecasting using
statsmodels Exponential Smoothing with confidence bounds.
"""

from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

_ID_HINTS = ("id", "code", "zip", "postal", "phone", "year", "lat", "lon")


def detect_date_columns(df: pd.DataFrame) -> List[str]:
    """Return existing datetime columns plus parseable date-like text columns."""
    if df is None or df.empty:
        return []

    found = list(df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns)

    for col in df.select_dtypes(include=["object", "string"]).columns:
        if col in found:
            continue
        lower = col.lower()
        if any(tok in lower for tok in ("date", "time", "month", "day", "period", "order")):
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            if parsed.notna().sum() >= max(6, int(len(df) * 0.5)):
                found.append(col)

    return found


def detect_forecast_metrics(df: pd.DataFrame) -> List[str]:
    """Return non-ID numeric columns suitable for forecasting."""
    if df is None or df.empty:
        return []

    metrics = []
    for col in df.select_dtypes(include=np.number).columns:
        lower = col.lower().strip()
        if any(lower == h or lower.endswith(f"_{h}") or lower.startswith(f"{h}_") for h in _ID_HINTS):
            continue
        if df[col].dropna().nunique() > 1:
            metrics.append(col)
    return metrics


def run_forecast(
    df: pd.DataFrame,
    date_col: str,
    metric_col: str,
    freq: str = "ME",
    horizon: int = 6,
    agg: str = "sum",
) -> Tuple[Optional[pd.DataFrame], Optional[dict], Optional[str]]:
    """
    Fit a time-series forecast and return (result_df, summary_dict, error_message).
    """
    if df is None or df.empty:
        return None, None, "Dataset is empty."

    if date_col not in df.columns or metric_col not in df.columns:
        return None, None, "Selected date or metric column is not in the dataset."

    work = df[[date_col, metric_col]].copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce", format="mixed")
    work = work.dropna(subset=[date_col, metric_col]).sort_values(date_col)

    if work.empty:
        return None, None, f"No valid dates found in '{date_col}'."

    resampler = work.set_index(date_col)[metric_col].resample(freq)
    series = resampler.mean() if agg == "mean" else resampler.sum()
    series = series.dropna()
    if agg == "sum":
        # Drop leading/trailing pure-zero buckets if gaps exist
        series = series[series.index.notna()]

    if len(series) < 4:
        return (
            None,
            None,
            f"Only {len(series)} time periods found at frequency '{freq}'. "
            "At least 4 periods are needed to build a forecast (try Weekly or Daily frequency).",
        )

    # Fit Exponential Smoothing with safe fallbacks
    fitted_model = None
    model_name = "Linear Trend"
    try:
        if freq == "ME" and len(series) >= 24:
            fitted_model = ExponentialSmoothing(
                series,
                trend="add",
                seasonal="add",
                seasonal_periods=12,
                initialization_method="estimated",
            ).fit(optimized=True)
            model_name = "Holt-Winters Seasonal"
        elif len(series) >= 6:
            fitted_model = ExponentialSmoothing(
                series,
                trend="add",
                initialization_method="estimated",
            ).fit(optimized=True)
            model_name = "Holt Linear Trend"
    except Exception:
        fitted_model = None

    if fitted_model is not None:
        forecast_vals = fitted_model.forecast(horizon)
        residuals = series - fitted_model.fittedvalues
        resid_std = float(residuals.std(ddof=1)) if len(residuals) > 2 else float(series.std(ddof=1) * 0.1)
    else:
        x_hist = np.arange(len(series), dtype=float)
        slope, intercept = np.polyfit(x_hist, series.values, 1)
        x_future = np.arange(len(series), len(series) + horizon, dtype=float)
        future_index = pd.date_range(
            start=series.index[-1],
            periods=horizon + 1,
            freq=freq,
        )[1:]
        forecast_vals = pd.Series(slope * x_future + intercept, index=future_index)
        resid_std = float(np.std(series.values - (slope * x_hist + intercept)))

    if not np.isfinite(resid_std) or resid_std == 0:
        resid_std = max(abs(float(series.mean())) * 0.05, 1.0)

    steps = np.arange(1, horizon + 1, dtype=float)
    margin = 1.96 * resid_std * np.sqrt(steps)

    hist_df = pd.DataFrame({
        "Date": series.index,
        "Actual": series.values,
        "Forecast": np.nan,
        "Lower": np.nan,
        "Upper": np.nan,
    })

    fc_df = pd.DataFrame({
        "Date": forecast_vals.index,
        "Actual": np.nan,
        "Forecast": forecast_vals.values,
        "Lower": forecast_vals.values - margin,
        "Upper": forecast_vals.values + margin,
    })

    result_df = pd.concat([hist_df, fc_df], ignore_index=True)

    last_actual = float(series.iloc[-1])
    next_forecast = float(forecast_vals.iloc[0])
    end_forecast = float(forecast_vals.iloc[-1])
    avg_hist = float(series.mean())
    avg_fc = float(forecast_vals.mean())
    growth_pct = ((end_forecast - last_actual) / abs(last_actual) * 100) if last_actual != 0 else 0.0

    summary = {
        "model": model_name,
        "periods_used": int(len(series)),
        "horizon": int(horizon),
        "last_actual": round(last_actual, 2),
        "next_forecast": round(next_forecast, 2),
        "end_forecast": round(end_forecast, 2),
        "projected_total": round(float(forecast_vals.sum()), 2),
        "avg_historical": round(avg_hist, 2),
        "avg_forecast": round(avg_fc, 2),
        "growth_pct": round(growth_pct, 2),
    }

    return result_df, summary, None
