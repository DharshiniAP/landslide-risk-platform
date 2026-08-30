"""
FastAPI entrypoint for the Landslide Early Warning System backend.

Run locally:
    uvicorn backend.main:app --reload --port 8000

Then visit http://localhost:8000/docs for interactive API docs.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import Base, engine
from backend.routers import risk_zones, field_reports, alerts, backtest

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Landslide Early Warning System API",
    description="SIH 2026 - PS 26001 - MDoNER. MVP scope: Aizawl, Mizoram.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # MVP only -- tighten before any real deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(risk_zones.router)
app.include_router(field_reports.router)
app.include_router(alerts.router)
app.include_router(backtest.router)


@app.get("/")
def root():
    return {
        "service": "Landslide EWS API",
        "status": "ok",
        "scope": "MVP - Aizawl, Mizoram - simulated live-feed/SMS layers, real data-fusion core",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
