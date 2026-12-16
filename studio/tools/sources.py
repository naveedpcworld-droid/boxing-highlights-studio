#!/usr/bin/env python3
"""sources.py — kisi fight ka YouTube source dhoondo (built-in list mein na ho, jaise nayi fights).

  python3 studio/tools/sources.py "Anthony Joshua vs Wladimir Klitschko"
  python3 studio/tools/sources.py "Joshua vs Ngannou" --n 15

Har result: title · channel · minutes · views · TYPE
  FULL      = poori fight (sab se acha: intro + rounds + KO)
  HILITE    = kisi channel ki 'full fight highlights' (chal jati hai, par FULL behtar)
  OFFICIAL  = promoter/broadcaster ki apni highlights (DAZN, Matchroom, Top Rank, PBC, Queensberry …)
  COMP      = kisi channel ki compilation / edit  -> SOURCE MAT BANAO (unki edit + strike)
  OTHER     = baqi (interview/preview — aksar kaam ka nahi)
Chuna hua link story.json / build / compile mein do. KO ka waqt `sheet.py --video` se dekh kar pakka karo.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YTDLP_CMD, col

OFFICIAL = re.compile(r"dazn|matchroom|top rank|premier boxing|pbc|queensberry|frank warren|golden boy|showtime|"
                      r"espn|sky sports|tnt sports|bt sport|ring magazine|the ring|riyadh season|hbo boxing|fox sports|"
                      r"probox|wbc|wba|ibf|wbo|most valuable promotions", re.I)
COMP = re.compile(r"top \d+|best (knockouts|kos)|compilation|minutes of|every knockout|all knockouts|brutal|"
                  r"craziest|reaction|reacts|breakdown|analysis|explained|story of|tribute|shorts?\b", re.I)
NOT_FIGHT = re.compile(r"press conference|presser|weigh[- ]?in|interview|preview|predict|face ?off|trailer|"
                       r"media day|open workout|podcast|vlog", re.I)


def classify(title, channel, minutes):
    t = f"{title}".lower()
    if NOT_FIGHT.search(t):
        return "OTHER"
    if COMP.search(t) and not OFFICIAL.search(channel or ""):
        return "COMP"
    if "highlight" in t:
        return "OFFICIAL" if OFFICIAL.search(channel or "") else "HILITE"
    if "full fight" in t or "full-fight" in t or (minutes and minutes >= 25 and " vs" in t):
        return "FULL"
    if OFFICIAL.search(channel or ""):
        return "OFFICIAL"
    return "OTHER"


def search(q, n=12):
    out = []
    for query in (f"{q} full fight", f"{q} highlights knockout"):
        p = subprocess.run([*YTDLP_CMD, "--flat-playlist", "-j", f"ytsearch{n}:{query}"],
                           capture_output=True, text=True, timeout=180)
        for ln in p.stdout.splitlines():
            try:
                d = json.loads(ln)
            except Exception:
                continue
            if any(x["id"] == d.get("id") for x in out):
                continue
            mins = round((d.get("duration") or 0) / 60, 1)
            out.append(dict(id=d.get("id"), title=d.get("title") or "", channel=d.get("channel") or "",
                            minutes=mins, views=d.get("view_count") or 0,
                            url=f"https://www.youtube.com/watch?v={d.get('id')}",
                            type=classify(d.get("title"), d.get("channel"), mins)))
    rank = {"FULL": 0, "OFFICIAL": 1, "HILITE": 2, "OTHER": 3, "COMP": 4}
    out.sort(key=lambda x: (rank[x["type"]], -x["views"]))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query")
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    res = search(a.query, a.n)
    if not res:
        sys.exit(col("✗ kuch nahi mila — naam badal kar dobara (sirf surnames: 'Joshua vs Klitschko').", "r"))
    words = [w for w in re.findall(r"[a-z]+", a.query.lower()) if w not in ("vs", "v", "and")]
    for r in res:
        rel = sum(w in r["title"].lower() for w in words)
        mark = {"FULL": "🟢", "OFFICIAL": "🔵", "HILITE": "🟡", "OTHER": "⚪", "COMP": "🔴"}[r["type"]]
        print(f"{mark} {r['type']:8} {r['minutes']:6.1f}m {r['views']:>11,}  {r['channel'][:22]:22} {r['title'][:70]}"
              + ("" if rel >= min(2, len(words)) else "   (naam match kam)"))
        print(f"           {r['url']}")
    print(col("\n🔴 COMP = kisi aur ki edit — source mat banao. 🟢 FULL best, 🔵 OFFICIAL theek.", "b"))
