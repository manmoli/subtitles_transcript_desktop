from pathlib import Path

from subtitlegen.api.schemas import JobPhase
from subtitlegen.jobs.job_manager import JobManager


def test_job_manager_can_be_created(tmp_path):
    class Config:
        jobs_dir = tmp_path
        model_name = "test"
        model_dir = tmp_path / "model"
        bundled_model_dir = tmp_path / "bundled-model"
        ffmpeg_path = Path("ffmpeg.exe")
        ffprobe_path = Path("ffprobe.exe")

    manager = JobManager(Config())  # type: ignore[arg-type]

    assert manager.get_job("missing") is None
    assert JobPhase.queued.value == "queued"

