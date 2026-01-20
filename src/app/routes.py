from pathlib import Path
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from src.data.loader import read_excel
from src.data.preprocess import build_timeseries
from src.forecasting.predictor import evaluate_model
from src.utils.errors import DataValidationError
from src.visualization.plotly_builder import build_plot


BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter()


class ForecastRequest(BaseModel):
    file_id: str = Field(..., min_length=1)
    time_col: str
    value_col: str
    test_size: int = Field(..., gt=0)
    model: str = Field(..., pattern="^(baseline|advanced)$")


@router.get("/")
def index() -> FileResponse:
    return FileResponse(BASE_DIR / "frontend" / "index.html")


@router.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only Excel files are supported.")

    file_id = str(uuid.uuid4())
    dest = UPLOAD_DIR / f"{file_id}_{file.filename}"

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file.")

    dest.write_bytes(content)

    try:
        df = read_excel(dest)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid Excel file: {exc}")

    return {"file_id": file_id, "columns": list(df.columns)}


@router.post("/forecast")
def forecast(payload: ForecastRequest) -> JSONResponse:
    match = list(UPLOAD_DIR.glob(f"{payload.file_id}_*"))
    if not match:
        raise HTTPException(status_code=404, detail="Uploaded file not found.")

    path = match[0]
    try:
        df = read_excel(path)
        ts = build_timeseries(df, payload.time_col, payload.value_col)
        result = evaluate_model(ts, payload.test_size, payload.model)
        plot_json = build_plot(ts, result["backtest_forecast"], result["next_point"])
    except DataValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Forecasting failed: {exc}")

    return JSONResponse(
        {
            "metrics": result["metrics"],
            "next_prediction": result["next_prediction"],
            "plot_json": plot_json,
        }
    )
