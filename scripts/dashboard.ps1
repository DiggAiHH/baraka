# BARAKA Dashboard Launcher
# Regenerates dashboard data and opens the dashboard in the default browser.
#
# Usage:
#   .\dashboard.ps1

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$Generator = Join-Path $RepoRoot "dashboard\generate-dashboard.py"
$Dashboard = Join-Path $RepoRoot "dashboard\dashboard.html"

if (-not (Test-Path $Generator)) {
    Write-Error "Dashboard generator not found: $Generator"
    exit 1
}

Write-Host "Generating dashboard data…" -ForegroundColor Cyan
python "`"$Generator`""
if ($LASTEXITCODE -ne 0) {
    Write-Error "Dashboard generation failed."
    exit 1
}

$Url = "file:///$Dashboard".Replace('\', '/')
Write-Host "Opening dashboard…" -ForegroundColor Cyan
Start-Process $Url
Write-Host "Dashboard ready." -ForegroundColor Green
