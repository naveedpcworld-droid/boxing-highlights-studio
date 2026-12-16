#!/usr/bin/env python3
"""templates.py — editing templates (copyright se bachne ke liye visual transforms).

Har template sirf VISUAL editing hai — koi music, koi commentary, koi text.
Asli fight audio jyon ka tyon rehta hai (keep). build.py in ko ffmpeg filter
mein badalta hai.

Keys:
  flip    : horizontal mirror (sabse strong visual dodge)
  zoom    : >1.0 = punch-in (edges crop -> ticker/logo bhi hat jaata)
  rotate  : halka tilt (degrees)
  grade   : contrast | teal-orange | bw | vintage | None
  grain   : film grain overlay
  vignette: kinaare halke kaale
  speed   : 1.0 = normal; >1 global tez (fingerprint todta; 2nd pass)
  cut     : hard | flash
"""

# ---- grade presets (ffmpeg filter snippets) ----
GRADES = {
    "contrast":    "eq=contrast=1.14:saturation=1.06:brightness=0.01",
    "teal-orange": "colorbalance=rs=.05:gs=-.02:bs=-.06:rm=.03:bm=-.03:rh=.06:bh=-.09,eq=contrast=1.1:saturation=1.12",
    "bw":          "hue=s=0,eq=contrast=1.18:brightness=0.02",
    "vintage":     "colorbalance=rm=.06:gm=.02:bm=-.06:rh=.04:bh=-.05,eq=contrast=1.06:saturation=0.82:brightness=0.02,curves=all='0/0.05 1/0.95'",
    "punch":       "eq=contrast=1.12:saturation=1.3:brightness=0.01,unsharp=5:5:0.9:5:5:0.0",
}

TEMPLATES = {
    "mirror": dict(
        desc="Horizontal mirror + halka zoom — visual fingerprint sabse zyada todta hai.",
        flip=True, zoom=1.10, rotate=0, grade=None, grain=False, vignette=False,
        speed=1.0, cut="hard"),

    "zoom": dict(
        desc="Punch-in zoom + edge crop — frame change + ticker/channel-logo gayab.",
        flip=False, zoom=1.28, rotate=0, grade="contrast", grain=False, vignette=True,
        speed=1.0, cut="hard"),

    "grade": dict(
        desc="Color shift + grain + vignette — pixels/rang badal jaate hain.",
        flip=False, zoom=1.06, rotate=0, grade="teal-orange", grain=True, vignette=True,
        speed=1.0, cut="hard"),

    "film": dict(
        desc="Vintage B/W-ish film look + grain + vignette — era alag, strong grade.",
        flip=False, zoom=1.08, rotate=0, grade="vintage", grain=True, vignette=True,
        speed=1.0, cut="hard"),

    "speed": dict(
        desc="Halka global speed-up + flash cuts — retiming se match kamzor.",
        flip=False, zoom=1.12, rotate=0, grade="contrast", grain=False, vignette=False,
        speed=1.12, cut="flash"),

    "reframe": dict(
        desc="Mirror + zoom + halka rotate + crop + grade — sab mila ke, sabse strong.",
        flip=True, zoom=1.22, rotate=2, grade="contrast", grain=True, vignette=True,
        speed=1.0, cut="hard"),

    "boost": dict(
        desc="Sharp + punchy rang (saturation/contrast) + halka zoom — motion highlight look, lambi reel ke liye.",
        flip=False, zoom=1.08, rotate=0, grade="punch", grain=False, vignette=False,
        speed=1.0, cut="hard"),
}

DEFAULT = "reframe"


def core_vf(p):
    """select,setpts ke BAAD lagne wale transform filters (source-scale par)."""
    f = []
    if p.get("flip"):
        f.append("hflip")
    rot = float(p.get("rotate", 0) or 0)
    if rot:
        # rotate, phir corners chhupane ke liye thoda extra zoom neeche hota hai
        f.append(f"rotate={rot}*PI/180:ow=iw:oh=ih")
    z = float(p.get("zoom", 1.0) or 1.0)
    if rot and z < 1.18:
        z = 1.18                                   # rotate ke black corners dhakne ke liye
    if z > 1.001:
        f.append(f"scale=ceil(iw*{z}/2)*2:ceil(ih*{z}/2)*2,crop=iw/{z}:ih/{z}")
    if p.get("grade"):
        f.append(GRADES[p["grade"]])
    if p.get("grain"):
        f.append("noise=alls=8:allf=t")
    if p.get("vignette"):
        f.append("vignette=PI/5")
    return ",".join(f)


def look_vf(p):
    """Sirf rang/grain/vignette (crop/zoom/flip render.py khud fighters dekh ke karta hai)."""
    f = []
    if p.get("grade"):
        f.append(GRADES[p["grade"]])
    if p.get("grain"):
        f.append("noise=alls=8:allf=t")
    if p.get("vignette"):
        f.append("vignette=PI/5")
    return ",".join(f)


if __name__ == "__main__":
    for k, v in TEMPLATES.items():
        print(f"  {k:9} — {v['desc']}")
