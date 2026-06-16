from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class CoverageStatus(str, Enum):
    COVERED = "covered"
    PARTIAL = "partial"
    MISSED = "missed"


class QuestionCoverage(BaseModel):
    question_id: str
    question_text: str
    covered: bool
    evidence: Optional[str] = None  # excerpt from transcript supporting coverage


class ScreeningCoverage(BaseModel):
    screening_id: str
    screening_name: str
    status: CoverageStatus
    questions_covered: int
    questions_total: int
    covered_questions: list[QuestionCoverage] = Field(default_factory=list)
    recommendation: Optional[str] = None


class BlindSpotAlert(BaseModel):
    screening_id: str
    screening_name: str
    severity: str  # "high" | "medium" | "low"
    message: str
    missed_questions: list[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    transcript_length_chars: int
    screenings: list[ScreeningCoverage]
    blind_spots: list[BlindSpotAlert]
    latency_ms: Optional[float] = None

    @property
    def missed_count(self) -> int:
        return sum(1 for s in self.screenings if s.status == CoverageStatus.MISSED)


class TranscriptSegment(BaseModel):
    text: str
    start_time: float
    end_time: float
    speaker: Optional[str] = None  # "doctor" | "patient" | None


class SessionState(BaseModel):
    session_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    transcript: str = ""
    segments: list[TranscriptSegment] = Field(default_factory=list)
    last_analysis: Optional[AnalysisResult] = None
    is_active: bool = True


# --- Request / Response models for REST endpoints ---

class AnalyzeRequest(BaseModel):
    transcript: str
    session_id: Optional[str] = "manual"


class AnalyzeResponse(BaseModel):
    result: AnalysisResult


class SessionSummaryResponse(BaseModel):
    session_id: str
    duration_seconds: float
    transcript_chars: int
    blind_spots_detected: int
    screenings_covered: list[str]
    screenings_missed: list[str]
