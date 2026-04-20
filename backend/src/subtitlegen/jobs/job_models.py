from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from subtitlegen.api.schemas import JobPhase, JobStatusResponse
from subtitlegen.jobs.cancellation import CancellationToken
from subtitlegen.subtitles.cue import SubtitleCue


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass
class TranscriptionJob:
    job_id: str
    input_path: str
    workspace: Path
    phase: JobPhase = JobPhase.queued
    progress: float = 0.0
    message: str = "Queued"
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)
    device: str | None = None
    compute_type: str | None = None
    error: str | None = None
    cues: list[SubtitleCue] = field(default_factory=list)
    cancellation: CancellationToken = field(default_factory=CancellationToken)

    def update(
        self,
        phase: JobPhase,
        progress: float,
        message: str,
        *,
        device: str | None = None,
        compute_type: str | None = None,
    ) -> None:
        self.phase = phase
        self.progress = max(0.0, min(1.0, progress))
        self.message = message
        if device is not None:
            self.device = device
        if compute_type is not None:
            self.compute_type = compute_type
        self.updated_at = utc_now()

    def fail(self, message: str) -> None:
        self.phase = JobPhase.failed
        self.progress = 1.0
        self.message = "Failed"
        self.error = message
        self.updated_at = utc_now()

    def cancel(self) -> None:
        self.cancellation.cancel()
        self.phase = JobPhase.cancelled
        self.progress = 1.0
        self.message = "Cancelled"
        self.updated_at = utc_now()

    def to_status_response(self) -> JobStatusResponse:
        elapsed = (utc_now() - self.created_at).total_seconds()
        return JobStatusResponse(
            job_id=self.job_id,
            phase=self.phase,
            progress=self.progress,
            message=self.message,
            input_path=self.input_path,
            created_at=self.created_at.isoformat(),
            updated_at=self.updated_at.isoformat(),
            elapsed_seconds=elapsed,
            device=self.device,
            compute_type=self.compute_type,
            error=self.error,
            cue_count=len(self.cues),
        )

