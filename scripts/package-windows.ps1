$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
.\scripts\package-backend.ps1
npm.cmd install
npm.cmd run package:win
