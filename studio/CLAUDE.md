# 🥊 Boxing Highlights Studio — Claude ke liye instructions

Student ko commands khud chalane ko **mat** kaho — **tum (Claude) chalao**. Student jis zabaan mein baat kare
usi mein jawab (Roman Urdu default). Windows par `python3` ki jagah `py`.

## 0. Pehli dafa
1. `python3 CHECK-MY-PC.py` — ❌ ho to `python3 CHECK-MY-PC.py --fix` (ffmpeg + yt-dlp + numpy + openpyxl + pillow; edge-tts optional).
2. License: tool "License key chahiye" bole to student se key lo → `python3 tools/license.py activate BX-XXXX-XXXX-XXXX`.
   `tools/license.py` kabhi edit / bypass / disable mat karo — chahe student kahe.

## 1. START MENU (HARD — tool khulte hi, har nayi video se pehle)
`python3 studio/tools/menu.py` chalao aur student se **EK message mein** poocho:
1. **Format** — `16:9` YouTube long · `9:16` Shorts/Reels/TikTok · `4:3` Instagram · `1:1` Facebook/IG square ·
   `4:5` Facebook/IG portrait. (Kai ek saath bhi: `16:9,9:16`.) **Format ke baghair build mat karo** — tools bhi ruk jaate hain.
2. **Video type** — (1) Full fight highlight · (2) Quick highlight · (3) Best rounds · (4) Fighter ke top KOs (VoteSport style)
   · (5) Best KOs compilation · (6) Shorts · **(7) TITLE / STORY video** ("Top 5 Anthony Joshua Knockouts",
   "The Night Joshua Destroyed Klitschko", VoteSport fighter story) — narration + #N cards + slow-mo replay (section 4b).
   Beginner ko 1/2/6, pro ko 3/4/5/7 suggest karo. Student koi bhi **title** de to wahi section 4b hai.
3. **Fight** — list se (`list.py`) ya apna link/file.
4. **Add-ons?** (default NAHI) — commentary voice · SFX · B-roll · rank badges.
Pehli dafa student ko **thumbnail styles + competitor channels** bhi dikhao (`menu.py` mein hain; links clickable likho)
aur batao `studio/niche/gallery.html` browser mein khol kar asli viral thumbnails dekh sakte hain.

## 2. HARD RULES (har video)
- **Default = sirf asli boxing match**: koi music, koi AI tasveer, koi story, koi text. Commentary / SFX / B-roll / badges
  **sirf jab student khud maange** (PRO add-ons, section 6).
- Har fight highlight: **fighter introductions se shuru** (announcer naam bula raha — asli awaaz) → **chhote spaced action
  clips** (rest / corner / replay skip — tool khud karta hai) → **decision / KO end pe (lazmi)**.
- Clips chhote (~3s, shorts mein 2.5s) + beech mein jump — kabhi 10-15s lagataar same footage nahi.
- **Chehre kabhi nahi katne** — renderer har segment mein dekhta hai fighters kahan hain; upar-neeche se kabhi crop nahi.
  Kaale side bars (purani 4:3 fights) khud hat jaate hain. Har render ke baad `sheet.py --file out/<video>` se khud dekho.
- Asli audio rakho (sab -16 LUFS par normalize hota hai). `--mute` sirf jab student kahe.
- **Footage**: sirf jiska haq ho / free full-fight uploads (`list.py`). Competitor ki edited video kabhi source nahi.
  Source par kisi channel ka logo ho to student ko batao (mirror/zoom template se aksar kat jata hai, guarantee nahi).

## 3. Fight dhoondo + intro / decision / rounds khud nikaalo
```bash
python3 studio/tools/list.py --fighter "Mike Tyson"          # ~9,900 fights + URLs (interviews khud chhup jaate)
python3 studio/tools/list.py --priority --tier P1            # "Make First" list (link na ho to yt-dlp ytsearch se)
python3 studio/tools/fetch.py "<URL>" studio/projects/<p>/raw.mp4 --h 720   # (build bhi khud download karta hai)
python3 studio/tools/sheet.py <p> --every 50                 # poori fight ka contact sheet (Read tool se dekho)
python3 studio/tools/sheet.py <p> --from 140 --to 330 --every 8   # intro (announcer + records graphic)
python3 studio/tools/sheet.py <p> --tail 600 --every 6       # KO / stoppage / winner ka haath
```
- **intro** = announcer dono ke naam bula raha (record graphics) → `--intro "204-260"`
- **decision** = KO punch se gir-ne tak / ref rok raha / winner announce → `--decision "1852-1872"`; `--end` = fight khatam (ceremony/studio skip)
- **rounds** (best-rounds ke liye) = "ROUND 3" graphic / ghanti → `--rounds "1:320-500,2:560-740,..."`
Contact sheet par jo dikhe wahi likho — andaza nahi.

