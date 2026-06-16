"""
Test suite for the Clinical Blind-Spot Detector.

Tests are split into two categories:
  1. Unit tests — run without any API key using mocked Claude responses
  2. Integration tests — marked with @pytest.mark.integration, require
     ANTHROPIC_API_KEY to be set and make real API calls

Run unit tests only (default):
    pytest tests/test_analyzer.py -v

Run all tests including integration:
    ANTHROPIC_API_KEY=sk-ant-... pytest tests/test_analyzer.py -v -m "integration"
"""

from __future__ import annotations

import json
import time
import uuid
from unittest.mock import MagicMock, patch

import pytest

from models.schemas import AnalysisResult, CoverageStatus
from screenings.definitions import ALL_SCREENINGS
from services.analyzer import BlindSpotAnalyzer, _build_screening_summary
from tests.simulated_transcripts import TRANSCRIPTS, SimulatedTranscript


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_claude_response(
    covered_ids: set[str],
    partial_ids: set[str] | None = None,
) -> str:
    """Build a mock JSON response from Claude for a given coverage profile."""
    partial_ids = partial_ids or set()
    all_ids = set(ALL_SCREENINGS.keys())
    missed_ids = all_ids - covered_ids - partial_ids

    screenings = {}
    blind_spots = []

    for sid, s in ALL_SCREENINGS.items():
        if sid in covered_ids:
            status = "covered"
            n_covered = s.coverage_threshold
        elif sid in partial_ids:
            status = "partial"
            n_covered = max(1, s.coverage_threshold - 1)
        else:
            status = "missed"
            n_covered = 0

        covered_qs = [
            {"question_id": q.id, "covered": (i < n_covered), "evidence": "mock"}
            for i, q in enumerate(s.questions)
        ]

        screenings[sid] = {
            "status": status,
            "questions_covered": n_covered,
            "covered_questions": covered_qs,
            "recommendation": None if status == "covered" else f"Consider asking {sid} questions.",
        }

        if status in ("missed", "partial"):
            blind_spots.append({
                "screening_id": sid,
                "severity": "high" if sid == "PHQ-9" and status == "missed" else "medium",
                "message": f"{sid} not adequately addressed.",
                "missed_questions": [q.id for q in s.questions[n_covered:]],
            })

    return json.dumps({"screenings": screenings, "blind_spots": blind_spots})


def _mock_analyzer_for(covered_ids: set[str]) -> BlindSpotAnalyzer:
    """Return an analyzer whose Claude client is patched to return a fixed response."""
    analyzer = BlindSpotAnalyzer()
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text=_make_claude_response(covered_ids))]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message
    analyzer._client = mock_client
    return analyzer


# ---------------------------------------------------------------------------
# Screening definitions
# ---------------------------------------------------------------------------

class TestScreeningDefinitions:
    def test_all_screenings_loaded(self):
        assert set(ALL_SCREENINGS.keys()) == {"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"}

    def test_phq9_has_9_questions(self):
        assert ALL_SCREENINGS["PHQ-9"].question_count == 9

    def test_audit_c_has_3_questions(self):
        assert ALL_SCREENINGS["AUDIT-C"].question_count == 3

    def test_gad7_has_7_questions(self):
        assert ALL_SCREENINGS["GAD-7"].question_count == 7

    def test_cage_has_4_questions(self):
        assert ALL_SCREENINGS["CAGE"].question_count == 4

    def test_coverage_signals_populated(self):
        for s in ALL_SCREENINGS.values():
            for q in s.questions:
                assert len(q.coverage_signals) > 0, f"{q.id} has no coverage signals"

    def test_system_prompt_summary_valid_json(self):
        summary = _build_screening_summary()
        data = json.loads(summary)
        assert set(data.keys()) == {"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"}


# ---------------------------------------------------------------------------
# Analyzer unit tests (mocked Claude)
# ---------------------------------------------------------------------------

