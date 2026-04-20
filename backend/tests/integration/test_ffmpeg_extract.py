from pathlib import Path

import pytest

from subtitlegen.media.ffmpeg import get_version


def test_ffmpeg_placeholder_is_replaceable():
    ffmpeg = Path("resources/ffmpeg/win64/ffmpeg.exe")
    if not ffmpeg.exists():
        pytest.skip("FFmpeg binary is not bundled in this workspace")

    assert "ffmpeg" in get_version(ffmpeg).lower()

