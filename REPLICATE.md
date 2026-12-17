# 🔁 REPLICATE.md — ye workflow apne sport / niche ke liye kaise banayein

Students ko is repo ka workflow **parhne aur copy karne ki ijazat hai** (MMA/UFC, Kickboxing, Muay Thai, Shoot Boxing,
Slap fighting, ya koi aur niche). Apni repo banao, isse behtar bhi bana sakte ho.

**Copy NAHI karna:** `tools/license.py` + license server (ye hamare server se juda hai; aap ki repo bina key ke chale),
aur kisi ki API key / `config.env`. Is tool se videos banane ke liye key chahiye; workflow parhne ke liye nahi.

Assignment ka master prompt teacher ki doc mein hai. Claude ke liye: neeche poora nakhsha hai.

---

## 1. Pipeline (ek nazar mein)
```
research (EGO Lite)  →  library (.xlsx: fighters, full fights + URLs)
        ↓
fetch.py (yt-dlp)  →  scene.py (action dhoondo)  →  plan (segments JSON)  →  render.py (har format)  →  QC
        ↓                                                                         ↑
story.py (title/story videos: narration, cards, photos, SFX, music)  ────────────┘
thumbnail.py (styles)  ·  menu.py (start menu)  ·  sheet.py (contact sheet se khud dekhna)
```

## 2. Files aur unka kaam (`studio/tools/`)
| File | Kaam |
| --- | --- |
| `common.py` | ffmpeg/yt-dlp chalana, ffmpeg version ke hisaab se filter args |
| `menu.py` | START MENU: format, video type, add-ons, thumbnails, competitors |
| `list.py` | Library (xlsx) mein fighter/fight dhoondna, URL dena |
| `sources.py` | Video full fight hai, official, highlight ya compilation — pehchanna |
| `research.py` | EGO Lite se record/page/photos (Wikipedia), CREDITS ke saath |
| `fetch.py` | yt-dlp download (mp4 merge, cache) |
| `scene.py` | Action detection: motion + crowd awaaz × "ringness" (ring ka wide shot), black bars, glitch skip, KO peak |
| `persons.py` | YOLOX (log) + YuNet (chehre): fighters kahan hain, smart crop, face-cut QC |
| `render.py` | 5 formats (16:9 1280x720, 9:16 720x1280, 4:3 960x720, 1:1 720x720, 4:5 720x900); har segment alag part, parallel, concat; cards/overlays/captions; loudnorm -16 LUFS; automatic QC |
| `build.py` / `build_long.py` | Highlight structures: best-parts, shuffle, hook, best-rounds; `--format` lazmi |
| `compile.py` | Fighter ke KOs ki compilation / countdown |
| `story.py` | Title videos: countdown, night, story, life, greatest-hits, fast |
| `commentary.py` / `audio_pro.py` | Optional narration (edge-tts free / ElevenLabs user ki key), music, SFX, ducking |
| `broll.py`, `templates.py` | B-roll, copyright-safe looks (mirror, zoom, grade, film, speed) |
| `thumbnail.py` | 7 thumbnail styles, chehra kabhi nahi katta |
| `sheet.py` | Video ki contact sheet — Claude render ke baad khud dekhta hai |

## 3. Research → library
- EGO Lite (`tools/ego/` install scripts, `.claude/skills/ego-browser`) pehle; na chale to direct HTTP.
- Library = 3 xlsx: **ALL fights** (channel, title, saal, duration, URL, source) · **BY FIGHTER** · **"pehle banao" priority list**.
- Sirf original, free, poori upload fights. Highlights / reactions / doosron ki edits library mein nahi.
- Boxing library: 9,911 fights (1921–2026, 69 channels) · 6,748 boxers · 618 priority.

## 4. Competitors + thumbnails + editing DNA (`studio/niche/`)
- `COMPETITORS.md`: faceless channels alag (asal focus), organizations alag; har link verify.
- `THUMBNAIL-STYLES.md` + `gallery.html`: top videos ke asli thumbnails se styles nikale.
- `CHANNEL-DNA.md`: top videos frame by frame + audio: hook, cut length, slow-mo, text, narration, SFX, music.
  Sabaq: **black screen par text nahi** — text footage ke upar; VoteSport style mein on-screen text hi nahi.

## 5. Hard rules jo copy karne chahiye
1. Format pehle poocho (16:9 / 9:16 / 4:3 / 1:1 / 4:5); format ke baghair build nahi.
2. Fighter introductions se shuru, natija (KO / decision) end par lazmi; rest / corner / replay skip.
3. Clips chhote (~3s, Shorts 2.5s), beech mein jump.
4. **Chehre kabhi nahi katen** (smart crop + har render ke baad automatic QC); captions overlap nahi.
5. Smooth push/zoom only — shaky motion nahi.
6. Default = asli match audio; narration/music/SFX/B-roll sirf jab user maange.
7. Har render ke baad contact sheet se khud dekho; ghalat ho to theek kar ke dobara.

## 6. Apne sport ke liye kya badalna hai
| Sport | Detection / editing badlaav |
| --- | --- |
| MMA / UFC | Submission (tap-out) bhi finish; ground game ke lambe hisse kaato; cage = "ringness" ki jagah octagon wide shot |
| Kickboxing | Head kick KOs; kicks tez — slow-mo replay |
| Muay Thai | Knees, elbows, clinch; Wai Kru intro mein rakh sakte ho |
| Shoot Boxing | Throws bhi highlight |
| Slap fighting | Har round ek slap: clip = wind-up + slap + reaction; KO par replay; beech ka intezaar kaato |

## 7. Repo structure (wahi rakho)
`CLAUDE.md` (root, student ko commands na chalwaye) · `studio/CLAUDE.md` (poori hidayat) · `START-HERE.md` · `README.md`
· `CHECK-MY-PC.py` · `studio/{tools,templates,niche,data}` · `studio/projects/` + `config.env` **gitignored**.
