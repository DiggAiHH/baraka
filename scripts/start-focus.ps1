# BARAKA Focus Mode Launcher
# Starts the local focus server and opens the browser in tunnel mode.
#
# Usage:
#   .\start-focus.ps1              # Opens task selector or default task
#   .\start-focus.ps1 -Task T-001  # Opens focus mode directly for T-001

param(
    [string]$Task = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ServerScript = Join-Path $RepoRoot "scripts\focus-server.py"
$FocusHtml = Join-Path $RepoRoot "focus\focus.html"

# Verify server script exists
if (-not (Test-Path $ServerScript)) {
    Write-Error "focus-server.py not found at $ServerScript"
    exit 1
}

# Check if server already running
try {
    $null = Invoke-RestMethod -Uri "http://localhost:7842/health" -Method GET -TimeoutSec 2
    Write-Host "Focus server already running on port 7842." -ForegroundColor Green
    $serverStarted = $false
} catch {
    Write-Host "Starting focus server…" -ForegroundColor Cyan
    $proc = Start-Process -FilePath "python" -ArgumentList "`"$ServerScript`"" -WindowStyle Hidden -PassThru
    $serverStarted = $true
    # Wait for health endpoint
    $maxWait = 30
    $waited = 0
    while ($waited -lt $maxWait) {
        Start-Sleep -Seconds 1
        $waited++
        try {
            $null = Invoke-RestMethod -Uri "http://localhost:7842/health" -Method GET -TimeoutSec 2
            Write-Host "Server ready after ${waited}s." -ForegroundColor Green
            break
        } catch {
            if ($waited -eq $maxWait) {
                Write-Error "Server failed to start within ${maxWait} seconds."
                exit 1
            }
        }
    }
}

# Build URL
if ($Task) {
    $Url = "http://localhost:7842/focus/focus.html?task=$Task"
    # Actually we want file:// protocol for the HTML, server is just API
    $Url = "file:///$FocusHtml?task=$Task"
} else {
    $Url = "file:///$FocusHtml"
}

# Normalize file URL slashes
$Url = $Url.Replace('\', '/')

Write-Host "Opening focus mode…" -ForegroundColor Cyan
Start-Process $Url

Write-Host "`nBARAKA Focus ready. Close browser tab when done." -ForegroundColor Green
if ($serverStarted) {
    Write-Host "Server PID: $($proc.Id) — stop with: Stop-Process -Id $($proc.Id)" -ForegroundColor DarkGray
}
