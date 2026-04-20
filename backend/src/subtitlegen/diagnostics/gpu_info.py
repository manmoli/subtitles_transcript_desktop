from __future__ import annotations

from subtitlegen.asr.device_detection import detect_cuda


def get_gpu_info() -> dict[str, object]:
    return detect_cuda()

