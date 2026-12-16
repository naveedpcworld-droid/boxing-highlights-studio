#!/usr/bin/env python3
"""fetch.py — fight video yt-dlp se download.

  python3 studio/tools/fetch.py <url> <out.mp4> [--section 27:00-36:00] [--h 480]

Note: sirf aisi footage download karo jiska tumhe haq hai. Copyright qaide README mein.
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YTDLP_CMD, FFMPEG, run, col, probe_dur


def download(url, out, section=None, max_h=480, keyframes=True):
    # wahi URL pehle se download hai to dobara nahi (har build pe 1-2 GB dobara na utre)
    meta = os.path.abspath(out) + ".source.json"
    want = dict(url=url, section=section, h=max_h)
    try:
        if os.path.exists(out) and json.load(open(meta)) == want and probe_dur(out) > 0:
            print(col(f"  ✓ pehle se downloaded: {out}  ({probe_dur(out):.0f}s)", "g"))
            return out
    except Exception:
        pass
    fmt = f"bv*[height<={max_h}]+ba/b[height<={max_h}]/b"
    base = os.path.splitext(out)[0]
    for old in [out] + [base + x for x in (".mkv", ".webm", ".mp4.mkv", ".mp4.webm", ".part")]:
        if os.path.exists(old):
            os.remove(old)                                     # purani/adhoori file hatao
    cmd = [*YTDLP_CMD, "-f", fmt, "--merge-output-format", "mp4", "--no-playlist",
           "--no-part", "-o", base + ".%(ext)s"]
    if section:
        cmd += ["--download-sections", section if section.startswith("*") else f"*{section}"]
        if keyframes:
            cmd += ["--force-keyframes-at-cuts"]
    cmd += [url]
    print(col(f"  ↓ download: {url}  {section or '(full)'}", "c"))
    run(cmd, quiet=False)
    # yt-dlp extension guess — exact out file dhoondo
    if os.path.exists(out) and probe_dur(out) <= 0:
        raise SystemExit(col(f"✗ download kharab hai: {out}", "r"))
    if not os.path.exists(out):
        for ext in (".mkv", ".webm", ".mov", ".m4v"):
            if os.path.exists(base + ext):
                # mp4 container mein daalo (copy, re-encode nahi)
                r = subprocess.run([FFMPEG, "-y", "-v", "error", "-i", base + ext, "-c", "copy", out])
                if r.returncode != 0:
                    run([FFMPEG, "-y", "-v", "error", "-i", base + ext, "-c:v", "libx264", "-preset", "veryfast",
                         "-crf", "20", "-c:a", "aac", out])
                os.remove(base + ext)
                break
    if not os.path.exists(out) or probe_dur(out) <= 0:
        raise SystemExit(col("✗ download nahi hua (video private/age-restricted? link check karo).", "r"))
    json.dump(want, open(meta, "w"))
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
