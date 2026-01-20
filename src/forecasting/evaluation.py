from darts.metrics import mae, mape, rmse
from darts import TimeSeries


def compute_metrics(actual: TimeSeries, pred: TimeSeries) -> dict:
    return {
        "MAE": float(mae(actual, pred)),
        "RMSE": float(rmse(actual, pred)),
        "MAPE": float(mape(actual, pred)),
    }
