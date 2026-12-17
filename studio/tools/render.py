#!/usr/bin/env python3
"""render.py — EK renderer sab ke liye (build.py, build_long.py, compile.py isi ko bulate hain).

Plan (JSON) = kaunsi videos (inputs) + kaunse hisse (segments) + format + template:

  {"format": "9:16", "template": "boost", "mute": false, "zoom_slow": 1.2,
   "inputs": ["raw.mp4", "broll_presser.mp4"],
   "segments": [
     {"in": 0, "s": 150, "e": 160, "kind": "intro"},
     {"in": 0, "s": 412.5, "e": 415.5, "low": false},
     {"in": 1, "s": 30, "e": 34, "kind": "broll"},          # B-roll (sirf pro + commentary)
     {"in": 0, "s": 1490, "e": 1499, "kind": "decision", "badge": "#1"}
   ],
   "out": "out/LONG.mp4"}

  python3 studio/tools/render.py <project>                  # plan.json edit kar ke dobara render
  python3 studio/tools/render.py <project> --plan plan_9x16.json

FORMATS — har ek mein fighters frame ke andar rehte hain:
  16:9  1280x720   YouTube long video
  9:16  720x1280   Shorts / Reels / TikTok
  4:3   960x720    Instagram (feed)
  1:1   720x720    Facebook / Instagram square
  4:5   720x900    Facebook / Instagram portrait feed
Smart reframe: har segment mein motion se dekha jata hai ke dono fighters chaurai mein kahan hain;
crop sirf utna jitna action ko na kaate (+10% margin). Camera pan ho ya fighters door-door hon to
pura frame + blur background (kuch nahi katta). Upar/neeche se kabhi crop nahi = sar kabhi nahi katta.
Koi text/caption nahi (rank badge sirf pro countdown mein, `badge`).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, col, run, ensure, probe_dur, probe_wh, graph_args, STUDIO
import templates as T

FORMATS = {
    "16:9": dict(W=1280, H=720, name="YouTube long video (16:9)", target=600),
    "9:16": dict(W=720, H=1280, name="Shorts / Reels / TikTok (9:16)", target=55),
    "4:3":  dict(W=960, H=720, name="Instagram (4:3)", target=90),
    "1:1":  dict(W=720, H=720, name="Facebook / Instagram square (1:1)", target=120),
    "4:5":  dict(W=720, H=900, name="Facebook / Instagram portrait feed (4:5)", target=120),
}
ALIASES = {
    "long": "16:9", "youtube": "16:9", "yt": "16:9", "16x9": "16:9", "landscape": "16:9",
    "short": "9:16", "shorts": "9:16", "reel": "9:16", "reels": "9:16", "tiktok": "9:16", "9x16": "9:16", "vertical": "9:16",
    "instagram": "4:3", "insta": "4:3", "ig": "4:3", "4x3": "4:3",
    "square": "1:1", "facebook": "1:1", "fb": "1:1", "1x1": "1:1",
    "portrait": "4:5", "fb-feed": "4:5", "feed": "4:5", "4x5": "4:5",
}


def fmt_key(f):
    f = (f or "16:9").strip().lower()
    f = ALIASES.get(f, f)
    if f == "native":
        return "16:9"
    if f not in FORMATS:
        raise SystemExit(col(f"✗ format '{f}' nahi. Options: {', '.join(FORMATS)} (ya: long, shorts, reel, instagram, facebook, fb-feed)", "r"))
    return f


def formats_help():
    return "\n".join(f"  {k:5} {v['name']}" for k, v in FORMATS.items())


def _badge_png(text, path, h):
    """Rank badge (#10 … #1) — sirf pro countdown. Pillow se PNG (ffmpeg drawtext har build mein nahi hota)."""
    from PIL import Image, ImageDraw, ImageFont
    size = max(48, int(h * 0.11))
    font = None
    for c in ["/System/Library/Fonts/Supplemental/Impact.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/impact.ttf",
              "C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(c):
            font = ImageFont.truetype(c, size)
            break
    font = font or ImageFont.load_default()
    tmp = Image.new("RGBA", (10, 10))
    bb = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = int(size * 0.28)
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(size * 0.2), fill=(200, 16, 30, 235))
    d.text((pad - bb[0], pad - bb[1]), text, font=font, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    im.save(path)
    return path


FONTS = os.path.join(STUDIO, "templates", "fonts")


def _font(size, bold=True):
    """bold='impact' -> Anton (bade titles) · 'bebas' -> Bebas Neue (subs) · True -> Oswald Bold. Repo mein OFL fonts."""
    from PIL import ImageFont
    pick = {"impact": "Anton-Regular.ttf", "bebas": "BebasNeue-Regular.ttf"}.get(bold, "Oswald-Variable.ttf")
    p = os.path.join(FONTS, pick)
    if os.path.exists(p):
        f = ImageFont.truetype(p, size)
        if pick.startswith("Oswald"):
            try:
                f.set_variation_by_name("Bold")
            except Exception:
                pass
        return f
    for c in ["/System/Library/Fonts/Supplemental/Impact.ttf", "C:/Windows/Fonts/impact.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _fit(draw, text, font_fn, size, maxw):
    while size > 14 and draw.textlength(text, font=font_fn(size)) > maxw:
        size -= 2
    return font_fn(size)


def _spaced(text, n=1):
    return (" " * n).join(list(text)) if n else text


def _shadow_text(im, xy, text, font, fill, anchor="mm", blur=8, alpha=200):
    from PIL import Image, ImageDraw, ImageFilter
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=font, fill=(0, 0, 0, alpha), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill, anchor=anchor)


RED = (226, 28, 36)


def card_png(path, W, H, big="", title="", sub=""):
    """Cinematic card: (#5 bada, safed) + TITLE (Anton) + laal patli line + sub (Bebas, letter-spaced). Transparent PNG."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # vignette: kinare gehre
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(min(W, H) // 6))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 170))
    dark.putalpha(Image.eval(vg, lambda v: int(170 * (1 - v / 255))))
    im.alpha_composite(dark)
    d = ImageDraw.Draw(im)
    u = min(W, H)
    y = H * (0.36 if big else 0.45)
    if big:
        f = _fit(d, big, lambda z: _font(z, "impact"), int(u * 0.36), W * 0.8)
        _shadow_text(im, (W / 2, y), big, f, (255, 255, 255, 255))
        bb = d.textbbox((W / 2, y), big, font=f, anchor="mm")
        d.rectangle([bb[0], bb[3] + u * 0.012, bb[0] + (bb[2] - bb[0]) * 0.35, bb[3] + u * 0.022], fill=RED)
        y = bb[3] + u * 0.11
    if title:
        f = _fit(d, title.upper(), lambda z: _font(z, "impact"), int(u * (0.085 if big else 0.12)), W * 0.88)
        _shadow_text(im, (W / 2, y), title.upper(), f, (255, 255, 255, 255))
        y += u * (0.085 if big else 0.10)
    if sub:
        t = _spaced(sub.upper(), 1)
        f = _fit(d, t, lambda z: _font(z, "bebas"), int(u * 0.048), W * 0.86)
        d.text((W / 2, y), t, font=f, fill=(230, 230, 230, 255), anchor="mm")
        tw = d.textlength(t, font=f)
        d.rectangle([W / 2 - tw / 2 - u * 0.04, y - 1, W / 2 - tw / 2 - u * 0.015, y + 2], fill=RED)
        d.rectangle([W / 2 + tw / 2 + u * 0.015, y - 1, W / 2 + tw / 2 + u * 0.04, y + 2], fill=RED)
    im.save(path)
    return path


def ovcard_png(path, W, H, big="", title="", sub=""):
    """Broadcast-style graphic CHALTI footage ke upar (koi black screen nahi): '#5' + naam + sub, baayen-neeche.
    Halka kaala gradient sirf text ke peeche taake parha jaye."""
    from PIL import Image, ImageDraw
    u = min(W, H)
    fb = _font(int(u * 0.20), "impact") if big else None
    f1 = _font(int(u * 0.068), "impact")
    st = _spaced(sub.upper(), 1)
    f2 = _font(int(u * 0.042), "bebas")
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bw = tmp.textlength(big, font=fb) + u * 0.03 if big else 0
    tw = max(tmp.textlength(title.upper(), font=f1), tmp.textlength(st, font=f2))
    w = int(min(W * 0.92, bw + tw + u * 0.09))
    h = int(u * (0.22 if big else 0.15))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for xx in range(w):
        d.line([(xx, 0), (xx, h)], fill=(6, 6, 8, int(185 * (1 - xx / w) ** 0.9)))
    x = int(u * 0.025)
    if big:
        _shadow_text(im, (x, h * 0.53), big, fb, (255, 255, 255, 255), anchor="lm", blur=5)
        x += int(bw)
        d.rectangle([x - u * 0.012, h * 0.2, x - u * 0.007, h * 0.8], fill=RED)
        x += int(u * 0.01)
    d.text((x, h * (0.42 if big else 0.38)), title.upper(), font=f1, fill=(255, 255, 255), anchor="lm")
    if sub:
        d.text((x, h * (0.72 if big else 0.80)), st, font=f2, fill=RED, anchor="lm")
    im.save(path)
    return path


def ovtitle_png(path, W, H, title="", sub=""):
    """Video ka title CHALTI footage ke upar (beech mein, shadow, laal underline) — black screen nahi."""
    from PIL import Image, ImageDraw
    u = min(W, H)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    f1 = _fit(tmp, title.upper(), lambda z: _font(z, "impact"), int(u * 0.11), W * 0.86)
    st = _spaced(sub.upper(), 1)
    f2 = _font(int(u * 0.045), "bebas")
    bb = tmp.textbbox((0, 0), title.upper(), font=f1)
    w, h = int(min(W * 0.95, bb[2] - bb[0] + u * 0.1)), int(bb[3] - bb[1] + u * (0.13 if sub else 0.08))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _shadow_text(im, (w / 2, (bb[3] - bb[1]) / 2 + u * 0.02), title.upper(), f1, (255, 255, 255, 255), blur=10, alpha=230)
    d = ImageDraw.Draw(im)
    d.rectangle([w * 0.42, (bb[3] - bb[1]) + u * 0.04, w * 0.58, (bb[3] - bb[1]) + u * 0.048], fill=RED)
    if sub:
        d.text((w / 2, h - u * 0.035), st, font=f2, fill=(235, 235, 235), anchor="mm")
    im.save(path)
    return path


def chapter_png(path, W, H, title="", sub=""):
    """Documentary chapter card (BLTV/YouTube Boxing): neeche gradient, laal patti + bada safed TITLE + chhota sub."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).rectangle([0, int(H * 0.50), W, H], fill=215)
    im.paste((0, 0, 0, 255), (0, 0), g.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(im)
    u = min(W, H)
    x = int(W * 0.07)
    yb = int(H * 0.82)
    f1 = _fit(d, title.upper(), lambda z: _font(z, "impact"), int(u * 0.13), W * 0.84)
    tb = d.textbbox((x, yb), title.upper(), font=f1, anchor="ls")
    d.rectangle([x, tb[1] - u * 0.045, x + u * 0.09, tb[1] - u * 0.032], fill=RED)
    _shadow_text(im, (x, yb), title.upper(), f1, (255, 255, 255, 255), anchor="ls")
    if sub:
        t = _spaced(sub.upper(), 1)
        f2 = _fit(d, t, lambda z: _font(z, "bebas"), int(u * 0.05), W * 0.84)
        d.text((x, yb + int(u * 0.065)), t, font=f2, fill=(225, 28, 36, 255), anchor="ls")
    im.save(path)
    return path


def caption_png(path, W, H, text):
    """Hype caption: BADA safed text (Anton), soft shadow — KO / soundbite par."""
    from PIL import Image, ImageDraw
    u = min(W, H)
    t = text.upper()
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    f = _fit(tmp, t, lambda z: _font(z, "impact"), int(u * 0.09), W * 0.9)
    bb = tmp.textbbox((0, 0), t, font=f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    _shadow_text(im, (im.width / 2, im.height / 2), t, f, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([im.width * 0.38, im.height - 8, im.width * 0.62, im.height - 4], fill=RED)
    im.save(path)
    return path


def lower_png(path, W, H, title="", sub=""):
    """Lower third: laal patti + safed TITLE (Anton) + sub (Bebas) halke kaale gradient par."""
    from PIL import Image, ImageDraw
    u = min(W, H)
    f1, f2 = _font(int(u * 0.058), "impact"), _font(int(u * 0.040), "bebas")
    st = _spaced(sub.upper(), 1)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(max(tmp.textlength(title.upper(), font=f1), tmp.textlength(st, font=f2)) + u * 0.10)
    w = min(w, int(W * 0.92))
    h = int(u * 0.14)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for xx in range(w):                       # baayen se daayen fade hota kaala
        a = int(200 * (1 - xx / w) ** 0.8)
        d.line([(xx, 0), (xx, h)], fill=(8, 8, 10, a))
    d.rectangle([0, 0, int(u * 0.010), h], fill=RED)
    d.text((int(u * 0.03), int(h * 0.36)), title.upper(), font=f1, fill=(255, 255, 255), anchor="lm")
    d.text((int(u * 0.03), int(h * 0.80)), st, font=f2, fill=(226, 28, 36), anchor="lm")
    im.save(path)
    return path


def _seg_video(i, seg, src_path, fullW, fullH, F, p, zoom_slow, extent_fn, box=(0, 0, 1, 1)):
    """Ek segment ka video chain -> [v{i}] (W x H). box = kaale bars ke andar asli tasveer."""
    W, H = F["W"], F["H"]
    bx0, by0, bx1, by1 = box
    srcW = int(fullW * (bx1 - bx0)) // 2 * 2
    srcH = int(fullH * (by1 - by0)) // 2 * 2
    ta, sa = W / H, srcW / srcH
    wide = abs(ta - sa) < 0.06                        # target aur tasveer ka aspect barabar -> zoom-crop
    s, e = float(seg["s"]), float(seg["e"])
    speed = float(p.get("speed", 1.0) or 1.0) * float(seg.get("slow", 1.0) or 1.0)
    flip = bool(p.get("flip"))
    x0, x1 = extent_fn(seg["in"], s, e)
    bw = max(1e-6, bx1 - bx0)
    x0, x1 = min(max((x0 - bx0) / bw, 0.0), 1.0), min(max((x1 - bx0) / bw, 0.0), 1.0)
    if x1 - x0 > 0.85:
        x0, x1 = 0.0, 1.0
    if flip:
        x0, x1 = 1 - x1, 1 - x0
    cx = (x0 + x1) / 2
    need = max(0.05, x1 - x0)                         # action ki chaurai (fraction)

    ch = ["[0:v]setpts=PTS-STARTPTS"]                  # input pehle se -ss/-t se kata hua (sirf ye hissa decode)
    if speed != 1.0:
        ch.append(f"setpts=PTS/{speed}")
    if box != (0, 0, 1, 1):
        ch.append(f"crop={srcW}:{srcH}:{int(fullW * bx0)}:{int(fullH * by0)}")   # kaale bars hatao
    ch.append(f"scale={srcW}:{srcH},setsar=1")
    if flip:
        ch.append("hflip")
    rot = float(p.get("rotate", 0) or 0)
    if wide or ta > sa:
        # 16:9 target (ya 4:3 fight -> 16:9): template ka zoom/rotate, magar action (fighters) kabhi na kate
        z = float(p.get("zoom", 1.0) or 1.0)
        if seg.get("low") and seg.get("kind") not in ("intro", "decision", "broll"):
            z *= zoom_slow
        z *= float(seg.get("zoom", 1.0) or 1.0)       # replay punch-in (story)
        if rot:
            z = max(z, 1.18)                          # rotate ke kaale kone chhupane ko
        z = min(z, 1.0 / need) if need < 1 else 1.0   # zoom kabhi action (fighters) ko na kaate
        if rot and z < 1.18:
            rot = 0                                   # itna zoom mumkin nahi -> rotate band (kone na dikhein)
        if z > 1.001:
            cw, chh = srcW / z, srcH / z
            xo = min(max(cx * srcW - cw / 2, 0), srcW - cw)
            yo = (srcH - chh) / 2
            ch.append(f"crop={int(cw) // 2 * 2}:{int(chh) // 2 * 2}:{int(xo)}:{int(yo)}")
        look = T.look_vf(p)
        if wide:
            ch.append(f"scale={W}:{H},setsar=1")
            if rot:
                ch.append(f"rotate={rot}*PI/180:ow=iw:oh=ih")
            if look:
                ch.append(look)
            return ",".join(ch) + f"[v{i}]"
        # target zyada chaura: poori tasveer (fit) + dono taraf blur
        g = ",".join(ch) + f",split[b{i}][f{i}];"
        g += (f"[b{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"boxblur=22:2,eq=brightness=-0.2:saturation=0.85[bb{i}];")
        g += f"[f{i}]scale={W}:{H}:force_original_aspect_ratio=decrease"
        if rot:
            g += f",rotate={rot}*PI/180:ow=iw:oh=ih:c=none"
        if look:
            g += "," + look
        g += f"[ff{i}];[bb{i}][ff{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[v{i}]"
        return g
    # --- reframe: pura height, chaurai sirf action tak, baqi blur bg.
    # Target tasveer se zyada chaura ho (jaise 4:3 fight -> 16:9) to kuch crop nahi: pura frame + blur sides.
    min_frac = min(1.0, ta / sa)                      # target aspect ka bilkul fit crop
    frac = min(1.0, max(need, min_frac, 0.5 if ta < 0.7 else min_frac))
    if seg.get("zoom"):
        frac = max(need, min_frac, frac / float(seg["zoom"]))
    if seg.get("kind") in ("intro", "decision"):
        frac = max(frac, min(1.0, need + 0.1))
    cw = int(srcW * frac) // 2 * 2
    xo = int(min(max(cx * srcW - cw / 2, 0), srcW - cw))
    seg["_fgh"] = min(H, W * srcH / cw)               # tasveer ki oonchai (lower-third ko blur patti mein rakhne ke liye)
    look = T.look_vf(p)
    base = ",".join(ch)
    g = f"{base},split[b{i}][f{i}];"
    g += (f"[b{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"boxblur=22:2,eq=brightness=-0.2:saturation=0.85[bb{i}];")
    g += f"[f{i}]crop={cw}:{srcH}:{xo}:0,scale={W}:{H}:force_original_aspect_ratio=decrease"
    if look:
        g += "," + look
    g += f"[ff{i}];[bb{i}][ff{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[v{i}]"
    return g


def _part(job):
    """Ek segment -> chhoti .ts file (alag ffmpeg; parallel)."""
    i, sg, src, vg, dur, mute, has_a, overlays, fade_in, fade_out, preset, crf, outp = job
    if sg.get("kind") == "photo" or src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        cmd = [FFMPEG, "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", src]
    else:
        cmd = [FFMPEG, "-y", "-v", "error", "-ss", f"{sg['s']:.3f}", "-t", f"{(sg['e'] - sg['s']):.3f}", "-i", src]
    g = vg.replace(f"[v{i}]", "[vx]")
    cur = "vx"
    if sg.get("freeze"):                                # aakhri frame rok do (KO ke baad / replay)
        g += f";[{cur}]tpad=stop_mode=clone:stop_duration={float(sg['freeze']):.2f}[vz]"
        cur = "vz"
    for k, (png, x, y, t0, t1) in enumerate(overlays or []):
        cmd += ["-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", png]
        fo = max(t0, t1 - 0.3)
        g += (f";[{k + 1}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.3:alpha=1,"
              f"fade=t=out:st={fo:.2f}:d=0.3:alpha=1[ol{k}]")           # text aahista aata/jata hai
        g += f";[{cur}][ol{k}]overlay={x}:{y}:enable='between(t,{t0:.2f},{t1:.2f})'[ov{k}]"
        cur = f"ov{k}"
    fx = []
    if sg.get("_flash"):
        fx.append("fade=t=in:st=0:d=0.12:color=white")
    if sg.get("kind") == "card":
        fx.append("fade=t=in:st=0:d=0.25")                             # card par halka dip-to-black (cinematic)
    if fade_in:
        fx.append("fade=t=in:st=0:d=0.4")
    if fade_out:
        fx.append(f"fade=t=out:st={max(0, dur - 0.6):.2f}:d=0.6")
    fx.append("format=yuv420p")
    g += f";[{cur}]{','.join(fx)}[v]"
    maps = ["-map", "[v]"]
    if not mute:
        sp = sg.get("_speed", 1.0)
        if has_a and sp < 0.5:
            sp = 0.5
        if has_a and not sg.get("silent"):
            a = "[0:a]asetpts=PTS-STARTPTS"
            if sp != 1.0:
                a += f",atempo={sp}"
            if sg.get("kind") == "broll":
                a += ",volume=0.25"
            if sg.get("slow"):
                a += ",volume=0.55"
        else:
            a = f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.3f}"
        a += ",aformat=sample_rates=48000:channel_layouts=stereo"
        if fade_in:
            a += ",afade=t=in:st=0:d=0.4"
        if fade_out:
            a += f",afade=t=out:st={max(0, dur - 0.6):.2f}:d=0.6"
        a += f",apad,atrim=0:{dur:.3f}[a]"
        g += ";" + a
        maps += ["-map", "[a]"]
    cmd += ["-filter_complex", g, *maps, "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
            "-r", "30", "-g", "60", "-bf", "0", "-threads", "2"]
    cmd += (["-an"] if mute else ["-c:a", "aac", "-b:a", "160k", "-ar", "48000"])
    cmd += ["-f", "mpegts", outp]
    import subprocess
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        return i, (r.stderr or "").strip().splitlines()[-3:]
    return i, None


def render(plan, plan_dir, preset="veryfast", crf=21):
    F = FORMATS[fmt_key(plan.get("format"))]
    W, H = F["W"], F["H"]
    tname = plan.get("template") or "boost"
    if tname not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{tname}' nahi. {', '.join(T.TEMPLATES)}", "r"))
    p = T.TEMPLATES[tname]
    mute = bool(plan.get("mute"))
    zoom_slow = float(plan.get("zoom_slow", 1.2))
    inputs = [x if os.path.isabs(x) else os.path.join(plan_dir, x) for x in plan["inputs"]]
    for x in inputs:
        if not os.path.exists(x):
            raise SystemExit(col(f"✗ input nahi mila: {x}", "r"))
    dims = [probe_wh(x) for x in inputs]
    durs = [probe_dur(x) for x in inputs]
    import scene as S
    boxes = [tuple(plan["box"]) if plan.get("box") else S.content_box(x) for x in inputs]
    for x, b in zip(inputs, boxes):
        if b != (0, 0, 1, 1) and b != (0.0, 0.0, 1.0, 1.0):
            print(col(f"  kaale bars hataye: {os.path.basename(x)} -> tasveer {b}", "b"))
    segs = []
    for sg in plan["segments"]:
        if sg.get("kind") == "photo" or str(plan["inputs"][sg["in"]]).lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            segs.append(dict(sg, s=0.0, e=round(float(sg.get("e", 4.0)), 2)))
            continue
        d = durs[sg["in"]]
        s, e = max(0.0, float(sg["s"])), min(d, float(sg["e"]))
        if e - s >= 0.4:
            segs.append(dict(sg, s=round(s, 2), e=round(e, 2)))
    if not segs:
        raise SystemExit(col("✗ plan mein koi segment nahi.", "r"))

    import scene as S
    cache = {}

    import persons as P
    use_p = P.available() and not plan.get("no_reframe") and FORMATS[fmt_key(plan.get("format"))]["W"] / H < 1.5

    def extent(k, s, e):
        if (k, s, e) not in cache:
            ex = None
            if use_p:                                  # fighters ko dekh kar (YOLOX) — vertical/square formats
                try:
                    ex = P.fighter_extent(inputs[k], s, e, boxes[k])
                except Exception as err:
                    print(col(f"  ⚠️ person detector band ({err}) — motion se crop", "y"))
            if ex is None:
                ex = S.action_extent(inputs[k], s, e) if not plan.get("no_reframe") else (0.0, 1.0)
            cache[(k, s, e)] = ex
        return cache[(k, s, e)]

    speed = float(p.get("speed", 1.0) or 1.0)
    has_audio = [_has_audio(x) for x in inputs]
    out = plan.get("out") or "out/FINAL.mp4"
    out = out if os.path.isabs(out) else os.path.join(plan_dir, out)
    ensure(os.path.dirname(out))
    tmp = ensure(os.path.join(os.path.dirname(out), "_parts_" + os.path.splitext(os.path.basename(out))[0]))
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    jobs, tot = [], 0.0
    n = len(segs)
    print(col(f"  → render {F['name']} {W}x{H} · template={tname} · {n} segments …", "y"))
    for i, sg in enumerate(segs):
        sw, sh = dims[sg["in"]]
        sw -= sw % 2
        sh -= sh % 2
        spd = speed * float(sg.get("slow", 1.0) or 1.0)
        dur = (sg["e"] - sg["s"]) / spd + float(sg.get("freeze", 0) or 0)
        sg["_speed"] = spd
        sg["_flash"] = p.get("cut") == "flash" and i > 0
        ov = []
        src_i = inputs[sg["in"]]
        is_img = src_i.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        sc_img = None
        if is_img and (sg.get("kind") == "photo" or sg.get("style") == "chapter"):
            try:                                       # chehra-safe crop (chehra hamesha poora, upar ki taraf)
                import persons as P
                sc_img = P.smart_crop(src_i, W / H, os.path.join(tmp, f"sc{i}.jpg")) if P.available() else None
            except Exception:
                sc_img = None
            if sc_img:
                src_i = sc_img
        if sg.get("kind") == "photo":                 # tasveer: chehra-safe fill (ya poori tasveer blur bg par) + aahista zoom
            nfr = int(dur * 30) + 2
            if sc_img:
                vg = (f"[0:v]scale={W * 2}:{H * 2},setsar=1,"
                      f"zoompan=z='1+0.05*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih*0.35-(ih/zoom*0.35)':d=1:s={W}x{H}:fps=30,"
                      f"setsar=1[v{i}]")
            else:
                vg = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=decrease,setsar=1,split[pb{i}][pf{i}];"
                      f"[pb{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,"
                      f"eq=brightness=-0.3[pbb{i}];"
                      f"[pf{i}]scale={int(W * 0.92)}:{int(H * 0.92)}:force_original_aspect_ratio=decrease[pff{i}];"
                      f"[pbb{i}][pff{i}]overlay=(W-w)/2:(H-h)/2,scale={W * 2}:{H * 2},"
                      f"zoompan=z='1+0.04*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
                      f"setsar=1[v{i}]")
            sg["silent"] = True
        elif sg.get("kind") == "card" and sg.get("style") == "chapter":   # black-white tasveer + laal heading
            if is_img and not sc_img:                  # chehra-safe crop na ho saka -> poori tasveer, blur bg (kuch nahi katta)
                vg = (f"[0:v]setpts=PTS-STARTPTS,hue=s=0,split[cb{i}][cf{i}];"
                      f"[cb{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.35[cbb{i}];"
                      f"[cf{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[cff{i}];"
                      f"[cbb{i}][cff{i}]overlay=(W-w)/2:(H-h)/2,eq=contrast=1.15,setsar=1[v{i}]")
            else:
                vg = (f"[0:v]setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                      f"hue=s=0,eq=contrast=1.15:brightness=-0.05,setsar=1[v{i}]")
            sg["silent"] = True
            ov.append((chapter_png(os.path.join(tmp, f"c{i}.png"), W, H, sg.get("title", ""), sg.get("sub", "")),
                       0, 0, 0, dur))
        elif sg.get("kind") == "card":                  # full-screen card: blur pichla/agla frame + bada text
            vg = (f"[0:v]setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"boxblur=28:3,eq=brightness=-0.34:saturation=0.7,setsar=1[v{i}]")
            sg["silent"] = True
            ov.append((card_png(os.path.join(tmp, f"c{i}.png"), W, H, sg.get("big", ""), sg.get("title", ""),
                                sg.get("sub", "")), 0, 0, 0, dur))
        else:
            vg = _seg_video(i, sg, inputs[sg["in"]], sw, sh, F, p, zoom_slow, extent, boxes[sg["in"]])
        if sg.get("badge"):
            ov.append((_badge_png(sg["badge"], os.path.join(tmp, f"b{i}.png"), H), 24, 24, 0, min(dur, 3.0)))
        if sg.get("caption"):                         # hype caption: vertical = blur patti mein, warna neeche beech
            cp = caption_png(os.path.join(tmp, f"t{i}.png"), W, H, sg["caption"])
            from PIL import Image as _I
            cw_, ch_ = _I.open(cp).size
            band = (H - sg.get("_fgh", H)) / 2
            y = int((band - ch_) / 2) if band >= ch_ + 10 else int(H * 0.80 - ch_)
            ov.append((cp, (W - cw_) // 2, max(4, y), 0.2, dur))
        if sg.get("ovcard") or sg.get("ovtitle"):
            from PIL import Image as _I
            band = (H - sg.get("_fgh", H)) / 2
            if sg.get("ovcard"):
                oc = sg["ovcard"]
                op = ovcard_png(os.path.join(tmp, f"oc{i}.png"), W, H, oc.get("big", ""), oc.get("title", ""), oc.get("sub", ""))
                ow, oh = _I.open(op).size
                if band >= oh + 12:                    # vertical: blur patti mein, fighters par nahi
                    x, y = (W - ow) // 2, int(H - band + (band - oh) / 2)
                else:
                    x, y = int(W * 0.035), int(H - oh - H * 0.07)
                ov.append((op, x, y, 0.2, min(dur, float(oc.get("dur", 3.5)))))
            if sg.get("ovtitle"):
                ot = sg["ovtitle"]
                op = ovtitle_png(os.path.join(tmp, f"ot{i}.png"), W, H, ot.get("title", ""), ot.get("sub", ""))
                ow, oh = _I.open(op).size
                y = int((band - oh) / 2) if band >= oh + 12 else int((H - oh) / 2)
                ov.append((op, (W - ow) // 2, max(6, y), 0.15, min(dur, float(ot.get("dur", 3.0)))))
        if sg.get("lower"):
            lw = sg["lower"]
            lp = lower_png(os.path.join(tmp, f"l{i}.png"), W, H, lw.get("title", ""), lw.get("sub", ""))
            from PIL import Image as _I
            lw_, lh_ = _I.open(lp).size
            band = (H - sg.get("_fgh", H)) / 2
            if band >= lh_ + 12:                      # blur patti mein — fighters ke upar kabhi nahi
                x, y = (W - lw_) // 2, int(H - band + (band - lh_) / 2)
            else:
                x, y = int(W * 0.04), int(H - lh_ - H * 0.07)
            ov.append((lp, x, y, 0.3, min(dur, float(lw.get("dur", 4.0)))))
        jobs.append((i, sg, src_i, vg, dur, mute, has_audio[sg["in"]], ov, i == 0, i == n - 1,
                     preset, crf, os.path.join(tmp, f"p{i:04d}.ts")))
        tot += dur
    from concurrent.futures import ThreadPoolExecutor
    workers = max(2, min(6, (os.cpu_count() or 4) // 2))
    done = 0
    with ThreadPoolExecutor(workers) as ex:
        for i, err in ex.map(_part, jobs):
            done += 1
            if err:
                raise SystemExit(col(f"\n✗ segment {i} render fail:\n" + "\n".join(err), "r"))
            if done % 10 == 0 or done == n:
                print(col(f"    {done}/{n}", "b"), flush=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for j in jobs:
            f.write(f"file '{os.path.basename(j[-1])}'\n")
    # jodo: video copy; awaaz ek hi level par (-16 LUFS, YouTube standard) — purani fights bahut halki hoti hain
    run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy",
         "-movflags", "+faststart"] + (["-an"] if mute else
                                       ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]) + [out])
    import shutil as _sh
    _sh.rmtree(tmp, ignore_errors=True)
    w, h = probe_wh(out)
    print(col(f"  ✓ DONE  {out}  ({w}x{h} · {probe_dur(out):.1f}s)", "g"))
    qc_faces(out, plan, plan_dir, jobs)
    return out


def qc_faces(out, plan, plan_dir, jobs):
    """AUTOMATIC QC: koi bada chehra kinare par kata to nahi (jo source mein poora tha). qc.json likhta hai."""
    try:
        import persons as P
        if not P.available():
            print(col("  ⚠️ QC (chehre) skip — opencv-python-headless install karo", "y"))
            return None
        tl, t = [], 0.0
        for j in jobs:
            tl.append((t, t + j[4], j[1]))
            t += j[4]
        probs = P.face_cut_qc(out, dict(plan, _H=FORMATS[fmt_key(plan.get("format"))]["H"]), plan_dir, tl)
    except Exception as e:
        print(col(f"  ⚠️ QC chal nahi saka: {e}", "y"))
        return None
    json.dump({"video": os.path.basename(out), "face_cut": probs}, open(os.path.splitext(out)[0] + ".qc.json", "w"), indent=1)
    if probs:
        print(col(f"  ❌ QC FAIL: {len(probs)} jagah chehra kata: " + ", ".join(f"{a}s ({k}, {s})" for a, k, s in probs[:8]), "r"))
        print(col("     -> plan.json mein us segment ka waqt/photo badlo ya 'no_reframe': true, phir render.py", "r"))
    else:
        print(col("  ✅ QC PASS: koi chehra nahi kata", "g"))
    return probs


def _has_audio(path):
    import subprocess
    from common import FFPROBE
    try:
        o = subprocess.check_output([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries",
                                     "stream=index", "-of", "csv=p=0", path], text=True)
        return bool(o.strip())
    except Exception:
        return False


def save_plan(plan, path):
    with open(path, "w") as f:
        json.dump(plan, f, indent=1)
    return path


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    pp = sys.argv[1]
    pname = sys.argv[sys.argv.index("--plan") + 1] if "--plan" in sys.argv else "plan.json"
    if os.path.isdir(pp):
        pp = os.path.join(pp, pname)
    elif not os.path.exists(pp):
        pp = os.path.join(STUDIO, "projects", pp, pname)
    plan = json.load(open(pp))
    if "--format" in sys.argv:
        plan["format"] = sys.argv[sys.argv.index("--format") + 1]
    render(plan, os.path.dirname(os.path.abspath(pp)))
