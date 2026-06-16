"""
WebSocket endpoint for live microphone streaming.

Flow:
  1. Client connects to  ws://<host>/ws/session/{session_id}
  2. Server starts mic capture + Whisper transcription
  3. Every ANALYSIS_INTERVAL_SECONDS, Claude analyzes the rolling transcript
  4. Server pushes JSON events back to the client:
       {"type": "transcript", "text": "...", "start": 0.0, "end": 5.0}
       {"type": "analysis",   "result": { ... AnalysisResult ... }}
       {"type": "error",      "message": "..."}
  5. Client sends {"type": "stop"} to end the session
"""

from __future__ import annotations

import asyncio
import json
import logging
import time

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from config import settings
from services import session as session_svc
from services.analyzer import analyzer
from services.transcriber import LiveTranscriber

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ws", tags=["audio"])


@router.websocket("/session/{session_id}")
async def live_session(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for a live clinical visit.
    The server streams transcript segments and periodic blind-spot analyses.
    """
    await websocket.accept()

    state = session_svc.get_session(session_id)
    if state is None:
        await websocket.send_json({"type": "error", "message": f"Unknown session: {session_id}"})
        await websocket.close()
        return

    transcriber = LiveTranscriber()
    last_analysis_time = time.monotonic()
    stop_event = asyncio.Event()

    async def listen_for_stop():
        """Watch for client-sent stop command."""
        try:
            while not stop_event.is_set():
                msg = await websocket.receive_text()
                data = json.loads(msg)
                if data.get("type") == "stop":
                    stop_event.set()
        except (WebSocketDisconnect, Exception):
            stop_event.set()

    asyncio.create_task(listen_for_stop())

    try:
        async for segment in transcriber.stream():
            if stop_event.is_set():
                break

            # Accumulate transcript
            session_svc.append_segment(session_id, segment)

            # Send transcript event
            await websocket.send_json({
                "type": "transcript",
                "text": segment.text,
                "start": segment.start_time,
                "end": segment.end_time,
            })

            # Periodic blind-spot analysis
            now = time.monotonic()
            if now - last_analysis_time >= settings.analysis_interval_seconds:
                last_analysis_time = now
                current_transcript = state.transcript
                if current_transcript.strip():
                    result = await analyzer.analyze_async(current_transcript, session_id)
                    session_svc.set_analysis(session_id, result)
                    await websocket.send_json({
                        "type": "analysis",
                        "result": result.model_dump(mode="json"),
                    })

    except WebSocketDisconnect:
        logger.info("Client disconnected from session %s", session_id)
    except Exception as exc:
        logger.exception("Error in live session %s", session_id)
        try:
            await websocket.send_json({"type": "error", "message": str(exc)})
        except Exception:
            pass
    finally:
        session_svc.close_session(session_id)
        try:
            await websocket.close()
        except Exception:
            pass