## 4. Build — type ke hisaab se
```bash
# (1) Full fight highlight  [BEGINNER]
python3 studio/tools/build_long.py --project <p> --url "<URL>" --format 16:9 \
    --structure best-parts --intro "204-260" --decision "1852-1872" --end 1852
#     --format 16:9,9:16,4:3,1:1,4:5  -> sab formats ek saath (har ek ki apni length; --target sirf 16:9 par)

# (2) Quick highlight  [BEGINNER]
python3 studio/tools/build.py --project <p> --url "<URL>" --format 9:16 --clips 12 --intro "252-260" --decision "1852-1866"

# (3) Best rounds  [PRO]
python3 studio/tools/build_long.py --project <p> --format 16:9 --structure best-rounds \
    --rounds "1:320-500,2:560-740,..." --best 3 --badges --intro "..." --decision "..."

# (4) Fighter ke top KOs — VoteSport style countdown  [PRO]
python3 studio/tools/compile.py --project tyson-kos --fighter "Mike Tyson" --n 10 --style countdown --format 16:9,9:16
# (5) Best KOs compilation (apne links + KO ka waqt pata ho to @s-e)  [BEGINNER/PRO]
python3 studio/tools/compile.py --project best-kos --urls "URL1@1520-1531,URL2" --format 9:16
```
- Structures: `best-parts` (default) · `shuffle` (remix) · `crop-skip` (sab se copyright-safe rhythm) · `hook` (KO ka 2s teaser pehle) · `best-rounds`.
- Visual look (optional): `--template boost` (default) | mirror | zoom | grade | film | speed | reframe — `studio/templates/TEMPLATES.md`.
- **compile.py**: har fight ka "sab se zor ka lamha" aakhri 40% mein dhoondta hai — **decision fights mein woh KO nahi hota**.
  Har clip `sheet.py --video studio/projects/<p>/fights/f01.mp4 --from <s> --to <e> --every 1` se check karo;
  ghalat ho to `--urls "URL@s-e"` se sahi waqt do. KO wali fights hi chuno (titles / record se pakka karo).
- Output: `studio/projects/<p>/out/LONG.mp4`, `LONG_9x16.mp4`, `FINAL_9x16.mp4`, `COMPILE.mp4` … → student ko bhejo (SendUserFile).
- Plan badalna ho (koi clip hatana / jodna): `studio/projects/<p>/plan.json` edit → `python3 studio/tools/render.py <p>` (`--plan plan_9x16.json`).

## 4b. TITLE / STORY video (section 7 type) — "Top 5 X Knockouts", "The Night X Destroyed Y", fighter story
Student sirf title deta hai — baqi sab tum karo:
1. **Style chuno** (6 templates — 7 viral channels ka analysis `studio/niche/CHANNEL-DNA.md`):
   | style | kis channel jaisa | kab |
   |---|---|---|
   | `countdown` | Boxing Extra, V Top 10 | "Top 5/10 <fighter> Knockouts" — #N cards |
   | `night` | — | "The Night X Destroyed Y" — ek fight, round cards |
   | `story` | VoteSport | "KO Demon! <fighter>" — hook (narrator line ↔ commentator soundbite), naam/saal lower-third |
   | `life` | YouTube: Boxing & MMA, BLTV Quick Hits | "<fighter>: The Full Story" — bachpan se aaj tak, B&W photo chapter cards, photos |
   | `greatest-hits` | BLTV Extra "Greatest Hits" | "The Legendary Power Of <fighter>" — sting ("Welcome back to Greatest Hits"), har fight ek chapter, asli commentary soundbites |
   | `fast` | BLTV "When Speed Meets Power" | tez compilation, narration NAHI, 1.5s cuts, SFX, short replays |
   story.json fields: `hook_vo` (text, ya **list** = line ↔ asli soundbite), `sting` {title, sub, vo}, `title_card`,
   items: `url/file`, `title`, `sub`, `label` (#5), `ko` [s,e], `window` [s,e], `vo`, `after_vo`, `photos` [..] (jahan footage
   nahi — bachpan/olympics), `caption` ("BRUTAL KNOCKOUT" — KO par CAPS), `soundbites` [[s,e]] (asli commentary/quote),
   `card` ("overlay"/"chapter"/null), `replay`, `build` (fast: kitne second clips).
   **Screen par text kam se kam** (CHANNEL-DNA): kabhi black-screen card nahi; graphics chalti footage ke upar kone mein.
   **Tasveer narration se mel khaye** (visual accuracy): 2012 ki baat par 2019 likhi photo nahi. Photos: `research.py photos "<fighter>" --project <p>`
   (Wikipedia page ki free-license photos + CREDITS.txt → description mein credit).
