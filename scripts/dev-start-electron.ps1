$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
$desktop = Join-Path $repo "apps\desktop"
$venvPython = Join-Path $repo ".venv\Scripts\python.exe"
if (Test-Path $venvPython) {
  $env:SUBTITLEGEN_PYTHON = $venvPython
}
Set-Location $repo
npm.cmd install
npm.cmd --workspace apps/desktop run build

Set-Location $desktop
$vite = Start-Process npm.cmd -ArgumentList "run", "dev" -PassThru
try {
  Start-Sleep -Seconds 2
  npm.cmd run dev:electron
} finally {
  if ($vite -and -not $vite.HasExited) {
    Stop-Process -Id $vite.Id -Force
  }
}
