from __future__ import annotations

from pathlib import Path


def recent_errors(log_file: Path, limit: int = 20) -> list[str]:
    if not log_file.exists():
        return []
    lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
    errors = [line for line in lines if " ERROR " in line or " failed" in line.lower()]
    return errors[-limit:]