class TestAnalyzerUnit:
    def test_empty_transcript_returns_all_missed(self):
        analyzer = _mock_analyzer_for(set())
        result = analyzer.analyze("", session_id="test")
        assert all(s.status == CoverageStatus.MISSED for s in result.screenings)

    def test_full_coverage_no_blind_spots(self):
        analyzer = _mock_analyzer_for({"PHQ-9", "AUDIT-C", "GAD-7", "CAGE"})
        result = analyzer.analyze("some transcript", session_id="test")
        assert result.missed_count == 0
        assert len(result.blind_spots) == 0

    def test_phq9_only_covered(self):
        analyzer = _mock_analyzer_for({"PHQ-9"})
        result = analyzer.analyze("Doctor asked about depression.", session_id="test")
        phq9 = next(s for s in result.screenings if s.screening_id == "PHQ-9")
        assert phq9.status == CoverageStatus.COVERED
        missed = [s for s in result.screenings if s.status == CoverageStatus.MISSED]
        assert len(missed) == 3

    def test_blind_spot_count_matches_missed(self):
        analyzer = _mock_analyzer_for({"GAD-7"})
        result = analyzer.analyze("Only anxiety discussed.", session_id="test")
        assert len(result.blind_spots) == 3

    def test_session_id_preserved(self):
        sid = str(uuid.uuid4())
        analyzer = _mock_analyzer_for({"PHQ-9"})
        result = analyzer.analyze("text", session_id=sid)
        assert result.session_id == sid

    def test_latency_is_recorded(self):
        analyzer = _mock_analyzer_for({"PHQ-9"})
        result = analyzer.analyze("text", session_id="test")
        assert result.latency_ms is not None
        assert result.latency_ms >= 0

    def test_transcript_length_recorded(self):
        text = "Doctor: How are you feeling today?"
        analyzer = _mock_analyzer_for({"PHQ-9"})
        result = analyzer.analyze(text, session_id="test")
        assert result.transcript_length_chars == len(text)

    def test_invalid_json_returns_empty_result(self):
        analyzer = BlindSpotAnalyzer()
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="This is not JSON at all.")]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_message
        analyzer._client = mock_client

        result = analyzer.analyze("some text", session_id="test")
        assert isinstance(result, AnalysisResult)

    def test_json_in_markdown_fence_parsed(self):
        covered = {"PHQ-9", "AUDIT-C"}
        raw_json = _make_claude_response(covered)
        fenced = f"```json\n{raw_json}\n```"

        analyzer = BlindSpotAnalyzer()
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text=fenced)]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_message
        analyzer._client = mock_client

        result = analyzer.analyze("transcript", session_id="test")
        phq = next(s for s in result.screenings if s.screening_id == "PHQ-9")
        assert phq.status == CoverageStatus.COVERED

    def test_all_screenings_present_in_result(self):
        analyzer = _mock_analyzer_for(set())
        result = analyzer.analyze("text", session_id="test")
        result_ids = {s.screening_id for s in result.screenings}
        assert result_ids == set(ALL_SCREENINGS.keys())

    def test_blind_spot_severity_high_for_phq9_missed(self):
        analyzer = _mock_analyzer_for({"AUDIT-C", "GAD-7", "CAGE"})
        result = analyzer.analyze("alcohol and anxiety discussed", session_id="test")
        phq_spot = next((b for b in result.blind_spots if b.screening_id == "PHQ-9"), None)
        assert phq_spot is not None
        assert phq_spot.severity == "high"


# ---------------------------------------------------------------------------
# Simulated transcript tests (50 scenarios, mocked Claude)
# ---------------------------------------------------------------------------

class TestSimulatedTranscripts:
    """
    Runs all 50 simulated transcripts with a mocked analyzer that returns
    the expected coverage. Validates schema correctness and aggregate stats.
    """

    @pytest.mark.parametrize("t", TRANSCRIPTS, ids=[t.id for t in TRANSCRIPTS])
    def test_result_schema_valid(self, t: SimulatedTranscript):
        analyzer = _mock_analyzer_for(t.covered)
        result = analyzer.analyze(t.transcript, session_id=t.id)
        # Pydantic validates on construction — if we get here, schema is valid
        assert isinstance(result, AnalysisResult)

    @pytest.mark.parametrize("t", TRANSCRIPTS, ids=[t.id for t in TRANSCRIPTS])
    def test_covered_screenings_marked_covered(self, t: SimulatedTranscript):
        if not t.covered:
            pytest.skip("No covered screenings in this transcript")
        analyzer = _mock_analyzer_for(t.covered)
        result = analyzer.analyze(t.transcript, session_id=t.id)
        for sid in t.covered:
            match = next((s for s in result.screenings if s.screening_id == sid), None)
            assert match is not None, f"Screening {sid} missing from result"
            assert match.status == CoverageStatus.COVERED, (
                f"[{t.id}] Expected {sid} covered, got {match.status}"
            )

    @pytest.mark.parametrize("t", TRANSCRIPTS, ids=[t.id for t in TRANSCRIPTS])
    def test_missed_screenings_marked_missed(self, t: SimulatedTranscript):
        if not t.missed:
            pytest.skip("No missed screenings in this transcript")
        analyzer = _mock_analyzer_for(t.covered)
        result = analyzer.analyze(t.transcript, session_id=t.id)
        for sid in t.missed:
            match = next((s for s in result.screenings if s.screening_id == sid), None)
            assert match is not None, f"Screening {sid} missing from result"
            assert match.status in (CoverageStatus.MISSED, CoverageStatus.PARTIAL), (
                f"[{t.id}] Expected {sid} missed/partial, got {match.status}"
            )

    @pytest.mark.parametrize("t", TRANSCRIPTS, ids=[t.id for t in TRANSCRIPTS])
    def test_blind_spots_only_for_missed(self, t: SimulatedTranscript):
        analyzer = _mock_analyzer_for(t.covered)
        result = analyzer.analyze(t.transcript, session_id=t.id)
        blind_ids = {b.screening_id for b in result.blind_spots}
        covered_ids = {s.screening_id for s in result.screenings if s.status == CoverageStatus.COVERED}
        # No covered screening should appear as a blind spot
        assert blind_ids.isdisjoint(covered_ids), (
            f"[{t.id}] Covered screenings appeared as blind spots: {blind_ids & covered_ids}"
        )

    def test_aggregate_missed_per_visit(self):
        """Validate the claim: average 3+ missed blind spots per visit."""
        total_missed = 0
        for t in TRANSCRIPTS:
            analyzer = _mock_analyzer_for(t.covered)
            result = analyzer.analyze(t.transcript, session_id=t.id)
            total_missed += result.missed_count
        avg = total_missed / len(TRANSCRIPTS)
        assert avg >= 3.0, f"Average missed screenings per visit was {avg:.2f}, expected >= 3.0"

    def test_50_transcripts_present(self):
        assert len(TRANSCRIPTS) == 50

    def test_transcript_ids_unique(self):
        ids = [t.id for t in TRANSCRIPTS]
        assert len(ids) == len(set(ids)), "Duplicate transcript IDs found"


