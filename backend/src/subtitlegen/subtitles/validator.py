from __future__ import annotations

from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.readability import MAX_LINES


def validate_cues(cues: list[SubtitleCue]) -> list[str]:
    errors: list[str] = []
    previous_end = -1
    for position, cue in enumerate(cues, start=1):
        label = f"Cue {position}"
        if cue.start_ms < 0:
            errors.append(f"{label}: start time cannot be negative")
        if cue.end_ms <= cue.start_ms:
            errors.append(f"{label}: end time must be greater than start time")
        if cue.start_ms < previous_end:
            errors.append(f"{label}: cue overlaps the previous cue")
        if not cue.text.strip():
            errors.append(f"{label}: text cannot be empty")
        lines = cue.text.splitlines()
        if len(lines) > MAX_LINES:
            errors.append(f"{label}: text has more than {MAX_LINES} lines")
        if any(len(line) > 42 for line in lines):
            errors.append(f"{label}: a line is longer than 42 characters")
        previous_end = max(previous_end, cue.end_ms)
    return errors


def reindex_cues(cues: list[SubtitleCue]) -> list[SubtitleCue]:
    return [
        SubtitleCue(
            index=index,
            start_ms=cue.start_ms,
            end_ms=cue.end_ms,
            text=cue.text.strip(),
            edited=cue.edited,
            confidence=cue.confidence,
        )
        for index, cue in enumerate(cues, start=1)
    ]

