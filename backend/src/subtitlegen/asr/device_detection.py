from __future__ import annotations

import subprocess


def detect_cuda() -> dict[str, object]:
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except Exception as exc:
        return {"available": False, "reason": str(exc), "gpus": []}

    if result.returncode != 0:
        return {"available": False, "reason": result.stderr.strip() or "nvidia-smi failed", "gpus": []}

    gpus = []
    for line in result.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if parts and parts[0]:
            gpus.append({"name": parts[0], "driver_version": parts[1] if len(parts) > 1 else None, "memory": parts[2] if len(parts) > 2 else None})
    return {"available": bool(gpus), "reason": None, "gpus": gpus}


def recommended_device_config() -> tuple[str, str]:
    cuda = detect_cuda()
    if cuda["available"]:
        return "cuda", "float16"
    return "cpu", "int8"

