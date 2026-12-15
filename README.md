# 🥊 Boxing Highlights Studio

Boxing fight ki poori video → **copyright-safe highlight**: tool video download karta hai,
andar se **best moments** (crowd roar / knockdown / KO) khud dhoondta hai, unke **3-3 second
clips** kaat ke jodta hai, aur upar se **visual editing templates** (mirror, zoom, speed,
color-grade, reframe) lagata hai taake automated copyright-match se bacha ja sake.
**16:9 (ya 9:16 Shorts)** output. **Koi music nahi, koi commentary nahi** — sirf asli fight.

## Setup (ek dafa — Claude khud karta hai)
1. Ye folder Claude Code mein kholo.
2. Claude se kaho: **"setup karo"** → woh `python3 CHECK-MY-PC.py --fix` chala kar jo missing hai install karega:
   - Mac: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg`
   - `python3 -m pip install -U yt-dlp numpy`
3. **License** (optional, bechne ke liye): `python3 tools/license.py activate BX-XXXX-XXXX-XXXX` — ek key = ek PC.

## Highlight banana
Claude se kaho: **"highlight banao"**. Woh poochega: fight (link ya local file), template, kitne clips, aspect.
Baqi sab Claude chalata hai:

```bash
# link se (poori video ka action hissa):
python3 studio/tools/build.py --project tyson \
    --url "https://youtu.be/XXXX" --section 27:00-36:00 \
    --template reframe --aspect 16:9 --clips 11 --clip-len 3

# local file se:
python3 studio/tools/build.py --project tyson --input fight.mkv --template mirror

# apne chune moments (seconds):
python3 studio/tools/build.py --project tyson --input fight.mkv --times 95,120,448,456,459
```

Output: `studio/projects/<naam>/out/FINAL.mp4` + `out/config.json`

## Kaise kaam karta hai
1. **fetch** (`studio/tools/fetch.py`) — yt-dlp se fight download (section de do to sirf wahi hissa).
2. **action** (`studio/tools/action.py`) — audio ki crowd-loudness (RMS) ke peaks = bade lamhe; top-N moments khud chunta hai. Ya `--times` se khud do.
3. **build** (`studio/tools/build.py`) — clips kaat ke jodta hai + template ka visual transform lagata hai + aspect fill (16:9 blurred side-fill).

## Templates (sirf visual editing — copyright dodge)
`studio/templates/TEMPLATES.md` mein tafseel. 6 ready:

| Template | Kya karta hai |
|---|---|
| **mirror** | Horizontal flip + halka zoom (visual fingerprint sabse zyada todta) |
| **zoom** | Punch-in zoom + edge crop (ticker/channel-logo bhi gayab) |
| **grade** | Color shift (teal-orange) + grain + vignette |
| **film** | Vintage look + grain + vignette |
| **speed** | Halka global speed-up + flash cuts (retiming) |
| **reframe** | Mirror + zoom + rotate + crop + grade — **sab mila ke, sabse strong** |

Apna template banana: `studio/templates/TEMPLATES.md` (ya `templates.py` ka `TEMPLATES` dict).

## Qaide (zaroori parho)
- **Sirf wahi footage jiska tumhe haq hai** (apni, licensed, ya jahan tumhein ijazat ho).
- Ye visual edits automated **Content-ID match kam** karte hain — **lekin footage phir bhi copyrighted hai, ye use legal nahi bana dete.** Boxing rights-holders (Top Rank, Matchroom, DAZN, PBC, networks) claim/strike karte hain.
- Sabse bada copyright trigger **audio** hota hai (commentary/crowd/music). Ye tool asli audio keep karta hai (tumhari pasand) — matlab visual-only se **aadha** bachaav hota hai. Pura chaho to audio mute/replace karna padega.
- License code edit / bypass nahi hota.

> ⚠️ Ye tool editing ke liye hai. Doosron ki copyright footage ko bina haq ke upload karna tumhari zimmedari hai, tool ki nahi.
