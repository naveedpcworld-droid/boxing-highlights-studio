#!/usr/bin/env python3
"""Common helpers — paths, ffmpeg/ffprobe, chhote utils. (Roman Urdu comments)"""
import os, shutil, subprocess, sys, json

# ---- paths ----
TOOLS = os.path.dirname(os.path.abspath(__file__))      # studio/tools
STUDIO = os.path.dirname(TOOLS)                           # studio
ROOT = os.path.dirname(STUDIO)                            # repo root
PROJECTS = os.path.join(STUDIO, "projects")
TEMPLATES_DIR = os.path.join(STUDIO, "templates")

C = dict(g="\033[92m", y="\033[93m", r="\033[91m", b="\033[90m", c="\033[96m", x="\033[0m")


def col(s, k="x"):
    return f"{C.get(k, '')}{s}{C['x']}"


def _find(bin_names):
    for b in bin_names:
        p = shutil.which(b)
        if p:
            return p
    return bin_names[0]


FFMPEG = _find(["ffmpeg"])
FFPROBE = _find(["ffprobe"])
YTDLP = _find(["yt-dlp", "yt_dlp"])


def ensure(d):
    os.makedirs(d, exist_ok=True)
    return d


def run(cmd, quiet=True):
    """ffmpeg/yt-dlp chalao; fail pe clean error."""
    r = subprocess.run(cmd, stdout=(subprocess.DEVNULL if quiet else None),
                       stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        tail = "\n".join((r.stderr or "").strip().splitlines()[-4:])
        raise SystemExit(col(f"\n✗ command fail:\n{tail}\n", "r"))
    return r


def probe_dur(path):
    try:
        out = subprocess.check_output([FFPROBE, "-v", "error", "-show_entries",
                                       "format=duration", "-of", "csv=p=0", path], text=True)
        return float(out.strip())
    except Exception:
        return 0.0


def probe_wh(path):
    try:
        out = subprocess.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0",
                                       "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", path], text=True)
        w, h = out.strip().split("x")[:2]
        return int(w), int(h)
    except Exception:
        return 1280, 720


def project_dir(name):
    return ensure(os.path.join(PROJECTS, name))
