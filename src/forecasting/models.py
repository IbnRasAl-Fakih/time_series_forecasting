from darts.models import ExponentialSmoothing, Theta


def get_model(name: str):
    if name == "baseline":
        return ExponentialSmoothing(seasonal=None, seasonal_periods=None)
    if name == "advanced":
        return Theta()
    raise ValueError(f"Unknown model: {name}")
