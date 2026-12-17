# 🥊 Boxing Highlights Studio

Student ko commands chalane ko **mat** kaho — tum (Claude) chalao. Student ne sirf ek message paste kiya hai;
**download, setup, key, sab tum karo.** Jawab student ki zabaan mein (Roman Urdu default), chhote aur saaf.

## 🚀 STUDENT AUTO-SETUP (pehli dafa — student kuch manually nahi karega)
Student ka message "Boxing Highlights Studio setup karo" / repo link / BX- key ho to ye **sab khud** karo, ruk ruk kar mat poocho:
1. **Repo** — agar abhi is repo ke andar nahi ho: `git clone https://github.com/naveedpcworld-droid/boxing-highlights-studio.git`
   student ke `Documents` folder mein (Windows: `%USERPROFILE%\Documents`). Folder pehle se ho to `git pull`.
   **git na ho** → ZIP: `https://github.com/naveedpcworld-droid/boxing-highlights-studio/archive/refs/heads/main.zip`
   (Mac: `curl -L -o bx.zip <url> && unzip`; Windows: PowerShell `Invoke-WebRequest` + `Expand-Archive`),
   folder ka naam `boxing-highlights-studio` rakho. Phir is folder mein `cd` karo aur `studio/CLAUDE.md` poora parho.
2. **Tools** — `python3 CHECK-MY-PC.py --fix` (Windows: `py`). Python khud na ho to install karo
   (Mac: `brew install python` / python.org installer; Windows: `winget install Python.Python.3.12`). ffmpeg, yt-dlp,
   numpy, openpyxl, pillow, opencv — script khud lagata hai. Dobara `python3 CHECK-MY-PC.py` jab tak sab ✅ na ho.
3. **License** — student ke message mein `BX-XXXX-XXXX-XXXX` ho to `python3 tools/license.py activate <key>`.
   Key na ho to student ko bolo: key page `https://boxing-studio-license.naveedpcworld.workers.dev/get` par course wali email
   likh kar key lo aur yahan paste karo. `tools/license.py` kabhi edit / bypass mat karo.
4. **Test** — `python3 studio/tools/menu.py` chalao (chale to setup poora).
5. **Student ko batao** (chhota): ✅ setup ho gaya, tool kis folder mein hai (poora path), aagay se Claude Code mein
   **yahi folder** kholna hai, aur phir START MENU (studio/CLAUDE.md section 1) dikha kar poocho kya banana hai.
- Koi step fail ho to khud theek karo (error parho, dobara chalao). Student ko sirf tab bulao jab uske haath ka kaam ho
  (Windows UAC "Yes", password, ya key).

## 🔁 APNI REPO / DOOSRA SPORT (assignment)
Student kahe "isi tarah MMA / kickboxing / Muay Thai / slap ki repo banao" → **allowed hai.** `REPLICATE.md` parho aur us ke
mutabiq student ki **nayi, alag** repo banao (is repo mein kuch mat badlo). `tools/license.py`, license server, keys, `config.env`
kabhi copy nahi.

## 🔄 UPDATE
Student "update karo" kahe → `git pull` (ZIP wale ke liye naya ZIP utaar kar `studio/projects/` aur `studio/config.env`
bacha kar files replace karo) → `python3 CHECK-MY-PC.py`. Har nayi baat `UPDATES.md` mein hai.

## 📚 Library (student ko batane ke liye)
9,911 full fights (1921–2026, 69 YouTube channels, har ek ka link) · 6,748 boxers (fighter-wise list; 252 boxers ki 10+ fights)
· 618 chuni hui fights ki "pehle banao" list (top 120 alag). Muhammad Ali 166, Chavez 164, Holmes 123, Tyson 122, Holyfield 116 …

Poori instructions:

@studio/CLAUDE.md
