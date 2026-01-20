# Time Series Forecasting Web App

Modern web app for time series forecasting using FastAPI + Darts with Plotly visualizations.

## Install

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Open: http://localhost:8000

## API

- `GET /` serves the frontend
- `POST /upload` accepts Excel and returns file id + columns
- `POST /forecast` runs training + backtesting and returns metrics + plot

Example `POST /forecast` body:

```json
{
  "file_id": "<from-upload>",
  "time_col": "date",
  "value_col": "value",
  "test_size": 12,
  "model": "baseline"
}
```