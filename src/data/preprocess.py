from __future__ import annotations

import pandas as pd
from pandas.tseries.frequencies import to_offset
from darts import TimeSeries

from src.utils.errors import DataValidationError


MIN_POINTS = 3


def _regularize_series(
    data: pd.DataFrame, time_col: str, value_col: str
) -> tuple[pd.DataFrame, str]:
    series = data.set_index(time_col)[value_col].sort_index()
    inferred = pd.infer_freq(series.index)
    if inferred is None:
        deltas = series.index.to_series().diff().dropna()
        if deltas.empty:
            raise DataValidationError("Cannot infer frequency from a single timestamp.")
        mode_delta = deltas.mode().iloc[0]
        inferred = to_offset(mode_delta).freqstr

    full_index = pd.date_range(series.index.min(), series.index.max(), freq=inferred)
    series = series.reindex(full_index).interpolate(method="time")
    return series.reset_index().rename(columns={"index": time_col}), inferred


def build_timeseries(df: pd.DataFrame, time_col: str, value_col: str) -> TimeSeries:
    if time_col not in df.columns or value_col not in df.columns:
        raise DataValidationError("Missing required columns.")

    data = df[[time_col, value_col]].copy()
    data[time_col] = pd.to_datetime(data[time_col], errors="coerce")
    values = data[value_col].astype(str).str.replace(",", ".", regex=False)
    data[value_col] = pd.to_numeric(values, errors="coerce")
    data = data.dropna(subset=[time_col, value_col])

    if data.empty:
        raise DataValidationError("No valid rows after cleaning.")

    data = data.sort_values(time_col).drop_duplicates(subset=[time_col])
    if len(data) < MIN_POINTS:
        raise DataValidationError("Not enough data points for forecasting.")

    data, inferred_freq = _regularize_series(data, time_col, value_col)

    return TimeSeries.from_dataframe(
        data,
        time_col=time_col,
        value_cols=value_col,
        fill_missing_dates=True,
        freq=inferred_freq,
    )
