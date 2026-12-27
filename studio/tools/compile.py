#!/usr/bin/env python3
"""compile.py — KAI fights se ek compilation: "Mike Tyson ke Top 10 KOs", "Best Knockouts 2024", VoteSport-style.

  # fighter ki fights list se khud (sirf asli fights, interviews nahi):
  python3 studio/tools/compile.py --project tyson-kos --fighter "Mike Tyson" --n 10 --format 16:9

  # apne links (har ek ke saath optional KO ka waqt):
  python3 studio/tools/compile.py --project best-kos --format 9:16 \
      --urls "https://youtu.be/AAA@1520-1531,https://youtu.be/BBB"

  # file se (har line: URL  ya  URL@start-end):
  python3 studio/tools/compile.py --project best-kos --from-file kos.txt --format 4:5

--style beginner  : bas KOs ek ke baad ek (koi text nahi)             [default]
--style countdown : PRO — #10 → #1 (sab se zabardast aakhir mein) + chhota rank badge (VoteSport jaisa)

KO kahan hai? Waqt na do to tool fight ke aakhri hisse mein sab se zor ka action dhoondta hai (KO aksar
wahin). Har fight ka clip banne ke baad Claude `sheet.py --video <clip>` se dekh ke tasdeeq kare; ghalat ho
to `URL@start-end` de kar dobara. Har fight 480p mein download (--h); dobara chalao to dobara download nahi hota.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YTDLP_CMD, col, ensure, project_dir, probe_dur, count_video
import fetch as fetchmod
import scene as S
import render as R
import templates as T

NOT_FIGHT = re.compile(r"interview|press|presser|conference|reacts?|reaction|weigh|preview|breakdown|"
                       r"exclusive|podcast|trailer|faceoff|face off|training|camp|analysis|predict|talks|"
                       r"vlog|documentary|tribute", re.I)


def fighter_urls(name, n):
    import list as L
    hdr, rows = L.load(L.ALL)
    ti, ui = L.col_idx(hdr, "Title"), L.col_idx(hdr, "URL")
    out = []
    for r in rows:
        t = str(r[ti] or "")
        if name.lower() in t.lower() and (" vs" in t.lower() or " v " in t.lower()) and not NOT_FIGHT.search(t):
            out.append((t, r[ui]))
    seen, uniq = set(), []
    for t, u in out:
        k = re.sub(r"[^a-z]", "", t.lower())[:40]
        if k not in seen:
            seen.add(k)
            uniq.append((t, u))
    return uniq[:n]


def yt_duration(url):
    try:
        o = subprocess.check_output([*YTDLP_CMD, "--no-playlist", "--print", "duration", url],
                                    text=True, stderr=subprocess.DEVNULL, timeout=120)
        return float(o.strip().splitlines()[-1])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--format", default=None, help="16:9 | 9:16 | 4:3 | 1:1 | 4:5 (kai: 16:9,9:16)")
    ap.add_argument("--fighter", default=None)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--urls", default=None)
    ap.add_argument("--from-file", dest="from_file", default=None)
    ap.add_argument("--style", default="beginner", choices=["beginner", "countdown"])
    ap.add_argument("--clip", type=float, default=9.0, help="har KO clip kitne second (peak se 6s pehle)")
    ap.add_argument("--tail", type=float, default=0.4, help="fight ka aakhri kitna hissa (0.4 = 40%%) dekho")
    ap.add_argument("--template", default="boost")
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--h", type=int, default=480)
    a = ap.parse_args()
    if not a.format:
        print(col("\n❓ Format chuno — --format do:", "y"))
        print(R.formats_help())
        sys.exit(2)
    fmts = [R.fmt_key(f) for f in a.format.split(",")]
    if a.template not in T.TEMPLATES:
        raise SystemExit(col(f"✗ template '{a.template}' nahi.", "r"))

    items = []
    if a.fighter:
        items = [(t, u, None) for t, u in fighter_urls(a.fighter, a.n)]
        if not items:
            raise SystemExit(col(f"✗ list mein '{a.fighter}' ki fights nahi mili. list.py --fighter se dekho.", "r"))
    lines = []
    if a.urls:
        lines += [x.strip() for x in a.urls.split(",") if x.strip()]
    if a.from_file:
        lines += [x.strip() for x in open(a.from_file) if x.strip() and not x.startswith("#")]
    for ln in lines:
        m = re.match(r"(\S+?)(?:@(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?))?$", ln.split()[0])
        items.append((ln, m.group(1), (float(m.group(2)), float(m.group(3))) if m.group(2) else None))
    if not items:
        raise SystemExit(col("✗ --fighter ya --urls ya --from-file do.", "r"))

    pdir = project_dir(a.project)
    clipdir = ensure(os.path.join(pdir, "fights"))
    found = []
    for i, (title, url, ko) in enumerate(items, 1):
        print(col(f"\n[{i}/{len(items)}] {title[:80]}", "c"))
        raw = os.path.join(clipdir, f"f{i:02d}.mp4")
        try:
            # poori fight download (yt-dlp ka tez downloader). Sirf "section" download YouTube par real-time
            # speed se chalta hai (40 min fight = 16+ min) — poori 480p/720p file 1-2 min mein aa jati hai.
            fetchmod.download(url, raw, None, a.h)
        except SystemExit as e:
            print(col(f"  ⚠️ skip (download fail): {e}", "y"))
            continue
        dur = probe_dur(raw)
        off = 0
        if ko:
            s, e = ko
            score = S.score_window(raw, s, e)
        else:
            pk = S.find_ko_peak(raw, dur * (1 - a.tail), dur)
            if pk is None:
                print(col("  ⚠️ skip (action nahi mila)", "y"))
                continue
            s, e = max(0, pk - a.clip * 0.67), min(dur, pk + a.clip * 0.33)
            score = S.score_window(raw, s, e)
        found.append(dict(title=title, url=url, file=os.path.basename(raw), s=round(s, 2), e=round(e, 2),
                          src_from=off, score=round(score, 3)))
        print(col(f"  ✓ KO clip {s:.0f}-{e:.0f}s (source {off + s:.0f}s)  score {score:.2f}", "g"))

    if not found:
        raise SystemExit(col("✗ koi clip nahi bana.", "r"))
    if a.style == "countdown":
        found.sort(key=lambda x: x["score"])             # sab se kamzor pehle (#N) … sab se zabardast aakhir (#1)
    json.dump(found, open(os.path.join(pdir, "compile.json"), "w"), indent=1)
    inputs = [os.path.join("fights", f["file"]) for f in found]
    segs = []
    for k, f in enumerate(found):
        sg = {"in": k, "s": f["s"], "e": f["e"], "kind": "ko"}
        if a.style == "countdown":
            sg["badge"] = f"#{len(found) - k}"
        segs.append(sg)
    for fmt in fmts:
        tag = "" if fmt == "16:9" else "_" + fmt.replace(":", "x")
        plan = dict(project=a.project, format=fmt, template=a.template, mute=a.mute, zoom_slow=1.0,
                    inputs=inputs, segments=segs, out=f"out/COMPILE{tag}.mp4")
        R.save_plan(plan, os.path.join(pdir, f"plan_compile{tag}.json"))
        count_video(R.render(plan, pdir), a.template)
    print(col(f"\n  compile.json = har clip ka source + waqt (credits / tasdeeq ke liye)", "b"))


if __name__ == "__main__":
    main()
