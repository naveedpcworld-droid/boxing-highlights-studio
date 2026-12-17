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


# ---------------- FACES (YuNet) — photos / thumbnails / QC: chehra kabhi na kate ----------------
FACE_MODEL = os.path.join(STUDIO, "templates", ".models", "yunet.onnx")
FACE_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"


def faces(img_bgr, min_frac=0.05, thr=0.75):
    """[(x, y, w, h), ...] bade chehre (frame ki chhoti side ka >= min_frac). img = numpy BGR."""
    import cv2
    if not os.path.exists(FACE_MODEL):
        import urllib.request
        os.makedirs(os.path.dirname(FACE_MODEL), exist_ok=True)
        urllib.request.urlretrieve(FACE_URL, FACE_MODEL + ".part")
        os.replace(FACE_MODEL + ".part", FACE_MODEL)
    h, w = img_bgr.shape[:2]
    sc = 960 / max(h, w) if max(h, w) > 960 else 1.0
    im = cv2.resize(img_bgr, (int(w * sc), int(h * sc))) if sc != 1.0 else img_bgr
    det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (im.shape[1], im.shape[0]), thr, 0.3, 5000)
    _, r = det.detect(im)
    out = []
    for f in (r if r is not None else []):
        x, y, fw, fh = [float(v) / sc for v in f[:4]]
        if fh >= min_frac * min(h, w):
            out.append((x, y, fw, fh))
    return out


def smart_crop(src_path, aspect, out_path):
    """Photo ko `aspect` (W/H) mein kaato — saare bade chehre poore andar (upar 0.8x, neeche 2.2x face jagah).
    Na ho sake (chehra/chehre fit na hon) ya chehra na mile -> None (caller poori tasveer blur bg par dikhaye)."""
    import cv2
    img = cv2.imread(src_path)
    if img is None:
        return None
    H, W = img.shape[:2]
    fs = faces(img, 0.04)
    if not fs:
        return None
    big = max(f[3] for f in fs)
    fs = [f for f in fs if f[3] >= 0.5 * big]               # chhote / aadhe chehre (peeche wale log) ignore
    x0 = min(f[0] for f in fs); x1 = max(f[0] + f[2] for f in fs)
    fh = big
    y0 = max(0, min(f[1] for f in fs) - 0.6 * fh)
    y1 = min(H, max(f[1] + f[3] for f in fs) + 0.35 * fh)    # zaroori: poora chehra + thodi thodi (chest optional)
    x0, x1 = max(0, x0 - 0.35 * fh), min(W, x1 + 0.35 * fh)
    # sab se bada crop jo aspect par ho aur image ke andar
    if W / H > aspect:
        ch, cw = H, H * aspect
    else:
        cw, ch = W, W / aspect
    if cw < (x1 - x0) or ch < (y1 - y0):
        return None
    cx = min(max((x0 + x1) / 2 - cw / 2, 0), W - cw)
    # chehre ke upar margin, chehra upar wale ~40% mein
    cy = min(max(y0 - 0.10 * ch, 0), H - ch)
    if cy > y0 or cy + ch < y1:
        return None
    crop = img[int(cy):int(cy + ch), int(cx):int(cx + cw)]
    cv2.imwrite(out_path, crop, [cv2.IMWRITE_JPEG_QUALITY, 93])
    return out_path


def face_cut_qc(out_video, plan, plan_dir, timeline):
    """Har segment ke beech ka frame: output mein BADA chehra kinare par kata ho aur source mein poora ho -> FAIL.
    timeline = [(out_start, out_end, seg)]. Return list of problems."""
    import numpy as np
    probs = []
    inputs = [x if os.path.isabs(x) else os.path.join(plan_dir, x) for x in plan["inputs"]]

    def frame(path, t, still=False):
        if still:
            import cv2
            return cv2.imread(path)
        return _grab(path, t, 960)
    for a, b, sg in timeline:
        if sg.get("kind") == "card" and sg.get("style") != "chapter":
            continue
        tm = (a + b) / 2
        out_f = frame(out_video, tm)
        if out_f is None:
            continue
        H, W = out_f.shape[:2]
        # sirf asli tasveer wala hissa (vertical formats mein upar-neeche blur patti ko ignore)
        fgh = float(sg.get("_fgh") or 0)
        ratio = H / float(plan.get("_H") or H)
        top = (H - fgh * ratio) / 2 if fgh else 0
        bot = H - top
        big = [f for f in faces(out_f, 0.10) if f[3] >= 0.10 * H and top - 2 <= f[1] + f[3] / 2 <= bot + 2]
        cut = [f for f in big if f[1] < top + 2 or f[0] < 2 or f[0] + f[2] > W - 2 or f[1] + f[3] > bot - 2]
        if not cut:
            continue
        src = inputs[sg["in"]]
        still = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        sf = frame(src, (sg["s"] + sg["e"]) / 2, still)
        if sf is not None:
            sh, sw = sf.shape[:2]
            s_cut = [f for f in faces(sf, 0.06) if f[1] < 2 or f[0] < 2 or f[0] + f[2] > sw - 2 or f[1] + f[3] > sh - 2]
            if s_cut:
                continue                      # asli footage mein hi chehra kinare par tha — hamari galti nahi
        probs.append((round(tm, 1), sg.get("kind", "clip"), os.path.basename(src)))
    return probs
