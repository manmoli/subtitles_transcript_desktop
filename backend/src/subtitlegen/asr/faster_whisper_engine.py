from __future__ import annotations

import logging
import os
from pathlib import Path
import site
from typing import Any

from subtitlegen.asr.device_detection import recommended_device_config
from subtitlegen.asr.engine import AsrRuntimeInfo, TranscriptResult, TranscriptSegment, TranscriptWord
from subtitlegen.asr.model_manager import resolve_model_path
from subtitlegen.config import AppConfig


logger = logging.getLogger(__name__)


def _configure_windows_dll_paths() -> None:
    if os.name != "nt":
        return

    candidate_dirs: list[Path] = [Path(__file__).resolve().parents[3] / "ctranslate2"]
    for site_dir in site.getsitepackages():
        root = Path(site_dir)
        candidate_dirs.extend(
            [
                root / "ctranslate2",
                root / "nvidia" / "cublas" / "bin",
                root / "nvidia" / "cuda_runtime" / "bin",
                root / "nvidia" / "cuda_nvrtc" / "bin",
            ]
        )

    path_entries: list[str] = []
    for directory in candidate_dirs:
        if directory.exists():
            path_entries.append(str(directory))
            try:
                os.add_dll_directory(str(directory))
            except (FileNotFoundError, OSError):
                logger.debug("dll_path_add_failed path=%s", directory)
    if path_entries:
        current_path = os.environ.get("PATH", "")
        os.environ["PATH"] = ";".join(path_entries + [current_path])


class FasterWhisperEngine:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.device, self.compute_type = recommended_device_config()
        self._model: Any | None = None

    def runtime_info(self) -> AsrRuntimeInfo:
        return AsrRuntimeInfo(
            engine="faster-whisper",
            model=self.config.model_name,
            device=self.device,
            compute_type=self.compute_type,
        )

    def _load_model(self) -> Any:
        if self._model is not None:
            return self._model

        _configure_windows_dll_paths()
        from faster_whisper import WhisperModel

        model_path = resolve_model_path(self.config)
        logger.info(
            "model_load_started engine=faster-whisper model_path=%s device=%s compute_type=%s",
            model_path,
            self.device,
            self.compute_type,
        )
        try:
            self._model = WhisperModel(str(model_path), device=self.device, compute_type=self.compute_type)
        except Exception:
            if self.device == "cuda":
                logger.exception("model_load_failed_cuda_fallback_cpu")
                self.device = "cpu"
                self.compute_type = "int8"
                self._model = WhisperModel(str(model_path), device=self.device, compute_type=self.compute_type)
            else:
                raise
        logger.info("model_load_completed device=%s compute_type=%s", self.device, self.compute_type)
        return self._model

    def transcribe(self, audio_path: Path) -> TranscriptResult:
        try:
            return self._transcribe_once(audio_path)
        except Exception:
            if self.device != "cuda":
                raise
            logger.exception("transcription_failed_cuda_fallback_cpu")
            self.device = "cpu"
            self.compute_type = "int8"
            self._model = None
            return self._transcribe_once(audio_path)

    def _transcribe_once(self, audio_path: Path) -> TranscriptResult:
        model = self._load_model()
        segments_iter, info = model.transcribe(
            str(audio_path),
            language="es",
            task="transcribe",
            beam_size=5,
            best_of=5,
            temperature=0,
            vad_filter=True,
            word_timestamps=True,
            condition_on_previous_text=False,
        )

        segments: list[TranscriptSegment] = []
        for segment in segments_iter:
            words = [
                TranscriptWord(
                    word=word.word,
                    start=float(word.start),
                    end=float(word.end),
                    probability=getattr(word, "probability", None),
                )
                for word in (getattr(segment, "words", None) or [])
            ]
            segments.append(
                TranscriptSegment(
                    id=int(segment.id),
                    start=float(segment.start),
                    end=float(segment.end),
                    text=segment.text.strip(),
                    words=words,
                    avg_logprob=getattr(segment, "avg_logprob", None),
                    no_speech_prob=getattr(segment, "no_speech_prob", None),
                )
            )

        return TranscriptResult(
            language=getattr(info, "language", "es"),
            duration_seconds=getattr(info, "duration", None),
            segments=segments,
        )
