# Final self-check of kit v3 (task WIS-13). Read-only: it writes only its report under _tools\build\lead\checks\.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File final_check.ps1
$ErrorActionPreference = 'Continue'
$root  = 'C:\Projects\FusionMind-presentation'
$v3    = "$root\v3"
$tools = "$v3\_tools"
$py    = "$root\scratch\venv\Scripts\python.exe"
$repo  = 'C:\Projects\FusionMind'
$pkg   = 'C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07'
$wt    = 'C:\Projects\FusionMind-wt'
$out   = "$tools\build\lead\checks"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:PYTHONDONTWRITEBYTECODE = '1'; $env:PYTHONIOENCODING = 'utf-8'
$problems = New-Object System.Collections.Generic.List[string]
function Note($ok, $text) { if ($ok) { "   ok    $text" } else { "   FAIL  $text"; $script:problems.Add($text) } }

"== 1. Versions 1 and 2 unchanged"
$r = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\check_frozen.ps1"
$r | Where-Object { $_ -match '^(v1|v2):|CHANGED|MISSING|^\s+new\s|^problems' }
Note ($LASTEXITCODE -eq 0) 'v1 and v2 match their hash lists'

"== 2. The owner's checkout"
$branch = git -C $repo rev-parse --abbrev-ref HEAD; $head = git -C $repo rev-parse --short HEAD
$st = @(git -C $repo status --porcelain)
"   $branch $head; status: $($st -join ' | ')"
Note ($branch -eq 'feature/m6-dashboard' -and $head -eq 'eb1f04e') 'branch feature/m6-dashboard at eb1f04e'
Note (@($st | Where-Object { $_ -notmatch '^\?\? (\.claude/|skills-lock\.json)$' }).Count -eq 0) 'no change besides the two untracked entries that were there before'

"== 3. Worktrees: nothing staged, nothing committed"
foreach ($b in 'jury-mode', 'open-benchmark', 'exploratory-tuners') {
    $p = "$wt\feature\$b"
    $h = git -C $p rev-parse --short HEAD
    $staged = @(git -C $p diff --cached --name-only)
    $n = @(git -C $p status --porcelain --untracked-files=all).Count
    "   feature/$b at $h; entries $n; staged $($staged.Count)"
    Note ($staged.Count -eq 0) "feature/$b has nothing staged"
    $base = if ($b -eq 'jury-mode') { 'eb1f04e' } else { '6de9fde' }
    Note ($h -eq $base) "feature/$b has no new commit (HEAD $base)"
}

"== 4. Outcome rule self-test"
$r = & $py -B "$tools\test_kit.py" 2>&1; $r | Select-Object -Last 1
Note ($LASTEXITCODE -eq 0) 'test_kit.py passes'

"== 5. Sources"
$r = & $py -B "$tools\check_sources_v3.py" $v3 $repo $pkg $wt 2>&1
$r | Where-Object { $_ -match '^(SOURCES|reports/)|^problems|NOT FOUND|NO SUCH|MISSING|CITED BUT' } | Select-Object -First 30
Note ($LASTEXITCODE -eq 0) 'check_sources_v3.py: no problem'

"== 6. Wording of the public materials (banned words and internal codes)"
$public = @("$v3\slides\slide-text.md", "$v3\speech\Speech-3min.md", "$v3\speech\Speech-1min.md",
            "$v3\handout\Handout-text.md", "$v3\paper\FusionMind-paper.md") | Where-Object { Test-Path $_ }
& $py -B "$tools\scan_words.py" --report "$out\final-scan-public.txt" --only banned @public
$hits = (Get-Content "$out\final-scan-public.txt" -Encoding UTF8 | Select-String -Pattern '^banned hits to look at: (\d+)').Matches.Groups[1].Value
"   public files: $($public.Count); banned hits: $hits (report: $out\final-scan-public.txt; each hit is read by a person)"
$team = @("$v3\qa\Jury-QA.md", "$v3\speech\Speech-RU-crib.md", "$v3\demo\TRY-TO-CHEAT-30s.md") + @(Get-ChildItem "$v3\drill" -Filter *.md -File | ForEach-Object FullName)
& $py -B "$tools\scan_words.py" --report "$out\final-scan-team.txt" --only banned @team
$hits2 = (Get-Content "$out\final-scan-team.txt" -Encoding UTF8 | Select-String -Pattern '^banned hits to look at: (\d+)').Matches.Groups[1].Value
"   team files: $($team.Count); banned hits: $hits2 (report: $out\final-scan-team.txt; trap questions and 'words not to say' lists hold them on purpose)"

"== 7. The pending kit holds no result slot and no result number"
$slotRx = '\[(IAE diff|CI low|CI high|n cases|failures B|failures C|only C failed|only B failed|both failed|date of test|run id|unclear reason)\]'
$pending = $public + @("$v3\qa\Jury-QA.md", "$v3\speech\Speech-RU-crib.md") | Where-Object { Test-Path $_ }
$left = @(Select-String -Path $pending -Pattern $slotRx -Encoding UTF8)
$left | Select-Object -First 8 | ForEach-Object { "   $($_.Filename):$($_.LineNumber)  $($_.Line.Trim())" }
Note ($left.Count -eq 0) 'no result placeholder in the pending kit'
$toml = Get-Content "$v3\result-slots\RESULT.toml" -Encoding UTF8 | Select-String -Pattern '^done = false'
Note ($null -ne $toml) 'RESULT.toml still says done = false'

