from __future__ import annotations

from pathlib import Path

from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.timecode import format_srt_time
from subtitlegen.subtitles.validator import reindex_cues, validate_cues


def render_srt(cues: list[SubtitleCue]) -> str:
    normalized = reindex_cues(cues)
    errors = validate_cues(normalized)
    if errors:
        raise ValueError("; ".join(errors))

    blocks: list[str] = []
    for cue in normalized:
        text_lines = cue.text.strip().replace("\r\n", "\n").replace("\r", "\n").split("\n")
        blocks.append(
            "\r\n".join(
                [
                    str(cue.index),
                    f"{format_srt_time(cue.start_ms)} --> {format_srt_time(cue.end_ms)}",
                    *text_lines,
                ]
            )
        )
    return "\r\n\r\n".join(blocks) + "\r\n"


def write_srt_file(cues: list[SubtitleCue], output_path: str) -> Path:
    path = Path(output_path).expanduser()
    if path.suffix.lower() != ".srt":
        raise ValueError("Output file must use the .srt extension")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_srt(cues), encoding="utf-8", newline="")
    return path
