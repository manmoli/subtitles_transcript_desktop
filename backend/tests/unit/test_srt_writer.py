from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.srt_writer import render_srt


def test_render_srt_uses_davinci_compatible_format():
    text = render_srt([SubtitleCue(index=9, start_ms=1000, end_ms=2500, text="Hola mundo")])

    assert text == "1\r\n00:00:01,000 --> 00:00:02,500\r\nHola mundo\r\n"


def test_render_srt_normalizes_multiline_cues_to_crlf():
    text = render_srt([SubtitleCue(index=1, start_ms=0, end_ms=1000, text="Linea uno\nLinea dos")])

    assert text == "1\r\n00:00:00,000 --> 00:00:01,000\r\nLinea uno\r\nLinea dos\r\n"
