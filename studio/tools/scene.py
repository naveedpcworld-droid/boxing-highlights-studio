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


def gray_frames(video, fps=4, w=64, h=36):
    """Chhote gray frames (fps=4, 64x36) — ek dafa decode, `<video>.motion.npy` mein cache.
    Isi se action score bhi aur smart-crop (fighters kahan hain) bhi nikalta hai."""
    import numpy as np
    cache = video + f".motion{fps}.npy"
    try:
        if os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(video):
            return np.load(cache)
    except Exception:
        pass
    p = subprocess.run([FFMPEG, "-v", "error", "-i", video, "-an",
                        "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "gray",
                        "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    buf = np.frombuffer(p.stdout, dtype=np.uint8)
    nf = len(buf) // (w * h)
    if nf < 3:
        return None
    fr = buf[:nf * w * h].reshape(nf, h, w)
    try:
        np.save(cache, fr)
    except Exception:
        pass
    return fr


def _motion_activity(video, fps=4, w=64, h=36):
    import numpy as np
    fr = gray_frames(video, fps, w, h)
    if fr is None:
        return None
    frames = fr.reshape(len(fr), -1).astype(np.float32)
    diff = np.abs(np.diff(frames, axis=0)).mean(axis=1)      # per-frame motion
    diff = np.concatenate([[diff[0]], diff])
    fpb = max(1, int(round(fps * BIN)))                      # frames per bin
    m = len(diff) // fpb
    if m < 2:
        return None
    return diff[:m * fpb].reshape(m, fpb).mean(axis=1)


def content_box(video, fps=4):
    """Kaale bars (letterbox/pillarbox) ke andar asli tasveer ka dabba (x0, y0, x1, y1) 0..1.
    Purani 4:3 fights aksar 16:9 file mein kaale side bars ke saath hoti hain."""
    import numpy as np
    fr = gray_frames(video, fps)
    if fr is None or len(fr) < 10:
        return 0.0, 0.0, 1.0, 1.0
    f = fr[::max(1, len(fr) // 400)].astype(np.float32)
    colm, colsd = f.mean(axis=(0, 1)), f.std(axis=0).mean(axis=0)
    rowm, rowsd = f.mean(axis=(0, 2)), f.std(axis=0).mean(axis=1)
    live_c = (colm > 22) | (colsd > 8)
    live_r = (rowm > 22) | (rowsd > 8)
    if live_c.sum() < 8 or live_r.sum() < 6:
        return 0.0, 0.0, 1.0, 1.0
    w, h = len(colm), len(rowm)
    xs, ys = np.where(live_c)[0], np.where(live_r)[0]
    x0, x1 = xs[0] / w, (xs[-1] + 1) / w
    y0, y1 = ys[0] / h, (ys[-1] + 1) / h
    # 64px grid mota hai: andar ki taraf 1 cell ka aadha kaato (bar ki patli lakeer na rahe)
    x0 = x0 + (0.5 / w if x0 > 0 else 0)
    x1 = x1 - (0.5 / w if x1 < 1 else 0)
    y0 = y0 + (0.5 / h if y0 > 0 else 0)
    y1 = y1 - (0.5 / h if y1 < 1 else 0)
    if x1 - x0 < 0.4 or y1 - y0 < 0.4:
        return 0.0, 0.0, 1.0, 1.0
    m = 0.008                                                # bar ka kinara bilkul na dikhe
    return (round(float(x0 + (m if x0 > 0 else 0)), 4), round(float(y0 + (m if y0 > 0 else 0)), 4),
            round(float(x1 - (m if x1 < 1 else 0)), 4), round(float(y1 - (m if y1 < 1 else 0)), 4))


def action_extent(video, s, e, fps=4):
    """Segment [s,e] mein action (dono fighters) frame ki chaurai mein kahan hai.
    Return (x0, x1) 0..1 — motion energy ke 4%..96% hisse + margin. Camera pan / pura frame
    hile to (0,1) = pura frame rakho (kuch crop nahi)."""
    import numpy as np
    fr = gray_frames(video, fps)
    if fr is None:
        return 0.0, 1.0
    a, b = max(1, int(s * fps)), min(len(fr), int(e * fps) + 1)
    if b - a < 2:
        return 0.0, 1.0
    seg = fr[a - 1:b].astype(np.float32)
    d = np.abs(np.diff(seg, axis=0))                         # (n, h, w)
    d = np.where(d > 12, d, 0)                               # noise/compression hata do
    col = d.sum(axis=(0, 1))
    tot = col.sum()
    if tot <= 0:
        return 0.0, 1.0
    c = np.cumsum(col) / tot
    w = len(col)
    x0 = float(np.searchsorted(c, 0.04)) / w
    x1 = float(np.searchsorted(c, 0.96) + 1) / w
    pad = 0.07                                               # chehre/haath ke liye safety margin
    x0, x1 = max(0.0, x0 - pad), min(1.0, x1 + pad)
    # bahut chaura spread (pan / crowd) = pura frame
    if x1 - x0 > 0.85:
        return 0.0, 1.0
    return x0, x1


def ringness(video, fps=4):
    """Har 0.5s bin: kya ye RING ka wide shot hai (fight) ya close-up (corner / rest / trainer / bucket)?
    Fight ka zyada hissa wide ring camera hota hai -> us ki median tasveer se milta-julta frame = ring.
    Saath ring ki rassiyon (horizontal edges) ka score. Adaptive: har fight ke apne percentiles se 0..1."""
    import numpy as np
    fr = gray_frames(video, fps)
    if fr is None:
        return None
    f = fr.astype(np.float32)
    n = len(f)
    mid = f[int(n * 0.1):int(n * 0.9)] if n > 40 else f
    ref = np.median(mid[::4], axis=0)
    sim = 1 - np.abs(f - ref).reshape(n, -1).mean(axis=1) / 128.0
    edge = np.abs(np.diff(f, axis=1)).reshape(n, -1).mean(axis=1) / 100.0
    r = sim + edge
    fpb = max(1, int(round(fps * BIN)))
    m = n // fpb
    r = r[:m * fpb].reshape(m, fpb).mean(axis=1)
    r = np.convolve(r, np.ones(9) / 9, mode="same")            # ~4.5s: corner/rest lamba hota hai
    lo, hi = np.percentile(r, 20), np.percentile(r, 55)
    return np.clip((r - lo) / (hi - lo + 1e-9), 0.1, 1.0)


_ACT = {}


def activity(video, motion_w=0.65):
    """0.5s bins ka combined action score (motion + crowd awaaz) x ring-shot weight, 0..1."""
    key = (os.path.abspath(video), motion_w, os.path.getmtime(video))
    if key not in _ACT:
        _ACT[key] = _activity(video, motion_w)
    return _ACT[key]


def _activity(video, motion_w=0.65):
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

    def nz(x):
        x = x[:n] - x[:n].min()
        return x / (x.max() + 1e-9)
    act = motion_w * nz(mot) + (1 - motion_w) * nz(aud)
    # VHS static / replay wipe / scene-cut glitch: poora frame ek dam badle -> action nahi
    m = mot[:n]
    act = np.where(m > np.percentile(m, 99.3), act * 0.25, act)
    # glitch (tape static / dropout / replay flash): 1 second ke andar 2 bade jump -> wahan se clip mat lo
    fr = gray_frames(video)
    if fr is not None and len(fr) > 4:
        f = fr.reshape(len(fr), -1).astype(np.float32)
        jump = np.abs(np.diff(f, axis=0)).mean(axis=1)
        big = np.where(jump > max(28.0, np.percentile(jump, 98)))[0]
        for x, y in zip(big[:-1], big[1:]):
            if y - x <= 4:                                  # 4 frames = 1s @4fps
                bi = int(x / (4 * BIN))
                act[max(0, bi - 4):bi + 6] *= 0.05
    rg = ringness(video)
    if rg is not None:
        k = min(len(act), len(rg))
        act = act[:k] * rg[:k]
    return act


def find_ko_peak(video, start=None, end=None, tail_frac=0.35):
    """KO / fight-ending lamha: video ke aakhri `tail_frac` hisse (ya start-end) mein sab se zor ka action.
    Return peak second. Claude contact sheet (sheet.py) se zaroor check kare."""
    import numpy as np
    act = activity(video)
    if act is None:
        return None
    dur = len(act) * BIN
    lo = start if start is not None else dur * (1 - tail_frac)
    hi = end if end is not None else dur
    a, b = int(lo / BIN), max(int(lo / BIN) + 1, int(hi / BIN))
    sm = np.convolve(act, np.ones(5) / 5, mode="same")       # 2.5s smoothing — ek bada lamha, ek spike nahi
    i = a + int(np.argmax(sm[a:b]))
    return round(i * BIN, 2)


def score_window(video, s, e):
    """Kisi hisse (jaise ek round) ka action score = top 30% bins ka average."""
    import numpy as np
    act = activity(video)
    if act is None:
        return 0.0
    x = act[int(s / BIN):max(int(s / BIN) + 1, int(e / BIN))]
    if len(x) == 0:
        return 0.0
    k = max(1, int(len(x) * 0.3))
    return float(np.sort(x)[-k:].mean())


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
    act = activity(video, motion_w)
    if act is None:
        return None
    mot = _motion_activity(video)
    mot = np.zeros_like(act) if mot is None else mot

    def nz(x):
        x = x - x.min()
        return x / (x.max() + 1e-9)

    n = min(len(act), len(mot))
    act, mot_n = act[:n], nz(mot[:n])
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
