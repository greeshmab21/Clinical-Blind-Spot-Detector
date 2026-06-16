"""
Clinical Blind-Spot Detector
FastAPI application entry point.

Run with:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.analysis import router as analysis_router
from routers.audio import router as audio_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Clinical Blind-Spot Detector",
    description=(
        "Real-time AI pipeline that streams live visit audio through Whisper + Claude "
        "to surface unasked screening questions (PHQ-9, AUDIT-C, GAD-7, CAGE) "
        "before the patient leaves."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten for production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router)
app.include_router(audio_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/")
async def root() -> dict:
    return {
        "service": "Clinical Blind-Spot Detector",
        "docs": "/docs",
        "health": "/health",
        "screenings": "/screenings",
    }
