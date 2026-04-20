from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from subtitlegen.api.schemas import SubtitleListResponse, UpdateSubtitlesRequest
from subtitlegen.subtitles.validator import validate_cues


router = APIRouter(tags=["subtitles"])


@router.get("/jobs/{job_id}/subtitles", response_model=SubtitleListResponse)
def get_subtitles(job_id: str, request: Request) -> SubtitleListResponse:
    job = request.app.state.job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    cues = job.cues
    return SubtitleListResponse(job_id=job_id, cues=[cue.to_schema() for cue in cues], validation_errors=validate_cues(cues))


@router.patch("/jobs/{job_id}/subtitles", response_model=SubtitleListResponse)
def update_subtitles(job_id: str, payload: UpdateSubtitlesRequest, request: Request) -> SubtitleListResponse:
    job = request.app.state.job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    cues = request.app.state.job_manager.update_cues(job_id, payload.cues)
    errors = validate_cues(cues)
    return SubtitleListResponse(job_id=job_id, cues=[cue.to_schema() for cue in cues], validation_errors=errors)

