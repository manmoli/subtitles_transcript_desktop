from __future__ import annotations

from pathlib import Path

from subtitlegen.config import AppConfig
from subtitlegen.media.ffmpeg import ensure_executable, run_command
from subtitlegen.media.supported_formats import validate_supported_media_path


def extract_audio_to_wav(input_path: str, output_path: Path, config: AppConfig) -> Path:
    source = validate_supported_media_path(input_path)
    ensure_executable(config.ffmpeg_path, "ffmpeg")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    run_command(
        [
            str(config.ffmpeg_path),
            "-y",
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(output_path),
        ],
        timeout_seconds=None,
    )

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("FFmpeg did not create a valid WAV file")
    return output_path

