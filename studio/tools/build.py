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
from common import (col, ensure, project_dir, probe_dur, count_video)
import fetch as fetchmod
import action as actionmod
import templates as T

import render as R


def build(project, template, aspect, clips, clip_len, times, input_file, url, section, mute, h, out_name=None,
          intro=None, decision=None):
    if template not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{template}' nahi. Options: {', '.join(T.TEMPLATES)}", "r"))
    fmts = [R.fmt_key(f) for f in aspect.split(",")]
    pdir = project_dir(project)
    raw = os.path.join(pdir, "raw.mp4")
    out_dir = ensure(os.path.join(pdir, "out"))

    # 1) video hasil karo
    if url:
        fetchmod.download(url, raw, section, h)
    elif input_file:
        if not os.path.exists(input_file):
            raise SystemExit(col(f"✗ file nahi mili: {input_file}", "r"))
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
        starts = actionmod.find_clips(raw, clips, clip_len, head=(intro[1] if intro else 4.0))
    if not starts:
        raise SystemExit(col("✗ koi clip time nahi mila.", "r"))
    print(col(f"  {len(starts)} clips x {clip_len}s @ {starts}", "c"))

    segs = []
    if intro:
        segs.append(dict(s=intro[0], e=intro[1], kind="intro"))
    segs += [dict(s=st, e=min(dur, st + clip_len)) for st in starts]
    if decision:
        segs.append(dict(s=decision[0], e=decision[1], kind="decision"))
    for d in segs:
        d["in"] = 0
    outs = []
    for fmt in fmts:
        tag = "" if fmt == "16:9" else "_" + fmt.replace(":", "x")
        name = out_name or f"FINAL{tag}.mp4"
        if out_name and len(fmts) > 1:
            b, ext = os.path.splitext(out_name)
            name = f"{b}{tag}{ext or '.mp4'}"
        out = name if os.path.isabs(name) else os.path.join("out", os.path.basename(name))
        plan = dict(project=project, format=fmt, template=template, mute=mute, zoom_slow=1.0,
                    inputs=[os.path.basename(raw)], segments=segs, out=out)
        R.save_plan(plan, os.path.join(pdir, "plan_short.json" if len(fmts) == 1 else f"plan_short{tag or '_16x9'}.json"))
        outs.append(R.render(plan, pdir, "fast", 20))
        count_video(outs[-1], template)

    cfg = dict(project=project, template=template, formats=fmts, clips=len(starts),
               clip_len=clip_len, starts=starts, mute=mute, source=os.path.basename(raw), outputs=outs)
    with open(os.path.join(out_dir, "config.json"), "w") as f:
        json.dump(cfg, f, indent=2)
    return outs[0] if len(outs) == 1 else outs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--template", default=T.DEFAULT)
    ap.add_argument("--format", "--aspect", dest="aspect", default=None,
                    help="16:9 | 9:16 | 4:3 | 1:1 | 4:5 (ya shorts/reel/instagram/facebook) — student se poocho")
    ap.add_argument("--intro", default=None, help="'start-end' sec (optional)")
    ap.add_argument("--decision", default=None, help="'start-end' sec (optional, end pe result)")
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
    if not a.aspect:
        print(col("\n❓ Format chuno (student se poocho) — --format do:", "y"))
        print(R.formats_help())
        sys.exit(2)
    times = [t.strip() for t in a.times.split(",")] if a.times else None
    rng = lambda x: tuple(float(v) for v in x.split("-")) if x else None
    build(a.project, a.template, a.aspect, a.clips, a.clip_len, times,
          a.input, a.url, a.section, a.mute, a.h, a.out, rng(a.intro), rng(a.decision))
