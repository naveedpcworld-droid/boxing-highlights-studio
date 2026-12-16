# 🥊 Boxing Highlights Studio

Boxing fight ki poori video → **copyright-safe full highlight**. Tool fight download karta
hai, andar se **best action moments** khud dhoondta hai, chhote **spaced clips** (jump cuts,
non-continuous) kaat ke jodta hai — **rounds ke beech ka rest/dead-time poora skip**,
**fighter introductions** se shuru, aur **decision/result** end pe. Saath ek **real-face
thumbnail** (fight ke apne frames se).

> **Sirf highlights. Koi AI nahi, koi story nahi, koi music nahi, koi commentary/narration
> nahi, koi text overlay nahi.** Sirf asli boxing match.

---

## 📋 Fight lists (built-in)
Tool ke paas ready lists hain `studio/data/` mein — **list se fight choose karo** (ya apna link):

| List | Count | File |
|---|---|---|
| **ALL 1930-2026** | ~9,900 fights | `Boxing Full Fights ALL 1930-2026.xlsx` |
| **BY FIGHTER** | fighter-wise | `Boxing Full Fights BY FIGHTER.xlsx` |
| **Priority** | 618 ranked (P1 first) | `boxing-fights-list.xlsx` |

```bash
python3 studio/tools/list.py --fighter "Mike Tyson"       # kisi ek fighter ki saari
python3 studio/tools/list.py --priority --tier P1          # "Make First" shortlist
python3 studio/tools/list.py --search "Wilder" --year 2017
```
Har result ke saath YouTube URL hota hai — utha ke build me do.

---

## ⚙️ Setup (ek dafa — Claude khud karta hai)
Claude se kaho **"setup karo"** → `python3 CHECK-MY-PC.py --fix` chalega:
- ffmpeg (Mac `brew install ffmpeg` · Windows `winget install Gyan.FFmpeg`)
- `python3 -m pip install -U yt-dlp numpy openpyxl`

---

## 🎬 Highlight banana
Claude se kaho **"highlight banao"**. Woh poochega:
1. **Fight** — list se (`list.py`) ya apna YouTube link / local file
2. **Kitni** — ek, ek fighter ki saari, ya batch
3. **Structure template** (neeche) — Claude best suggest bhi karega
4. **Options** — flip? zoom? koi round hide?

**Full highlight (8 min+, action-only, rest skip):**
```bash
python3 studio/tools/build_long.py --project wilder --url "<URL>" \
    --structure best-parts --aspect 16:9 \
    --intro "150-196" --decision "1490-1499" --end 1345
```
- `--intro "s-e"` = fighter introductions (ring announcer naam bula raha) — **shuru**
- `--decision "s-e"` = KO stoppage / winner announcement — **end (lazmi)**
- `--end N` = is waqt ke baad kuch nahi (ceremony skip)

**Chhoti highlight (quick, N clips):** `studio/tools/build.py` (same idea, short).

Output: `studio/projects/<naam>/out/*.mp4` + `config_long.json`.

---

## 🧩 Structure templates (fight kaise kaata/arrange hoga)
Ye **structure** hai — editing look nahi. Har template mein **intro + decision lazmi**,
clips **short + spaced** (copyright-safe).

| `--structure` | Kya karta hai |
|---|---|
| **best-parts** | Har round ke best punch moments, chronological (round-wise) |
| **shuffle** | Wahi best parts, order aage-peeche (remix) |
| **crop-skip** | ~3s dikhao, ~4-5s skip, repeat (mechanical copyright rhythm) |
| **hook** | End ka 2s teaser pehle (hook), phir intro + poori fight |

### Visual options (upar se, optional) — `--template`
Structure choose karne ke baad: `mirror` (flip), `zoom`, `grade`, `film`, `speed`,
`reframe`, `boost`. Tafseel: [`studio/templates/TEMPLATES.md`](studio/templates/TEMPLATES.md).

---

## 🖼️ Thumbnail (real faces)
1. Fight ke apne frames se **dono fighters ke face crops** (ffmpeg).
2. ChatGPT pe dono upload → prompt: *"fighter A punching fighter B, B's face swollen +
   bloody, dono real faces, dramatic 16:9"*. → real faces wali thumbnail.
3. Kabhi **injured face** (soojа aankh, cut, blood) — high-CTR.

Example output `examples/` mein.

---

## ⚖️ Qaide (zaroori parho)
- **Sirf wahi footage jiska haq ho** (apni / licensed / ijazat wali).
- Ye short-spaced-clip + rest-skip + reorder **automated Content-ID match kam** karte hain —
  **lekin footage phir bhi copyrighted hai, ye use legal nahi bana dete.** Rights-holders
  (Top Rank, Matchroom, DAZN, PBC, networks) claim/strike karte hain.
- Asli audio keep rehti hai (visual-only se aadha bachaav). Pura chaho to audio badalna padega.
- License code edit / bypass nahi. Keys sirf `studio/config.env` — kabhi share/commit nahi.

> ⚠️ Ye tool editing ke liye hai. Doosron ki copyright footage bina haq ke upload karna
> tumhari zimmedari hai, tool ki nahi.