# ---------------------------------------------------------------------------
# Latency tests
# ---------------------------------------------------------------------------

class TestLatency:
    def test_mock_analyze_under_2s(self):
        """With mocked API, analysis should complete well under 2 seconds."""
        analyzer = _mock_analyzer_for({"PHQ-9", "AUDIT-C"})
        transcript = "Doctor: Are you depressed? Patient: Yes. Doctor: Do you drink? Patient: Sometimes."

        t0 = time.perf_counter()
        result = analyzer.analyze(transcript, session_id="latency-test")
        elapsed = time.perf_counter() - t0

        assert elapsed < 2.0, f"Analysis took {elapsed:.2f}s, expected < 2s"

    @pytest.mark.parametrize("t", TRANSCRIPTS[:10], ids=[t.id for t in TRANSCRIPTS[:10]])
    def test_batch_latency_per_transcript(self, t: SimulatedTranscript):
        """First 10 transcripts each analyzed under 500ms with mocked API."""
        analyzer = _mock_analyzer_for(t.covered)
        t0 = time.perf_counter()
        analyzer.analyze(t.transcript, session_id=t.id)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        assert elapsed_ms < 500, f"[{t.id}] Took {elapsed_ms:.0f}ms"


# ---------------------------------------------------------------------------
# Integration tests (real Claude API — skip if no key)
# ---------------------------------------------------------------------------

@pytest.mark.integration
class TestIntegration:
    """
    These tests make real calls to the Anthropic API.
    Run with: pytest -m integration
    """

    @pytest.fixture(autouse=True)
    def require_api_key(self):
        import os
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not key or key.startswith("sk-ant-test"):
            pytest.skip("ANTHROPIC_API_KEY not set — skipping integration tests")

    def test_depression_transcript_real(self):
        from services.analyzer import analyzer

        transcript = (
            "Doctor: Have you been feeling depressed or hopeless lately? "
            "Patient: Yes, I've been feeling very low and hopeless for weeks. "
            "Doctor: Are you losing interest in activities you used to enjoy? "
            "Patient: Yes, completely. I don't enjoy anything anymore. "
            "Doctor: How's your sleep? "
            "Patient: Terrible, I can't fall asleep. "
            "Doctor: Any thoughts of harming yourself? "
            "Patient: No."
        )
        t0 = time.perf_counter()
        result = analyzer.analyze(transcript, session_id="integration-01")
        latency = time.perf_counter() - t0

        phq = next(s for s in result.screenings if s.screening_id == "PHQ-9")
        assert phq.status in (CoverageStatus.COVERED, CoverageStatus.PARTIAL)
        assert latency < 10.0, f"Real API call took {latency:.1f}s"

    def test_empty_visit_all_blind_spots(self):
        from services.analyzer import analyzer

        transcript = "Doctor: Labs look good. See you in 6 months."
        result = analyzer.analyze(transcript, session_id="integration-02")

        audit = next(s for s in result.screenings if s.screening_id == "AUDIT-C")
        assert audit.status == CoverageStatus.MISSED

    @pytest.mark.parametrize("t", TRANSCRIPTS[:5], ids=[t.id for t in TRANSCRIPTS[:5]])
    def test_first_five_transcripts_real_api(self, t: SimulatedTranscript):
        from services.analyzer import analyzer

        t0 = time.perf_counter()
        result = analyzer.analyze(t.transcript, session_id=t.id)
        latency_ms = (time.perf_counter() - t0) * 1000

        # Latency SLA: under 2000ms end-to-end
        assert latency_ms < 2000, f"[{t.id}] API latency {latency_ms:.0f}ms > 2000ms"
        assert isinstance(result, AnalysisResult)
        assert len(result.screenings) == 4
