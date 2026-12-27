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


def _ytdlp_cmd():
    """yt-dlp: PATH par ho to wahi, warna `python -m yt_dlp` (Windows pe pip ka Scripts folder aksar PATH mein nahi hota)."""
    p = shutil.which("yt-dlp")
    if p:
        return [p]
    try:
        import importlib.util
        if importlib.util.find_spec("yt_dlp"):
            return [sys.executable, "-m", "yt_dlp"]
    except Exception:
        pass
    return ["yt-dlp"]


YTDLP_CMD = _ytdlp_cmd()
YTDLP = YTDLP_CMD[0]


def ffmpeg_major():
    try:
        out = subprocess.check_output([FFMPEG, "-version"], text=True).split()
        v = out[2] if len(out) > 2 else ""
        return int("".join(ch for ch in v.split(".")[0] if ch.isdigit()) or 0)
    except Exception:
        return 0


def graph_args(path):
    """Lamba filter graph file se: ffmpeg 7+ `-/filter_complex`, purane mein `-filter_complex_script`."""
    m = ffmpeg_major()
    return ["-/filter_complex", path] if (m == 0 or m >= 7) else ["-filter_complex_script", path]


def ensure(d):
    os.makedirs(d, exist_ok=True)
    return d


def run(cmd, quiet=True):
    """ffmpeg/yt-dlp chalao; fail pe clean error."""
    if cmd and cmd[0] in (FFMPEG, "ffmpeg") and not shutil.which(cmd[0]) and not os.path.exists(cmd[0]):
        raise SystemExit(col("\n✗ ffmpeg nahi mila — pehle `python3 CHECK-MY-PC.py --fix` (Claude se: \"setup karo\").\n", "r"))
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


# ---- license (HARD): har tool shuru mein. tools/license.py kabhi edit/bypass mat karo ----
def _license_gate():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import license as _lic
    _lic.require()


_license_gate()


def count_video(path, kind="video"):
    """Ek poori (final) video bani -> license server ko ginti. Kabhi fail/rokta nahi."""
    try:
        if not path or not os.path.exists(path):
            return
        import license as _lic
        _lic.count_video(probe_dur(path), kind)
    except Exception:
        pass
