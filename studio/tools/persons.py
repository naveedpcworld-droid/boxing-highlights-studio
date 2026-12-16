#!/usr/bin/env python3
"""persons.py — fighters kahan hain (YOLOX person detector, OpenCV DNN). Vertical/square formats ka crop isi se:
saare fighters (sab se bade 2 log) hamesha frame ke andar -> chehre/jism kabhi nahi katte. Crowd (chhote log) ignore.

Model (36 MB) pehli dafa khud download: studio/templates/.models/yolox_s.onnx (opencv_zoo, Apache-2.0).
OpenCV na ho (`pip install opencv-python-headless`) to render.py purana motion tareeqa use karta hai.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, STUDIO

MODEL = os.path.join(STUDIO, "templates", ".models", "yolox_s.onnx")
URL = "https://github.com/opencv/opencv_zoo/raw/main/models/object_detection_yolox/object_detection_yolox_2022nov.onnx"
S = 640
_net = None


def available():
    try:
        import cv2, numpy  # noqa
        return hasattr(cv2, "dnn")
    except Exception:
        return False


def _load():
    global _net
    if _net is None:
        import cv2
        if not os.path.exists(MODEL):
            import urllib.request
            os.makedirs(os.path.dirname(MODEL), exist_ok=True)
            print("  ⬇️  person-detector model (36 MB, ek dafa) ...", flush=True)
            urllib.request.urlretrieve(URL, MODEL + ".part")
            os.replace(MODEL + ".part", MODEL)
        _net = cv2.dnn.readNet(MODEL)
    return _net


def _grab(video, t, w=960):
    p = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                        "-vf", f"scale={w}:-2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    import numpy as np
    n = len(p.stdout)
    if not n:
        return None
    h = n // (w * 3)
    return np.frombuffer(p.stdout, np.uint8)[: w * h * 3].reshape(h, w, 3)


def detect(img, thr=0.4):
    import cv2, numpy as np
    net = _load()
    h, w = img.shape[:2]
    r = min(S / h, S / w)
    pad = np.full((S, S, 3), 114, np.uint8)
    rs = cv2.resize(img, (int(w * r), int(h * r)))
    pad[:rs.shape[0], :rs.shape[1]] = rs
    net.setInput(cv2.dnn.blobFromImage(pad.astype(np.float32), 1.0, (S, S), swapRB=False))
    out = net.forward()[0]
    g, st = [], []
    for s in (8, 16, 32):
        n = S // s
        yy, xx = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
        g.append(np.stack([xx, yy], -1).reshape(-1, 2))
        st.append(np.full((n * n, 1), s))
    g, st = np.concatenate(g), np.concatenate(st)
    xy = (out[:, :2] + g) * st
    wh = np.exp(out[:, 2:4]) * st
    sc = out[:, 4] * out[:, 5]                                    # class 0 = person
    k = sc > thr
    b = np.concatenate([xy - wh / 2, wh], 1)[k] / r
    s = sc[k]
    idx = cv2.dnn.NMSBoxes(b.tolist(), s.tolist(), thr, 0.5)
    return [tuple(b[i]) for i in np.array(idx).flatten()] if len(idx) else []


def fighter_extent(video, s, e, box=(0, 0, 1, 1)):
    """(x0, x1) 0..1 (poori file ki chaurai mein) jis mein clip ke fighters hain, ya None (kuch na mila)."""
    cache_p = video + ".persons.json"
    try:
        cache = json.load(open(cache_p))
    except Exception:
        cache = {}
    key = f"{s:.2f}-{e:.2f}"
    if key in cache:
        v = cache[key]
        return tuple(v) if v else None
    xs = []
    for t in (s + 0.2, (s + e) / 2, max(s, e - 0.3)):
        img = _grab(video, t)
        if img is None:
            continue
        H, W = img.shape[:2]
        bx0, by0, bx1, by1 = box
        big = [b for b in detect(img) if b[3] >= 0.30 * H * (by1 - by0) or b[2] >= 0.30 * W * (bx1 - bx0)]
        big = sorted(big, key=lambda b: -b[2] * b[3])[:2]       # sab se bade 2 = fighters (ref aksar peeche/chhota)
        for x, y, w, h in big:
            xs += [x / W, (x + w) / W]
    res = None
    if xs:
        x0, x1 = max(0.0, min(xs) - 0.04), min(1.0, max(xs) + 0.04)
        res = (round(x0, 4), round(x1, 4))
    cache[key] = list(res) if res else None
    try:
        json.dump(cache, open(cache_p, "w"))
    except Exception:
        pass
    return res
