from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from subtitlegen.api.schemas import (
    CreateJobRequest,
    CreateJobResponse,
    JobStatusResponse,
    MediaProbeRequest,
    MediaProbeResponse,
)
from subtitlegen.media.probe import probe_media


router = APIRouter(tags=["jobs"])


@router.post("/media/probe", response_model=MediaProbeResponse)
def probe_media_route(payload: MediaProbeRequest, request: Request) -> MediaProbeResponse:
    try:
        return probe_media(payload.input_path, request.app.state.config)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/jobs", response_model=CreateJobResponse)
def create_job(payload: CreateJobRequest, request: Request) -> CreateJobResponse:
    try:
        job_id = request.app.state.job_manager.create_job(payload.input_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CreateJobResponse(job_id=job_id, status_url=f"/jobs/{job_id}")


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job(job_id: str, request: Request) -> JobStatusResponse:
    job = request.app.state.job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.to_status_response()


@router.post("/jobs/{job_id}/cancel", response_model=JobStatusResponse)
def cancel_job(job_id: str, request: Request) -> JobStatusResponse:
    job = request.app.state.job_manager.cancel_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.to_status_response()

