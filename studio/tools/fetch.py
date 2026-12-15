#!/usr/bin/env python3
"""fetch.py — fight video yt-dlp se download.

  python3 studio/tools/fetch.py <url> <out.mp4> [--section 27:00-36:00] [--h 480]

Note: sirf aisi footage download karo jiska tumhe haq hai. Copyright qaide README mein.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YTDLP, FFMPEG, run, col, probe_dur


def download(url, out, section=None, max_h=480):
    fmt = f"bv*[height<={max_h}]+ba/b[height<={max_h}]"
    cmd = [YTDLP, "-f", fmt, "-o", out]
    if section:
        cmd += ["--download-sections", f"*{section}", "--force-keyframes-at-cuts"]
    cmd += [url]
    print(col(f"  ↓ download: {url}  {section or '(full)'}", "c"))
    run(cmd, quiet=False)
    # yt-dlp extension guess — exact out file dhoondo
    if not os.path.exists(out):
        base = os.path.splitext(out)[0]
        for ext in (".mkv", ".mp4", ".webm"):
            if os.path.exists(base + ext):
                os.replace(base + ext, out)
                break
    print(col(f"  ✓ {out}  ({probe_dur(out):.0f}s)", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--section", default=None, help="e.g. 27:00-36:00")
    ap.add_argument("--h", type=int, default=480)
    a = ap.parse_args()
    download(a.url, a.out, a.section, a.h)
