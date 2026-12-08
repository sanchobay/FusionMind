# Build the presentation kit v4 with one command (no result: the comparison is not run before WISPO).
#
#   make_kit.ps1                       texts, slides, handout, QR code (when TEAM.toml has a link) and the QR site files
#   -SkipSlides -SkipHandout -SkipTexts -SkipSite   skip a step
#
# Team names, roles, the QR link and the AI-tools sentence come from _tools\TEAM.toml.
# Run it as:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v4\_tools\make_kit.ps1
# Nothing is installed or sent. PowerPoint and a headless browser render; one heavy job at a time (lock.ps1).
param(
    [switch]$SkipTexts,
    [switch]$SkipSlides,
    [switch]$SkipHandout,
    [switch]$SkipSite
)

$v4 = 'C:\Projects\FusionMind-presentation\v4'
$tools = "$v4\_tools"
$fonts = "$v4\slides\fonts"
$build = "$tools\build\kit"
$py = 'C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe'   # python-pptx, fontTools, Pillow
$pw = 'C:\Projects\fm-tools\venv\Scripts\python.exe'                          # Playwright
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
New-Item -ItemType Directory -Force $build | Out-Null
$lockOwner = "v4-kit-$PID"
Set-Location $tools

function Stop-Build([string]$message) { Write-Output ""; Write-Output "STOPPED: $message"; exit 1 }

function Invoke-Heavy([scriptblock]$job) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" acquire -Owner $lockOwner -WaitSeconds 900
    if ($LASTEXITCODE -ne 0) { Stop-Build "another heavy job holds the lock (see lock.ps1 status)" }
    try { & $job } finally {
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" release -Owner $lockOwner | Out-Null
    }
}

Write-Output "== team: $tools\TEAM.toml"
& $py -B -c "import team; t = team.load(); print('   ', t.names, '| QR:', t.qr, '| QR ready:', t.qr_ready)"
if ($LASTEXITCODE -ne 0) { Stop-Build "TEAM.toml could not be read" }

# ------------------------------------------------------------------ QR code (only when TEAM.toml holds a real link)
$qrLink = & $py -B -c "import team; print(team.load().qr)"
if ($qrLink -match '^https://') {
    Write-Output "== QR code for $qrLink"
    & $py -B "$tools\make_qr.py" $qrLink "$v4\qr"
    if ($LASTEXITCODE -ne 0) { Stop-Build "the QR code could not be made or did not decode to the link" }
} else {
    Write-Output "== QR code: TEAM.toml has no link yet ($qrLink); slide 11 and the handout show the placeholder"
}

if (-not $SkipTexts) {
    Write-Output "== texts"
    & $py -B "$tools\build_texts_v4.py" --templates "$tools\templates" --out $v4
    if ($LASTEXITCODE -ne 0) { Stop-Build "the texts could not be built" }
}

$shot = "$v4\demo\Fallback-try-to-cheat.png"
if (-not (Test-Path $shot)) { Stop-Build "the Try to cheat picture is missing: $shot" }

if (-not $SkipSlides) {
    Write-Output "== slides"
    $draft = "$build\FusionMind-WISPO-v4-draft.pptx"
    & $py -B "$tools\build_deck_v4.py" --fonts $fonts --out $draft --text-dir "$v4\slides" --screenshot $shot --speech "$v4\speech\Speech-3min.md"
    if ($LASTEXITCODE -ne 0) { Stop-Build "the slide builder reported a layout problem" }
    Invoke-Heavy {
        if (Test-Path "$v4\slides\png") { Remove-Item "$v4\slides\png" -Recurse -Force -Confirm:$false }
        $rendered = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\render.ps1" `
            -Pptx $draft -FontDir $fonts -PngDir "$v4\slides\png" `
            -Pdf "$v4\slides\FusionMind-WISPO-v4.pdf" -EmbedTo "$v4\slides\FusionMind-WISPO-v4.pptx"
        $rendered | Where-Object { $_ -match 'slides:|saved|error|fail' } | ForEach-Object { Write-Output "   $_" }
    }
    if (-not (Test-Path "$v4\slides\png\slide-11.png")) { Stop-Build "PowerPoint did not render all 11 slides" }
}

if (-not $SkipHandout) {
    Write-Output "== handout"
    $page = "$build\handout.html"
    & $py -B "$tools\make_handout_v4.py" --fonts $fonts --html $page --text "$v4\handout\Handout-text.md"
    if ($LASTEXITCODE -ne 0) { Stop-Build "the handout could not be built" }
    $script:handoutLog = @()
    Invoke-Heavy {
        $script:handoutLog = & $pw -I -B "$tools\print_handout.py" $page "$v4\handout\Handout-A4.pdf" "$v4\handout\Handout-A4.png"
    }
    $script:handoutLog | ForEach-Object { Write-Output "   $_" }
    if (-not ($script:handoutLog -match 'pages: 1$')) { Stop-Build "the handout does not fit on one page" }
    if ($script:handoutLog -match 'SMALL TEXT') { Stop-Build "the handout has text below 9 pt" }
}

if (-not $SkipSite) {
    Write-Output "== QR site files"
    & $py -B "$tools\build_site.py" --site "$v4\qr-site"
    if ($LASTEXITCODE -ne 0) { Stop-Build "the QR site could not be built" }
}

Write-Output ""
Write-Output "DONE: kit v4 built in $v4"
