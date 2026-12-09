# Build the presentation kit v3 with one command.
#
#   make_kit.ps1                 the kit WITHOUT a result ("experiments pending") into v3\
#   make_kit.ps1 -Result         the kit WITH the result of result-slots\RESULT.toml into v3\with-result\
#   make_kit.ps1 -Previews       the side-by-side result slots (result-slots\RESULT-SLOTS.md and pictures)
#
#   -AcceptStatedOutcome   keep the outcome written in RESULT.toml even if the rule proposal gives another
#   -NoExploratory         leave the three exploratory items off slide 10
#   -SkipSlides -SkipHandout -SkipPaper   skip a slow step
#   -ResultFile <file> -OutDir <folder>   another fill-in file and output folder (for a trial run)
#
# Run it as:  powershell -NoProfile -ExecutionPolicy Bypass -File make_kit.ps1 [switches]
# Nothing is installed or sent. PowerPoint and a headless browser are used to render; one "heavy" job
# runs at a time on this PC (lock.ps1). Python comes from two existing venvs and writes no bytecode.
param(
    [switch]$Result,
    [switch]$Previews,
    [switch]$AcceptStatedOutcome,
    [switch]$NoExploratory,
    [switch]$SkipSlides,
    [switch]$SkipHandout,
    [switch]$SkipPaper,
    [string]$ResultFile = '',   # another fill-in file than result-slots\RESULT.toml (for a trial run)
    [string]$OutDir = ''        # another folder for the built kit (for a trial run)
)

$v3 = 'C:\Projects\FusionMind-presentation\v3'
$tools = "$v3\_tools"
$fonts = "$v3\slides\fonts"
$templates = "$tools\templates"
$build = "$tools\build\lead"
$py = 'C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe'   # python-pptx, fontTools
$pw = 'C:\Projects\fm-tools\venv\Scripts\python.exe'                          # Playwright
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
New-Item -ItemType Directory -Force $build | Out-Null
# one name per run: the lock lets the same name in twice, and two heavy jobs must not overlap
$lockOwner = "lead-kit-$PID"

function Stop-Build([string]$message) {
    Write-Output ""
    Write-Output "STOPPED: $message"
    exit 1
}

function Invoke-Heavy([scriptblock]$job) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" acquire -Owner $lockOwner -WaitSeconds 600
    if ($LASTEXITCODE -ne 0) { Stop-Build "another heavy job holds the lock (see lock.ps1 status)" }
    try { & $job } finally {
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" release -Owner $lockOwner | Out-Null
    }
}

function Build-Deck([string]$state, [string]$pptx, [string]$textDir, [string]$speech) {
    $deckArgs = @("$tools\build_deck_v3.py", '--fonts', $fonts, '--state', $state, '--out', $pptx, '--text-dir', $textDir)
    if ($speech -ne '') { $deckArgs += @('--speech', $speech) }
    if ($AcceptStatedOutcome) { $deckArgs += '--accept-stated-outcome' }
    if ($NoExploratory) { $deckArgs += '--no-exploratory' }
    & $py -B @deckArgs
    if ($LASTEXITCODE -eq 2) { Stop-Build "the result file is not complete or not consistent (see the line above)" }
    if ($LASTEXITCODE -ne 0) { Stop-Build "the slide builder reported a layout problem" }
}

Write-Output "== self-test of the result helpers"
& $py -B "$tools\test_kit.py"
if ($LASTEXITCODE -ne 0) { Stop-Build "kit self-test failed" }

