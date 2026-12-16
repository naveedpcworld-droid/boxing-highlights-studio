#!/usr/bin/env python3
"""broll.py — OPTIONAL (PRO + commentary): highlight ke beech chhote B-roll (3-6s) — commentary ki line ke neeche.
Jaise: walkout, crowd, corner, face-off, press conference, training camp, purani fight ka lamha.

  python3 studio/tools/broll.py <project> list                                  # segments + index
  python3 studio/tools/broll.py <project> add --self 120-125 --after 3           # isi fight ka hissa (walkout/crowd)
  python3 studio/tools/broll.py <project> add --url "<URL>" --s 30 --e 35 --after 12   # doosri video ka hissa
  python3 studio/tools/broll.py <project> remove 4                               # segment #4 hatao (sirf broll)
  python3 studio/tools/render.py <project>                                       # phir dobara render

--plan plan_9x16.json  (kai format hon to). B-roll par asli awaaz 25% (commentary upar aati hai).
Qaide: har B-roll 3-6s, kul video ka 10% se kam, sirf boxing/is fight se juda; competitor ki edited video kabhi nahi.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import col, ensure, project_dir, probe_dur
import fetch as fetchmod


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("action", choices=["list", "add", "remove"])
    ap.add_argument("index", nargs="?", type=int)
    ap.add_argument("--plan", default="plan.json")
    ap.add_argument("--self", dest="self_rng", default=None)
    ap.add_argument("--url", default=None)
    ap.add_argument("--s", type=float, default=None)
    ap.add_argument("--e", type=float, default=None)
    ap.add_argument("--after", type=int, default=None, help="is segment # ke baad daalo")
    a = ap.parse_args()
    pdir = project_dir(a.project)
    pp = os.path.join(pdir, a.plan)
    if not os.path.exists(pp):
        raise SystemExit(col(f"✗ {pp} nahi — pehle build_long.py --plan-only (ya build) chalao.", "r"))
    plan = json.load(open(pp))
    segs = plan["segments"]
    if a.action == "list":
        for i, sg in enumerate(segs):
            print(f"  #{i:3d}  in{sg['in']} {sg['s']:8.1f}-{sg['e']:8.1f}  {sg.get('kind', 'action')}")
        return
    if a.action == "remove":
        if a.index is None or not (0 <= a.index < len(segs)) or segs[a.index].get("kind") != "broll":
            raise SystemExit(col("✗ sirf broll segment hata sakte ho (list se index dekho).", "r"))
        segs.pop(a.index)
    else:
        if a.after is None or not (0 <= a.after < len(segs)):
            raise SystemExit(col("✗ --after <segment #> do (list se).", "r"))
        if a.self_rng:
            s, e = (float(x) for x in a.self_rng.split("-"))
            k = 0
        elif a.url and a.s is not None and a.e is not None:
            bdir = ensure(os.path.join(pdir, "broll"))
            n = len([f for f in os.listdir(bdir) if f.endswith(".mp4")]) + 1
            f = os.path.join(bdir, f"b{n:02d}.mp4")
            fetchmod.download(a.url, f, f"*{a.s:.0f}-{a.e:.0f}", 720, keyframes=False)
            rel = os.path.relpath(f, pdir)
            plan["inputs"].append(rel)
            k = len(plan["inputs"]) - 1
            s, e = 0.0, min(probe_dur(f), a.e - a.s)
        else:
            raise SystemExit(col("✗ --self s-e  ya  --url + --s + --e do.", "r"))
        if e - s > 6.5:
            e = s + 6.0
            print(col("  B-roll 6s tak kaata (qaida 3-6s).", "y"))
        segs.insert(a.after + 1, {"in": k, "s": round(s, 2), "e": round(e, 2), "kind": "broll"})
    tot = sum(x["e"] - x["s"] for x in segs)
    br = sum(x["e"] - x["s"] for x in segs if x.get("kind") == "broll")
    json.dump(plan, open(pp, "w"), indent=1)
    print(col(f"  ✓ {pp} — B-roll {br:.0f}s / kul {tot:.0f}s ({br / max(tot, 1) * 100:.0f}%)", "g"))
    if br / max(tot, 1) > 0.10:
        print(col("  ⚠️ B-roll 10% se zyada — kuch hatao.", "y"))
    print(col("  phir: python3 studio/tools/render.py " + a.project + (f" --plan {a.plan}" if a.plan != "plan.json" else ""), "b"))


if __name__ == "__main__":
    main()
