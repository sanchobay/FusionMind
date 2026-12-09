# Publish the QR site (v4\qr-site) to Vercel production: https://fusionmind-wispo.vercel.app
# Run make_kit.ps1 first (it rebuilds the site files), then:
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v4\_tools\deploy_site.ps1
# Uses the Vercel CLI through npx (nothing is installed in the system) and the account already signed in on this PC.
# The folder is linked to the project fusionmind-wispo (qr-site\.vercel). Token files are never uploaded (.vercelignore).
$site = 'C:\Projects\FusionMind-presentation\v4\qr-site'
if (-not (Test-Path "$site\index.html")) { Write-Output 'STOPPED: the site is not built (run make_kit.ps1)'; exit 1 }
$env:VERCEL_TELEMETRY_DISABLED = '1'
$env:NO_UPDATE_NOTIFIER = '1'
Set-Location $site
$out = npx --yes vercel@latest deploy --prod --yes 2>&1 | ForEach-Object { "$_" }
$code = $LASTEXITCODE
$out | Where-Object { $_ -match 'Production|Aliased|Error|error' } | ForEach-Object { Write-Output "   $_" }
if (Test-Path "$site\.env.local") { Remove-Item "$site\.env.local" -Force -Confirm:$false }  # a token file the CLI may leave; not needed
if ($code -ne 0) { Write-Output 'STOPPED: the deploy failed'; exit 1 }
Write-Output 'DONE: https://fusionmind-wispo.vercel.app'
