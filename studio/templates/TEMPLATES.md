# 🥊 Templates

Do tarah ke "templates" hain:

1. **Structure templates** — fight ko **kaise kaata/arrange** kiya jaye (`build_long.py --structure`).
2. **Visual options** — upar se halka look/transform (`--template`), copyright-match todne ke liye.

Har highlight mein, har structure ke saath: **fighter introductions se shuru → short spaced
action clips (rest/dead-time skip) → decision/result end pe (lazmi)**. Koi music / commentary
/ text / AI nahi.

---

## 1) Structure templates — `--structure`

| Structure | Kya karta hai | Kab |
|---|---|---|
| **best-parts** | Har round ke best punch moments, chronological (round-wise) | Default; saaf full highlight |
| **shuffle** | Wahi best parts, order aage-peeche (remix) | Variety / re-upload |
| **crop-skip** | ~3s show, ~4-5s skip, repeat (mechanical rhythm) | Zyada copyright-safe |
| **hook** | End ka 2s teaser pehle, phir intro + poori fight | Retention / hook |
| **best-rounds** | Sirf sab se zabardast 2-4 rounds (`--rounds "1:320-500,..."` `--best 3`, `--badges` = "ROUND 7") | Pro, lambi fights |

```bash
python3 studio/tools/build_long.py --project <naam> --url "<URL>" \
    --structure best-parts --intro "150-196" --decision "1490-1499" --format 16:9
```

**Clip controls:** `--clip-len` (har clip kitne second, default 3), `--gap` (do clips ke beech
kam se kam itna JUMP — continuous na ho), `--target` (approx total action seconds),
`--end` (is waqt ke baad kuch nahi).

---

**Formats** (`--format`, lazmi): 16:9 · 9:16 · 4:3 · 1:1 · 4:5 — zoom/crop har format mein fighters ko dekh kar hota hai
(action kabhi nahi katta; zarurat ho to zoom khud kam ho jata hai).

## 2) Visual options — `--template` (optional)

Sab **sirf visual editing** — asli fight audio keep.

| Template | Transforms |
|---|---|
| **mirror** | hflip + zoom 1.1 |
| **zoom** | zoom 1.28 + edge crop + contrast + vignette |
| **grade** | zoom 1.06 + teal-orange + grain + vignette |
| **film** | zoom 1.08 + vintage + grain + vignette |
| **speed** | zoom 1.12 + global speed 1.12x + contrast |
| **reframe** | hflip + zoom 1.22 + rotate 2° + crop + contrast + grain + vignette |
| **boost** | zoom 1.08 + punch grade (contrast/sat/sharpen) — halka, natural |

Naya visual template `studio/tools/templates.py` ke `TEMPLATES` dict mein daalo:
```python
"my-look": dict(desc="...", flip=True, zoom=1.15, rotate=1,
                grade="teal-orange", grain=True, vignette=True, speed=1.0),
```

---

## Claude kya suggest kare
- Purani / low-quality fight → `best-parts` + light `boost` (zyada transform artefact laata).
- Re-upload / copyright heavy → `crop-skip` ya `shuffle` + `reframe`/`mirror`.
- Hook/retention chahiye → `hook`.
- Shorts (9:16) → `--format 9:16` (clip 2.5s + ~55s khud).

## Honest note
Transforms + short spaced clips + rest-skip match **kam** karte hain — footage phir bhi
copyrighted hai. Sabse bada trigger **audio** (ye tool asli audio keep karta hai), isliye
visual-only se **aadha** bachaav.