# ------------------------------------------------------------------ side-by-side result slots
if ($Previews) {
    $slotDir = "$v3\result-slots"
    New-Item -ItemType Directory -Force "$slotDir\slides" | Out-Null
    foreach ($name in 'pending', 'ce-better', 'grid-better', 'no-difference', 'unclear') {
        $state = if ($name -eq 'pending') { 'pending' } else { "preview:$name" }
        Write-Output "== slides for: $name"
        Build-Deck $state "$build\deck-$name.pptx" "$build\text-$name" ''
    }
    if (-not $SkipSlides) {
        Invoke-Heavy {
            foreach ($name in 'pending', 'ce-better', 'grid-better', 'no-difference', 'unclear') {
                if (Test-Path "$build\png-$name") { Remove-Item "$build\png-$name" -Recurse -Force -Confirm:$false }
                # the whole output is collected first: cutting the pipe short would stop the render half-way
                $rendered = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\render.ps1" `
                    -Pptx "$build\deck-$name.pptx" -FontDir $fonts -PngDir "$build\png-$name"
                Write-Output "   ${name}: $(($rendered | Where-Object { $_ -match '^slides:' }) -join ' ')"
                if (-not (Test-Path "$build\png-$name\slide-10.png")) { Stop-Build "PowerPoint did not render the slides for '$name'" }
                foreach ($n in '01', '06', '09', '10') {
                    Copy-Item "$build\png-$name\slide-$n.png" "$slotDir\slides\slide-$n-$name.png" -Force
                }
            }
        }
    }
    if (-not $SkipHandout) {
        New-Item -ItemType Directory -Force "$slotDir\handout" | Out-Null
        $script:previewLog = @()
        foreach ($name in 'pending', 'ce-better', 'grid-better', 'no-difference', 'unclear') {
            $state = if ($name -eq 'pending') { 'pending' } else { "preview:$name" }
            & $py -B "$tools\make_handout_v3.py" --fonts $fonts --state $state --html "$build\handout-$name.html" `
                --text "$build\Handout-text-$name.md" | Out-Null
        }
        Invoke-Heavy {
            foreach ($name in 'pending', 'ce-better', 'grid-better', 'no-difference', 'unclear') {
                $log = & $pw -I -B "$tools\print_handout.py" "$build\handout-$name.html" `
                    "$slotDir\handout\Handout-$name.pdf" "$slotDir\handout\Handout-$name.png"
                $script:previewLog += "handout ${name}: " + (($log | Select-Object -First 2) -join ' | ')
            }
        }
        $script:previewLog | ForEach-Object { Write-Output "   $_" }
        if ($script:previewLog | Where-Object { $_ -notmatch 'pages: 1 ' }) {
            Stop-Build "a handout variant does not fit on one page"
        }
    }
    Write-Output "== RESULT-SLOTS.md"
    & $py -B "$tools\build_texts.py" slots --templates $templates --slide-texts $build --out "$slotDir\RESULT-SLOTS.md"
    Write-Output ""
    Write-Output "DONE: $slotDir\RESULT-SLOTS.md and $slotDir\slides\"
    exit 0
}

# ------------------------------------------------------------------ one kit
if ($Result) {
    $state = if ($ResultFile -ne '') { $ResultFile } else { "$v3\result-slots\RESULT.toml" }
    $out = if ($OutDir -ne '') { $OutDir } else { "$v3\with-result" }
    $tag = 'result'
} else {
    $state = 'pending'
    $out = if ($OutDir -ne '') { $OutDir } else { $v3 }
    $tag = 'pending'
}
$accept = @()
if ($AcceptStatedOutcome) { $accept = @('--accept-stated-outcome') }

Write-Output "== texts"
& $py -B "$tools\build_texts.py" render --templates $templates --state $state --out $out @accept
if ($LASTEXITCODE -ne 0) { Stop-Build "the texts could not be built (see the line above)" }
if ($Result) {
    $check = & $py -B -c "import sys; sys.path.insert(0, r'$tools'); import kit; s = kit.load_result(r'$state', $(if ($AcceptStatedOutcome) { 'True' } else { 'False' })); print(s.outcome)"
    if ($check -eq 'pending') { Stop-Build "RESULT.toml still says done = false: there is no result to insert" }
    Write-Output "   outcome: $check"
}

if (-not $SkipSlides) {
    Write-Output "== slides"
    $draft = "$build\FusionMind-WISPO-v3-$tag.pptx"
    Build-Deck $state $draft "$out\slides" "$out\speech\Speech-3min.md"
    Invoke-Heavy {
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\render.ps1" `
            -Pptx $draft -FontDir $fonts -PngDir "$out\slides\png" `
            -Pdf "$out\slides\FusionMind-WISPO-v3.pdf" -EmbedTo "$out\slides\FusionMind-WISPO-v3.pptx"
    }
}

if (-not $SkipHandout) {
    Write-Output "== handout"
    $page = "$build\handout-$tag.html"
    & $py -B "$tools\make_handout_v3.py" --fonts $fonts --state $state --html $page --text "$out\handout\Handout-text.md" @accept
    if ($LASTEXITCODE -ne 0) { Stop-Build "the handout could not be built" }
    $script:handoutLog = @()
    Invoke-Heavy {
        $script:handoutLog = & $pw -I -B "$tools\print_handout.py" $page "$out\handout\Handout-A4.pdf" "$out\handout\Handout-A4.png"
    }
    $script:handoutLog | ForEach-Object { Write-Output "   $_" }
    if (-not ($script:handoutLog -match 'pages: 1$')) { Stop-Build "the handout does not fit on one page" }
}

if (-not $SkipPaper) {
    if ((Test-Path "$tools\build_paper.py") -and (Test-Path "$templates\Paper.md")) {
        Write-Output "== paper"
        & $py -B "$tools\build_paper.py" --template "$templates\Paper.md" --state $state --out-dir "$out\paper" `
            --fonts $fonts --figures "$v3\paper\figures" @accept
        if ($LASTEXITCODE -ne 0) { Stop-Build "the paper could not be built" }
        if (Test-Path "$tools\print_paper.py") {
            Invoke-Heavy {
                & $pw -I -B "$tools\print_paper.py" "$out\paper\FusionMind-paper.html" "$out\paper\FusionMind-paper.pdf"
            }
        }
    } else {
        Write-Output "== paper: no source yet (build_paper.py or templates\Paper.md is missing), skipped"
    }
}

Write-Output ""
Write-Output "DONE: kit built for the state '$tag' in $out"
