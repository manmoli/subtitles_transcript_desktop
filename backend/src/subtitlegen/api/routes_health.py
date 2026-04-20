from __future__ import annotations

from fastapi import APIRouter, Request

from subtitlegen import __version__
from subtitlegen.api.schemas import HealthResponse


router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    config = request.app.state.config
    return HealthResponse(
        ok=True,
        version=__version__,
        model_name=config.model_name,
        model_path=str(config.model_dir),
        ffmpeg_path=str(config.ffmpeg_path),
        ffprobe_path=str(config.ffprobe_path),
        log_file=str(request.app.state.log_file),
    )