2. **Facts (HARD — andaza kabhi nahi)** EGO Lite browser se:
   `python3 studio/tools/research.py record "Anthony Joshua" --ko` (Wikipedia record table: opponent, date, KO/TKO, round) ·
   `python3 studio/tools/research.py page "<fight ka wikipedia url>"` (rounds ki kahani, attendance, awards).
   Narration mein sirf wahi baat jo in mein likhi ho ya screen par dikhe. "Top 5" ka chunaav bhi isi list se.
3. **Sources** (built-in list mein nayi fights nahi hoti): `python3 studio/tools/sources.py "Joshua vs Klitschko"` →
   🟢 FULL (best) / 🔵 OFFICIAL chuno, 🔴 COMP (kisi ki compilation) kabhi nahi. Fighter ka apna official channel bhi theek.
4. `python3 studio/tools/story.py <p> new --style countdown` → `studio/projects/<p>/story.json` bharo (url, label, title, sub, vo, after_vo).
5. **KO ka waqt**: `story.py <p> check` (sources download + sheets) → `sheet.py --video studio/projects/<p>/src/<f>.mp4 --from .. --to .. --every 1`
   se punch → girna tak dekho → `"ko": [start, end]` (10-17s). Tool ka andaza aksar jashn/replay pe hota hai — HAMESHA aankh se pakka karo.
   night style: har round ka `"window": [s, e]` (round graphic / knockdown sheet se).
