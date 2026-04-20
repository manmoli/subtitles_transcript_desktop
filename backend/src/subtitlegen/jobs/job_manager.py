from __future__ import annotations

import logging
import shutil
import threading
import uuid
from pathlib import Path

from subtitlegen.api.schemas import JobPhase, SubtitleCueSchema
from subtitlegen.asr.faster_whisper_engine import FasterWhisperEngine
from subtitlegen.config import AppConfig
from subtitlegen.jobs.cancellation import JobCancelledError
from subtitlegen.jobs.job_models import TranscriptionJob, utc_now
from subtitlegen.media.audio_extract import extract_audio_to_wav
from subtitlegen.media.probe import probe_media
from subtitlegen.subtitles.cue import SubtitleCue
from subtitlegen.subtitles.segmenter import segment_transcript
from subtitlegen.subtitles.validator import reindex_cues


logger = logging.getLogger(__name__)


class JobManager:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._jobs: dict[str, TranscriptionJob] = {}
        self._threads: dict[str, threading.Thread] = {}
        self._lock = threading.Lock()
        self._asr_engine = FasterWhisperEngine(config)

    def create_job(self, input_path: str) -> str:
        job_id = uuid.uuid4().hex
        workspace = self.config.jobs_dir / job_id
        workspace.mkdir(parents=True, exist_ok=True)
        job = TranscriptionJob(job_id=job_id, input_path=input_path, workspace=workspace)
        runtime = self._asr_engine.runtime_info()
        job.device = runtime.device
        job.compute_type = runtime.compute_type

        with self._lock:
            self._jobs[job_id] = job

        thread = threading.Thread(target=self._run_job, args=(job,), name=f"job-{job_id}", daemon=True)
        self._threads[job_id] = thread
        logger.info("job_created job_id=%s input_path=%s", job_id, input_path)
        thread.start()
        return job_id

    def get_job(self, job_id: str) -> TranscriptionJob | None:
        with self._lock:
            return self._jobs.get(job_id)

    def cancel_job(self, job_id: str) -> TranscriptionJob | None:
        job = self.get_job(job_id)
        if job is None:
            return None
        job.cancel()
        logger.info("job_cancelled job_id=%s", job_id)
        return job

    def update_cues(self, job_id: str, cue_schemas: list[SubtitleCueSchema]) -> list[SubtitleCue]:
        job = self.get_job(job_id)
        if job is None:
            raise KeyError(job_id)
        cues = [SubtitleCue.from_schema(schema) for schema in cue_schemas]
        job.cues = reindex_cues(cues)
        job.updated_at = utc_now()
        return job.cues

    def shutdown(self) -> None:
        with self._lock:
            jobs = list(self._jobs.values())
        for job in jobs:
            if job.phase not in {JobPhase.ready, JobPhase.failed, JobPhase.cancelled}:
                job.cancel()

    def _run_job(self, job: TranscriptionJob) -> None:
        try:
            job.update(JobPhase.probing, 0.05, "Probing media")
            logger.info("media_probe_started job_id=%s", job.job_id)
            probe_media(job.input_path, self.config)
            job.cancellation.raise_if_cancelled()
            logger.info("media_probe_completed job_id=%s", job.job_id)

            job.update(JobPhase.extracting_audio, 0.15, "Extracting audio")
            logger.info("audio_extract_started job_id=%s", job.job_id)
            wav_path = extract_audio_to_wav(job.input_path, job.workspace / "audio.wav", self.config)
            job.cancellation.raise_if_cancelled()
            logger.info("audio_extract_completed job_id=%s wav_path=%s", job.job_id, wav_path)

            runtime = self._asr_engine.runtime_info()
            job.update(
                JobPhase.loading_model,
                0.25,
                "Loading transcription model",
                device=runtime.device,
                compute_type=runtime.compute_type,
            )

            job.update(JobPhase.transcribing, 0.35, "Transcribing Spanish audio")
            logger.info("transcription_started job_id=%s", job.job_id)
            transcript = self._asr_engine.transcribe(wav_path)
            runtime = self._asr_engine.runtime_info()
            job.update(JobPhase.transcribing, 0.85, "Transcription completed", device=runtime.device, compute_type=runtime.compute_type)
            job.cancellation.raise_if_cancelled()
            logger.info("transcription_completed job_id=%s segments=%s", job.job_id, len(transcript.segments))

            job.update(JobPhase.generating_subtitles, 0.9, "Generating subtitles")
            logger.info("subtitle_generation_started job_id=%s", job.job_id)
            job.cues = segment_transcript(transcript)
            job.cancellation.raise_if_cancelled()
            logger.info("subtitle_generation_completed job_id=%s cues=%s", job.job_id, len(job.cues))

            job.update(JobPhase.ready, 1.0, "Ready for review")
            self._cleanup_audio(job.workspace)
        except JobCancelledError:
            job.cancel()
            self._cleanup_audio(job.workspace)
        except Exception as exc:
            logger.exception("job_failed job_id=%s", job.job_id)
            job.fail(str(exc))

    def _cleanup_audio(self, workspace: Path) -> None:
        wav_path = workspace / "audio.wav"
        if wav_path.exists():
            try:
                wav_path.unlink()
            except OSError:
                logger.warning("audio_cleanup_failed path=%s", wav_path)
        temp_dir = workspace / "temp"
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)
