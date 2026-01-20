from darts import TimeSeries

from src.forecasting.evaluation import compute_metrics
from src.forecasting.models import get_model
from src.utils.errors import DataValidationError


def evaluate_model(ts: TimeSeries, test_size: int, model_name: str) -> dict:
    if test_size <= 0:
        raise DataValidationError("test_size must be positive.")
    if len(ts) <= test_size:
        raise DataValidationError("test_size is larger than the series length.")

    train = ts[:-test_size]
    test = ts[-test_size:]

    model = get_model(model_name)
    model.fit(train)
    backtest = model.predict(len(test))

    metrics = compute_metrics(test, backtest)

    model.fit(ts)
    next_point = model.predict(1)
    next_val = float(next_point.values()[-1][0])

    return {
        "metrics": metrics,
        "backtest_forecast": backtest,
        "next_point": next_point,
        "next_prediction": next_val,
    }