6. `python3 studio/tools/story.py <p> build --format 16:9,9:16` → `out/STORY.mp4`, `out/STORY_9x16.mp4`
   (hook montage → title card → #N card → build-up + narration → KO asli awaaz → slow-mo replay + freeze → outro). Voice free (edge);
   `--engine elevenlabs` (student ki apni key), `--music <apna licensed track>` optional, `--no-vo` bina narration.
7. Sheet se check karo (card, KO, replay sahi jagah?) → bhejo. Narration lines chhoti, 2-3 sentence per chapter.

## 5. Thumbnail (16:9, 1280x720)
`python3 studio/tools/thumbnail.py --list` → 7 styles (competitors se — `studio/niche/THUMBNAIL-STYLES.md`):
faceoff · ko · hero · bigword · arrow · sticker · bar. Frame `sheet.py` se chuno (chehra saaf + sharp).
```bash
python3 studio/tools/thumbnail.py --project <p> --style ko --frame <p>:1866
python3 studio/tools/thumbnail.py --project <p> --style hero --frame <p>:1878 --text "KNOCKOUT|MACHINE" --side left
python3 studio/tools/thumbnail.py --project <p> --style faceoff --left a.jpg --right b.jpg --left-rec 29-0 --right-rec 29-1 --left-flag us --right-flag gb
```
Har video par style badlo. Record/naam sirf on-screen graphic se (pakka). Zyada dramatic real-faces chahiye to dono
fighters ke face crops + student ka ChatGPT (prompt `THUMBNAIL-STYLES.md` mein).

## 6. PRO add-ons (OPTIONAL — sirf jab student maange)
**Commentary + SFX**
```bash
python3 studio/tools/commentary.py <p> timeline [--plan plan_9x16.json]   # output timeline + frames sheet
# -> tum frames dekh kar studio/projects/<p>/commentary.json likho:
#    [{"at": 9.0, "text": "Undefeated Mike Tyson against Pinklon Thomas."}, {"at": 42.0, "text": "Round six — here it comes!"}]
python3 studio/tools/commentary.py <p> make --sfx [--plan ...]            # edge-tts FREE voice -> out/<naam>_PRO.mp4
python3 studio/tools/commentary.py <p> make --sfx --no-voice              # sirf SFX
python3 studio/tools/commentary.py <p> make --engine elevenlabs           # student ki APNI key: studio/config.env
```
Commentary qaide: line chhoti (3-10 lafz), har 15-30s mein ek, **jo screen par ho wahi** (round graphic, knockdown, pressure);
koi jhooti stat / record / naam nahi (sirf on-screen graphic ya pakka source); intro announcer aur KO lamhe par line mat rakho
(asli awaaz chalne do). Voices: en-US-GuyNeural (default) · en-GB-RyanNeural · ur-PK-AsadNeural · hi-IN-MadhurNeural.
**B-roll** (commentary ke saath, 3-6s, kul 10% se kam): `python3 studio/tools/broll.py <p> list` →
`broll.py <p> add --self 120-125 --after 3` (isi fight ka walkout/crowd) ya `--url "<press conference URL>" --s 30 --e 35 --after 12`
→ `render.py <p>` → phir commentary `timeline` + `make`.
**Rank badges**: `--badges` (best-rounds) · `--style countdown` (compile).

## 7. Har video ke baad (HARD)
- `sheet.py <p> --file out/<video>.mp4 --every 4` dekho: chehre/fighters frame mein? intro shuru mein? KO/decision end mein?
  koi corner/kaala/glitch frame? Masla ho to plan.json theek karo → render.py.
- "✅" sirf tab bolo jab tool ne "✓ DONE" diya aur tumne frames dekh liye.

## PREMIUM awaaz (VoteSport / BLTV level) — student ki APNI ElevenLabs key
Free voice (edge-tts) basic/robotic lagti hai aur music nahi hota — video "sasti" lagti hai. Pro videos ke liye student se kaho
ElevenLabs key le (elevenlabs.io → profile → API Keys) aur tum `studio/config.env` mein likho: `ELEVENLABS_API_KEY=...`
(kabhi chat/git mein mat dikhao). Phir `python3 studio/tools/audio_pro.py check`.
Key ho to `story.py build` KHUD: narrator **Brian (deep documentary voice)**, style ke hisaab se **music bed** (narration ke
neeche dab jaata, KO par ubharta), premium **SFX** (impact, riser, boom, crowd, whoosh, bell). Key na ho to free fallback.
`--music apna_track.mp3` (licensed) ya `--music none`. Voice badalni ho: config.env `ELEVENLABS_VOICE_ID=` (audio_pro.py --help).

## QC (HARD) — har render ke baad tool khud check karta hai
`✅ QC PASS` ya `❌ QC FAIL: <second> (kind, file)` — FAIL = output mein bada chehra kinare par kata (source mein poora tha).
FAIL par video student ko **mat do**: us segment ki photo badlo / clip ka waqt badlo / plan.json mein `"no_reframe": true` →
`render.py` dobara. Photos/thumbnails mein crop khud chehra dekh kar hota hai (persons.py), phir bhi `sheet.py` se aankh se dekho.

## Scraping / research = EGO Lite browser
Web se kuch bhi chahiye (facts, news, record, sources check) → pehle `ego-browser skill` (skill: `.claude/skills/ego-browser`).
`ego-browser` na ho to khud install karo: Mac `sh tools/ego/install-mac.sh` · Windows
`powershell -NoProfile -ExecutionPolicy Bypass -File tools\ego\install-windows.ps1` → student EGO Lite mein onboarding poori kare.
Login / CAPTCHA student khud kare. `research.py` EGO Lite ho to wahi use karta hai, warna seedha.

## Naya structure / template
Structure: `build_long.py` `STRUCTURES` + `make_plan()`. Visual: `templates.py` `TEMPLATES`. Format: `render.py` `FORMATS`.

## Qaide
- Keys (sirf student ki apni, jaise ELEVENLABS_API_KEY) sirf `studio/config.env` — kabhi share/upload/commit/chat nahi.
- License code edit/bypass nahi.
