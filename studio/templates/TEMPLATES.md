# 🥊 Editing Templates

Sab **sirf visual editing** hain — koi music, koi commentary, koi text. Asli fight audio
keep rehti hai. Maqsad: automated **copyright-match (Content-ID)** kam karna.

| Template | Transforms | Dodge |
|---|---|---|
| **mirror** | hflip + zoom 1.1 | 🔴 mirror = visual fingerprint sabse zyada todta |
| **zoom** | zoom 1.28 + edge crop + contrast + vignette | 🟠 frame change + ticker/logo gayab |
| **grade** | zoom 1.06 + teal-orange + grain + vignette | 🟡 rang/pixels badalte |
| **film** | zoom 1.08 + vintage + grain + vignette | 🟡 era alag, strong grade |
| **speed** | zoom 1.12 + global speed 1.12x + contrast | 🟠 retiming se match kamzor |
| **reframe** | hflip + zoom 1.22 + rotate 2° + crop + contrast + grain + vignette | 🔴 sab mila ke sabse strong |

## Istemaal
```bash
python3 studio/tools/build.py --project <naam> --input fight.mkv --template reframe --aspect 16:9
```

## Naya template banana
`studio/tools/templates.py` ke `TEMPLATES` dict mein entry daalo:
```python
"my-look": dict(
    desc="...",
    flip=True, zoom=1.15, rotate=1, grade="teal-orange",
    grain=True, vignette=True, speed=1.0, cut="hard"),
```
Keys: `flip` (mirror), `zoom` (>1 punch-in+crop), `rotate` (°), `grade`
(contrast|teal-orange|bw|vintage|None), `grain`, `vignette`, `speed` (>1 tez).

## Honest note
Ye transforms match **kam** karte hain — footage phir bhi copyrighted hai. Sabse bada
trigger **audio** hota hai (ye tool asli audio keep karta hai), isliye visual-only se
**aadha** bachaav. Chhote clips + reorder + 2-3 transforms stack karna sabse asar-dar.
