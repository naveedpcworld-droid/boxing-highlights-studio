# Updates

## v1.4 (2026-12-16) — "premium pass" + chehra kabhi na kate
- **Face-safe crop**: photos, chapter cards, thumbnails — pehle chehra detect (YuNet), crop chehre ko poora andar rakhta hai;
  na ho sake to poori tasveer blur bg par. Koi chehra beech se nahi katega.
- **Automatic QC** har render ke baad: bada chehra kinare par kata to ❌ FAIL + second (`*.qc.json`).
- **Premium audio** (ElevenLabs, student ki apni key): Brian documentary narrator, style-wise music bed (ducking), SFX pack
  (impact, riser, boom, crowd, whoosh, bell). `audio_pro.py`.
- **Naya design**: Anton / Bebas Neue / Oswald fonts (OFL, repo mein), cinematic cards (vignette, laal accent), documentary
  chapter cards, modern lower-thirds, text fade in/out, card par dip-to-black.

## v1.3 (2026-12-16)
- 7 viral videos (BLTV Extra, YouTube: Boxing & MMA, VoteSport, Ali Way) frame-by-frame + audio analysis -> `studio/niche/CHANNEL-DNA.md`.
- Naye story templates: `life` (poori zindagi, B&W chapter cards, photos, CAPS captions), `greatest-hits` (BLTV sting + soundbites),
  `fast` (tez compilation, narration nahi). `story` cold open ab narrator line ↔ commentator soundbite.
- `research.py photos` — fighter ke Wikipedia page ki free-license photos + CREDITS; photo chapters (aahista zoom, koi shake nahi).
- Vertical (9:16 / 4:5 / 1:1): **fighter detector** (YOLOX) — crop hamesha dono fighters ko andar rakhta hai, crowd ignore;
  pehli dafa 36 MB model khud download (opencv-python-headless chahiye; na ho to purana tareeqa).

## v1.2 (2026-12-16)
- **Title / story videos** (`story.py`): "Top 5 <fighter> Knockouts" (countdown), "The Night X Destroyed Y" (ek fight,
  round-by-round), VoteSport-style fighter story. Hook montage, title card, #N cards, naam/saal lower-third, narration
  (free edge-tts ya apni ElevenLabs key) fights ke upar, KO par asli awaaz, slow-mo zoom replay + freeze, outro. Sab formats.
- **EGO Lite browser** scraping: `research.py` (Wikipedia record table / kisi bhi page ka text), installers `tools/ego/`,
  Claude skill `.claude/skills/ego-browser`. `sources.py`: kisi bhi fight ka YouTube source (FULL / OFFICIAL / COMP flag).
- Renderer: cards, lower-thirds (vertical mein blur patti mein — fighters par nahi), slow-motion, freeze-frame, replay zoom.

## v1.1 (2026-12-16)
**Naya**
- Format picker: 16:9 · 9:16 · 4:3 · 1:1 · 4:5 (kai ek saath `--format 16:9,9:16`); har format ki apni length.
- Smart reframe: fighters har clip mein dekh kar crop — chehre/sar kabhi nahi katte; kaale side bars khud hatte hain.
- Naye types: `best-rounds` (+ ROUND badge), `compile.py` (fighter ke top KOs / KOs compilation, countdown #10→#1).
- Optional PRO: `commentary.py` (free edge-tts ya apni ElevenLabs key + ducking), SFX (bell/whoosh/impact), `broll.py`.
- Thumbnails: 7 styles (faceoff, ko, hero, bigword, arrow, sticker, bar) + asli mulk ke flags.
- `studio/niche/`: verified competitor channels, title formulas, thumbnail styles, gallery.html.
- `menu.py` start menu, `sheet.py` contact sheets (intro/KO/rounds dhoondna + QC), `render.py` plan se dobara render.
- License: BX- key client (server live hone par).

**Fix**
- Download `raw.mp4.mkv` ban jata tha → build fail. Ab hamesha `raw.mp4`; dobara build par dobara download nahi.
- Action finder corner/rest close-ups (trainer, sponge, bucket) utha raha tha → ab ring-shot detection se skip.
- Tape static / replay flash frames skip.
- Awaaz bahut halki (-34 dB) → -16 LUFS normalize.
- Render 5x tez (sirf zaroori hissa decode, parallel).
- 4:3 fights 16:9 mein stretch/kaale bars → ab sahi fit.
- `speed` template ki flash cuts kaam nahi karti thi; long mode mein speed lagti hi nahi thi → theek.
- Thumbnail: UK/Puerto Rico par US flag ban jata tha → asli flag. Pillow setup mein missing tha.
- Setup: Mac Homebrew Python par pip "externally-managed" error → khud handle.
- Fight list: 53% rows mein saal khaali (ab title se), interviews/press-conference chhupaye, Priority list ke links.
- yt-dlp PATH par na ho (Windows) to `python -m yt_dlp`.

## v1.0
- Pehla release. download → action-find (crowd loudness) → clip cut → visual template edit → 16:9/9:16 output.
- 6 editing templates: mirror, zoom, grade, film, speed, reframe.
- Auto action-finder (audio RMS peaks) + manual `--times`.
- Blurred side-fill 16:9 (aur 9:16 Shorts).
- Asli fight audio keep; koi music/commentary nahi.
