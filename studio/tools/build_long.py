#!/usr/bin/env python3
"""build_long.py — poori fight se FULL highlight (action-only, rounds ka rest skip).

  python3 studio/tools/build_long.py --project wilder --url "<URL>" --format 16:9 \
      --structure best-parts --intro "150-196" --decision "1490-1499" --end 1345

--format (LAZMI — student se poocho):  16:9 (YouTube) · 9:16 (Shorts/Reels) · 4:3 (Instagram) ·
          1:1 (Facebook/IG square) · 4:5 (Facebook/IG portrait)   [--aspect purana naam, wahi kaam]
Length khud format se: 16:9 ~10 min · 9:16 ~55s · 4:3 ~90s · 1:1/4:5 ~2 min  (--target se badlo)

Kaam:
  1) scene.py se poore fight ke ACTION clips (motion+crowd awaaz) — rest/corner/announcer skip.
  2) intro (naam announcement) shuru mein, decision/result end pe (lazmi).
  3) structure ke hisaab se arrange, phir render.py (har format mein fighters frame ke andar).
Asli fight audio keep. Koi music/commentary/text nahi (commentary/SFX sirf commentary.py se, optional).
"""
import argparse, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import col, ensure, project_dir, probe_dur, count_video
import fetch as fetchmod
import scene as scenemod
import templates as T
import render as R

# STRUCTURE templates = fight ko kis tarah kaata/arrange kiya jaye (editing look nahi)
STRUCTURES = {
    "best-parts":  "Har round ke best punch moments, chronological (round-wise).",
    "shuffle":     "Wahi best parts, order aage-peeche (remix).",
    "crop-skip":   "~3s dikhao, ~4-5s skip, repeat (mechanical copyright rhythm).",
    "hook":        "End ka 2s teaser pehle (hook), phir intro + poori fight.",
    "best-rounds": "Sirf sab se zabardast 2-4 ROUNDS (har round ke best clips) — --rounds ya --num-rounds do.",
}


def _rng(x):
    if not x:
        return None
    s, e = str(x).split("-")
    return (float(s), float(e))


def parse_rounds(txt, num, start, end):
    """--rounds "1:200-380,2:440-620" ya --num-rounds 12 (intro ke baad se end tak barabar hisse)."""
    if txt:
        out = []
        for part in txt.split(","):
            k, r = part.split(":")
            s, e = _rng(r)
            out.append((int(k), s, e))
        return out
    if num:
        L = (end - start) / num
        return [(i + 1, start + i * L, start + (i + 1) * L) for i in range(num)]
    return None


