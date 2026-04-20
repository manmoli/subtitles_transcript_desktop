from __future__ import annotations

import platform
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from subtitlegen import __version__
from subtitlegen.api.schemas import DiagnosticsResponse
from subtitlegen.asr.model_manager import model_status
from subtitlegen.config import AppConfig
from subtitlegen.diagnostics.gpu_info import get_gpu_info
from subtitlegen.diagnostics.log_reader import recent_errors
from subtitlegen.media.ffmpeg import get_version


def _tool_status(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"path": str(path), "available": False, "version": None, "error": "not found"}
    try:
        return {"path": str(path), "available": True, "version": get_version(path), "error": None}
    except Exception as exc:
        return {"path": str(path), "available": False, "version": None, "error": str(exc)}


def _package_version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def build_diagnostics(config: AppConfig, log_file: Path) -> DiagnosticsResponse:
    return DiagnosticsResponse(
        app_version=__version__,
        python_version=sys.version,
        platform=platform.platform(),
        ffmpeg=_tool_status(config.ffmpeg_path),
        ffprobe=_tool_status(config.ffprobe_path),
        gpu=get_gpu_info(),
        model={
            **model_status(config),
            "faster_whisper_version": _package_version("faster-whisper"),
            "ctranslate2_version": _package_version("ctranslate2"),
        },
        paths={
            "app_data": str(config.app_data_root),
            "logs": str(config.logs_dir),
            "jobs": str(config.jobs_dir),
            "temp": str(config.temp_dir),
            "diagnostics": str(config.diagnostics_dir),
        },
        recent_errors=recent_errors(log_file),
    )
