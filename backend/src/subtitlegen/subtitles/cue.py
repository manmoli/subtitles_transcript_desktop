from __future__ import annotations

from dataclasses import dataclass

from subtitlegen.api.schemas import SubtitleCueSchema


@dataclass
class SubtitleCue:
    index: int
    start_ms: int
    end_ms: int
    text: str
    edited: bool = False
    confidence: float | None = None

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms

    def to_schema(self) -> SubtitleCueSchema:
        return SubtitleCueSchema(
            index=self.index,
            start_ms=self.start_ms,
            end_ms=self.end_ms,
            text=self.text,
            edited=self.edited,
            confidence=self.confidence,
        )

    @classmethod
    def from_schema(cls, schema: SubtitleCueSchema) -> "SubtitleCue":
        return cls(
            index=schema.index,
            start_ms=schema.start_ms,
            end_ms=schema.end_ms,
            text=schema.text,
            edited=schema.edited,
            confidence=schema.confidence,
        )

