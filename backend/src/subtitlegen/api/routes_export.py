from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from subtitlegen.api.schemas import ExportSrtRequest, ExportSrtResponse
from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.srt_writer import write_srt_file
from subtitlegen.subtitles.validator import validate_cues


router = APIRouter(tags=["export"])


@router.post("/jobs/{job_id}/export", response_model=ExportSrtResponse)
def export_srt(job_id: str, payload: ExportSrtRequest, request: Request) -> ExportSrtResponse:
    job = request.app.state.job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    cues = [SubtitleCue.from_schema(cue) for cue in payload.cues] if payload.cues is not None else job.cues
    errors = validate_cues(cues)
    if errors:
        raise HTTPException(status_code=400, detail={"message": "Subtitles are invalid", "errors": errors})

    try:
        write_srt_file(cues, payload.output_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ExportSrtResponse(output_path=payload.output_path, cue_count=len(cues))

