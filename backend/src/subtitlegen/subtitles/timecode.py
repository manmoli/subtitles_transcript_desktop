from __future__ import annotations

import re


SRT_TIMECODE_RE = re.compile(r"^(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})$")


def format_srt_time(milliseconds: int) -> str:
    if milliseconds < 0:
        raise ValueError("SRT time cannot be negative")
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, millis = divmod(remainder, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def parse_srt_time(value: str) -> int:
    match = SRT_TIMECODE_RE.match(value.strip())
    if not match:
        raise ValueError(f"Invalid SRT timecode: {value}")
    hours, minutes, seconds, millis = [int(part) for part in match.groups()]
    return hours * 3_600_000 + minutes * 60_000 + seconds * 1_000 + millis


def seconds_to_ms(seconds: float | None) -> int:
    if seconds is None:
        return 0
    return max(0, int(round(seconds * 1000)))

