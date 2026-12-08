# Record a fallback film of version 3 from the jury view of the new dashboard.
#
# A copy of record_dashboard.ps1 (version 2), changed:
# - the dashboard is started from the jury-mode worktree, exactly as that branch
#   starts it, with nothing changed and FM_DASHBOARD_MODE not set (the jury view):
#     <worktree>\dashboard\run.py --port 8501 --headless
#   with PYTHONPATH=<worktree>;<worktree>\src and PYTHONDONTWRITEBYTECODE=1.
#   --headless is the launcher's own flag: Streamlit opens no browser window.
# - one film per run (-Film cheat | bench), or -Film probe (no film: where the
#   parts of both screens are). The page is opened only by the headless browser
#   of record_jury.py.
# - the whole run is under the shared lock (lock.ps1), owner video3-<PID of this run>,
#   released at the end, also after a failure.
# At the end this script stops the one process it started (by its PID, with its
# children) and nothing else.
#
# Run:  powershell.exe -NoProfile -ExecutionPolicy Bypass -File record_jury.ps1 -Film cheat|bench|probe

param(
    [Parameter(Mandatory = $true)][ValidateSet('probe', 'cheat', 'bench')][string]$Film,
    [int]$Port = 8501
)

$ErrorActionPreference = "Stop"
$wt = "C:\Projects\FusionMind-wt\feature\jury-mode"
$repo = "C:\Projects\FusionMind"
$v3 = Split-Path -Parent $PSScriptRoot
$py = "C:\Projects\FusionMind\.venv\Scripts\python.exe"
$rec = "C:\Projects\fm-tools\venv\Scripts\python.exe"
$build = Join-Path $v3 "_tools\build\video3"
$lock = Join-Path $PSScriptRoot "lock.ps1"
$owner = "video3-$PID"
$films = @{
    cheat = @((Join-Path $v3 "demo\Fallback-try-to-cheat.mp4"), (Join-Path $v3 "demo\Fallback-try-to-cheat.png"))
    bench = @((Join-Path $v3 "demo\Fallback-bench.mp4"), (Join-Path $v3 "demo\Fallback-bench.png"))
}
New-Item -ItemType Directory -Force $build | Out-Null

# 1. Before: the port is free, no test folder (Test-Path only), note the state of the worktree.
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { throw "port $Port is busy: nothing was started" }
foreach ($tree in @($wt, $repo)) {
    if (Test-Path (Join-Path $tree "results\tier1-v1\test")) { throw "a test folder exists under ${tree}: the dashboard is not started" }
}
if ($env:FM_DASHBOARD_MODE) { throw "FM_DASHBOARD_MODE is set in this shell ($env:FM_DASHBOARD_MODE): the jury view needs it unset" }
$before = (git -C $wt status --porcelain --untracked-files=all) -join "`n"

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $lock acquire -Owner $owner
if ($LASTEXITCODE -ne 0) { throw "the lock is held by another job: nothing was started" }
try {
    # 2. Start. No bytecode files are written into the worktree.
    $env:PYTHONPATH = "$wt;$wt\src"
    $env:PYTHONDONTWRITEBYTECODE = "1"
    $server = Start-Process -FilePath $py `
        -ArgumentList "-B", "dashboard\run.py", "--port", "$Port", "--headless" `
        -WorkingDirectory $wt -PassThru -NoNewWindow `
        -RedirectStandardOutput (Join-Path $build "streamlit-$Film-out.txt") `
        -RedirectStandardError (Join-Path $build "streamlit-$Film-err.txt")
    "started the dashboard, process $($server.Id)"
    try {
        $ready = $false
        for ($i = 0; $i -lt 90 -and -not $ready; $i++) {
            # curl.exe ships with Windows; Invoke-WebRequest spends its timeout on proxy detection
            $answer = & curl.exe -s -m 3 "http://localhost:$Port/_stcore/health" 2>$null
            $ready = "$answer" -match "ok"
            if (-not $ready) { Start-Sleep -Seconds 1 }
            if ($server.HasExited) { throw "the dashboard stopped by itself: see streamlit-$Film-err.txt" }
        }
        if (-not $ready) { throw "the dashboard did not answer in 90 seconds" }
        $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
        "the dashboard answers; port $Port is held by process $($listener.OwningProcess)"

        # 3. Record (or probe).
        if ($Film -eq 'probe') {
            & $rec -I -B (Join-Path $PSScriptRoot "record_jury.py") probe "http://localhost:$Port"
        }
        else {
            & $rec -I -B (Join-Path $PSScriptRoot "record_jury.py") $Film "http://localhost:$Port" $films[$Film][0] --still $films[$Film][1]
        }
        if ($LASTEXITCODE -ne 0) { throw "record_jury.py $Film failed" }
    }
    finally {
        # 4. Stop only what was started here.
        & taskkill.exe /PID $server.Id /T /F | Out-Null
        Start-Sleep -Seconds 2
    }
}
finally {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $lock release -Owner $owner
}

# 5. After: the port is free again and the worktree has not changed.
# closed connections stay listed for a minute as TimeWait; only a listener means a running server
$busy = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
"port $Port after: " + $(if ($busy) { "STILL BUSY" } else { "free" })
"process $($server.Id) after: " + $(if (Get-Process -Id $server.Id -ErrorAction SilentlyContinue) { "STILL RUNNING" } else { "stopped" })
$after = (git -C $wt status --porcelain --untracked-files=all) -join "`n"
"worktree unchanged: " + ($before -eq $after)
