# Build the v2 deck and render it: PPTX (fonts embedded), PDF, PNG 1920x1080.
# Python comes from the v1 scratch venv and is only read (no bytecode is written).
# Usage: powershell -File make_slides_v2.ps1 [-BuildOnly]
param([switch]$BuildOnly)

$v2 = "C:\Projects\FusionMind-presentation\v2"
$py = "C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe"
$pkg = "C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONIOENCODING = "utf-8"
$draft = "$v2\_tools\build\FusionMind-WISPO-v2.pptx"

& $py "$v2\_tools\build_deck_v2.py" $v2 $pkg "$v2\slides\fonts" $draft
if ($LASTEXITCODE -ne 0) { Write-Output "build failed"; exit 1 }
if ($BuildOnly) { exit 0 }

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$v2\_tools\render.ps1" `
    -Pptx $draft -FontDir "$v2\slides\fonts" -PngDir "$v2\slides\png" `
    -Pdf "$v2\slides\FusionMind-WISPO-v2.pdf" -EmbedTo "$v2\slides\FusionMind-WISPO-v2.pptx"
