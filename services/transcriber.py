"""
Live microphone transcription using openai-whisper.
No compilation needed on Windows — installs from a pre-built wheel.
"""
from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncGenerator
from typing import Optional

import numpy as np

from config import settings
from models.schemas import TranscriptSegment

logger = logging.getLogger(__name__)
SAMPLE_RATE = 16_000
CHANNELS = 1


def _load_model():
    import whisper
    logger.info("Loading Whisper model: %s", settings.whisper_model)
    return whisper.load_model(settings.whisper_model)


class LiveTranscriber:
    def __init__(self) -> None:
        self._model = None
        self._chunk_samples = settings.audio_chunk_seconds * SAMPLE_RATE

    @property
    def model(self):
        if self._model is None:
            self._model = _load_model()
        return self._model

    def _transcribe_chunk(self, audio_bytes: bytes, time_offset: float) -> list[TranscriptSegment]:
        audio_np = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        result = self.model.transcribe(audio_np, language="en", fp16=False)
        return [
            TranscriptSegment(
                text=seg["text"].strip(),
                start_time=time_offset + seg["start"],
                end_time=time_offset + seg["end"],
            )
            for seg in result.get("segments", []) if seg["text"].strip()
        ]

    async def stream(self) -> AsyncGenerator[TranscriptSegment, None]:
        import pyaudio
        pa = pyaudio.PyAudio()
        stream = pa.open(
            format=pyaudio.paInt16, channels=CHANNELS,
            rate=SAMPLE_RATE, input=True, frames_per_buffer=1024,
        )
        logger.info("Microphone open — streaming at %d Hz", SAMPLE_RATE)
        time_offset = 0.0
        try:
            while True:
                loop = asyncio.get_event_loop()
                audio_data = await loop.run_in_executor(
                    None, stream.read, self._chunk_samples, False
                )
                segs = await loop.run_in_executor(
                    None, self._transcribe_chunk, audio_data, time_offset
                )
                for seg in segs:
                    yield seg
                time_offset += settings.audio_chunk_seconds
        finally:
            stream.stop_stream()
            stream.close()
            pa.terminate()


class FileTranscriber:
    def __init__(self) -> None:
        self._model: Optional[object] = None

    @property
    def model(self):
        if self._model is None:
            self._model = _load_model()
        return self._model

    async def transcribe_file(self, file_path: str) -> tuple[str, list[TranscriptSegment]]:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, lambda: self.model.transcribe(file_path, language="en", fp16=False)
        )
        segments, parts = [], []
        for seg in result.get("segments", []):
            text = seg["text"].strip()
            if text:
                segments.append(TranscriptSegment(
                    text=text, start_time=seg["start"], end_time=seg["end"]
                ))
                parts.append(text)
        return " ".join(parts), segments
