# 🥊 Boxing Highlights Studio

Boxing fight ki poori video → **copyright-safe highlight**, kisi bhi platform ke format mein.
Tool fight download karta hai, andar se **best action** khud dhoondta hai (rounds ka rest, corner, replays,
tape-glitch khud skip), chhote **spaced clips** jodta hai — **fighter introductions** se shuru, **KO / decision** end pe.
Saath **thumbnail** (7 viral styles) aur **competitor channels** ki verified list.

> Default: **sirf asli boxing match** — koi music, AI, story, text nahi.
> Commentary voice / SFX / B-roll / rank badges = **optional PRO add-ons** (sirf jab tum maango).

## 🚀 Shuru kaise karein (3 qadam)
1. **Repo lo** — GitHub link: https://github.com/naveedpcworld-droid/boxing-highlights-studio
   - Green **Code** button → **Download ZIP** → unzip, **ya** terminal: `git clone https://github.com/naveedpcworld-droid/boxing-highlights-studio.git`
   - Tool **isi repo ke andar** hai — alag kuch download/install nahi karna.
2. **Claude Code** mein ye folder kholo → likho **`setup karo`** (ffmpeg wagaira Claude khud install karta hai).
3. **Key**: https://boxing-studio-license.naveedpcworld.workers.dev/get par course wali email → `BX-` key →
   Claude ko likho **`meri license key ye hai: BX-XXXX-XXXX-XXXX`** → phir **`highlight banao`**.

---

## 📐 Formats (tool shuru mein poochta hai)
| Format | Kahan | Length (default) |
|---|---|---|
| **16:9** | YouTube long video | ~6-10 min |
| **9:16** | YouTube Shorts / Reels / TikTok | ~55s |
| **4:3** | Instagram | ~90s |
| **1:1** | Facebook / Instagram square | ~2 min |
| **4:5** | Facebook / Instagram portrait feed | ~2 min |

Har format mein **fighters frame ke andar** rehte hain (tool har clip mein dekhta hai fighters kahan hain;
upar-neeche se kabhi crop nahi, purani fights ke kaale side-bars khud hat jaate hain). Ek command mein kai formats:
`--format 16:9,9:16,4:5`.

## 🎬 Video types
| Type | Level | Kya |
|---|---|---|
| Full fight highlight | Beginner | intro + har round ka best action + KO/decision |
| Quick highlight | Beginner | 10-15 best clips |
| Best rounds | Pro | sirf sab se zabardast 2-4 rounds (+ "ROUND 7" badge) |
| Fighter ke top KOs | Pro | VoteSport style — ek fighter ki kai fights, countdown #10 → #1 |
| Best KOs compilation | Beginner/Pro | alag fights ke KOs ek video mein |
| Shorts / Reels | Beginner | upar wala koi bhi, `9:16` mein |
| **Top N countdown** | Pro | "Top 5 Anthony Joshua Knockouts" — #5…#1 cards, narration, KO + slow-mo replay |
| **The Night X destroyed Y** | Pro | ek fight ki kahani, round cards, narration |
| **Fighter story** (VoteSport) | Pro | cold open: narrator line ↔ commentator soundbite, chronological KOs |
| **Life story** (YouTube Boxing / BLTV) | Pro | bachpan se aaj tak — B&W chapter cards, free-license photos, CAPS hype captions |
| **Greatest Hits** (BLTV) | Pro | "The Legendary Power Of X" — sting + har fight ek chapter + asli commentary soundbites |
| **Fast-paced compilation** | Beginner | "When Speed Meets Power" — narration nahi, tez cuts, SFX, replays |

Ye templates 7 viral channels ke frame-by-frame + audio analysis se bane hain: `studio/niche/CHANNEL-DNA.md`.

## ➕ Optional PRO add-ons
- **Commentary** — round-by-round chhoti lines (jo screen par ho wahi), **free voice** (edge-tts, koi key nahi) ya apni ElevenLabs key.
  Asli awaaz line ke dauran halki (ducking).
- **SFX** — bell / whoosh / impact, tool khud banata hai (koi download, koi copyright nahi).
- **B-roll** — walkout / crowd / press conference 3-6s, commentary ke neeche.

## 🔎 Research / scraping — EGO Lite browser
Facts (fighter ka record, KO round, tareekh), fight ki kahani aur YouTube sources Claude **EGO Lite browser** se nikalta hai
(`research.py`, `sources.py`). EGO Lite nahi hai to Claude khud install karta hai (`tools/ego/`). Narration mein koi andaza nahi.

## 🖼️ Thumbnails — 7 styles (competitors se)
`faceoff` (flags + record) · `ko` (asli knockdown) · `hero` (VoteSport) · `bigword` · `arrow` · `sticker` ("BEST KNOCKOUTS!!!") · `bar` (DAZN style).
Asli viral misaalein: `studio/niche/gallery.html` · tafseel `studio/niche/THUMBNAIL-STYLES.md`.

## 📺 Competitor channels
Verified list + title formulas: `studio/niche/COMPETITORS.md` (VoteSport, Timeless Boxing, Boxing Extra, The Boxing Round Up …).

## 📋 Fight lists (built-in, `studio/data/`)
| List | Count |
|---|---|
| ALL 1930-2026 | ~9,900 fights + YouTube links |
| BY FIGHTER | fighter-wise |
| Priority | 618 ranked (P1 = "Make First") |

---

## ⚙️ Setup — Claude se kaho **"setup karo"**
`python3 CHECK-MY-PC.py --fix` → ffmpeg + yt-dlp + numpy + openpyxl + pillow (+ edge-tts optional).

## ▶️ Chalana — Claude se kaho **"highlight banao"**
Claude format, video type, fight aur add-ons poochega — phir sab khud chalata hai. Commands: `studio/CLAUDE.md`.

## ⚖️ Qaide (zaroori parho)
- **Sirf wahi footage jiska haq ho** (apni / licensed / ijazat wali / free uploads).
- Short-spaced-clips + rest-skip + reorder **automated Content-ID match kam** karte hain —
  **lekin footage phir bhi copyrighted hai, ye use legal nahi bana dete.** Rights-holders (Top Rank, Matchroom, DAZN, PBC,
  networks) claim/strike karte hain. Nayi fights sab se zyada khatarnak, purani classic fights kam.
- Competitor channel ki edited video kabhi source nahi.
- License code edit / bypass nahi. Apni keys sirf `studio/config.env` — kabhi share/commit nahi.

> ⚠️ Ye tool editing ke liye hai. Doosron ki copyright footage bina haq ke upload karna tumhari zimmedari hai, tool ki nahi.

## 🔁 Apna sport / niche banana hai?
Is repo ka workflow parhna aur copy karna students ke liye **allowed** hai (MMA, kickboxing, Muay Thai, slap fighting…). Poora nakhsha: [REPLICATE.md](REPLICATE.md). License key system aur keys copy nahi karni.
