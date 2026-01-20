from pydantic import BaseSettings


class Settings(BaseSettings):
    time_col: str = "date"
    value_col: str = "value"
    test_size: int = 12
    model: str = "baseline"


settings = Settings()
