#!/usr/bin/env python3
"""sheet.py — contact sheet: video ke frames ek tasveer mein, har frame par uska second.
Isi se Claude khud dekhta hai: intro (ring announcer), har round ka start (round card / ghanti),
KO / stoppage, decision (winner ka haath uthna), aur render ke baad QC (chehre kat to nahi rahe).

  python3 studio/tools/sheet.py <project>                       # poori fight, ~48 frames
  python3 studio/tools/sheet.py <project> --from 0 --to 400 --every 10
  python3 studio/tools/sheet.py <project> --tail 300 --every 6  # aakhri 5 min (KO/decision)
  python3 studio/tools/sheet.py <project> --file out/LONG_9x16.mp4   # output ka QC
  python3 studio/tools/sheet.py --video any.mp4 --every 5

Output: <project>/sheets/sheet_<from>-<to>.jpg  (Read tool se kholo).
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, col, ensure, probe_dur, project_dir


def sheet(video, out, t0=0.0, t1=None, every=None, cols=6, max_frames=48, w=320):
    from PIL import Image, ImageDraw, ImageFont
    dur = probe_dur(video)
    t1 = min(t1 or dur, dur)
    if t1 <= t0:
        raise SystemExit(col("✗ ghalat range", "r"))
    every = every or max(1.0, (t1 - t0) / max_frames)
    times, t = [], t0
    while t < t1 and len(times) < 400:
        times.append(round(t, 1))
        t += every
    tiles = []
    for t in times:
        p = subprocess.run([FFMPEG, "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1",
                            "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                           stdout=subprocess.PIPE)
        if not p.stdout:
            continue
        import io
        im = Image.open(io.BytesIO(p.stdout)).convert("RGB")
        d = ImageDraw.Draw(im)
        m, s = divmod(int(t), 60)
        lab = f"{t:.0f}s  {m}:{s:02d}"
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
        except Exception:
            try:
                f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
            except Exception:
                f = ImageFont.load_default()
        d.rectangle([0, 0, 120, 24], fill=(0, 0, 0))
        d.text((4, 2), lab, fill=(255, 255, 0), font=f)
        tiles.append(im)
    if not tiles:
        raise SystemExit(col("✗ koi frame nahi nikla", "r"))
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    big = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
    for i, im in enumerate(tiles):
        big.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    ensure(os.path.dirname(out))
    big.save(out, quality=85)
    print(col(f"  ✓ sheet: {out}  ({len(tiles)} frames, har {every:.1f}s)", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?")
    ap.add_argument("--video", default=None)
    ap.add_argument("--file", default=None, help="project ke andar koi aur file (jaise out/LONG.mp4)")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--tail", type=float, default=None, help="aakhri itne second")
    ap.add_argument("--every", type=float, default=None)
    ap.add_argument("--cols", type=int, default=6)
    a = ap.parse_args()
    if a.video:
        v = a.video
        outdir = os.path.dirname(os.path.abspath(v))
    else:
        if not a.project:
            sys.exit(__doc__)
        pdir = project_dir(a.project)
        v = os.path.join(pdir, a.file or "raw.mp4")
        outdir = os.path.join(pdir, "sheets")
    if not os.path.exists(v):
        raise SystemExit(col(f"✗ video nahi: {v}", "r"))
    t0, t1 = a.t0, a.t1
    if a.tail:
        t1 = probe_dur(v)
        t0 = max(0.0, t1 - a.tail)
    tag = os.path.splitext(os.path.basename(v))[0]
    out = os.path.join(outdir, f"sheet_{tag}_{int(t0)}-{int(t1 or probe_dur(v))}.jpg")
    sheet(v, out, t0, t1, a.every, a.cols)
