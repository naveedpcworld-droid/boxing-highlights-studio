#!/usr/bin/env python3
"""audio_pro.py — PREMIUM awaaz (VoteSport / BLTV level): narrator voice, music bed, SFX pack.
Student ki APNI ElevenLabs key (studio/config.env: ELEVENLABS_API_KEY=...). Key na ho -> free fallback
(edge-tts voice, synthesized SFX, music nahi) — chalega, lekin "premium" nahi lagega.

  python3 studio/tools/audio_pro.py check                     # key + bache characters
  python3 studio/tools/audio_pro.py sfx                       # SFX pack ek dafa (studio/templates/.sfx/)
  python3 studio/tools/audio_pro.py music "dark cinematic hip hop, boxing documentary" --sec 180 --out bed.mp3

Voices (premade, har account mein): Brian nPczCjzI2devNBz1zQrb (deep, resonant — DEFAULT) ·
Adam pNInz6obpgDQGcFmaJgB (dominant) · George JBFqnCBsd6RMkjVDRZzb (british storyteller) · Daniel onwK4e9ZLuTAKqWW03F9 (broadcaster)
"""
import argparse, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import STUDIO, col, ensure

API = "https://api.elevenlabs.io/v1"
SFX_DIR = os.path.join(STUDIO, "templates", ".sfx")
DEFAULT_VOICE = "nPczCjzI2devNBz1zQrb"           # Brian — deep, resonant narrator

SFX_PACK = {
    "impact": ("cinematic boxing punch impact, deep sub bass boom, punchy and heavy, no music", 1.4),
    "whoosh": ("fast cinematic whoosh transition, airy swoosh, short", 0.8),
    "bell":   ("boxing ring bell, single clear ding ding, arena", 2.0),
    "riser":  ("short tension riser into a hit, cinematic trailer", 2.0),
    "boom":   ("huge trailer boom hit with long reverb tail, cinematic", 2.5),
    "crowd":  ("arena crowd roar swells after a knockout, cheering", 3.0),
}

MUSIC_PROMPTS = {
    "countdown": "Dark cinematic hip hop instrumental for a boxing knockout countdown, heavy 808 bass, hard drums, tense strings, 90 BPM, no vocals",
    "night": "Epic dark orchestral and hybrid trailer instrumental for a boxing fight documentary, building tension, big drums, no vocals",
    "story": "Aggressive dark trap and cinematic strings instrumental for a fighter documentary, heavy bass, menacing, 85 BPM, no vocals",
    "life": "Emotional cinematic documentary instrumental, piano and strings building into epic drums, inspiring and dark, no vocals",
    "greatest-hits": "Classic boom bap hip hop instrumental with cinematic strings for a boxing career documentary, 88 BPM, no vocals",
    "fast": "High energy aggressive phonk / trap instrumental for fast boxing knockout compilation, heavy bass, 140 BPM, no vocals",
}


def key():
    p = os.path.join(STUDIO, "config.env")
    if os.path.exists(p):
        for ln in open(p):
            if ln.strip().startswith("ELEVENLABS_API_KEY="):
                v = ln.split("=", 1)[1].strip().strip('"').strip("'")
                if v:
                    return v
    return os.environ.get("ELEVENLABS_API_KEY")


def voice_id():
    p = os.path.join(STUDIO, "config.env")
    if os.path.exists(p):
        for ln in open(p):
            if ln.strip().startswith("ELEVENLABS_VOICE_ID="):
                v = ln.split("=", 1)[1].strip().strip('"')
                if v:
                    return v
    return DEFAULT_VOICE


def _post(path, body, out, timeout=600):
    k = key()
    if not k:
        raise RuntimeError("ELEVENLABS_API_KEY nahi (studio/config.env)")
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": k, "content-type": "application/json", "accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=timeout) as r, open(out + ".part", "wb") as f:
        f.write(r.read())
    os.replace(out + ".part", out)
    return out


def tts(text, out, voice=None):
    """Narrator line — documentary style (thoda dramatic, stable)."""
    return _post(f"/text-to-speech/{voice or voice_id()}?output_format=mp3_44100_128",
                 {"text": text, "model_id": "eleven_multilingual_v2",
                  "voice_settings": {"stability": 0.42, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}},
                 out)


def sfx_pack(force=False):
    """Premium SFX (ek dafa, cache). Key na ho -> {} (commentary.py ki synthesized SFX chalegi)."""
    ensure(SFX_DIR)
    out = {}
    if not key():
        return out
    for name, (prompt, dur) in SFX_PACK.items():
        p = os.path.join(SFX_DIR, f"{name}.mp3")
        if force or not os.path.exists(p):
            try:
                _post("/sound-generation", {"text": prompt, "duration_seconds": dur, "prompt_influence": 0.5}, p, 120)
                print(col(f"  ✓ sfx {name}", "g"))
            except Exception as e:
                print(col(f"  ⚠️ sfx {name}: {e}", "y"))
                continue
        out[name] = p
    return out


def music(prompt, seconds, out):
    """Instrumental music bed (ElevenLabs Music). 10-300s; lambi video mein loop hota hai."""
    seconds = int(max(10, min(300, seconds)))
    return _post("/music", {"prompt": prompt, "music_length_ms": seconds * 1000, "force_instrumental": True}, out, 900)


def check():
    k = key()
    if not k:
        print(col("❌ ELEVENLABS_API_KEY nahi — studio/config.env mein daalo (student ki APNI key).", "r"))
        return False
    req = urllib.request.Request(API + "/user/subscription", headers={"xi-api-key": k})
    j = json.load(urllib.request.urlopen(req, timeout=30))
    print(col(f"✅ ElevenLabs: tier {j.get('tier')} · {j.get('character_limit', 0) - j.get('character_count', 0)} characters bache", "g"))
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["check", "sfx", "music"])
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--sec", type=int, default=120)
    ap.add_argument("--out", default="music.mp3")
    a = ap.parse_args()
    if a.action == "check":
        check()
    elif a.action == "sfx":
        print(sfx_pack(force=True))
    else:
        print(music(a.prompt or MUSIC_PROMPTS["story"], a.sec, a.out))
