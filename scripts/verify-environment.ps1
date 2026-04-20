$ErrorActionPreference = "Continue"

Write-Host "Node:"
node --version

Write-Host "Python:"
if (Get-Command python -ErrorAction SilentlyContinue) {
  python --version
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
  py --version
  py -3.12 --version
} else {
  Write-Host "Missing Python 3.11 or 3.12"
}

Write-Host "FFmpeg:"
$ffmpeg = Join-Path (Split-Path -Parent $PSScriptRoot) "resources\ffmpeg\win64\ffmpeg.exe"
if (Test-Path $ffmpeg) {
  & $ffmpeg -version | Select-Object -First 1
} else {
  Write-Host "Missing $ffmpeg"
}

Write-Host "NVIDIA:"
nvidia-smi
