#!/bin/sh
# EGO Lite browser (scraping / research ke liye) — Mac installer. Official CDN se download.
#   sh tools/ego/install-mac.sh
# Install ke baad EGO Lite khulega: onboarding poori karo (Chrome se import optional) -> `ego-browser` command ban jata hai.
set -eu
if command -v ego-browser >/dev/null 2>&1 || [ -x "$HOME/.local/bin/ego-browser" ]; then
  echo "✅ EGO Lite pehle se installed hai."; open -a "ego lite" 2>/dev/null || true; exit 0
fi
if [ "$(uname -m)" = "arm64" ]; then ARCH=arm64; else ARCH=x64; fi
URL="https://cdn.ego.app/setup/macos/$ARCH/egolite-fHoqgZ74bOEM.dmg"
TMP=$(mktemp -d); MNT="$TMP/mnt"
cleanup() { hdiutil detach "$MNT" -quiet >/dev/null 2>&1 || true; rm -rf "$TMP"; }
trap cleanup EXIT
echo "⬇️  EGO Lite download ($ARCH) ..."
curl -fL --retry 3 -o "$TMP/egolite.dmg" "$URL"
mkdir -p "$MNT"
hdiutil attach "$TMP/egolite.dmg" -nobrowse -quiet -mountpoint "$MNT"
APP=$(find "$MNT" -maxdepth 2 -name "*.app" | head -1)
[ -n "$APP" ] || { echo "❌ DMG mein app nahi mili"; exit 1; }
DEST=/Applications
cp -R "$APP" "$DEST/" 2>/dev/null || { DEST="$HOME/Applications"; mkdir -p "$DEST"; cp -R "$APP" "$DEST/"; }
xattr -dr com.apple.quarantine "$DEST/$(basename "$APP")" >/dev/null 2>&1 || true
echo "✅ installed: $DEST/$(basename "$APP") — ab app khul rahi hai, onboarding poori karo."
open "$DEST/$(basename "$APP")"
