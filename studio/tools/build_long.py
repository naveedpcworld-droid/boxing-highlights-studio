#!/usr/bin/env python3
"""build_long.py — LAMBI full highlight (8 min+): action-only, rounds-rest skip.

  python3 studio/tools/build_long.py --project wilder-full \
      --template boost --aspect 16:9 --target 600

Kaam:
  1) scene.py se poore fight ke ACTION segments (motion+audio) — rounds ke beech ka
     rest / corner / announcer apne-aap nikal jaata hai.
  2) har segment ko kaat ke jodta hai (chronological, hard cuts = highlight pace).
  3) "slow / low-motion" segments par thoda punch-in zoom (taake wo lamhe bhi chalein).
  4) chune hue template ka visual look poori reel par ek baar.
Asli fight audio keep rehti hai (koi music/commentary nahi).
"""
import argparse, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, col, run, ensure, project_dir, probe_dur, probe_wh
import fetch as fetchmod
import scene as scenemod
import templates as T

ASPECTS = {"16:9": (1280, 720), "9:16": (720, 1280), "native": None}

# STRUCTURE templates = fight ko kis tarah kaata/arrange kiya jaye (editing look nahi)
STRUCTURES = {
    "best-parts": "Har round ke best punch moments, chronological (round-wise).",
    "shuffle":    "Wahi best parts, order aage-peeche (remix).",
    "crop-skip":  "~3s dikhao, ~4-5s skip, repeat (mechanical copyright rhythm).",
    "hook":       "End ka 2s teaser pehle (hook), phir intro + poori fight.",
}


