#!/usr/bin/env python3
"""PC check — sab zaroori cheezein installed hain? (Mac + Windows)

    python3 CHECK-MY-PC.py          (Windows: py CHECK-MY-PC.py)
    python3 CHECK-MY-PC.py --fix    jo ❌ hai woh khud install (ffmpeg + python packages)
"""
import importlib, importlib.util as iu, os, platform, shutil, subprocess, sys

OK, BAD, OPT = "✅", "❌", "➖"
WIN = platform.system() == "Windows"
FIX = "--fix" in sys.argv
# tool ke python packages: pip naam -> import naam
PKGS = {"yt-dlp": "yt_dlp", "numpy": "numpy", "openpyxl": "openpyxl", "pillow": "PIL"}
OPTIONAL = {"edge-tts": "edge_tts", "opencv-python-headless": "cv2"}   # commentary voice · vertical fighter detector
bad = 0


def line(ok, name, msg="", optional=False):
    global bad
    if not ok and not optional:
        bad += 1
    print(f"{OK if ok else (OPT if optional else BAD)} {name:<14} {msg}")


def pip_install(pkgs):
    """pip install; Mac Homebrew Python 'externally-managed' error de to --user --break-system-packages."""
    base = [sys.executable, "-m", "pip", "install", "-U", *pkgs]
    r = subprocess.run(base, capture_output=True, text=True)
    if r.returncode != 0 and "externally-managed" in (r.stderr + r.stdout):
        r = subprocess.run(base + ["--user", "--break-system-packages"], capture_output=True, text=True)
    if r.returncode != 0:
        print("   ❌ pip install fail:\n   " + "\n   ".join((r.stderr or r.stdout).strip().splitlines()[-3:]))
    importlib.invalidate_caches()


def ffmpeg_version():
    try:
        v = subprocess.check_output(["ffmpeg", "-version"], text=True).split()[2]
        return v
    except Exception:
        return ""


def install_ffmpeg():
    if WIN:
        if shutil.which("winget"):
            subprocess.run(["winget", "install", "-e", "--id", "Gyan.FFmpeg",
                            "--accept-source-agreements", "--accept-package-agreements", "--silent"])
            print("   ℹ️  ffmpeg install hua — naya terminal / Claude Code dobara kholo taake PATH mein aa jaye.")
        else:
            print("   ❌ winget nahi — ffmpeg haath se install karo (https://www.gyan.dev/ffmpeg/builds/)")
    else:
        brew = shutil.which("brew") or next((b for b in ("/opt/homebrew/bin/brew", "/usr/local/bin/brew")
                                             if os.path.exists(b)), None)
        if brew:
            subprocess.run([brew, "install", "ffmpeg"])
        else:
            print('   ❌ Homebrew nahi — pehle: /bin/bash -c "$(curl -fsSL '
                  'https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')


print("\n=== 1. PROGRAMS ===")
line(sys.version_info >= (3, 9), "python", sys.version.split()[0] + ("" if sys.version_info >= (3, 9) else "  -> 3.9+ chahiye"))
if FIX and not shutil.which("ffmpeg"):
    install_ffmpeg()
v = ffmpeg_version()
line(bool(shutil.which("ffmpeg")), "ffmpeg", (shutil.which("ffmpeg") or "-> install") + (f"  (v{v})" if v else ""))
line(bool(shutil.which("ffprobe")), "ffprobe", shutil.which("ffprobe") or "(ffmpeg ke sath aata hai)")

print("\n=== 2. PYTHON PACKAGES ===")
missing = [p for p, m in PKGS.items() if iu.find_spec(m) is None]
if FIX and missing:
    pip_install(missing)
for p, m in PKGS.items():
    ok = iu.find_spec(m) is not None
    line(ok, p, "" if ok else "-> pip install " + p)

print("\n=== 3. OPTIONAL (commentary voice + research browser) ===")
omiss = [p for p, m in OPTIONAL.items() if iu.find_spec(m) is None]
if FIX and omiss:
    pip_install(omiss)
for p, m in OPTIONAL.items():
    ok = iu.find_spec(m) is not None
    msg = {"edge-tts": "free voice (koi key nahi)", "opencv-python-headless": "Shorts/Reels mein fighters ka smart crop"}[p]
    line(ok, p, msg if ok else msg + " — pip install " + p, optional=True)

ego = shutil.which("ego-browser") or (os.path.exists(os.path.expanduser("~/.local/bin/ego-browser")) and "~/.local/bin/ego-browser")
line(bool(ego), "EGO Lite", "research/scraping browser" if ego else
     ("install: sh tools/ego/install-mac.sh" if not WIN else
      "install: powershell -NoProfile -ExecutionPolicy Bypass -File tools\\ego\\install-windows.ps1"), optional=True)

print()
if bad:
    print(f"❌ {bad} cheez missing. `python3 CHECK-MY-PC.py --fix` chalao.")
    sys.exit(1)
print("✅ Sab ready! Ab Claude se kaho: \"highlight banao\".")
