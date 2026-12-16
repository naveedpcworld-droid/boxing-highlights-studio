# EGO Lite browser (scraping / research ke liye) — Windows installer. Official CDN se, signature check ke saath.
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\ego\install-windows.ps1
# "ego Installer" ka Windows permission (UAC) prompt aayega — YES dabao (kabhi taskbar par chhupa hota hai).
$ErrorActionPreference = 'Stop'
if (Get-Command ego-browser -ErrorAction SilentlyContinue) { Write-Host 'EGO Lite pehle se installed hai.'; exit 0 }
$url = 'https://cdn.ego.app/setup/windows/x64/egoliteSetup.exe'
$exe = Join-Path $env:TEMP 'egoliteSetup.exe'
Write-Host 'EGO Lite download ...'
Invoke-WebRequest -Uri $url -OutFile $exe -UseBasicParsing
$sig = Get-AuthenticodeSignature -LiteralPath $exe
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CITRO LABS PTE\. LIMITED') {
  Remove-Item $exe -Force; throw "Installer ka signature sahi nahi ($($sig.Status)) — install nahi kiya."
}
Write-Host 'Install ho raha hai — permission (UAC) prompt par YES dabao ...'
Start-Process -FilePath $exe -Wait
Write-Host 'Done. EGO Lite khol kar onboarding poori karo, phir naya terminal / Claude Code dobara kholo.'
