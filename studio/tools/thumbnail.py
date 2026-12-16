#!/usr/bin/env python3
"""thumbnail.py — "FACE-OFF" boxing thumbnail (X vs Y + records + flags).

  python3 studio/tools/thumbnail.py --project tyson \
      --left left.jpg --right right.jpg \
      --left-rec 24-1 --right-rec 16-2 \
      --left-flag us --right-flag us --out thumb.jpg

Layout: blue arena bg + do fighters face-off + seene pe flag + neeche bada
record (wins WHITE, loss RED) + beech mein white ring-post. 1280x720.
Flags: 2-letter code (built-in: us, mx, gb, pr, ...) ya apni flag image ka path.
"""
import argparse, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import col, project_dir, ensure, STUDIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1280, 720

# chhoti built-in flags (stripes/blocks). apni image chahiye to path do.
FLAGS = {
    "us": ("stripes", [(0.40, 0.10, 0.11)], "usa"),
    "mx": ("vbars", [(0, 104, 71), (255, 255, 255), (206, 17, 38)]),
    "gb": ("uk", None),
    "pr": ("pr", None),
    "ca": ("vbars", [(255, 0, 0), (255, 255, 255), (255, 0, 0)]),
    "ph": ("vbars", [(0, 56, 168), (255, 255, 255), (206, 17, 38)]),
}


def _font(size, bold=True):
    cands = [os.path.join(STUDIO, "templates", "fonts", "Anton-Regular.ttf"),"/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "/System/Library/Fonts/Supplemental/Impact.ttf",
             "/Library/Fonts/Arial Bold.ttf",
             "C:/Windows/Fonts/ariblk.ttf", "C:/Windows/Fonts/impact.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def arena_bg():
    """Neela arena: gradient + light beams + crowd + vignette."""
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    # vertical electric-blue gradient (upar bright blue, neeche gehra)
    top = np.array([30, 96, 210]); bot = np.array([6, 20, 66])
    img = (top * (1 - y) + bot * y)
    img = np.repeat(img[:, :, None] if img.ndim == 2 else img[:, :, :], 1, axis=1) if img.ndim == 2 else img
    base = np.zeros((H, W, 3))
    for i in range(3):
        base[:, :, i] = top[i] * (1 - y[:, 0])[:, None] + bot[i] * y[:, 0][:, None]
    # center glow
    cx, cy = 0.5, 0.33
    d = np.sqrt((x - cx) ** 2 + ((y - cy) * 1.4) ** 2)
    glow = np.clip(1 - d / 0.85, 0, 1)[:, :] ** 2
    for i, add in enumerate((55, 110, 190)):
        base[:, :, i] += glow * add
    im = Image.fromarray(np.clip(base, 0, 255).astype("uint8"))
    dr = ImageDraw.Draw(im, "RGBA")
    # light beams from top
    import random
    random.seed(7)
    for bx in np.linspace(0.08, 0.92, 9):
        col_ = (150, 195, 255, random.randint(28, 60))
        tipx = int(bx * W)
        dr.polygon([(tipx, 0), (tipx - 70, int(H * 0.62)), (tipx + 70, int(H * 0.62))], fill=col_)
    # crowd dots (neeche)
    for _ in range(1400):
        px = random.randint(0, W); py = random.randint(int(H * 0.30), int(H * 0.72))
        b = random.randint(45, 140)
        dr.ellipse([px, py, px + 2, py + 2], fill=(b, b + 25, b + 60, 170))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    v = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = np.clip(1 - (v - 0.6) * 0.9, 0.25, 1)
    arr = np.asarray(im).astype(float) * vig[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))


def _fade_mask(w, h, side):
    """fighter ke edges ko bg mein fade karne wala alpha mask."""
    xx, yy = np.mgrid[0:h, 0:w]
    fx = xx  # dummy
    # horizontal: outer edge (left img ki left side / right img ki right side) fade
    gx = np.linspace(0, 1, w)
    if side == "left":
        hmask = np.clip((1 - np.abs(gx - 0.62) * 1.5), 0, 1)
    else:
        hmask = np.clip((1 - np.abs(gx - 0.38) * 1.5), 0, 1)
    gy = np.linspace(0, 1, h)
    vmask = np.clip(np.minimum(gy / 0.12, (1 - gy) / 0.10 + 0.4), 0, 1)
    m = (hmask[None, :] * vmask[:, None])
    m = np.clip(m * 1.35, 0, 1)
    return Image.fromarray((m * 255).astype("uint8"))


