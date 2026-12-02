"""FastAPI service for the development dashboard."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from . import data, sample

ROOT = Path(__file__).resolve().parents[1]
REAL, SAMPLE = ROOT / "data" / "indicators.csv", ROOT / "data" / "sample_indicators.csv"

app = FastAPI(title="World Development Dashboard")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def data_path() -> Path:
    """Use the World Bank data in data/indicators.csv; fall back to the invented sample without it."""
    if os.getenv("INDICATORS_CSV"):
        return Path(os.environ["INDICATORS_CSV"])
    return REAL if REAL.exists() else SAMPLE


@lru_cache
def table():
    path = data_path()
    if path == SAMPLE and not SAMPLE.exists():
        sample.make_sample(SAMPLE)
    return data.load(path)


def check(indicator: str) -> str:
    if indicator not in data.INDICATORS:
        raise HTTPException(status_code=404, detail=f"Unknown indicator: {indicator}")
    return indicator


@app.get("/api/meta")
def meta():
    df = table()
    return {
        "indicators": [{"key": k, "label": v[1], "years": data.year_span(df, k),
                        "countries": int(df[df.indicator == k].country.nunique())}
                       for k, v in data.INDICATORS.items()],
        "countries": sorted(df.country.unique().tolist()),
        "default_countries": data.default_countries(df),
        "years": [int(df.year.min()), int(df.year.max())],
        "is_sample": data_path() == SAMPLE,
    }


@app.get("/api/series")
def series(indicator: str, countries: str = Query(..., description="comma-separated country names")):
    return {"series": data.series(table(), check(indicator), [c.strip() for c in countries.split(",") if c.strip()])}


@app.get("/api/scatter")
def scatter(x: str, y: str, year: Optional[int] = Query(None, description="defaults to the latest well-covered year")):
    df = table()
    if year is None:
        year = data.scatter_year(df, check(x), check(y))
    points = data.scatter(df, check(x), check(y), year) if year is not None else []
    return {"year": year, "points": points, "total": int(df.country.nunique())}


@app.get("/api/movers")
def movers(indicator: str, start: int, end: int):
    df = table()
    return {"movers": data.movers(df, check(indicator), start, end),
            "compared": len(data.compared(df, indicator, start, end)), "total": int(df.country.nunique())}
