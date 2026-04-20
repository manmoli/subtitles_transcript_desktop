from __future__ import annotations

from pathlib import Path

from subtitlegen.config import AppConfig


def resolve_model_path(config: AppConfig) -> Path:
    if config.model_dir.exists():
        return config.model_dir
    if config.bundled_model_dir.exists():
        return config.bundled_model_dir
    raise FileNotFoundError(
        "Model files were not found. Place whisper-large-v3-turbo under "
        f"{config.model_dir} or {config.bundled_model_dir}."
    )


def model_status(config: AppConfig) -> dict[str, object]:
    local_exists = config.model_dir.exists()
    bundled_exists = config.bundled_model_dir.exists()
    return {
        "name": config.model_name,
        "local_path": str(config.model_dir),
        "bundled_path": str(config.bundled_model_dir),
        "available": local_exists or bundled_exists,
        "selected_path": str(config.model_dir if local_exists else config.bundled_model_dir),
    }

