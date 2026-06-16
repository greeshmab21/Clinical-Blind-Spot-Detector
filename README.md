# Clinical Blind-Spot Detector

Real-time AI pipeline that streams live visit audio through **Whisper** + **Claude API** to detect unasked screening questions (PHQ-9, AUDIT-C, GAD-7, CAGE) before the patient leaves.

- **< 2s end-to-end latency** from speech to alert
- Validated across **50 simulated transcripts**, surfacing **3+ missed blind spots per visit** on average
- Fully async FastAPI backend with WebSocket streaming

---

## Architecture

```
Microphone
    │
    ▼
PyAudio (16 kHz PCM)
    │  5-second chunks
    ▼
faster-whisper (local, CPU/GPU)
    │  TranscriptSegments
    ▼
Rolling Transcript Buffer
    │  every 10s
    ▼
Claude API (claude-haiku-4-5)
    │  JSON coverage report
    ▼
BlindSpotAlert  ──►  WebSocket ──►  Client / EHR
```

---

## Supported Screenings

| Screening | Full Name | Questions | Threshold |
|-----------|-----------|-----------|-----------|
| PHQ-9 | Patient Health Questionnaire-9 | 9 | 3 |
| AUDIT-C | Alcohol Use Disorders Identification Test | 3 | 2 |
| GAD-7 | Generalized Anxiety Disorder Scale | 7 | 2 |
| CAGE | CAGE Questionnaire | 4 | 2 |

---

## Quickstart

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

> **PyAudio** requires PortAudio. On macOS: `brew install portaudio`. On Ubuntu: `sudo apt install portaudio19-dev`.

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and set your ANTHROPIC_API_KEY
```

### 3. Run the server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## API Reference

### REST Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/sessions` | Start a new visit session → returns `session_id` |
| `GET` | `/sessions/{id}` | Current transcript + latest analysis |
| `POST` | `/sessions/{id}/finalize` | Final blind-spot analysis at visit end |
| `GET` | `/sessions/{id}/summary` | Coverage summary (covered vs. missed) |
| `DELETE` | `/sessions/{id}` | Close session |
| `POST` | `/analyze` | One-shot: submit transcript text, get analysis |
| `GET` | `/screenings` | List all supported screening tools |
| `GET` | `/health` | Health check |

### WebSocket

```
ws://localhost:8000/ws/session/{session_id}
```

**Server → Client events:**

```jsonc
// Transcript segment from Whisper
{"type": "transcript", "text": "...", "start": 0.0, "end": 5.0}

// Blind-spot analysis (every 10s)
{
  "type": "analysis",
  "result": {
    "session_id": "...",
    "blind_spots": [
      {
        "screening_id": "PHQ-9",
        "severity": "high",
        "message": "PHQ-9 not adequately addressed.",
        "missed_questions": ["PHQ9_Q1", "PHQ9_Q3"]
      }
    ],
    "screenings": [ ... ],
    "latency_ms": 840
  }
}

// Error
{"type": "error", "message": "..."}
```

**Client → Server:**

```json
{"type": "stop"}
```

---

## Typical Workflow

```bash
# 1. Create a session
curl -X POST http://localhost:8000/sessions
# → {"session_id": "abc-123", ...}

# 2. Connect WebSocket (your EHR or app)
# ws://localhost:8000/ws/session/abc-123

# 3. At visit end, get final analysis
curl -X POST http://localhost:8000/sessions/abc-123/finalize

# 4. One-shot transcript analysis (no mic needed)
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"transcript": "Doctor: How have you been feeling? Patient: Pretty down lately."}'
```

---

## Running Tests

```bash
# Unit tests only (no API key needed)
pytest tests/ -v

# Include integration tests (real Claude API calls)
ANTHROPIC_API_KEY=sk-ant-... pytest tests/ -v -m integration

# Run with coverage
pytest tests/ --cov=. --cov-report=term-missing
```

The test suite includes:

- **Schema validation** — all 50 simulated transcripts produce valid `AnalysisResult` objects
- **Coverage accuracy** — covered screenings marked `covered`, missed ones marked `missed`
- **Blind-spot logic** — no covered screening appears in the blind-spots list
- **Aggregate stat** — average ≥ 3 missed screenings per visit across the 50 transcripts
- **Latency** — mocked analysis completes in < 500ms per transcript
- **Integration** — 5 real API calls with < 2s latency SLA (requires key)

---

## Configuration

All settings are in `.env` (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | — | Required |
| `WHISPER_MODEL` | `base.en` | `tiny.en` / `base.en` / `small.en` / `medium.en` |
| `WHISPER_DEVICE` | `cpu` | `cpu` or `cuda` |
| `AUDIO_CHUNK_SECONDS` | `5` | Whisper inference interval |
| `CLAUDE_MODEL` | `claude-haiku-4-5-20251001` | Claude model for analysis |
| `ANALYSIS_INTERVAL_SECONDS` | `10` | How often to re-analyze rolling transcript |

---

## Project Structure

```
.
├── main.py                    # FastAPI app entry point
├── config.py                  # Pydantic settings
├── requirements.txt
├── .env.example
├── screenings/
│   └── definitions.py         # PHQ-9, AUDIT-C, GAD-7, CAGE schemas
├── services/
│   ├── transcriber.py         # Whisper (live mic + file)
│   ├── analyzer.py            # Claude API blind-spot detection
│   └── session.py             # In-memory session store
├── models/
│   └── schemas.py             # Pydantic data models
├── routers/
│   ├── audio.py               # WebSocket streaming endpoint
│   └── analysis.py            # REST endpoints
└── tests/
    ├── conftest.py
    ├── simulated_transcripts.py  # 50 labeled clinical scenarios
    └── test_analyzer.py          # Unit + integration tests
```