def make_plan(project, fmt, template, structure, target_sec, raw, intro, decision, head_sec, end_sec,
              clip_len, gap, mute, zoom_slow, rounds=None, best=3, badges=False, out_name="LONG.mp4"):
    F = R.FORMATS[fmt]
    short = target_sec <= 150
    dur = probe_dur(raw)
    if intro and short:                       # reel/short: intro sirf aakhri ~8s (naam ka elaan)
        intro = (max(intro[0], intro[1] - 8), intro[1])
    if decision and short:
        decision = (decision[0], min(decision[1], decision[0] + 10))
    if intro and not head_sec:
        head_sec = intro[1]
    if short:                                 # shorts/reels: intro + decision mila ke bhi target ke andar
        extra = (intro[1] - intro[0] if intro else 0) + (decision[1] - decision[0] if decision else 0)
        target_sec = max(15.0, target_sec - extra)
    eff_gap = max(gap, 4.5) if structure == "crop-skip" else gap
    if short:
        clip_len = min(clip_len, 2.5)

    segs = []
    if structure == "hook" and decision:
        segs.append(dict(in_=0, s=decision[0], e=min(decision[0] + 2.0, decision[1]), kind="hook"))
    if intro:
        segs.append(dict(in_=0, s=intro[0], e=intro[1], kind="intro"))
        print(col(f"  intro: {intro[0]:.0f}-{intro[1]:.0f}s (fighter introductions)", "c"))

    if structure == "best-rounds":
        rl = rounds or parse_rounds(None, 12, head_sec or 0, end_sec or dur)
        scored = sorted(((scenemod.score_window(raw, s, e), k, s, e) for k, s, e in rl), reverse=True)
        pick = sorted(scored[:best], key=lambda x: x[2])
        print(col("  best rounds: " + ", ".join(f"R{k} ({sc:.2f})" for sc, k, s, e in pick), "c"))
        per = max(clip_len * 3, (target_sec - (intro[1] - intro[0] if intro else 0)) / max(1, len(pick)))
        for sc, k, s, e in pick:
            cl = scenemod.find_action_clips(raw, clip_len=clip_len, gap=eff_gap, target_sec=per,
                                            head_sec=s, end_sec=e) or []
            for j, (a, b, lo) in enumerate(cl):
                d = dict(in_=0, s=a, e=b, low=lo)
                if j == 0 and badges:
                    d["badge"] = f"ROUND {k}"
                segs.append(d)
    else:
        action = scenemod.find_action_clips(raw, clip_len=clip_len, gap=eff_gap, target_sec=target_sec,
                                            head_sec=head_sec, end_sec=end_sec)
        if not action:
            raise SystemExit(col("✗ koi action clip nahi mila.", "r"))
        if structure == "shuffle":
            import random
            random.seed(7)
            random.shuffle(action)
        segs += [dict(in_=0, s=a, e=b, low=lo) for a, b, lo in action]

    if decision:
        segs.append(dict(in_=0, s=decision[0], e=decision[1], kind="decision"))
        print(col(f"  decision/result: {decision[0]:.0f}-{decision[1]:.0f}s (end)", "c"))
    else:
        print(col("  ⚠️  --decision nahi diya — end pe result clip lazmi hai (sheet.py se dhoondo).", "y"))
    for d in segs:
        d["in"] = d.pop("in_")
        d["s"], d["e"] = round(d["s"], 2), round(d["e"], 2)
    tot = sum(d["e"] - d["s"] for d in segs)
    print(col(f"  structure: {structure} — {STRUCTURES[structure]}", "c"))
    print(col(f"  {len(segs)} segments · ~{tot:.0f}s ({tot/60:.1f} min) · format {F['name']}", "c"))
    return dict(project=project, format=fmt, template=template, structure=structure, mute=mute,
                zoom_slow=zoom_slow, inputs=[os.path.basename(raw)], segments=segs,
                out=f"out/{out_name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--format", "--aspect", dest="format", default=None,
                    help="16:9 | 9:16 | 4:3 | 1:1 | 4:5 (ya long/shorts/reel/instagram/facebook/fb-feed). "
                         "Kai ek saath: 16:9,9:16")
    ap.add_argument("--template", default="boost", help="visual look: " + ", ".join(T.TEMPLATES))
    ap.add_argument("--structure", default="best-parts", choices=list(STRUCTURES))
    ap.add_argument("--target", type=float, default=None, help="kitne second ka action (default format se)")
    ap.add_argument("--zoom-slow", type=float, default=1.2, dest="zoom_slow")
    ap.add_argument("--clip-len", type=float, default=3.0, dest="clip_len")
    ap.add_argument("--gap", type=float, default=2.5)
    ap.add_argument("--input", default=None)
    ap.add_argument("--url", default=None)
    ap.add_argument("--section", default=None)
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--h", type=int, default=720)
    ap.add_argument("--out", default=None, help="output naam (default LONG.mp4 / LONG_9x16.mp4 …)")
    ap.add_argument("--head", type=float, default=0.0, dest="head_sec")
    ap.add_argument("--end", type=float, default=None, dest="end_sec")
    ap.add_argument("--intro", default=None, help="'start-end' sec — fighter introductions (shuru)")
    ap.add_argument("--decision", default=None, help="'start-end' sec — KO stoppage / winner (end, LAZMI)")
    ap.add_argument("--rounds", default=None, help='best-rounds: "1:200-380,2:440-620,..." (sheet.py se)')
    ap.add_argument("--num-rounds", type=int, default=None, dest="num_rounds",
                    help="best-rounds: rounds ki ginti (barabar hisse — andaza; --rounds behtar)")
    ap.add_argument("--best", type=int, default=3, help="best-rounds: kitne rounds rakhne")
    ap.add_argument("--badges", action="store_true", help="PRO: 'ROUND 7' badge (warna koi text nahi)")
    ap.add_argument("--plan-only", action="store_true", dest="plan_only",
                    help="sirf plan.json likho (commentary/B-roll ke liye), render nahi")
    ap.add_argument("--preset", default="veryfast")
    a = ap.parse_args()

    if not a.format:
        print(col("\n❓ Format chuno (student se poocho) — --format do:", "y"))
        print(R.formats_help())
        print(col("   misaal: --format 16:9   ya   --format 9:16,4:5 (ek saath kai)\n", "b"))
        sys.exit(2)
    fmts = [R.fmt_key(f) for f in a.format.split(",")]
    if a.template not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{a.template}' nahi. {', '.join(T.TEMPLATES)}", "r"))

    pdir = project_dir(a.project)
    raw = os.path.join(pdir, "raw.mp4")
    ensure(os.path.join(pdir, "out"))
    if a.url:
        fetchmod.download(a.url, raw, a.section, a.h)
    elif a.input and os.path.abspath(a.input) != os.path.abspath(raw):
        if not os.path.exists(a.input):
            raise SystemExit(col(f"✗ file nahi mili: {a.input}", "r"))
        shutil.copy(a.input, raw)
    elif not os.path.exists(raw):
        raise SystemExit(col("✗ na --url na --input, aur raw.mp4 bhi nahi.", "r"))
    print(col(f"  source {raw}  {probe_dur(raw):.0f}s", "b"))

    intro, decision = _rng(a.intro), _rng(a.decision)
    rounds = parse_rounds(a.rounds, a.num_rounds, intro[1] if intro else a.head_sec,
                          a.end_sec or probe_dur(raw)) if a.structure == "best-rounds" else None
    outs = []
    for fmt in fmts:
        # --target sirf 16:9 par (ya akele format par); shorts/reels/feed apni default length rakhte hain
        target = a.target if (a.target and (fmt == "16:9" or len(fmts) == 1)) else R.FORMATS[fmt]["target"]
        tag = "" if fmt == "16:9" else "_" + fmt.replace(":", "x")
        name = a.out or f"LONG{tag}.mp4"
        if a.out and len(fmts) > 1:
            b, ext = os.path.splitext(a.out)
            name = f"{b}{tag}{ext or '.mp4'}"
        plan = make_plan(a.project, fmt, a.template, a.structure, target, raw, intro, decision,
                         a.head_sec, a.end_sec, a.clip_len, a.gap, a.mute, a.zoom_slow,
                         rounds, a.best, a.badges, name)
        pfile = os.path.join(pdir, "plan.json" if len(fmts) == 1 else f"plan{tag or '_16x9'}.json")
        R.save_plan(plan, pfile)
        print(col(f"  plan: {pfile}", "b"))
        if not a.plan_only:
            outs.append(R.render(plan, pdir, a.preset))
            count_video(outs[-1], a.template)
    with open(os.path.join(pdir, "out", "config_long.json"), "w") as f:
        json.dump(dict(vars(a), outputs=outs), f, indent=2)
    return outs


if __name__ == "__main__":
    main()
