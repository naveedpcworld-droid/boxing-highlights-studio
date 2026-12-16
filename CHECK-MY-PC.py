#!/usr/bin/env python3
"""PC check — sab zaroori cheezein installed hain? (Mac + Windows)

    python3 CHECK-MY-PC.py          (Windows: py CHECK-MY-PC.py)
    python3 CHECK-MY-PC.py --fix    jo ❌ hai woh khud install (ffmpeg + python packages)
"""
import os, platform, shutil, subprocess, sys

OK, BAD = "✅", "❌"
WIN = platform.system() == "Windows"
FIX = "--fix" in sys.argv
PKGS = ["yt-dlp", "numpy", "openpyxl"]      # tool ke python packages
bad = 0


def line(ok, name, msg=""):
    global bad
    bad += 0 if ok else 1
    print(f"{OK if ok else BAD} {name:<14} {msg}")


def install_ffmpeg():
    if WIN:
        if shutil.which("winget"):
            subprocess.run(["winget", "install", "-e", "--id", "Gyan.FFmpeg",
                            "--accept-source-agreements", "--accept-package-agreements", "--silent"])
        else:
            print("   ❌ winget nahi — ffmpeg haath se install karo (ffmpeg.org)")
    else:
        brew = shutil.which("brew") or next((b for b in ("/opt/homebrew/bin/brew", "/usr/local/bin/brew")
                                             if os.path.exists(b)), None)
        if brew:
            subprocess.run([brew, "install", "ffmpeg"])
        else:
            print('   ❌ Homebrew nahi — pehle: /bin/bash -c "$(curl -fsSL '
                  'https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')


print("\n=== 1. PROGRAMS ===")
line(sys.version_info >= (3, 9), "python", sys.version.split()[0])
if FIX and not shutil.which("ffmpeg"):
    install_ffmpeg()
line(bool(shutil.which("ffmpeg")), "ffmpeg", shutil.which("ffmpeg") or "-> install")
line(bool(shutil.which("ffprobe")), "ffprobe", shutil.which("ffprobe") or "(ffmpeg ke sath aata hai)")

print("\n=== 2. PYTHON PACKAGES ===")
import importlib.util as iu
mods = {"yt-dlp": "yt_dlp", "numpy": "numpy", "openpyxl": "openpyxl"}
missing = [p for p in PKGS if iu.find_spec(mods[p]) is None]
if FIX and missing:
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", *missing])
    missing = [p for p in PKGS if iu.find_spec(mods[p]) is None]
for p in PKGS:
    line(iu.find_spec(mods[p]) is not None, p, "" if iu.find_spec(mods[p]) else "-> pip install")

print()
if bad:
    print(f"❌ {bad} cheez missing. `python3 CHECK-MY-PC.py --fix` chalao.")
    sys.exit(1)
print("✅ Sab ready! Ab Claude se kaho: \"highlight banao\".")
