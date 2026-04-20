# Troubleshooting

## Backend does not start

Check that Python 3.11 or 3.12 is installed and available on PATH. Run:

```powershell
.\scripts\dev-start-backend.ps1
```

## FFmpeg missing

Copy `ffmpeg.exe` and `ffprobe.exe` into:

```text
resources/ffmpeg/win64/
```

## Model missing

Place `whisper-large-v3-turbo` model files in either:

```text
%LOCALAPPDATA%/SubtitleGen2/models/whisper-large-v3-turbo/
resources/models/whisper-large-v3-turbo/
```

## GPU unavailable

The backend falls back to CPU `int8` mode when CUDA is unavailable. Use the Diagnostics screen to confirm NVIDIA driver visibility.

