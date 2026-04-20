from __future__ import annotations

from dataclasses import dataclass

from subtitlegen.asr.engine import TranscriptResult, TranscriptWord
from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.readability import (
    MAX_CHARS_PER_LINE,
    MAX_DURATION_MS,
    MIN_DURATION_MS,
    MIN_GAP_MS,
    SOFT_PAUSE_MS,
    STRONG_PAUSE_MS,
    normalize_text,
    reading_speed_cps,
    wrap_subtitle_text,
)
from subtitlegen.subtitles.timecode import seconds_to_ms
from subtitlegen.subtitles.validator import reindex_cues


PUNCTUATION_BREAKS = (".", "?", "!", ";", ":")
SOFT_PUNCTUATION_BREAKS = (",",)


@dataclass
class WordGroup:
    words: list[TranscriptWord]

    @property
    def start_ms(self) -> int:
        return seconds_to_ms(self.words[0].start)

    @property
    def end_ms(self) -> int:
        return seconds_to_ms(self.words[-1].end)

    @property
    def text(self) -> str:
        return normalize_text(" ".join(word.word.strip() for word in self.words))

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms


def segment_transcript(result: TranscriptResult) -> list[SubtitleCue]:
    groups: list[WordGroup] = []
    current: list[TranscriptWord] = []

    words = result.all_words()
    if not words:
        return _fallback_segment_transcript(result)

    for index, word in enumerate(words):
        current.append(word)
        next_word = words[index + 1] if index + 1 < len(words) else None
        if _should_break(current, next_word):
            groups.append(WordGroup(current))
            current = []

    if current:
        groups.append(WordGroup(current))

    groups = _split_oversized_groups(groups)
    cues = [_group_to_cue(group, index) for index, group in enumerate(groups, start=1)]
    cues = _merge_short_cues(cues)
    cues = _prevent_overlaps(cues)
    return reindex_cues(cues)


def _fallback_segment_transcript(result: TranscriptResult) -> list[SubtitleCue]:
    cues = []
    for index, segment in enumerate(result.segments, start=1):
        text = wrap_subtitle_text(segment.text)
        if not text:
            continue
        start_ms = seconds_to_ms(segment.start)
        end_ms = max(seconds_to_ms(segment.end), start_ms + MIN_DURATION_MS)
        cues.append(SubtitleCue(index=index, start_ms=start_ms, end_ms=end_ms, text=text))
    return _prevent_overlaps(reindex_cues(cues))


def _should_break(current: list[TranscriptWord], next_word: TranscriptWord | None) -> bool:
    if next_word is None:
        return True

    group = WordGroup(current)
    text = group.text
    duration_ms = group.duration_ms
    next_gap_ms = max(0, seconds_to_ms(next_word.start) - seconds_to_ms(current[-1].end))
    projected_text = normalize_text(f"{text} {next_word.word}")

    if duration_ms >= MAX_DURATION_MS:
        return True
    if len(projected_text) > MAX_CHARS_PER_LINE * 2:
        return True
    if next_gap_ms >= STRONG_PAUSE_MS and duration_ms >= MIN_DURATION_MS:
        return True
    if text.endswith(PUNCTUATION_BREAKS) and duration_ms >= MIN_DURATION_MS:
        return True
    if next_gap_ms >= SOFT_PAUSE_MS and text.endswith(SOFT_PUNCTUATION_BREAKS) and duration_ms >= MIN_DURATION_MS:
        return True
    if reading_speed_cps(text, max(duration_ms, MIN_DURATION_MS)) > 20 and duration_ms >= MIN_DURATION_MS:
        return True
    return False


def _group_to_cue(group: WordGroup, index: int) -> SubtitleCue:
    start_ms = group.start_ms
    end_ms = max(group.end_ms, start_ms + MIN_DURATION_MS)
    return SubtitleCue(index=index, start_ms=start_ms, end_ms=end_ms, text=wrap_subtitle_text(group.text))


def _split_oversized_groups(groups: list[WordGroup]) -> list[WordGroup]:
    split_groups: list[WordGroup] = []
    for group in groups:
        split_groups.extend(_split_group_until_readable(group))
    return split_groups


def _split_group_until_readable(group: WordGroup) -> list[WordGroup]:
    wrapped = wrap_subtitle_text(group.text)
    lines = wrapped.splitlines()
    if len(group.words) <= 1 or (len(lines) <= 2 and all(len(line) <= MAX_CHARS_PER_LINE for line in lines)):
        return [group]

    split_index = _best_split_index(group.words)
    left = WordGroup(group.words[:split_index])
    right = WordGroup(group.words[split_index:])
    return _split_group_until_readable(left) + _split_group_until_readable(right)


def _best_split_index(words: list[TranscriptWord]) -> int:
    if len(words) <= 2:
        return 1

    text_lengths = [len(word.word.strip()) for word in words]
    total = sum(text_lengths) + len(words) - 1
    target = total / 2
    best_index = max(1, len(words) // 2)
    best_score = float("inf")
    running = 0
    for index in range(1, len(words)):
        running += text_lengths[index - 1]
        if index > 1:
            running += 1
        left_text = normalize_text(" ".join(word.word for word in words[:index]))
        right_text = normalize_text(" ".join(word.word for word in words[index:]))
        punctuation_bonus = -6 if left_text.endswith(PUNCTUATION_BREAKS + SOFT_PUNCTUATION_BREAKS) else 0
        line_penalty = 0
        if len(left_text) > MAX_CHARS_PER_LINE * 2:
            line_penalty += 100
        if len(right_text) > MAX_CHARS_PER_LINE * 2:
            line_penalty += 100
        score = abs(running - target) + punctuation_bonus + line_penalty
        if score < best_score:
            best_score = score
            best_index = index
    return best_index


def _merge_short_cues(cues: list[SubtitleCue]) -> list[SubtitleCue]:
    merged: list[SubtitleCue] = []
    for cue in cues:
        if (
            merged
            and cue.duration_ms < MIN_DURATION_MS
            and cue.end_ms - merged[-1].start_ms <= MAX_DURATION_MS
        ):
            combined_text = wrap_subtitle_text(f"{merged[-1].text.replace(chr(10), ' ')} {cue.text.replace(chr(10), ' ')}")
            if "\n" not in combined_text or all(len(line) <= MAX_CHARS_PER_LINE for line in combined_text.splitlines()):
                merged[-1] = SubtitleCue(
                    index=merged[-1].index,
                    start_ms=merged[-1].start_ms,
                    end_ms=cue.end_ms,
                    text=combined_text,
                    confidence=merged[-1].confidence,
                )
                continue
        merged.append(cue)
    return merged


def _prevent_overlaps(cues: list[SubtitleCue]) -> list[SubtitleCue]:
    adjusted: list[SubtitleCue] = []
    for cue in cues:
        start_ms = cue.start_ms
        if adjusted and start_ms < adjusted[-1].end_ms + MIN_GAP_MS:
            start_ms = adjusted[-1].end_ms + MIN_GAP_MS
        end_ms = max(cue.end_ms, start_ms + MIN_DURATION_MS)
        adjusted.append(
            SubtitleCue(
                index=cue.index,
                start_ms=start_ms,
                end_ms=end_ms,
                text=cue.text,
                edited=cue.edited,
                confidence=cue.confidence,
            )
        )
    return adjusted
