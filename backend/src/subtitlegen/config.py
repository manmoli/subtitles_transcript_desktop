from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .app_paths import ensure_app_dirs, repo_root


@dataclass(frozen=True)
class AppConfig:
    host: str
    port: int
    app_data_root: Path
    logs_dir: Path
    jobs_dir: Path
    temp_dir: Path
    diagnostics_dir: Path
    model_name: str
    model_dir: Path
    bundled_model_dir: Path
    ffmpeg_path: Path
    ffprobe_path: Path


def load_config() -> AppConfig:
    dirs = ensure_app_dirs()
    root = repo_root()
    model_name = os.environ.get("SUBTITLEGEN_MODEL", "whisper-large-v3-turbo")
    ffmpeg_dir = Path(os.environ.get("SUBTITLEGEN_FFMPEG_DIR", root / "resources" / "ffmpeg" / "win64"))
    bundled_model_dir = root / "resources" / "models" / model_name

    return AppConfig(
        host=os.environ.get("SUBTITLEGEN_HOST", "127.0.0.1"),
        port=int(os.environ.get("SUBTITLEGEN_PORT", "8765")),
        app_data_root=dirs["root"],
        logs_dir=dirs["logs"],
        jobs_dir=dirs["jobs"],
        temp_dir=dirs["temp"],
        diagnostics_dir=dirs["diagnostics"],
        model_name=model_name,
        model_dir=Path(os.environ.get("SUBTITLEGEN_MODEL_DIR", dirs["models"] / model_name)),
        bundled_model_dir=bundled_model_dir,
        ffmpeg_path=Path(os.environ.get("SUBTITLEGEN_FFMPEG", ffmpeg_dir / "ffmpeg.exe")),
        ffprobe_path=Path(os.environ.get("SUBTITLEGEN_FFPROBE", ffmpeg_dir / "ffprobe.exe")),
    )

