"""
In-memory session store.
Each clinical visit gets a SessionState that accumulates transcript segments
and caches the latest AnalysisResult.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from typing import Optional

from models.schemas import AnalysisResult, SessionState, TranscriptSegment

logger = logging.getLogger(__name__)

_sessions: dict[str, SessionState] = {}


def create_session() -> SessionState:
    sid = str(uuid.uuid4())
    state = SessionState(session_id=sid)
    _sessions[sid] = state
    logger.info("Session created: %s", sid)
    return state


def get_session(session_id: str) -> Optional[SessionState]:
    return _sessions.get(session_id)


def close_session(session_id: str) -> None:
    state = _sessions.get(session_id)
    if state:
        state.is_active = False
        logger.info("Session closed: %s", session_id)


def append_segment(session_id: str, segment: TranscriptSegment) -> None:
    state = _sessions.get(session_id)
    if state:
        state.segments.append(segment)
        state.transcript = " ".join(s.text for s in state.segments)


def set_analysis(session_id: str, result: AnalysisResult) -> None:
    state = _sessions.get(session_id)
    if state:
        state.last_analysis = result


def all_sessions() -> list[SessionState]:
    return list(_sessions.values())
