from subtitlegen.asr.engine import TranscriptResult, TranscriptSegment, TranscriptWord
from subtitlegen.subtitles.segmenter import segment_transcript


def test_segmenter_uses_punctuation_breaks():
    result = TranscriptResult(
        language="es",
        duration_seconds=3,
        segments=[
            TranscriptSegment(
                id=1,
                start=0,
                end=3,
                text="Hola mundo. Esto sigue.",
                words=[
                    TranscriptWord("Hola", 0.0, 0.3),
                    TranscriptWord("mundo.", 0.3, 1.0),
                    TranscriptWord("Esto", 1.2, 1.6),
                    TranscriptWord("sigue.", 1.6, 2.2),
                ],
            )
        ],
    )

    cues = segment_transcript(result)

    assert len(cues) == 2
    assert cues[0].text == "Hola mundo."

