import pandas as pd
import plotly.graph_objects as go
from darts import TimeSeries


def _to_series(ts: TimeSeries):
    if hasattr(ts, "to_pandas"):
        data = ts.to_pandas()
        if hasattr(data, "iloc"):
            return data.iloc[:, 0]
        return data
    if hasattr(ts, "pd_dataframe"):
        data = ts.pd_dataframe()
        return data.iloc[:, 0]
    if hasattr(ts, "pd_series"):
        return ts.pd_series()

    if hasattr(ts, "time_index") and hasattr(ts, "values"):
        values = ts.values()
        if values.ndim > 1:
            values = values[:, 0]
        return pd.Series(values, index=ts.time_index)

    raise AttributeError("Unsupported Darts TimeSeries version.")


def build_plot(actual: TimeSeries, backtest: TimeSeries, next_point: TimeSeries) -> str:
    actual_series = _to_series(actual)
    backtest_series = _to_series(backtest)
    next_series = _to_series(next_point)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=actual_series.index,
            y=actual_series.values,
            mode="lines",
            name="Actual",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=backtest_series.index,
            y=backtest_series.values,
            mode="lines",
            name="Backtest",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=next_series.index,
            y=next_series.values,
            mode="markers",
            name="Next",
            marker={"size": 10},
        )
    )

    fig.update_layout(
        template="plotly_white",
        margin={"l": 40, "r": 20, "t": 40, "b": 40},
        legend={"orientation": "h"},
    )

    return fig.to_json()
