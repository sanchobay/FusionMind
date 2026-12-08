# Run the test suite of one working tree under the shared lock, with the project's own venv.
#   run_suite.ps1 -Tree <working tree> -Log <file> [-Tests "tests"] [-Owner lead]
# The tree's own src folder is put first on the import path (the venv's editable install points at
# the owner's checkout). No bytecode and no pytest cache are written.
param(
    [Parameter(Mandatory = $true)][string]$Tree,
    [Parameter(Mandatory = $true)][string]$Log,
    [string]$Tests = '',
    [string]$Owner = ''
)
# one name per run: the lock lets the same name in twice, and two heavy jobs must not overlap
if ($Owner -eq '') { $Owner = "lead-suite-$PID" }
$tools = 'C:\Projects\FusionMind-presentation\v3\_tools'
$py = 'C:\Projects\FusionMind\.venv\Scripts\python.exe'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" acquire -Owner $Owner -WaitSeconds 900
if ($LASTEXITCODE -ne 0) { Write-Output "lock busy"; exit 3 }
try {
    $env:PYTHONPATH = "$Tree\src"
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    Push-Location $Tree
    $started = Get-Date
    if ($Tests -ne '') {
        & $py -B -m pytest -p no:cacheprovider -q ($Tests -split ' ') *> $Log
    } else {
        & $py -B -m pytest -p no:cacheprovider -q *> $Log
    }
    $code = $LASTEXITCODE
    Pop-Location
    "tree: $Tree | tests: $(if ($Tests) { $Tests } else { 'default (pyproject testpaths)' }) | exit $code | started $($started.ToString('HH:mm:ss')) | ended $((Get-Date).ToString('HH:mm:ss'))" | Add-Content -Path $Log -Encoding utf8
    Get-Content $Log -Tail 4
    exit $code
} finally {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" release -Owner $Owner | Out-Null
}
