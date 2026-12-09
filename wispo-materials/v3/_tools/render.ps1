# Render a .pptx to PDF and 1920x1080 PNGs with PowerPoint.
# The slide fonts are registered for this Windows session only (no install,
# no registry change) and unregistered again at the end.
#
# Usage: powershell -File render.ps1 -Pptx <file> -FontDir <dir> -PngDir <dir>
#                   [-Pdf <file>] [-EmbedTo <file.pptx>]
# -EmbedTo writes a copy of the deck with the fonts embedded in the file.
param(
    [Parameter(Mandatory = $true)][string]$Pptx,
    [Parameter(Mandatory = $true)][string]$FontDir,
    [Parameter(Mandatory = $true)][string]$PngDir,
    [string]$Pdf = "",
    [string]$EmbedTo = "",
    [string]$Prefix = "slide-"
)

$ErrorActionPreference = "Stop"

Add-Type -Namespace FmSlides -Name Gdi -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("gdi32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern int AddFontResourceEx(string name, uint flags, System.IntPtr reserved);
[System.Runtime.InteropServices.DllImport("gdi32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern bool RemoveFontResourceEx(string name, uint flags, System.IntPtr reserved);
[System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
public static extern System.IntPtr SendMessageTimeout(System.IntPtr hWnd, uint msg, System.UIntPtr wParam, System.IntPtr lParam, uint flags, uint timeout, out System.UIntPtr result);
'@

function Send-FontChange {
    $result = [System.UIntPtr]::Zero
    # HWND_BROADCAST = 0xffff, WM_FONTCHANGE = 0x001D, SMTO_ABORTIFHUNG = 2
    [void][FmSlides.Gdi]::SendMessageTimeout([System.IntPtr]0xffff, 0x001D, [System.UIntPtr]::Zero, [System.IntPtr]::Zero, 2, 1000, [ref]$result)
}

$wasRunning = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
if ($wasRunning) {
    Write-Output "PowerPoint is already running: its windows are left alone and it is not closed."
}

$fonts = Get-ChildItem -Path $FontDir -Filter *.ttf | Sort-Object Name
$added = @()
foreach ($font in $fonts) {
    $count = [FmSlides.Gdi]::AddFontResourceEx($font.FullName, 0, [System.IntPtr]::Zero)
    if ($count -gt 0) { $added += $font.FullName }
}
Write-Output ("fonts registered for this session: {0}" -f $added.Count)
Send-FontChange

New-Item -ItemType Directory -Force $PngDir | Out-Null
$app = $null
$deck = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    # Open(FileName, ReadOnly, Untitled, WithWindow); msoTrue = -1, msoFalse = 0
    $deck = $app.Presentations.Open($Pptx, -1, 0, 0)
    $n = $deck.Slides.Count
    Write-Output ("slides: {0}" -f $n)
    for ($i = 1; $i -le $n; $i++) {
        $target = Join-Path $PngDir ("{0}{1:D2}.png" -f $Prefix, $i)
        $deck.Slides.Item($i).Export($target, "PNG", 1920, 1080)
    }
    if ($Pdf -ne "") {
        if (Test-Path $Pdf) { Remove-Item $Pdf -Force -Confirm:$false }
        $deck.SaveAs($Pdf, 32)  # ppSaveAsPDF
        Write-Output ("pdf: {0}" -f $Pdf)
    }
    if ($EmbedTo -ne "") {
        if (Test-Path $EmbedTo) { Remove-Item $EmbedTo -Force -Confirm:$false }
        # whole fonts, not only the characters used, so the text stays editable elsewhere
        try { $deck.SaveSubsetFonts = 0 } catch { Write-Output "note: SaveSubsetFonts could not be set" }
        # SaveCopyAs(FileName, ppSaveAsOpenXMLPresentation = 24, EmbedTrueTypeFonts = msoTrue)
        $deck.SaveCopyAs($EmbedTo, 24, -1)
        Write-Output ("pptx with embedded fonts: {0}" -f $EmbedTo)
    }
    # which fonts the text on the slides really asks for
    $names = @{}
    foreach ($slide in $deck.Slides) {
        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame -and $shape.TextFrame.HasText) {
                foreach ($run in $shape.TextFrame.TextRange.Runs()) {
                    $names[$run.Font.Name] = 1 + [int]$names[$run.Font.Name]
                }
            }
        }
    }
    foreach ($key in ($names.Keys | Sort-Object)) {
        Write-Output ("font on slides: {0} ({1} runs)" -f $key, $names[$key])
    }
    foreach ($f in $deck.Fonts) {
        Write-Output ("font in file: {0} | embeddable: {1}" -f $f.Name, $f.Embeddable)
    }
}
finally {
    if ($deck -ne $null) { $deck.Close(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($deck) }
    if ($app -ne $null) {
        if (-not $wasRunning -and $app.Presentations.Count -eq 0) { $app.Quit() }
        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
    }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
    foreach ($path in $added) { [void][FmSlides.Gdi]::RemoveFontResourceEx($path, 0, [System.IntPtr]::Zero) }
    Send-FontChange
    Write-Output "fonts unregistered"
}
