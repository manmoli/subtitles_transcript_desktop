from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.validator import validate_cues


def test_validator_rejects_overlap():
    cues = [
        SubtitleCue(index=1, start_ms=0, end_ms=1000, text="Uno"),
        SubtitleCue(index=2, start_ms=900, end_ms=1500, text="Dos"),
    ]

    assert any("overlaps" in error for error in validate_cues(cues))


def test_validator_rejects_empty_text():
    cues = [SubtitleCue(index=1, start_ms=0, end_ms=1000, text="")]

    assert any("text cannot be empty" in error for error in validate_cues(cues))

