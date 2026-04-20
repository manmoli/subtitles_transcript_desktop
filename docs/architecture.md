# Architecture

SubtitleGen2 uses Electron for the Windows desktop shell and a local FastAPI backend for media processing, transcription, subtitle generation, export, and diagnostics.

Electron starts the backend on `127.0.0.1` with a local port. The renderer talks to FastAPI through typed HTTP calls. The backend never exposes cloud APIs and does not download model files during transcription.

Core flow:

1. Select a local media file.
2. Probe it with ffprobe.
3. Extract mono 16 kHz WAV with FFmpeg.
4. Transcribe Spanish audio with faster-whisper.
5. Build readable subtitle cues from word timestamps.
6. Let the user edit cues.
7. Validate and export UTF-8 SRT.