def place_fighter(bg, photo, side):
    from PIL import ImageOps
    im = Image.open(photo).convert("RGB")
    tw, th = int(W * 0.50), int(H * 0.96)
    im = ImageOps.fit(im, (tw, th), method=Image.LANCZOS)
    # halka contrast/sat boost
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.12)
    mask = _fade_mask(tw, th, side).filter(ImageFilter.GaussianBlur(6))
    x = 0 if side == "left" else W - tw
    bg.paste(im, (x, H - th), mask)
    return bg


def ring_post(im):
    dr = ImageDraw.Draw(im, "RGBA")
    pw = 54
    x0 = W // 2 - pw // 2
    for i in range(pw):  # subtle shading
        c = 235 - int(abs(i - pw / 2) / (pw / 2) * 70)
        dr.line([(x0 + i, int(H * 0.10)), (x0 + i, H)], fill=(c, c, c, 255))
    dr.rounded_rectangle([x0 - 6, int(H * 0.08), x0 + pw + 6, int(H * 0.14)], radius=10, fill=(245, 245, 245, 255))
    return im


def _flag_file(code):
    """Kisi bhi mulk ka asli flag (2-letter code: us, gb, mx, ph, pr, jp, gh, ua ...) — flagcdn.com se, cache."""
    code = (code or "").lower().strip()
    if not code or len(code) != 2 or not code.isalpha():
        return None
    d = ensure(os.path.join(STUDIO, "templates", ".flags"))
    p = os.path.join(d, f"{code}.png")
    if not os.path.exists(p):
        try:
            import urllib.request
            req = urllib.request.Request(f"https://flagcdn.com/w320/{code}.png", headers={"user-agent": "boxing-studio/1"})
            data = urllib.request.urlopen(req, timeout=20).read()
            open(p, "wb").write(data)
        except Exception:
            return None
    return p


