from subtitlegen.subtitles.timecode import format_srt_time, parse_srt_time


def test_format_srt_time():
    assert format_srt_time(3_723_004) == "01:02:03,004"


def test_parse_srt_time():
    assert parse_srt_time("01:02:03,004") == 3_723_004

