# Record the dashboard for the video fallback: the Overview and the Tamper check only.
#
# The dashboard is started exactly as the project starts it, with nothing changed:
#   .venv\Scripts\python.exe dashboard\run.py --port 8501 --headless
# --headless is the launcher's own flag (dashboard\run.py): Streamlit then does not
# open a browser window on the desktop. The page is opened only by the headless
# browser of record_video.py. At the end this script stops the one process it
# started (with its children) and nothing else.
#
# Run:  powershell.exe -NoProfile -ExecutionPolicy Bypass -File record_dashboard.ps1

$ErrorActionPreference = "Stop"
$repo = "C:\Projects\FusionMind"
$v2 = Split-Path -Parent $PSScriptRoot
$rec = "C:\Projects\fm-tools\venv\Scripts\python.exe"
$build = Join-Path $v2 "_tools\build\video"
New-Item -ItemType Directory -Force $build | Out-Null

# 1. Before: the port is free, no dashboard of ours runs, the repository is as it is.
if (Get-NetTCPConnection -LocalPort 8501 -State Listen -ErrorAction SilentlyContinue) { throw "port 8501 is busy: nothing was started" }
$before = (git -C $repo status --porcelain) -join "`n"
if (Test-Path (Join-Path $repo "results\tier1-v1\test")) { throw "a test folder exists: the dashboard is not started" }

# 2. Start. No bytecode files are written into the repository.
$env:PYTHONDONTWRITEBYTECODE = "1"
$server = Start-Process -FilePath (Join-Path $repo ".venv\Scripts\python.exe") `
    -ArgumentList "dashboard\run.py", "--port", "8501", "--headless" `
    -WorkingDirectory $repo -PassThru -NoNewWindow `
    -RedirectStandardOutput (Join-Path $build "streamlit-out.txt") `
    -RedirectStandardError (Join-Path $build "streamlit-err.txt")
"started the dashboard, process $($server.Id)"

try {
    $ready = $false
    for ($i = 0; $i -lt 90 -and -not $ready; $i++) {
        # curl.exe ships with Windows; Invoke-WebRequest spends its timeout on proxy detection
        $answer = & curl.exe -s -m 3 "http://localhost:8501/_stcore/health" 2>$null
        $ready = "$answer" -match "ok"
        if (-not $ready) { Start-Sleep -Seconds 1 }
        if ($server.HasExited) { throw "the dashboard stopped by itself: see streamlit-err.txt" }
    }
    if (-not $ready) { throw "the dashboard did not answer in 90 seconds" }
    "the dashboard answers"

    # 3. Record: the overview with the tamper check, then the tamper check alone.
    & $rec -I -B (Join-Path $v2 "_tools\record_video.py") dashboard "http://localhost:8501" (Join-Path $v2 "video\Fallback-dashboard.mp4")
    if ($LASTEXITCODE -ne 0) { throw "recording 1 failed" }
    & $rec -I -B (Join-Path $v2 "_tools\record_video.py") dashboard "http://localhost:8501" (Join-Path $v2 "video\Fallback-dashboard-tamper-only.mp4") --tamper-only
    if ($LASTEXITCODE -ne 0) { throw "recording 2 failed" }
}
finally {
    # 4. Stop only what was started here.
    & taskkill.exe /PID $server.Id /T /F | Out-Null
    Start-Sleep -Seconds 2
}

# 5. After: the port is free again and the repository has not changed.
# closed connections stay listed for a minute as TimeWait; only a listener means a running server
$busy = Get-NetTCPConnection -LocalPort 8501 -State Listen -ErrorAction SilentlyContinue
"port 8501 after: " + $(if ($busy) { "STILL BUSY" } else { "free" })
$after = (git -C $repo status --porcelain) -join "`n"
"repository unchanged: " + ($before -eq $after)
