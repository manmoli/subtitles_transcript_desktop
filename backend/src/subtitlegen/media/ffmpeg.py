from __future__ import annotations

import subprocess
from pathlib import Path


class FFmpegError(RuntimeError):
    pass


def ensure_executable(path: Path, name: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{name} was not found at {path}")
    if not path.is_file():
        raise ValueError(f"{name} path is not a file: {path}")


def run_command(args: list[str], timeout_seconds: int | None = None) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            check=False,
        )
    except FileNotFoundError as exc:
        raise FFmpegError(f"Executable not found: {args[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise FFmpegError(f"Command timed out: {args[0]}") from exc

    if result.returncode != 0:
        stderr = result.stderr.strip() or result.stdout.strip()
        raise FFmpegError(stderr or f"Command failed with exit code {result.returncode}: {args[0]}")
    return result


def get_version(executable: Path) -> str:
    ensure_executable(executable, executable.name)
    result = run_command([str(executable), "-version"], timeout_seconds=10)
    return result.stdout.splitlines()[0] if result.stdout else "unknown"

