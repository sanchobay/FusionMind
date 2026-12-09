# One "heavy" job at a time on this PC (owner's rule: one Streamlit, one browser,
# no full core test run while a browser check is running).
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File lock.ps1 acquire -Owner <who> [-WaitSeconds 90]
#   powershell -NoProfile -ExecutionPolicy Bypass -File lock.ps1 release -Owner <who>
#   powershell -NoProfile -ExecutionPolicy Bypass -File lock.ps1 status
#
# Exit codes: 0 = done, 3 = busy (somebody else holds it), 4 = not the owner.
# A lock older than 45 minutes is treated as abandoned and taken over (reported in the output).
param(
    [Parameter(Mandatory = $true, Position = 0)][ValidateSet('acquire', 'release', 'status')][string]$Action,
    [string]$Owner = 'unknown',
    [int]$WaitSeconds = 90,
    [int]$StaleMinutes = 45
)

$dir = 'C:\Projects\FusionMind-presentation\v3\_tools\locks'
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
$path = Join-Path $dir 'heavy.lock'

function Read-LockOwner {
    if (-not (Test-Path $path)) { return $null }
    try { return @(Get-Content $path -Encoding UTF8 -ErrorAction Stop) } catch { return @('?', '?') }
}

switch ($Action) {
    'status' {
        $c = Read-LockOwner
        if ($null -eq $c) { 'FREE' } else { "HELD by $($c[0]) since $($c[1])" }
        exit 0
    }
    'release' {
        $c = Read-LockOwner
        if ($null -eq $c) { 'FREE (nothing to release)'; exit 0 }
        if ($c[0] -ne $Owner) { "NOT RELEASED: held by $($c[0]), not by $Owner"; exit 4 }
        Remove-Item $path -Force
        "RELEASED by $Owner"
        exit 0
    }
    'acquire' {
        $deadline = (Get-Date).AddSeconds($WaitSeconds)
        while ($true) {
            try {
                $fs = [System.IO.File]::Open($path, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
                $bytes = [System.Text.Encoding]::UTF8.GetBytes("$Owner`n$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))`n")
                $fs.Write($bytes, 0, $bytes.Length)
                $fs.Close()
                "ACQUIRED by $Owner"
                exit 0
            }
            catch [System.IO.IOException] {
                $c = Read-LockOwner
                if ($null -ne $c -and $c[0] -eq $Owner) { "ALREADY HELD by $Owner"; exit 0 }
                $age = $null
                try { $age = ((Get-Date) - (Get-Item $path -ErrorAction Stop).LastWriteTime).TotalMinutes } catch { $age = $null }
                if ($null -ne $age -and $age -gt $StaleMinutes) {
                    "TAKING OVER an abandoned lock (held by $($c[0]) for $([int]$age) min)"
                    Remove-Item $path -Force -ErrorAction SilentlyContinue
                    continue
                }
                if ((Get-Date) -gt $deadline) { "BUSY: held by $($c[0]) since $($c[1]). Try again later."; exit 3 }
                Start-Sleep -Seconds 5
            }
        }
    }
}