def _fill(src, W, H):
    g = (f"[{src}]split[bg0][fg0];"
         f"[bg0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
         f"boxblur=22:2,eq=brightness=-0.18:saturation=0.9[bg];"
         f"[fg0]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
         f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[filled]")
    return g


def build_long(project, template, aspect, target_sec, input_file, url, section,
               mute, h, zoom_slow=1.2, clip_len=3.0, gap=2.5, out_name="LONG.mp4",
               head_sec=0.0, end_sec=None, intro=None, decision=None, preset="veryfast",
               structure="best-parts"):
    if template not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{template}' nahi. {', '.join(T.TEMPLATES)}", "r"))
    if structure not in STRUCTURES:
        raise SystemExit(col(f"✗ structure '{structure}' nahi. {', '.join(STRUCTURES)}", "r"))
    p = T.TEMPLATES[template]
    pdir = project_dir(project)
    raw = os.path.join(pdir, "raw.mp4")
    out_dir = ensure(os.path.join(pdir, "out"))

    if url:
        fetchmod.download(url, raw, section, h)
    elif input_file and os.path.abspath(input_file) != os.path.abspath(raw):
        shutil.copy(input_file, raw)
    elif not os.path.exists(raw):
        raise SystemExit(col("✗ na --url na --input, aur raw.mp4 bhi nahi.", "r"))

    dur = probe_dur(raw)
    W0, H0 = probe_wh(raw)
    W0 -= W0 % 2
    H0 -= H0 % 2
    print(col(f"  source {raw}  {W0}x{H0}  {dur:.0f}s", "b"))

    # intro opener (fighter introductions) — action detection iske BAAD se shuru ho
    if intro and not head_sec:
        head_sec = intro[1]

    # STRUCTURE template: clip selection ka tareeqa
    eff_gap = gap
    if structure == "crop-skip":
        eff_gap = max(gap, 4.5)   # ~3s show, ~4-5s skip (mechanical copyright rhythm)

    action = scenemod.find_action_clips(raw, clip_len=clip_len, gap=eff_gap,
                                        target_sec=target_sec,
                                        head_sec=head_sec, end_sec=end_sec)
    if not action:
        raise SystemExit(col("✗ koi action clip nahi mila.", "r"))

    if structure == "shuffle":
        import random
        random.seed(7)
        random.shuffle(action)    # best parts aage-peeche (remix)

    # timeline jodo: [hook?] + intro + action + decision
    segs = []
    if structure == "hook" and decision:
        hk = (round(decision[0], 2), round(min(decision[0] + 2.0, decision[1]), 2), False)
        segs.append(hk)
        print(col(f"  hook opener: {hk[0]:.0f}-{hk[1]:.0f}s (end ka teaser)", "c"))
    # introductions clip (asli audio = naam announcement)
    if intro:
        segs.append((round(intro[0], 2), round(intro[1], 2), False))
        print(col(f"  intro: {intro[0]:.0f}-{intro[1]:.0f}s (fighter introductions)", "c"))
    segs += action
    # DECISION / result clip sabse end pe (lazmi — KO stoppage ya winner announcement)
    if decision:
        segs.append((round(decision[0], 2), round(decision[1], 2), False))
        print(col(f"  decision/result: {decision[0]:.0f}-{decision[1]:.0f}s (end)", "c"))
    print(col(f"  structure: {structure} — {STRUCTURES[structure]}", "c"))

    tot = sum(e - s for s, e, _ in segs)
    nlow = sum(1 for *_, lo in segs if lo)
    print(col(f"  {len(segs)} action segments · ~{tot:.0f}s ({tot/60:.1f} min) · {nlow} slow→zoom", "c"))

    # per-segment trims (+ punch-in zoom on low-motion)
    z = float(zoom_slow)
    parts, labels = [], []
    for i, (s, e, lo) in enumerate(segs):
        vf = f"trim={s}:{e},setpts=PTS-STARTPTS"
        if lo and z > 1.001:
            vf += f",scale=ceil(iw*{z}/2)*2:ceil(ih*{z}/2)*2,crop=iw/{z}:ih/{z}"
        vf += f",scale={W0}:{H0},setsar=1"
        parts.append(f"[0:v]{vf}[v{i}]")
        parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + \
        f"concat=n={len(segs)}:v=1:a=1[cv][ca]"

    # template ka look ek baar poori reel par
    core = T.core_vf(p)
    cur = "cv"
    if core:
        graph += f";[cv]{core}[core]"
        cur = "core"

    tgt = ASPECTS[aspect]
    if tgt:
        W, H = tgt
        graph += ";" + _fill(cur, W, H)
        cur = "filled"
    else:
        graph += f";[{cur}]setsar=1[sc]"
        cur = "sc"
    graph += f";[{cur}]fade=t=in:st=0:d=0.4,fade=t=out:st={max(0,tot-0.6):.2f}:d=0.6[v]"

    maps = ["-map", "[v]"]
    if not mute:
        graph += f";[ca]afade=t=in:st=0:d=0.4,afade=t=out:st={max(0,tot-0.6):.2f}:d=0.6[a]"
        maps += ["-map", "[a]"]

    out = out_name if os.path.isabs(out_name) else os.path.join(out_dir, os.path.basename(out_name))
    gfile = os.path.join(out_dir, "_graph_long.txt")
    with open(gfile, "w") as f:
        f.write(graph)

    cmd = [FFMPEG, "-y", "-i", raw, "-/filter_complex", gfile, *maps,
           "-c:v", "libx264", "-crf", "22", "-preset", preset, "-pix_fmt", "yuv420p"]
    cmd += (["-an"] if mute else ["-c:a", "aac", "-b:a", "160k"])
    cmd += [out]

    print(col(f"  → render LONG ({template}, {aspect}) … ye der le sakta hai", "y"))
    run(cmd, quiet=False)

    cfg = dict(project=project, template=template, structure=structure, aspect=aspect, mode="long",
               segments=len(segs), total_sec=round(tot, 1), low_motion_zoomed=nlow,
               source=os.path.basename(raw))
    with open(os.path.join(out_dir, "config_long.json"), "w") as f:
        json.dump(cfg, f, indent=2)

    w, hh = probe_wh(out)
    print(col(f"\n  ✓ DONE  {out}", "g"))
    print(col(f"    {w}x{hh} · {probe_dur(out):.0f}s · {template} · {len(segs)} segments", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--template", default="boost", help="visual look (optional): " + ", ".join(T.TEMPLATES))
    ap.add_argument("--structure", default="best-parts", choices=list(STRUCTURES),
                    help="highlight ka structure: " + " | ".join(STRUCTURES))
    ap.add_argument("--aspect", default="16:9", choices=list(ASPECTS))
    ap.add_argument("--target", type=float, default=600, help="target action seconds (upper-ish)")
    ap.add_argument("--zoom-slow", type=float, default=1.2, dest="zoom_slow")
    ap.add_argument("--clip-len", type=float, default=3.0, dest="clip_len",
                    help="har clip kitne second (chhota = fast cuts)")
    ap.add_argument("--gap", type=float, default=2.5, dest="gap",
                    help="do clips ke beech source mein kam se kam itna JUMP (continuous na ho)")
    ap.add_argument("--input", default=None)
    ap.add_argument("--url", default=None)
    ap.add_argument("--section", default=None)
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--h", type=int, default=720)
    ap.add_argument("--out", default="LONG.mp4")
    ap.add_argument("--head", type=float, default=0.0, dest="head_sec",
                    help="shuru ke itne second skip (walkouts)")
    ap.add_argument("--end", type=float, default=None, dest="end_sec",
                    help="is waqt ke baad kuch nahi (KO/fight-end ke baad ceremony skip)")
    ap.add_argument("--intro", default=None,
                    help="opener clip 'start-end' sec (fighter introductions se shuru)")
    ap.add_argument("--decision", default=None,
                    help="end clip 'start-end' sec (DECISION/result — KO stoppage ya winner)")
    ap.add_argument("--preset", default="veryfast",
                    help="x264 preset (ultrafast=sabse tez render, slow=chhoti file)")
    a = ap.parse_args()
    def _rng(x):
        if not x:
            return None
        s, e = x.split("-")
        return (float(s), float(e))
    build_long(a.project, a.template, a.aspect, a.target, a.input, a.url, a.section,
               a.mute, a.h, a.zoom_slow, a.clip_len, a.gap, a.out,
               a.head_sec, a.end_sec, _rng(a.intro), _rng(a.decision), a.preset, a.structure)
