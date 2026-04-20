from __future__ import annotations

import re


MAX_LINES = 2
MAX_CHARS_PER_LINE = 42
PREFERRED_MIN_DURATION_MS = 1000
MIN_DURATION_MS = 800
MAX_DURATION_MS = 6000
PREFERRED_MAX_DURATION_MS = 4500
MIN_GAP_MS = 40
MAX_CHARS_PER_SECOND = 20
STRONG_PAUSE_MS = 500
SOFT_PAUSE_MS = 250


WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    return WHITESPACE_RE.sub(" ", text).strip()


def reading_speed_cps(text: str, duration_ms: int) -> float:
    if duration_ms <= 0:
        return float("inf")
    return len(text.replace("\n", "")) / (duration_ms / 1000)


def wrap_subtitle_text(text: str, max_chars: int = MAX_CHARS_PER_LINE) -> str:
    normalized = normalize_text(text)
    if len(normalized) <= max_chars:
        return normalized

    words = normalized.split(" ")
    total = sum(len(word) for word in words) + max(0, len(words) - 1)
    target = max(1, total // 2)
    best_index = 1
    best_score = float("inf")
    running = 0

    for index in range(1, len(words)):
        running += len(words[index - 1])
        if index > 1:
            running += 1
        left = " ".join(words[:index])
        right = " ".join(words[index:])
        if len(left) > max_chars or len(right) > max_chars:
            continue
        punctuation_bonus = -4 if left.endswith((",", ".", "?", "!", ";", ":")) else 0
        score = abs(running - target) + punctuation_bonus
        if score < best_score:
            best_score = score
            best_index = index

    left = " ".join(words[:best_index])
    right = " ".join(words[best_index:])
    if len(left) <= max_chars and len(right) <= max_chars:
        return f"{left}\n{right}"
    return normalized


def is_readable_text(text: str) -> bool:
    lines = text.splitlines() if text else []
    return 0 < len(lines) <= MAX_LINES and all(0 < len(line) <= MAX_CHARS_PER_LINE for line in lines)

