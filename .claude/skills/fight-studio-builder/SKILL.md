---
name: fight-studio-builder
description: Student ki apni combat-sport "Fight Studio" repo banao (MMA/UFC, Kickboxing, Muay Thai, Shoot Boxing, Slap fighting ya koi aur fight sport) jo Boxing Highlights Studio jaisa kaam kare — EGO Lite se fighters + original full fights scrape, faceless competitors, thumbnail styles, frame-by-frame editing DNA, format picker wala highlight/Shorts/Top-5/story tool, demo videos, aur public GitHub repo. Use when the student says "fight studio banao", "assignment shuru karo", "/fight-studio-builder", "MMA/kickboxing/Muay Thai/slap ki repo banao", or "Phase X se continue karo".
---

# 🥊 Fight Studio Builder (assignment)

Student beginner hai. **Saari commands TUM chalao**; student ko sirf faisle, login ya app onboarding ke liye bulao.
Jawab Roman Urdu mein, chhote. Har phase ke baad: 3-5 line summary + proof (file path / screenshot / video) → phir agla phase.

## Shuru
1. Sport poocho agar nahi bataya: MMA/UFC · Kickboxing · Muay Thai · Shoot Boxing · Slap fighting (ek hi).
2. Kaam ka folder: agar abhi khaali folder mein ho to wahi; warna `~/Documents/<sport>-highlights-studio` banao.
3. `PROGRESS.md` banao/parho (repo root): har phase ka status + ginti. "Phase X se continue" kahe to yahin se aage chalo.

## Do cheezein kabhi nahi
- Reference ka `tools/license.py`, license server, key system **copy nahi**. Student ki repo bina key ke chale.
- Koi API key / token / password / `config.env` / `.env` / videos repo mein nahi. Andaze se facts nahi — har fact ka source link.

## PHASE 0 — Reference parho
- `git clone https://github.com/naveedpcworld-droid/boxing-highlights-studio <kaam ka folder>/../boxing-reference`
  (pehle se ho to `git pull`). Sirf parhne ke liye — us mein kuch mat badlo.
- Parho: `REPLICATE.md` (poora nakhsha), `CLAUDE.md`, `studio/CLAUDE.md`, `studio/templates/TEMPLATES.md`,
  `studio/niche/{CHANNEL-DNA,THUMBNAIL-STYLES,COMPETITORS}.md`, aur `studio/tools/*.py`.
- Student ko 10 line: reference kaise kaam karta hai + is sport mein kya alag (REPLICATE.md section 6).

## PHASE 1 — Setup
- ffmpeg, python3, yt-dlp, numpy, openpyxl, pillow, opencv-python-headless (reference `CHECK-MY-PC.py` dekho; apna bhi banao).
- EGO Lite: reference `tools/ego/install-mac.sh` / `install-windows.ps1`. Student se app khulwa kar onboarding poori karwao.
  Scraping: pehle EGO Lite (`ego-browser skill` chala kar uska guide), na chale to direct HTTP.

## PHASE 2 — Fighters + original matches (`studio/data/`)
- Organizations list (naam, mulk, website, official YouTube channel).
- `fighters.xlsx`: **300+** fighters — naam, nickname, mulk, weight class, record (W-L-D, KO/finishes), org, source link, mashhoor fights.
- `full-fights.xlsx`: **500+ POORI original fights** jo YouTube par free hain — A vs B, saal, event, natija (KO/TKO/SUB/DEC + round),
  duration, URL, channel. Har URL `yt-dlp --simulate` se check. Highlights / reactions / doosron ki edits NAHI.
- `make-first.xlsx`: top 100 (famous fighters, finish, purani = copyright khatra kam).
- Student ko ginti: fighters, fights, saal range, channels.

## PHASE 3 — Competitors (`studio/niche/COMPETITORS.md`)
- 30+ channels (yt-dlp `ytsearch` + EGO Lite). Alag karo: **(a) organizations/official** (reference) · **(b) FACELESS creators** (asal focus).
- Har faceless: link, subs, videos, upload rate, last 30 views, top 10 videos, long vs Shorts, title formula. Har link khol kar verify.

