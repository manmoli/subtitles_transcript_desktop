$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $repo "backend"
$venvPython = Join-Path $repo ".venv\Scripts\python.exe"
$pythonExe = if (Test-Path $venvPython) { $venvPython } else { "python" }
$pythonArgs = @()
if (($pythonExe -eq "python") -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
  $pythonExe = "py"
  $pythonArgs = @("-3.12")
}
Set-Location $backend
& $pythonExe @pythonArgs -m PyInstaller `
  --name subtitlegen-backend `
  --onedir `
  --clean `
  --paths src `
  --collect-all ctranslate2 `
  --collect-all faster_whisper `
  --collect-all tokenizers `
  --collect-all onnxruntime `
  --collect-all av `
  --collect-all nvidia `
  src/subtitlegen_backend.py
