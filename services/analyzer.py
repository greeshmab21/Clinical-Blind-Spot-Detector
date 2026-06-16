"""
Blind spot analyzer using a local Ollama model.
No API key required — runs entirely on your machine.
"""
from __future__ import annotations

import json
import logging
import re
import time
import uuid
from typing import Optional

import ollama

from config import settings
from models.schemas import (
    AnalysisResult, BlindSpotAlert, CoverageStatus,
    QuestionCoverage, ScreeningCoverage,
)
from screenings.definitions import ALL_SCREENINGS

logger = logging.getLogger(__name__)


def _screening_summary() -> str:
    return json.dumps({
        sid: {"name": s.full_name, "questions": {q.id: q.text for q in s.questions}}
        for sid, s in ALL_SCREENINGS.items()
    }, indent=2)


SYSTEM_PROMPT = f"""You are a clinical quality-assurance AI.
Analyze the visit transcript and return ONLY valid JSON (no prose, no markdown fences):
{{
  "screenings": {{
    "<screening_id>": {{
      "status": "covered" | "partial" | "missed",
      "questions_covered": <int>,
      "covered_questions": [{{"question_id": "<id>", "covered": <bool>, "evidence": "<quote or null>"}}],
      "recommendation": "<one sentence or null>"
    }}
  }},
  "blind_spots": [
    {{"screening_id": "<id>", "severity": "high" | "medium" | "low", "message": "<alert>", "missed_questions": ["<id>"]}}
  ]
}}

Screening tools:
{_screening_summary()}

Rules:
- "covered" = >= threshold questions addressed; "partial" = 1 to threshold-1; "missed" = 0
- Only list a screening in blind_spots if status is partial or missed
- PHQ-9 fully missed = severity "high"; others = "medium"
- Only mark covered if transcript clearly shows it was discussed
"""


class BlindSpotAnalyzer:

    def __init__(self) -> None:
        self._client: Optional[ollama.Client] = None

    @property
    def client(self) -> ollama.Client:
        if self._client is None:
            self._client = ollama.Client(host=settings.ollama_host)
        return self._client

    def analyze(self, transcript: str, session_id: Optional[str] = None) -> AnalysisResult:
        sid = session_id or str(uuid.uuid4())
        if not transcript.strip():
            return self._empty_result(sid)

        t0 = time.perf_counter()
        response = self.client.chat(
            model=settings.ollama_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"TRANSCRIPT:\n{transcript}\n\nReturn the JSON report."},
            ],
            options={"temperature": 0},
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        raw = response["message"]["content"]

        data = self._parse_json(raw)
        if data is None:
            return self._empty_result(sid, latency_ms)
        return self._build_result(data, transcript, sid, latency_ms)

    async def analyze_async(
        self, transcript: str, session_id: Optional[str] = None
    ) -> AnalysisResult:
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.analyze, transcript, session_id)

    def _parse_json(self, raw: str):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            for pat in [r"```(?:json)?\s*([\s\S]+?)```", r"(\{[\s\S]+\})"]:
                m = re.search(pat, raw)
                if m:
                    try:
                        return json.loads(m.group(1))
                    except json.JSONDecodeError:
                        continue
            logger.error("Could not parse model response: %s", raw[:400])
            return None

    def _build_result(self, data, transcript, sid, latency_ms) -> AnalysisResult:
        screenings, blind_spots = [], []
        for sid_key, s_def in ALL_SCREENINGS.items():
            raw = data.get("screenings", {}).get(sid_key, {})
            try:
                status = CoverageStatus(raw.get("status", "missed"))
            except ValueError:
                status = CoverageStatus.MISSED
            q_map = {q.id: q for q in s_def.questions}
            covered_qs = [
                QuestionCoverage(
                    question_id=qr.get("question_id", ""),
                    question_text=q_map.get(qr.get("question_id", ""), s_def.questions[0]).text,
                    covered=qr.get("covered", False),
                    evidence=qr.get("evidence"),
                )
                for qr in raw.get("covered_questions", [])
            ]
            screenings.append(ScreeningCoverage(
                screening_id=sid_key, screening_name=s_def.full_name,
                status=status, questions_covered=raw.get("questions_covered", 0),
                questions_total=s_def.question_count, covered_questions=covered_qs,
                recommendation=raw.get("recommendation"),
            ))
        for b in data.get("blind_spots", []):
            s_id = b.get("screening_id", "")
            blind_spots.append(BlindSpotAlert(
                screening_id=s_id,
                screening_name=ALL_SCREENINGS.get(s_id, list(ALL_SCREENINGS.values())[0]).name,
                severity=b.get("severity", "medium"),
                message=b.get("message", ""),
                missed_questions=b.get("missed_questions", []),
            ))
        return AnalysisResult(
            session_id=sid, transcript_length_chars=len(transcript),
            screenings=screenings, blind_spots=blind_spots, latency_ms=latency_ms,
        )

    def _empty_result(self, sid, latency_ms=0.0) -> AnalysisResult:
        return AnalysisResult(
            session_id=sid, transcript_length_chars=0,
            screenings=[
                ScreeningCoverage(screening_id=s.id, screening_name=s.full_name,
                                  status=CoverageStatus.MISSED, questions_covered=0,
                                  questions_total=s.question_count)
                for s in ALL_SCREENINGS.values()
            ],
            blind_spots=[], latency_ms=latency_ms,
        )


analyzer = BlindSpotAnalyzer()
