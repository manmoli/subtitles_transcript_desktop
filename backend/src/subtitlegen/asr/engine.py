from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


@dataclass
class TranscriptWord:
    word: str
    start: float
    end: float
    probability: float | None = None


@dataclass
class TranscriptSegment:
    id: int
    start: float
    end: float
    text: str
    words: list[TranscriptWord] = field(default_factory=list)
    avg_logprob: float | None = None
    no_speech_prob: float | None = None


@dataclass
class TranscriptResult:
    language: str
    duration_seconds: float | None
    segments: list[TranscriptSegment]

    def all_words(self) -> list[TranscriptWord]:
        words: list[TranscriptWord] = []
        for segment in self.segments:
            words.extend(segment.words)
        return words


@dataclass
class AsrRuntimeInfo:
    engine: str
    model: str
    device: str
    compute_type: str


class AsrEngine(Protocol):
    def runtime_info(self) -> AsrRuntimeInfo:
        ...

    def transcribe(self, audio_path: Path) -> TranscriptResult:
        ...

