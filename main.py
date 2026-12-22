import logging
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

import analysis
import stock_data

load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")
app = FastAPI(title="FinSight AI – AI-Powered Stock Market Forecasting and Analysis System",
              description="FinSight AI provides NSE history, technical indicators, Chronos-Bolt forecasts and backtests.")
frontend = Path(__file__).parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend), name="static")
Company = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class Analysis(BaseModel):
    company: Company
    horizon: Literal[7, 15, 30]


@app.get("/")
def home():
    return FileResponse(frontend / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


def run_analysis(company, horizon=None):
    try:
        if horizon is None:
            return analysis.snapshot(company)[0]
        return analysis.analyze(company, horizon)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except stock_data.MarketUnavailable as exc:
        raise HTTPException(502, "Yahoo Finance unavailable. Please retry later.") from exc
    except analysis.ForecastUnavailable as exc:
        logging.warning("Chronos failure (%s)", type(exc.__cause__).__name__)
        raise HTTPException(503, str(exc)) from exc


@app.get("/api/stock")
def stock(company: Annotated[str, Query(min_length=1, max_length=80)]):
    return run_analysis(company)


@app.post("/api/analyze")
def analyze(request: Analysis):
    return run_analysis(request.company, request.horizon)
