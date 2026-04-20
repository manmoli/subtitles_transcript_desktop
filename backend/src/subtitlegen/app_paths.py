from __future__ import annotations

import os
import sys
from pathlib import Path


APP_NAME = "SubtitleGen2"


def is_packaged() -> bool:
    return bool(getattr(sys, "frozen", False))


def bundle_root() -> Path:
    if is_packaged():
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[3]


def repo_root() -> Path:
    return bundle_root()


def local_app_data_root() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / APP_NAME
    return Path.home() / f".{APP_NAME.lower()}"


def ensure_app_dirs() -> dict[str, Path]:
    root = local_app_data_root()
    paths = {
        "root": root,
        "logs": root / "logs",
        "jobs": root / "jobs",
        "models": root / "models",
        "temp": root / "temp",
        "diagnostics": root / "diagnostics",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths

