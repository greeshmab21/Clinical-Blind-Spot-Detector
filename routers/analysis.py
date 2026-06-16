"""
REST endpoints for transcript analysis and session management.

POST  /sessions                    — start a new live session, get session_id
GET   /sessions/{id}               — current session state + latest analysis
POST  /sessions/{id}/finalize      — run final analysis on complete transcript
POST  /analyze                     — one-shot: submit a transcript, get analysis
GET   /screenings                  — list all supported screening tools
DELETE /sessions/{id}              — close a session
"""

from __future__ import annotations

import time
from datetime import datetime

from fastapi import APIRouter, HTTPException

from models.schemas import (
    AnalysisResult,
    AnalyzeRequest,
    AnalyzeResponse,
    SessionSummaryResponse,
)
from screenings.definitions import ALL_SCREENINGS
from services import session as session_svc
from services.analyzer import analyzer

router = APIRouter(tags=["analysis"])


# ---------------------------------------------------------------------------
# Session lifecycle
# ---------------------------------------------------------------------------

@router.post("/sessions", summary="Start a new visit session")
async def create_session() -> dict:
    """Creates a session and returns the session_id to use with the WebSocket."""
    state = session_svc.create_session()
    return {"session_id": state.session_id, "started_at": state.started_at.isoformat()}


@router.get("/sessions/{session_id}", summary="Get current session state")
async def get_session(session_id: str) -> dict:
    state = session_svc.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": state.session_id,
        "is_active": state.is_active,
        "transcript_chars": len(state.transcript),
        "segment_count": len(state.segments),
        "last_analysis": state.last_analysis.model_dump(mode="json") if state.last_analysis else None,
    }


@router.post("/sessions/{session_id}/finalize", summary="Run final blind-spot analysis")
async def finalize_session(session_id: str) -> AnalyzeResponse:
    """
    Triggers a final Claude analysis on the full session transcript.
    Call this when the visit ends.
    """
    state = session_svc.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    if not state.transcript.strip():
        raise HTTPException(status_code=422, detail="Session transcript is empty")

    result = await analyzer.analyze_async(state.transcript, session_id)
    session_svc.set_analysis(session_id, result)
    session_svc.close_session(session_id)

    return AnalyzeResponse(result=result)


@router.get("/sessions/{session_id}/summary", summary="Get session summary")
async def session_summary(session_id: str) -> SessionSummaryResponse:
    state = session_svc.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    analysis = state.last_analysis
    duration = (datetime.utcnow() - state.started_at).total_seconds()

    covered = []
    missed = []
    if analysis:
        for s in analysis.screenings:
            (covered if s.status.value == "covered" else missed).append(s.screening_id)

    return SessionSummaryResponse(
        session_id=session_id,
        duration_seconds=duration,
        transcript_chars=len(state.transcript),
        blind_spots_detected=len(analysis.blind_spots) if analysis else 0,
        screenings_covered=covered,
        screenings_missed=missed,
    )


@router.delete("/sessions/{session_id}", summary="Close a session")
async def close_session(session_id: str) -> dict:
    state = session_svc.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    session_svc.close_session(session_id)
    return {"status": "closed", "session_id": session_id}


# ---------------------------------------------------------------------------
# One-shot transcript analysis
# ---------------------------------------------------------------------------

@router.post("/analyze", summary="Analyze a transcript directly")
async def analyze_transcript(body: AnalyzeRequest) -> AnalyzeResponse:
    """
    Submit a raw transcript string and receive a full blind-spot analysis.
    No session required — useful for testing or batch processing.
    """
    if not body.transcript.strip():
        raise HTTPException(status_code=422, detail="Transcript is empty")

    result = await analyzer.analyze_async(body.transcript, body.session_id)
    return AnalyzeResponse(result=result)


# ---------------------------------------------------------------------------
# Screening catalog
# ---------------------------------------------------------------------------

@router.get("/screenings", summary="List all supported screening tools")
async def list_screenings() -> dict:
    return {
        sid: {
            "name": s.full_name,
            "question_count": s.question_count,
            "coverage_threshold": s.coverage_threshold,
            "questions": [
                {"id": q.id, "text": q.text} for q in s.questions
            ],
        }
        for sid, s in ALL_SCREENINGS.items()
    }
