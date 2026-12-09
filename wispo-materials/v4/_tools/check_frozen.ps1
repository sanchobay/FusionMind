# Check that versions 1, 2 and 3 of the kit and the science owner's packages of 8 December (the old one and
# package b, the canon since 23:45) are unchanged: recompute SHA-256 of every file in the lists taken before
# the work on them started (v1, v2, v3, sanzhar and sanzhar-b hashes-before files in this folder).
# Read-only. Prints changed, missing and new files.
$root = 'C:\Projects\FusionMind-presentation'
$tools = 'C:\Projects\FusionMind-presentation\v4\_tools'
$sets = @(
    @{ name = 'v1'; list = "$tools\v1-hashes-before.txt"; base = $root },
    @{ name = 'v2'; list = "$tools\v2-hashes-before.txt"; base = "$root\v2" },
    @{ name = 'v3'; list = "$tools\v3-hashes-before.txt"; base = "$root\v3" },
    @{ name = 'package'; list = "$tools\sanzhar-hashes-before.txt"; base = "$root\sanzhar-2026-12-08" },
    @{ name = 'package b'; list = "$tools\sanzhar-b-hashes-before.txt"; base = "$root\sanzhar-2026-12-08b" }  # canon since 8 Dec 23:45, hashed at 23:47
)
$bad = 0
foreach ($set in $sets) {
    $known = @{}
    foreach ($line in (Get-Content $set.list -Encoding UTF8)) {
        $line = $line.TrimStart([char]0xFEFF)
        if ($line -match '^([0-9A-Fa-f]{64})\s+(.+)$') { $known[$Matches[2]] = $Matches[1].ToUpper() }
    }
    $changed = @(); $missing = @()
    foreach ($rel in $known.Keys) {
        $path = Join-Path $set.base $rel
        if (-not (Test-Path -LiteralPath $path)) { $missing += $rel; continue }
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $known[$rel]) { $changed += $rel }
    }
    $now = Get-ChildItem -LiteralPath $set.base -Recurse -File | ForEach-Object { $_.FullName.Substring($set.base.Length + 1) }
    if ($set.name -eq 'v1') { $now = $now | Where-Object { $_ -notmatch '^(v2|v3|v4|sanzhar-2026-12-08b?|scratch)\\' } }
    $new = @($now | Where-Object { -not $known.ContainsKey($_) })
    "$($set.name): listed $($known.Count), changed $($changed.Count), missing $($missing.Count), new $($new.Count)"
    $changed | ForEach-Object { "   CHANGED $_" }
    $missing | ForEach-Object { "   MISSING $_" }
    $new | ForEach-Object { "   new     $_" }
    $bad += $changed.Count + $missing.Count
}
"problems: $bad"
exit $(if ($bad) { 1 } else { 0 })
