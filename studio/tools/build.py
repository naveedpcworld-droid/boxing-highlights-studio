#!/usr/bin/env python3
"""build.py — HIGHLIGHT banao: download -> best moments cut -> template edit -> FINAL.mp4

  python3 studio/tools/build.py --project tyson \
      --url "https://youtu.be/XXXX" --section 27:00-36:00 \
      --template reframe --aspect 16:9 --clips 11 --clip-len 3

  # ya local file se:
  python3 studio/tools/build.py --project tyson --input fight.mkv --template mirror

  # ya apne chune hue moments:
  python3 studio/tools/build.py --project tyson --input fight.mkv --times 95,120,448,456

Qaide: asli fight audio keep rehti hai (koi music/commentary nahi). Sirf wahi footage
jiska tumhe haq hai. Copyright tafseel README mein.
"""
import argparse, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (FFMPEG, col, run, ensure, project_dir, probe_dur, probe_wh)
import fetch as fetchmod
import action as actionmod
import templates as T

ASPECTS = {"16:9": (1280, 720), "9:16": (720, 1280), "1:1": (720, 720), "native": None}


def _fill_graph(src, W, H):
    """blurred side/edge fill -> W x H. src label in, returns (graph, out_label)."""
    g = (f"[{src}]split[bgsrc][fgsrc];"
         f"[bgsrc]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
         f"boxblur=22:2,eq=brightness=-0.18:saturation=0.9[bg];")
    # fit foreground inside WxH (contain)
    g += f"[fgsrc]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
    g += f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[filled]"
    return g, "filled"


def build(project, template, aspect, clips, clip_len, times, input_file, url, section, mute, h, out_name=None):
    if template not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{template}' nahi. Options: {', '.join(T.TEMPLATES)}", "r"))
    pdir = project_dir(project)
    raw = os.path.join(pdir, "raw.mp4")
    out_dir = ensure(os.path.join(pdir, "out"))

    # 1) video hasil karo
    if url:
        fetchmod.download(url, raw, section, h)
    elif input_file:
        if os.path.abspath(input_file) != os.path.abspath(raw):
            shutil.copy(input_file, raw)
    elif not os.path.exists(raw):
        raise SystemExit(col("✗ na --url na --input, aur project mein raw.mp4 bhi nahi.", "r"))
    dur = probe_dur(raw)
    print(col(f"  source: {raw}  ({dur:.0f}s)", "b"))

    # 2) clip start times
    if times:
        starts = sorted(float(x) for x in times)
    else:
        starts = actionmod.find_clips(raw, clips, clip_len)
    if not starts:
        raise SystemExit(col("✗ koi clip time nahi mila.", "r"))
    print(col(f"  {len(starts)} clips x {clip_len}s @ {starts}", "c"))

    # 3) filter graph
    p = T.TEMPLATES[template]
    sel = "+".join(f"between(t,{s:.2f},{s+clip_len:.2f})" for s in starts)
    core = T.core_vf(p)
    vchain = f"[0:v]select='{sel}',setpts=N/FRAME_RATE/TB"
    if core:
        vchain += "," + core
    vchain += "[cut]"

    tgt = ASPECTS[aspect]
    graph = vchain + ";"
    if tgt:
        W, H = tgt
        fg, lbl = _fill_graph("cut", W, H)
        graph += fg + ";"
        cur = lbl
    else:
        graph += "[cut]scale=-2:720,setsar=1[sc];"
        cur = "sc"

    speed = float(p.get("speed", 1.0) or 1.0)
    total = len(starts) * clip_len / speed
    vpost = f"[{cur}]"
    if speed != 1.0:
        vpost += f"setpts=PTS/{speed},"
    vpost += f"fade=t=in:st=0:d=0.3,fade=t=out:st={max(0,total-0.5):.2f}:d=0.5[v]"
    graph += vpost

    cmd = [FFMPEG, "-y", "-i", raw]
    maps = ["-map", "[v]"]
    if not mute:
        ain = f"[0:a]aselect='{sel}',asetpts=N/SR/TB"
        if speed != 1.0:
            ain += f",atempo={speed}"
        ain += f",afade=t=in:st=0:d=0.3,afade=t=out:st={max(0,total-0.5):.2f}:d=0.5[a]"
        graph += ";" + ain
        maps += ["-map", "[a]"]

    out = out_name or os.path.join(out_dir, "FINAL.mp4")
    if not os.path.isabs(out):
        out = os.path.join(out_dir, os.path.basename(out))
    cmd += ["-filter_complex", graph, *maps,
            "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p"]
    cmd += (["-an"] if mute else ["-c:a", "aac", "-b:a", "160k"])
    cmd += [out]

    print(col(f"  → render ({template}, {aspect}) …", "y"))
    run(cmd, quiet=False)

    # config save
    cfg = dict(project=project, template=template, aspect=aspect, clips=len(starts),
               clip_len=clip_len, starts=starts, mute=mute, source=os.path.basename(raw))
    with open(os.path.join(out_dir, "config.json"), "w") as f:
        json.dump(cfg, f, indent=2)

    w, hh = probe_wh(out)
    print(col(f"\n  ✓ DONE  {out}", "g"))
    print(col(f"    {w}x{hh} · {probe_dur(out):.1f}s · template={template} · {len(starts)} clips", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--template", default=T.DEFAULT)
    ap.add_argument("--aspect", default="16:9", choices=list(ASPECTS))
    ap.add_argument("--clips", type=int, default=11)
    ap.add_argument("--clip-len", type=float, default=3.0, dest="clip_len")
    ap.add_argument("--times", default=None, help="comma-separated start seconds (auto skip)")
    ap.add_argument("--input", default=None)
    ap.add_argument("--url", default=None)
    ap.add_argument("--section", default=None)
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--h", type=int, default=480)
    ap.add_argument("--out", default=None, help="output filename (in project out/) or absolute path")
    a = ap.parse_args()
    times = [t.strip() for t in a.times.split(",")] if a.times else None
    build(a.project, a.template, a.aspect, a.clips, a.clip_len, times,
          a.input, a.url, a.section, a.mute, a.h, a.out)
