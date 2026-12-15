#!/usr/bin/env python3
"""action.py — fight ke "best moments" dhoondo (bina dekhe).

Tareeqa: crowd ki awaaz ka loudness (RMS) sabse bade lamhe (bade punch / knockdown /
KO) pe charhta hai. Audio ko decode kar ke per-second RMS nikalte hain, top-N loud
windows chunte hain (aapas mein kam se kam min_gap door), har ek ek clip ban jaati.

Agar numpy/audio na ho to evenly-spaced fallback.
"""
import os, sys, subprocess, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, probe_dur, col


def _rms_per_sec(video, sr=8000):
    """Mono PCM decode -> per-second RMS list."""
    try:
        import numpy as np
    except Exception:
        return None
    p = subprocess.run([FFMPEG, "-v", "error", "-i", video, "-vn", "-ac", "1",
                        "-ar", str(sr), "-f", "s16le", "-"], stdout=subprocess.PIPE)
    raw = p.stdout
    if not raw:
        return None
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    n = len(a) // sr
    if n < 2:
        return None
    a = a[:n * sr].reshape(n, sr)
    return np.sqrt((a ** 2).mean(axis=1))  # per-second rms, length = n seconds


def find_clips(video, n_clips=10, clip_len=3.0, min_gap=4.0, head=4.0, tail=3.0):
    """Return sorted list of clip START times (seconds)."""
    dur = probe_dur(video)
    usable_end = max(0.0, dur - clip_len - tail)
    rms = _rms_per_sec(video)

    picks = []
    if rms is not None and len(rms) > 5:
        import numpy as np
        order = np.argsort(rms)[::-1]           # loudest second first
        for sec in order:
            t = float(sec)
            if t < head or t > usable_end:
                continue
            start = max(head, t - clip_len / 2)
            if all(abs(start - p) >= min_gap for p in picks):
                picks.append(start)
            if len(picks) >= n_clips:
                break

    if len(picks) < n_clips:                    # fallback: evenly spaced
        span = max(1.0, usable_end - head)
        need = n_clips - len(picks)
        for i in range(need):
            start = head + span * (i + 0.5) / max(need, 1)
            if all(abs(start - p) >= min_gap for p in picks):
                picks.append(start)

    picks = sorted(set(round(p, 2) for p in picks))[:n_clips]
    return picks


if __name__ == "__main__":
    v = sys.argv[1]
    cs = find_clips(v, int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    print(col(f"  {len(cs)} action moments: {cs}", "c"))
