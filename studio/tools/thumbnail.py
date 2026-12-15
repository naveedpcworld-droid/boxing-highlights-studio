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
    cands = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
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


def draw_flag(im, cx, cy, code):
    fw, fh = 150, 95
    x0, y0 = int(cx - fw / 2), int(cy - fh / 2)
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="demo")
    ap.add_argument("--left", required=True)
    ap.add_argument("--right", required=True)
    ap.add_argument("--left-rec", default="24-1", dest="lrec")
    ap.add_argument("--right-rec", default="16-2", dest="rrec")
    ap.add_argument("--left-flag", default="us", dest="lflag")
    ap.add_argument("--right-flag", default="us", dest="rflag")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    build(a.project, a.left, a.right, a.lrec, a.rrec, a.lflag, a.rflag, a.out)
