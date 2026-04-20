from __future__ import annotations

import json
from typing import Any

from subtitlegen.api.schemas import MediaProbeResponse, MediaStreamInfo
from subtitlegen.config import AppConfig
from subtitlegen.media.ffmpeg import ensure_executable, run_command
from subtitlegen.media.supported_formats import validate_supported_media_path


def _safe_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _safe_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def probe_media(input_path: str, config: AppConfig) -> MediaProbeResponse:
    path = validate_supported_media_path(input_path)
    ensure_executable(config.ffprobe_path, "ffprobe")

    result = run_command(
        [
            str(config.ffprobe_path),
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        timeout_seconds=30,
    )
    payload = json.loads(result.stdout)
    format_info = payload.get("format", {})
    streams = payload.get("streams", [])
    audio_streams = []
    for stream in streams:
        if stream.get("codec_type") != "audio":
            continue
        audio_streams.append(
            MediaStreamInfo(
                codec_type="audio",
                codec_name=stream.get("codec_name"),
                duration_seconds=_safe_float(stream.get("duration") or format_info.get("duration")),
                sample_rate=_safe_int(stream.get("sample_rate")),
                channels=_safe_int(stream.get("channels")),
            )
        )

    if not audio_streams:
        raise ValueError("No audio stream was found in the selected media file")

    return MediaProbeResponse(
        input_path=str(path),
        duration_seconds=_safe_float(format_info.get("duration")),
        format_name=format_info.get("format_name"),
        audio_streams=audio_streams,
    )

