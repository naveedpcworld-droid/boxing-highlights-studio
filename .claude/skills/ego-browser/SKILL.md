---
name: ego-browser
description: Research / scraping ke liye EGO Lite browser (fighter ka record, fight ki tareekh/round, news, YouTube sources). Jab bhi web se facts ya data chahiye, isi ko use karo.
---

# EGO Lite browser (scraping)

1. `ego-browser skill` chalao aur us ka guide follow karo (version ke hisaab se API).
2. `ego-browser` command na mile → install karo (student ko commands mat do, tum chalao):
   - Mac: `sh tools/ego/install-mac.sh`
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File tools\ego\install-windows.ps1` (UAC prompt par student YES dabaye)
   - Phir student EGO Lite app mein onboarding poori kare (Chrome import optional) → `ego-browser skill` dobara.
3. Boxing ke tayyar scrapers: `python3 studio/tools/research.py record "Anthony Joshua"` (Wikipedia record table → KO list) ·
   `python3 studio/tools/research.py page "<url>"` (page ka text). Ye pehle EGO Lite use karte hain, na ho to seedha.
4. Har task ke aakhir `task.finish({ keep: [] })`. Login / CAPTCHA student khud kare.
