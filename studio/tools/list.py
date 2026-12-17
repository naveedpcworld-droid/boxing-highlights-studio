#!/usr/bin/env python3
"""list.py — fight list browser / selector (list-driven input).

Tool ke paas 3 ready lists hain `studio/data/` mein:
  • Boxing Full Fights ALL 1930-2026.xlsx   (9,911 fights, 6,748 boxers)   [default]
  • Boxing Full Fights BY FIGHTER.xlsx       (fighter-wise)   [--by-fighter]
  • boxing-fights-list.xlsx                   (618 ranked, P1 first) [--priority]

Misaalein:
  python3 studio/tools/list.py --fighter "Mike Tyson"
  python3 studio/tools/list.py --by-fighter --fighter "Canelo" --top 30
  python3 studio/tools/list.py --priority --tier P1
  python3 studio/tools/list.py --search "Wilder" --year 2017

Chuni hui fight ka YouTube URL utha ke de do:
  python3 studio/tools/build_long.py --project <naam> --url "<URL>" --structure best-parts ...
"""
import argparse, os, re, sys

try:
    import openpyxl
except ImportError:
    sys.exit("openpyxl chahiye: python3 -m pip install openpyxl  (ya 'setup karo')")

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
ALL = "Boxing Full Fights ALL 1930-2026.xlsx"
BYF = "Boxing Full Fights BY FIGHTER.xlsx"
PRI = "boxing-fights-list.xlsx"


def load(fname):
    path = os.path.join(DATA, fname)
    if not os.path.exists(path):
        sys.exit(f"✗ list nahi mili: {path}")
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return [], []
    hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
    return hdr, rows[1:]


def col_idx(hdr, *names):
    low = [h.lower() for h in hdr]
    for n in names:
        if n.lower() in low:
            return low.index(n.lower())
    return None


NOT_FIGHT = re.compile(r"interview|press conf|presser|reacts?\b|reaction|weigh[- ]?in|preview|breakdown|exclusive|"
                       r"podcast|trailer|face ?off|training|camp|analysis|predict|talks|vlog|documentary|"
                       r"tribute|q&a|media day|workout|sparring|retirement", re.I)
YEAR = re.compile(r"\b(19[2-9]\d|20[0-3]\d)\b")


def _year(raw, title):
    y = str(raw or "").split(".")[0]
    if y and y != "None":
        return y
    m = YEAR.search(title or "")
    return m.group(1) if m else ""


def _key(t):
    """'Mike Tyson vs Pinklon Thomas' -> {'tyson', 'thomas'} (surnames) — priority list ko URL se milane ke liye."""
    t = re.sub(r"\(.*?\)|\[.*?\]", " ", str(t or "").lower())
    parts = re.split(r"\s+(?:vs\.?|v\.?|versus)\s+", t)
    if len(parts) < 2:
        return None
    out = set()
    for p in parts[:2]:
        w = re.findall(r"[a-zà-ÿ']+", p)
        if w:
            out.add(w[-1] if len(w[-1]) > 2 else " ".join(w[-2:]))
    return frozenset(out) if len(out) == 2 else None


def url_index():
    idx = {}
    for fname in (ALL, BYF):
        hdr, rows = load(fname)
        ti, ui = col_idx(hdr, "Title"), col_idx(hdr, "URL")
        for r in rows:
            t = str(r[ti] or "")
            if NOT_FIGHT.search(t):
                continue
            k = _key(t)
            if k and r[ui] and k not in idx:
                idx[k] = str(r[ui])
    return idx


def main():
    ap = argparse.ArgumentParser(description="Boxing fight list selector")
    ap.add_argument("--fighter", help="specific fighter (Title/Fighter/Category mein dhoondo)")
    ap.add_argument("--search", help="title text filter")
    ap.add_argument("--year", help="year filter (e.g. 2017)")
    ap.add_argument("--priority", action="store_true", help="618 ranked shortlist (P1 — Make First)")
    ap.add_argument("--by-fighter", action="store_true", dest="byf", help="BY FIGHTER list")
    ap.add_argument("--tier", help="priority tier filter, e.g. P1")
    ap.add_argument("--top", type=int, default=20, help="kitni dikhani (default 20, 0=sab)")
    ap.add_argument("--all", action="store_true", help="interviews/press-conference/trailer wali rows bhi dikhao")
    a = ap.parse_args()

    fname = PRI if (a.priority or a.tier) else (BYF if a.byf else ALL)
    hdr, rows = load(fname)

    ti = col_idx(hdr, "Title", "Fight")
    yi = col_idx(hdr, "Year")
    ui = col_idx(hdr, "URL")
    fi = col_idx(hdr, "Fighter", "Category")
    tri = col_idx(hdr, "Tier")

    def val(r, i):
        return "" if (i is None or i >= len(r) or r[i] is None) else str(r[i])

    pri = fname == PRI
    idx = url_index() if pri else {}
    out = []
    for r in rows:
        title = val(r, ti)
        fighter = val(r, fi)
        year = _year(val(r, yi), title)
        url = val(r, ui)
        tier = val(r, tri)
        if not a.all and NOT_FIGHT.search(title):
            continue
        if pri and not url:
            k = _key(title)
            url = idx.get(k, "") if k else ""
            if not url:
                url = "(list mein link nahi — Claude: yt-dlp \"ytsearch5:" + title + " full fight\" se dhoondo)"
        hay = f"{title} {fighter}".lower()
        if a.fighter and a.fighter.lower() not in hay:
            continue
        if a.search and a.search.lower() not in title.lower():
            continue
        if a.year and a.year not in year:
            continue
        if a.tier and a.tier.lower() not in tier.lower():
            continue
        out.append((title, year, url, tier, fighter))

    lim = len(out) if a.top == 0 else min(a.top, len(out))
    print(f"# {fname}")
    print(f"# {len(out)} match — dikha rahe {lim}\n")
    for i, (title, year, url, tier, fighter) in enumerate(out[:lim], 1):
        line = f"{i:>4}. {title[:62]:<62} {year:<6}"
        if tier:
            line += f" [{tier}]"
        print(line)
        if url:
            print(f"      {url}")
    print(f"\n→ Chuni hui fight ka URL utha ke:  python3 studio/tools/build_long.py "
          f"--project <naam> --url \"<URL>\" --format <16:9|9:16|4:3|1:1|4:5> --structure best-parts "
          f"--intro <s-e> --decision <s-e>")


if __name__ == "__main__":
    main()
