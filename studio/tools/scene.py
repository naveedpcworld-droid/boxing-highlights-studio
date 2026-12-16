#!/usr/bin/env python3
"""scene.py — poore fight (ya broadcast) se ACTION segments dhoondo, rest/dead time skip.

Tareeqa: har 0.5s ke "bin" ke liye do cheezein naapte hain —
  • MOTION: video ko bahut chhota (64x36 gray) kar ke frame-to-frame farq (jitni
            hera-pheri utni action).
  • AUDIO : crowd/punch ki loudness (RMS).
Dono ko mila ke sabse ACTIVE bins rakhte hain. Rounds ke beech ka rest, corner time,
announcer, score-cards — ye sab low-motion/quiet hote hain, is liye apne-aap nikal
jaate hain. Chronological (start,end,is_low_motion) segments deta hai.

is_low_motion = True un segments par jinke paas action kam hai → build_long un par
thoda punch-in zoom laga deta hai (taake "slow" lamha bhi dekhne layak rahe).
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, probe_dur, col

BIN = 0.5  # seconds per analysis bin


def _audio_activity(video, sr=8000):
    import numpy as np
    p = subprocess.run([FFMPEG, "-v", "error", "-i", video, "-vn", "-ac", "1",
                        "-ar", str(sr), "-f", "s16le", "-"], stdout=subprocess.PIPE)
    a = np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32)
    per = int(sr * BIN)
    n = len(a) // per
    if n < 2:
        return None
    a = a[:n * per].reshape(n, per)
    return np.sqrt((a ** 2).mean(axis=1))


def _motion_activity(video, fps=4, w=64, h=36):
    import numpy as np
    p = subprocess.run([FFMPEG, "-v", "error", "-i", video, "-an",
                        "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "gray",
                        "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    buf = np.frombuffer(p.stdout, dtype=np.uint8)
    fsz = w * h
    nf = len(buf) // fsz
    if nf < 3:
        return None
    frames = buf[:nf * fsz].reshape(nf, fsz).astype(np.float32)
    diff = np.abs(np.diff(frames, axis=0)).mean(axis=1)      # per-frame motion
    diff = np.concatenate([[diff[0]], diff])
    fpb = max(1, int(round(fps * BIN)))                      # frames per bin
    m = len(diff) // fpb
    if m < 2:
        return None
    return diff[:m * fpb].reshape(m, fpb).mean(axis=1)


def find_action_segments(video, target_sec=600, motion_w=0.6,
                         pad=0.3, merge_gap=1.0, min_seg=1.0, floor_pct=50,
                         head_sec=0.0, end_sec=None):
    """Return [(start, end, is_low_motion), ...] chronological action segments.

    head_sec : shuru ke itne second skip (walkouts/intros).
    end_sec  : is waqt ke baad kuch nahi (fight khatam / KO ke baad ceremony skip).
    """
    import numpy as np
    aud = _audio_activity(video)
    mot = _motion_activity(video)
    if aud is None and mot is None:
        return None
    if aud is None:
        aud = np.zeros_like(mot)
    if mot is None:
        mot = np.zeros_like(aud)
    n = min(len(aud), len(mot))
    aud, mot = aud[:n], mot[:n]

    def nz(x):
        x = x - x.min()
        return x / (x.max() + 1e-9)

    act = motion_w * nz(mot) + (1 - motion_w) * nz(aud)

    # threshold: itne bins jitne target_sec ke liye chahiye, par floor_pct se neeche nahi
    order = np.argsort(act)[::-1]
    keep_bins = max(1, min(n, int(target_sec / BIN)))
    thr_target = act[order[keep_bins - 1]]
    thr_floor = np.percentile(act, floor_pct)
    thr = max(thr_target, thr_floor)
    active = act >= thr

    # window limits: intro/walkout head + post-fight (ceremony) tail
    if head_sec and head_sec > 0:
        active[:int(head_sec / BIN)] = False
    if end_sec:
        active[int(end_sec / BIN):] = False

    # contiguous active runs -> segments
    segs, i = [], 0
    while i < n:
        if active[i]:
            j = i
            while j < n and active[j]:
                j += 1
            segs.append([i * BIN, j * BIN, float(act[i:j].mean())])
            i = j
        else:
            i += 1
    if not segs:
        return None

    # merge small gaps
    merged = []
    for s, e, sc in segs:
        if merged and s - merged[-1][1] <= merge_gap:
            merged[-1][1] = e
            merged[-1][2] = max(merged[-1][2], sc)
        else:
            merged.append([s, e, sc])

    # pad + drop tiny
    dur = probe_dur(video)
    out = []
    for s, e, sc in merged:
        s2, e2 = max(0.0, s - pad), min(dur, e + pad)
        if e2 - s2 >= min_seg:
            out.append([round(s2, 2), round(e2, 2), sc])

    # low-motion flag = bottom 40% scored kept-segments
    if out:
        sc_sorted = sorted(x[2] for x in out)
        lowthr = sc_sorted[int(len(sc_sorted) * 0.4)]
        out = [(s, e, sc <= lowthr) for s, e, sc in out]
    return out


def find_action_clips(video, clip_len=3.0, gap=2.5, target_sec=460, motion_w=0.65,
                      head_sec=0.0, end_sec=None, floor_pct=40):
    """SHORT, SPACED clips (highlight pace). Har clip ~clip_len sec; do clips ke beech
    source mein kam se kam `gap` sec ka JUMP (continuous nahi) — copyright + pace ke liye.
    Sabse active lamhe chunta hai, rounds ka rest/quiet khud chhoot jaata hai.
    Return: [(start, end, is_low_motion), ...] chronological.
    """
    import numpy as np
    aud = _audio_activity(video)
    mot = _motion_activity(video)
    if aud is None and mot is None:
        return None
    if aud is None:
        aud = np.zeros_like(mot)
    if mot is None:
        mot = np.zeros_like(aud)
    n = min(len(aud), len(mot))
    aud, mot = aud[:n], mot[:n]

    def nz(x):
        x = x - x.min()
        return x / (x.max() + 1e-9)

    mot_n = nz(mot)
    act = motion_w * mot_n + (1 - motion_w) * nz(aud)
    dur = probe_dur(video)
    half = clip_len / 2.0
    lo_t = (head_sec or 0.0) + half
    hi_t = (end_sec if end_sec else dur) - half
    floor = np.percentile(act, floor_pct)
    n_clips = max(1, int(target_sec / clip_len))
    min_center_gap = clip_len + gap

    order = np.argsort(act)[::-1]
    picks = []
    for idx in order:
        t = idx * BIN
        if t < lo_t or t > hi_t:
            continue
        if act[idx] < floor:
            break
        if all(abs(t - pt) >= min_center_gap for pt in picks):
            picks.append(t)
        if len(picks) >= n_clips:
            break
    if not picks:
        return None

    sc = sorted(mot_n[int(round(t / BIN))] for t in picks)
    lowthr = sc[int(len(sc) * 0.4)]
    clips = []
    for t in sorted(picks):
        lo = bool(mot_n[int(round(t / BIN))] <= lowthr)
        clips.append((round(max(0.0, t - half), 2), round(min(dur, t + half), 2), lo))
    return clips


if __name__ == "__main__":
    v = sys.argv[1]
    tgt = float(sys.argv[2]) if len(sys.argv) > 2 else 600
    end = float(sys.argv[3]) if len(sys.argv) > 3 else None
    mode = sys.argv[4] if len(sys.argv) > 4 else "seg"
    if mode == "clips":
        segs = find_action_clips(v, target_sec=tgt, end_sec=end, head_sec=196)
    else:
        segs = find_action_segments(v, tgt, end_sec=end)
    tot = sum(e - s for s, e, _ in segs)
    print(col(f"  {len(segs)} segments · total {tot:.0f}s ({tot/60:.1f} min)", "c"))
    for s, e, lo in segs[:60]:
        print(f"   {s:7.1f} - {e:7.1f}  ({e-s:4.1f}s){'  [zoom]' if lo else ''}")