"== 8. No leftover process and the lock is free"
$lock = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$tools\lock.ps1" status
"   lock: $lock"
Note ($lock -match '^FREE') 'lock is free'
$procs = @(Get-CimInstance Win32_Process | Where-Object { ($_.Name -match '^(python|chrome-headless-shell)' -and $_.CommandLine -match 'FusionMind|fm-tools|streamlit|playwright') -or ($_.Name -eq 'POWERPNT.EXE' -and $_.CommandLine -match 'Embedding') })
$procs | ForEach-Object { "   running: $($_.ProcessId) $($_.Name) $($_.CommandLine.Substring(0, [Math]::Min(110, $_.CommandLine.Length)))" }
Note ($procs.Count -eq 0) 'no python, Chromium or PowerPoint automation of the kit running'

"== 9. Deliverables present"
foreach ($f in 'slides\FusionMind-WISPO-v3.pptx', 'slides\FusionMind-WISPO-v3.pdf', 'handout\Handout-A4.pdf', 'speech\Speech-3min.md',
               'speech\Speech-1min.md', 'speech\Speech-RU-crib.md', 'qa\Jury-QA.md', 'demo\TRY-TO-CHEAT-30s.md',
               'paper\FusionMind-paper.pdf', 'paper\REFERENCES-TO-VERIFY.md', 'result-slots\RESULT-SLOTS.md',
               'result-slots\RESULT.toml', 'result-slots\INSERT-RESULT.cmd', 'COMMITS.md', 'REFRAME.md', 'SOURCES-v3.md') {
    Note (Test-Path "$v3\$f") $f
}
foreach ($d in 'RUBRIC.md', 'MOCK-JUDGE-PROMPT.md', 'DRILL-10min.md', 'DRILL-20min.md') {
    $t = "$tools\templates\drill\$d"
    Note (Test-Path $t) "template drill\$d"
}
$crib = Get-Content "$v3\speech\Speech-RU-crib.md" -Encoding UTF8 -TotalCount 1
Note ($crib -notmatch 'DRAFT') 'the crib is not marked DRAFT'
Note (-not (Test-Path "$v3\poster")) 'no poster folder'
foreach ($f in 'demo\Fallback-try-to-cheat.mp4', 'demo\Fallback-try-to-cheat.png', 'demo\Fallback-bench.mp4',
               'demo\Fallback-bench.png', 'demo\README.md') {
    Note (Test-Path "$v3\$f") $f
}
Note (-not (Test-Path "$v3\video")) 'no film of version 2 left in v3 (they show the old dashboard)'

"== 10. The table of banned words over all of v3 (tools left out; reports, sources, COMMITS and STATUS are in)"
& $py -B "$tools\scan_words.py" --report "$out\final-scan-all.txt" --only banned $v3
$hits3 = (Get-Content "$out\final-scan-all.txt" -Encoding UTF8 | Select-String -Pattern '^banned hits to look at: (\d+)').Matches.Groups[1].Value
"   banned hits: $hits3 (report: $out\final-scan-all.txt; read by a person: trap questions, 'words not to say' lists, reference titles)"

"== 11. No TBD, 'pending Sanzhar' or MOCK in the texts people see"
$visible = @(Get-ChildItem "$v3\slides", "$v3\speech", "$v3\handout", "$v3\paper", "$v3\qa", "$v3\demo", "$v3\drill", "$v3\result-slots" -Filter *.md -File |
    ForEach-Object FullName) + "$v3\REFRAME.md"
$marks = @(Select-String -Path $visible -Pattern '\bTBD\b|pending Sanzhar|wording pending|\bMOCK\b(?!-JUDGE)' -CaseSensitive -Encoding UTF8)
$marks | Select-Object -First 8 | ForEach-Object { "   $($_.Filename):$($_.LineNumber)  $($_.Line.Trim())" }
Note ($marks.Count -eq 0) "no TBD, 'pending Sanzhar' or MOCK in $($visible.Count) text files"

"== 12. Every file named in COMMITS.md exists"
$tree = $null; $missing = @(); $named = 0
foreach ($line in (Get-Content "$v3\COMMITS.md" -Encoding UTF8)) {
    if ($line -match '^cd (C:\\Projects\\FusionMind-wt\\feature\\\S+)') { $tree = $Matches[1] }
    if ($line -match '^git add (.+)$') {
        foreach ($f in ($Matches[1] -split ' ')) { $named++; if (-not (Test-Path -LiteralPath (Join-Path $tree $f))) { $missing += "$tree : $f" } }
    }
}
$missing | ForEach-Object { "   missing: $_" }
Note ($named -gt 0 -and $missing.Count -eq 0) "all $named files of the git add lines exist"

"== 13. Tests and ruff per branch (the last runs; nothing is run again here)"
foreach ($pair in @(@('exploratory-tuners', "$out\suite-exploratory.log"), @('open-benchmark', "$out\suite-openbench.log"),
                    @('jury-mode', "$tools\build\jury2\suite.log"))) {
    $b, $log = $pair
    $line = (Get-Content $log | Select-String -Pattern ' passed' | Select-Object -Last 1).Line
    $p = "$wt\feature\$b"
    $last = @(git -C $p status --porcelain --untracked-files=all | ForEach-Object { Get-Item -LiteralPath (Join-Path $p $_.Substring(3)) }) |
        Sort-Object LastWriteTime | Select-Object -Last 1
    "   feature/${b}: $($line.Trim()) | log $((Get-Item $log).LastWriteTime.ToString('HH:mm')) | last file change $($last.LastWriteTime.ToString('HH:mm')) ($($last.Name))"
}

""
"problems: $($problems.Count)"
$problems | ForEach-Object { "   - $_" }
exit $(if ($problems.Count) { 1 } else { 0 })
