# Check that versions 1 and 2 of the kit are unchanged: recompute SHA-256 of every file listed in
# v1-hashes-before.txt (root folder, outside v2 and v3) and v2-hashes-before.txt (folder v2).
# Read-only. Prints changed, missing and new files.
$root = 'C:\Projects\FusionMind-presentation'
$tools = "$root\v3\_tools"
$bad = 0
foreach ($set in @(@{ name = 'v1'; list = "$tools\v1-hashes-before.txt"; base = $root }, @{ name = 'v2'; list = "$tools\v2-hashes-before.txt"; base = "$root\v2" })) {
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
    if ($set.name -eq 'v1') { $now = $now | Where-Object { $_ -notmatch '^(v2|v3)\\' } }
    $new = @($now | Where-Object { -not $known.ContainsKey($_) })
    "$($set.name): listed $($known.Count), changed $($changed.Count), missing $($missing.Count), new $($new.Count)"
    $changed | ForEach-Object { "   CHANGED $_" }
    $missing | ForEach-Object { "   MISSING $_" }
    # Working folders that were never part of the frozen set are only counted, not listed.
    $new | Where-Object { $_ -notmatch '^scratch\\' } | ForEach-Object { "   new     $_" }
    $bad += $changed.Count + $missing.Count
}
"problems: $bad"
exit $(if ($bad) { 1 } else { 0 })
