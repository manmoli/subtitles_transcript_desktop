$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $repo "backend"
$env:PYTHONPATH = Join-Path $backend "src"
$env:SUBTITLEGEN_PORT = if ($env:SUBTITLEGEN_PORT) { $env:SUBTITLEGEN_PORT } else { "8765" }
$venvPython = Join-Path $repo ".venv\Scripts\python.exe"
$pythonExe = if (Test-Path $venvPython) { $venvPython } else { "python" }
$pythonArgs = @()
if (($pythonExe -eq "python") -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
  $pythonExe = "py"
  $pythonArgs = @("-3.12")
}

Set-Location $backend
& $pythonExe @pythonArgs -m uvicorn subtitlegen.main:app --host 127.0.0.1 --port $env:SUBTITLEGEN_PORT --reload