def draw_flag(im, cx, cy, code):
    fw, fh = 150, 95
    x0, y0 = int(cx - fw / 2), int(cy - fh / 2)
    if code and not os.path.exists(code):
        code = _flag_file(code) or code
    if code and os.path.exists(code):
        fl = Image.open(code).convert("RGB").resize((fw, fh))
        im.paste(fl, (x0, y0))
    else:
        fl = Image.new("RGB", (fw, fh), (255, 255, 255))
        d = ImageDraw.Draw(fl)
        spec = FLAGS.get((code or "us").lower())
        if code == "us" or (spec and spec[0] == "stripes"):
            for i in range(13):
                d.rectangle([0, i * fh // 13, fw, (i + 1) * fh // 13], fill=(179, 25, 66) if i % 2 == 0 else (255, 255, 255))
            d.rectangle([0, 0, int(fw * 0.42), int(fh * 0.54)], fill=(10, 49, 97))
            for r in range(4):
                for cc in range(5):
                    d.text((6 + cc * 12, 4 + r * 11), "*", fill=(255, 255, 255))
        elif spec and spec[0] == "vbars":
            cols = spec[1]
            for i, cc in enumerate(cols):
                d.rectangle([i * fw // 3, 0, (i + 1) * fw // 3, fh], fill=cc)
        else:
            for i in range(13):
                d.rectangle([0, i * fh // 13, fw, (i + 1) * fh // 13], fill=(179, 25, 66) if i % 2 == 0 else (255, 255, 255))
            d.rectangle([0, 0, int(fw * 0.42), int(fh * 0.54)], fill=(10, 49, 97))
    # border
    bd = Image.new("RGB", (fw + 6, fh + 6), (255, 255, 255))
    bd.paste(fl, (3, 3))
    im.paste(bd, (x0 - 3, y0 - 3))
    return im


def draw_record(im, cx, y, rec):
    dr = ImageDraw.Draw(im)
    f = _font(118)
    parts = rec.split("-")
    wins = parts[0]
    loss = "-" + "-".join(parts[1:]) if len(parts) > 1 else ""
    ww = dr.textlength(wins, font=f)
    lw = dr.textlength(loss, font=f)
    total = ww + lw
    x = cx - total / 2

    def outlined(xx, txt, fill):
        for dx in (-4, -3, 0, 3, 4):
            for dy in (-4, -3, 0, 3, 4):
                dr.text((xx + dx, y + dy), txt, font=f, fill=(0, 0, 0))
        dr.text((xx, y), txt, font=f, fill=fill)
    outlined(x, wins, (255, 255, 255))
    outlined(x + ww, loss, (230, 20, 20))
    return im


def build(project, left, right, lrec, rrec, lflag, rflag, out):
    im = arena_bg()
    im = place_fighter(im, left, "left")
    im = place_fighter(im, right, "right")
    im = ring_post(im)
    im = draw_flag(im, W * 0.265, H * 0.62, lflag)
    im = draw_flag(im, W * 0.735, H * 0.62, rflag)
    im = draw_record(im, W * 0.265, H * 0.78, lrec)
    im = draw_record(im, W * 0.735, H * 0.78, rrec)
    if not out:
        out = os.path.join(ensure(os.path.join(project_dir(project), "out")), "thumb.jpg")
    im.convert("RGB").save(out, quality=92)
    print(col(f"  ✓ thumbnail: {out}  (1280x720)", "g"))
    return out


# =====================================================================================
#  STYLES — boxing highlights niche ke winning thumbnails (studio/niche/THUMBNAIL-STYLES.md)
#  faceoff (upar) · ko · hero · bigword · arrow · sticker · bar   — sab fight ke APNE frame se
# =====================================================================================
STYLES = {
    "faceoff": "Do fighters aamne-saamne + flags + record (Timeless Boxing / Die Hard Fighting) — --left --right photos",
    "ko":      "Asli KO / knockdown lamha, koi text nahi, patla rangeen border (Boxing Extra)",
    "hero":    "Ek fighter bada + side mein 2 chhoti lines (VoteSport: 'NUCLEAR / PUNCH')",
    "bigword": "Action frame + neeche bahut bada 1-3 lafz (The Boxing Round Up: 'UNDEFEATED KO'S')",
    "arrow":   "Asli lamha + laal arrow kisi cheez par + chhota number/text (Boxing Zone: '6.17 seconds')",
    "sticker": "Fighter + laal sticker 'BEST KNOCKOUTS!!!' + peela naam (V Top 10 / House of Highlights)",
    "bar":     "Broadcast style: action frame + neeche-baayen 'A x B' + 'HIGHLIGHTS' patti (DAZN / Matchroom)",
}


def grab_frame(spec):
    """'project:1857.5' ya 'video.mp4:1857.5' -> PIL image (kaale bars hata ke, action ke beech 16:9)."""
    import subprocess, io
    from common import FFMPEG, PROJECTS
    src, t = spec.rsplit(":", 1)
    if not os.path.exists(src):
        src = os.path.join(PROJECTS, src, "raw.mp4")
    if not os.path.exists(src):
        raise SystemExit(col(f"✗ video nahi: {src}", "r"))
    pr = subprocess.run([FFMPEG, "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-f", "image2pipe",
                         "-vcodec", "png", "-"], stdout=subprocess.PIPE)
    im = Image.open(io.BytesIO(pr.stdout)).convert("RGB")
    try:
        import scene as S
        x0, y0, x1, y1 = S.content_box(src)
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        ax0, ax1 = S.action_extent(src, max(0, float(t) - 1), float(t) + 1)
        cx = ((ax0 + ax1) / 2 - x0) / max(1e-6, x1 - x0)
    except Exception:
        cx = 0.5
    return cover(im, cx)


def _face_box(im):
    try:
        import numpy as np, persons as P
        if not P.available():
            return None
        fs = P.faces(np.asarray(im.convert("RGB"))[:, :, ::-1].copy(), 0.04)
        if not fs:
            return None
        big = max(f[3] for f in fs)
        fs = [f for f in fs if f[3] >= 0.5 * big]
        return (min(f[0] for f in fs), min(f[1] for f in fs), max(f[0] + f[2] for f in fs), max(f[1] + f[3] for f in fs))
    except Exception:
        return None


def cover(im, cx=0.5):
    """16:9 1280x720 bhar do — CHEHRE hamesha poore andar (face detect), warna action (cx) ke beech se."""
    r = W / H
    fb = _face_box(im)
    if fb:
        fx = (fb[0] + fb[2]) / 2 / im.width
        cx = fx
    if im.width / im.height > r:
        nw = int(im.height * r)
        x = int(min(max(cx * im.width - nw / 2, 0), im.width - nw))
        im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = int(im.width / r)
        y = int((im.height - nh) * 0.35)            # sar na kate: upar se kam kaato
        if fb:                                       # chehre ke upar thodi jagah, chehra poora andar
            fh = fb[3] - fb[1]
            y = int(min(max(fb[1] - 0.5 * fh, 0), im.height - nh))
            if fb[3] > y + nh:
                y = int(max(0, fb[3] + 0.2 * fh - nh))
        im = im.crop((0, y, im.width, y + nh))
    from PIL import ImageEnhance
    im = im.resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15)
    return ImageEnhance.Sharpness(im).enhance(1.4)


def _txt(dr, xy, text, size, fill, stroke=6, anchor="la", font=None):
    f = font or _font(size)
    dr.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    return f


def _fit_size(dr, text, maxw, start):
    s = start
    while s > 30 and dr.textlength(text, font=_font(s)) > maxw:
        s -= 4
    return s


def style_ko(im, a):
    dr = ImageDraw.Draw(im)
    c = {"yellow": (255, 214, 0), "red": (225, 20, 30), "blue": (30, 120, 255)}.get(a.color, (255, 214, 0))
    for k in range(8):
        dr.rectangle([k, k, W - 1 - k, H - 1 - k], outline=c)
    return im


def style_hero(im, a):
    dr = ImageDraw.Draw(im, "RGBA")
    l1, l2 = (a.text or "NUCLEAR|PUNCH").split("|")[:2] if "|" in (a.text or "NUCLEAR|PUNCH") else (a.text, "")
    x = int(W * (0.06 if a.side == "left" else 0.70))
    y = int(H * 0.40)
    _txt(dr, (x, y), l1.upper(), 64, (255, 255, 255), 5)
    if l2:
        _txt(dr, (x, y + 72), l2.upper(), 64, (60, 230, 90), 5)
    bx = x - 18 if a.side == "left" else x + int(dr.textlength(max(l1, l2, key=len).upper(), font=_font(64))) + 18
    dr.line([(bx, y + 6), (bx, y + 136)], fill=(60, 230, 90), width=6)
    return im


def style_bigword(im, a):
    dr = ImageDraw.Draw(im, "RGBA")
    t = (a.text or "BRUTAL KO'S").upper()
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).rectangle([0, int(H * 0.62), W, H], fill=170)
    im.paste((0, 0, 0), (0, 0), g.filter(ImageFilter.GaussianBlur(40)))
    dr = ImageDraw.Draw(im)
    size = _fit_size(dr, t, W * 0.92, 170)
    _txt(dr, (W // 2, int(H * 0.93)), t, size, (255, 255, 255), 8, "ms")
    return im


def style_arrow(im, a):
    dr = ImageDraw.Draw(im, "RGBA")
    px, py = (float(v) for v in (a.point or "0.5,0.45").split(","))
    tx, ty = int(px * W), int(py * H)
    sx, sy = tx + (260 if px < 0.6 else -260), ty - 200
    dr.line([(sx, sy), (tx, ty)], fill=(0, 0, 0), width=34)
    dr.line([(sx, sy), (tx, ty)], fill=(235, 25, 25), width=24)
    import math as _m
    ang = _m.atan2(ty - sy, tx - sx)
    for d in (2.6, -2.6):
        dr.line([(tx, ty), (tx + 90 * _m.cos(ang + d), ty + 90 * _m.sin(ang + d))], fill=(235, 25, 25), width=26)
    if a.text:
        lines = a.text.split("|")
        y = int(H * 0.08)
        for ln in lines[:2]:
            _txt(dr, (W - 40, y), ln, 92, (255, 255, 255), 7, "ra")
            y += 100
    return im


def style_sticker(im, a):
    dr = ImageDraw.Draw(im)
    t = (a.text or "BEST KNOCKOUTS!!!").upper()
    name = (a.name or "").upper()
    size = _fit_size(dr, t, W * 0.78, 96)
    f = _font(size)
    tw = dr.textlength(t, font=f)
    x0, y0 = (W - tw) / 2 - 30, H * 0.64
    dr.rounded_rectangle([x0, y0, x0 + tw + 60, y0 + size * 1.35], radius=28, fill=(235, 40, 20), outline=(255, 255, 255), width=6)
    _txt(dr, (W / 2, y0 + size * 0.68), t, size, (255, 255, 255), 4, "mm")
    if name:
        ns = _fit_size(dr, name, W * 0.9, 88)
        _txt(dr, (W / 2, H * 0.94), name, ns, (255, 214, 0), 7, "ms")
    return im


def style_bar(im, a):
    dr = ImageDraw.Draw(im, "RGBA")
    t = (a.text or "A x B").upper()
    sub = (a.name or "HIGHLIGHTS").upper()
    f1, f2 = _font(64), _font(84)
    w = max(dr.textlength(t, font=f1), dr.textlength(sub, font=f2)) + 70
    y0 = int(H * 0.66)
    dr.rectangle([0, y0, w, y0 + 190], fill=(230, 0, 110, 235))
    dr.text((34, y0 + 18), t, font=f1, fill=(255, 255, 255))
    dr.text((34, y0 + 88), sub, font=f2, fill=(255, 255, 255))
    return im


def build_style(a):
    if a.style == "faceoff":
        if not (a.left and a.right):
            raise SystemExit(col("✗ faceoff ke liye --left aur --right photo (dono fighters ke clear chehre) do.", "r"))
        return build(a.project, a.left, a.right, a.lrec, a.rrec, a.lflag, a.rflag, a.out)
    if not a.frame:
        raise SystemExit(col("✗ --frame <project>:<second>  ya  --frame photo.jpg  do (sheet.py se acha lamha chuno).", "r"))
    im = cover(Image.open(a.frame).convert("RGB")) if os.path.exists(a.frame) else grab_frame(a.frame)
    im = {"ko": style_ko, "hero": style_hero, "bigword": style_bigword, "arrow": style_arrow,
          "sticker": style_sticker, "bar": style_bar}[a.style](im, a)
    out = a.out or os.path.join(ensure(os.path.join(project_dir(a.project), "out")), f"thumb_{a.style}.jpg")
    im.convert("RGB").save(out, quality=92)
    print(col(f"  ✓ thumbnail ({a.style}): {out}  (1280x720)", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="demo")
    ap.add_argument("--style", default="faceoff", choices=list(STYLES), help=" | ".join(STYLES))
    ap.add_argument("--list", action="store_true", help="saare styles dikhao")
    ap.add_argument("--frame", default=None, help="'<project>:<second>' (fight ka frame) ya photo path")
    ap.add_argument("--text", default=None, help="style ka text (hero: 'LINE1|LINE2', arrow: '6.17|seconds')")
    ap.add_argument("--name", default=None, help="sticker: fighter ka naam · bar: neeche wali line (HIGHLIGHTS)")
    ap.add_argument("--point", default=None, help="arrow: kis jagah (x,y 0..1) e.g. 0.45,0.5")
    ap.add_argument("--side", default="right", choices=["left", "right"], help="hero: text kis taraf")
    ap.add_argument("--color", default="yellow", help="ko: border rang (yellow/red/blue)")
    ap.add_argument("--left", default=None)
    ap.add_argument("--right", default=None)
    ap.add_argument("--left-rec", default="24-1", dest="lrec")
    ap.add_argument("--right-rec", default="16-2", dest="rrec")
    ap.add_argument("--left-flag", default="us", dest="lflag")
    ap.add_argument("--right-flag", default="us", dest="rflag")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.list:
        for k, v in STYLES.items():
            print(f"  {k:8} {v}")
        sys.exit(0)
    build_style(a)
