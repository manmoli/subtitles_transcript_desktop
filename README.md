# SubtitleGen2

Local Windows desktop app for transcribing audio/video into Spanish subtitles and exporting DaVinci Resolve compatible SRT files.

## Stack

- Electron + TypeScript frontend
- Python + FastAPI local backend
- FFmpeg/ffprobe for media probing and audio extraction
- faster-whisper for local Spanish ASR
- SRT export with strict validation

## Development prerequisites

- Node.js 20+
- Python 3.11 or 3.12
- FFmpeg and ffprobe copied to `resources/ffmpeg/win64/`
- Local faster-whisper model files under `%LOCALAPPDATA%/SubtitleGen2/models/whisper-large-v3-turbo` or `resources/models/whisper-large-v3-turbo`

## Start backend

```powershell
.\scripts\dev-start-backend.ps1
```

## Start desktop app

```powershell
.\scripts\dev-start-electron.ps1
```

## Test backend

```powershell
cd backend
python -m pytest
```