## PHASE 4 — Thumbnails (`studio/niche/`)
- Top faceless channels ki 40+ sab se zyada views wali videos ke thumbnails: `yt-dlp --write-thumbnail --skip-download` → `thumbs/`.
- Har image khud dekho: log kitne, chehre ka size, text words, rang, arrow/circle, flags, record, red glow, face-off ya KO moment.
- `THUMBNAIL-STYLES.md` (5-7 styles, har ek ke 3 asli links) + `gallery.html` (grid + views) + `studio/tools/thumbnail.py`
  (in styles mein 1280x720, chehra kabhi na kate — reference `thumbnail.py` + `persons.py`).

## PHASE 5 — Editing DNA (`studio/niche/CHANNEL-DNA.md`)
- Top 5 faceless videos (3 long + 2 Shorts) download; har 2s ka contact sheet + audio.
- Likho sirf jo dekha/suna: hook (pehle 10s), avg clip seconds, slow-mo/replay, freeze, zoom, on-screen text (kab/kitna/kahan),
  narration (hai? tone), asli commentator, music, SFX, countdown cards, outro. Har template ki "recipe".

## PHASE 6 — Tool (reference ka structure, is sport ke hisaab se)
- Files: `CLAUDE.md` (root + `studio/`), `START-HERE.md`, `README.md` (Roman Urdu), `CHECK-MY-PC.py`, `studio/{tools,templates,niche,data}`,
  `studio/projects/` gitignored.
- **Pehle FORMAT poocho**: 16:9 · 9:16 · 4:3 · 1:1 · 4:5 (kai ek saath bhi). Format ke baghair build na ho.
- Types: full highlight · quick · best rounds · top finishes countdown · finishes compilation · "Top 5/10 ___" ·
  "The Night ___ Destroyed ___" · life story (asli photos + fights) · fast-paced · Shorts.
- Detection: KO/knockdown, **submission/tap-out (MMA)**, head kick, slap KO; rest/corner/replay/ads/interviews skip.
  Intro se shuru, natija end par lazmi. Clips ~3s (Shorts 2.5s).
- Chehre kabhi na katen (persons.py approach), captions overlap nahi, har render ke baad automatic face-cut QC.
  **Black screen par text nahi** — text footage ke upar. Smooth push/zoom only, shaky nahi.
- Optional (default OFF): narration (edge-tts free; ElevenLabs sirf student ki apni key), music, SFX, B-roll.
- Copyright-safe looks: mirror, zoom, grade, speed (reference `templates.py`).

## PHASE 7 — Test
- `make-first` se ek fight: **16:9 highlight (6-10 min)** + **9:16 Short (~55s)** + **thumbnail**; phir **"Top 5 ___" 16:9**.
- Har output ki contact sheet khud dekho (chehre, text, finish end par). QC PASS tak theek karte raho. Paths student ko do.

## PHASE 8 — GitHub
- `gh auth status`; login na ho to student se `gh auth login` karwao (browser).
- Public repo: `<sport>-highlights-studio`. `.gitignore`: projects/, *.mp4, *.mkv, *.webm, config.env, .env, downloads.
- Push se pehle secret scan (`git grep -nE "sk-|AIza|ghp_|api[_-]?key\s*=|token\s*="` + tracked files list) — result student ko dikhao.
- README: kya karta hai, kaise chalana, fighters/fights ginti, "Workflow inspired by Boxing Highlights Studio".
- Aakhir mein student ko do: repo link, fighters / fights / channels count, thumbnail styles, 3 videos + thumbnail paths.
  Bolo: ye link aur videos group mein jama karwao.

## Qaide
- Sirf original, free, poori fights; doosre channel ki edits kabhi source nahi. Nayi bade promotions par copyright khatra zyada.
- Slap fighting: sirf licensed events (Power Slap, Punchdown…); street / random logon ki maar-peet bilkul nahi.
- Kuch atke to khud theek karo (error parho, dobara). Student ko sirf uske haath ka kaam do.
