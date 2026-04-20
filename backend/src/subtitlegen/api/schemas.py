from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class JobPhase(str, Enum):
    queued = "queued"
    probing = "probing"
    extracting_audio = "extracting_audio"
    loading_model = "loading_model"
    transcribing = "transcribing"
    generating_subtitles = "generating_subtitles"
    ready = "ready"
    failed = "failed"
    cancelled = "cancelled"


class HealthResponse(BaseModel):
    ok: bool
    version: str
    model_name: str
    model_path: str
    ffmpeg_path: str
    ffprobe_path: str
    log_file: str


class MediaProbeRequest(BaseModel):
    input_path: str


class MediaStreamInfo(BaseModel):
    codec_type: str
    codec_name: str | None = None
    duration_seconds: float | None = None
    sample_rate: int | None = None
    channels: int | None = None


class MediaProbeResponse(BaseModel):
    input_path: str
    duration_seconds: float | None = None
    format_name: str | None = None
    audio_streams: list[MediaStreamInfo]


class CreateJobRequest(BaseModel):
    input_path: str

    @field_validator("input_path")
    @classmethod
    def input_path_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("input_path is required")
        return value


class CreateJobResponse(BaseModel):
    job_id: str
    status_url: str


class JobStatusResponse(BaseModel):
    job_id: str
    phase: JobPhase
    progress: float = Field(ge=0.0, le=1.0)
    message: str
    input_path: str
    created_at: str
    updated_at: str
    elapsed_seconds: float
    device: str | None = None
    compute_type: str | None = None
    error: str | None = None
    cue_count: int = 0


class SubtitleCueSchema(BaseModel):
    index: int
    start_ms: int
    end_ms: int
    text: str
    edited: bool = False
    confidence: float | None = None


class SubtitleListResponse(BaseModel):
    job_id: str
    cues: list[SubtitleCueSchema]
    validation_errors: list[str] = []


class UpdateSubtitlesRequest(BaseModel):
    cues: list[SubtitleCueSchema]


class ExportSrtRequest(BaseModel):
    output_path: str
    cues: list[SubtitleCueSchema] | None = None

    @field_validator("output_path")
    @classmethod
    def output_path_must_be_srt(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("output_path is required")
        if Path(value).suffix.lower() != ".srt":
            raise ValueError("output_path must end with .srt")
        return value


class ExportSrtResponse(BaseModel):
    output_path: str
    cue_count: int


class DiagnosticsResponse(BaseModel):
    app_version: str
    python_version: str
    platform: str
    ffmpeg: dict[str, Any]
    ffprobe: dict[str, Any]
    gpu: dict[str, Any]
    model: dict[str, Any]
    paths: dict[str, str]
    recent_errors: list[str]

