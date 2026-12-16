#!/usr/bin/env python3
"""research.py — story ke liye PAKKE facts (EGO Lite browser se scraping; na ho to seedha web).

  python3 studio/tools/research.py record "Anthony Joshua"        # Wikipedia "Professional boxing record" table
  python3 studio/tools/research.py record "Mike Tyson" --ko        # sirf KO / TKO / RTD wins
  python3 studio/tools/research.py page "https://en.wikipedia.org/wiki/Joshua_vs_Klitschko"   # page ka saaf text
  python3 studio/tools/research.py photos "Mike Tyson" --project tyson-life --n 8     # Wikipedia page ki free-license photos + CREDITS

Output: studio/research/<naam>_record.json / .txt  (story.json ke "sub" + narration isi se — andaza kabhi nahi).
EGO Lite: `ego-browser` command ho to wahi (student ke browser jaisa, block kam). Install: tools/ego/ (Claude chalata hai).
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import STUDIO, col, ensure

OUT = os.path.join(STUDIO, "research")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def ego_bin():
    return shutil.which("ego-browser") or next((p for p in (os.path.expanduser("~/.local/bin/ego-browser"),)
                                                if os.path.exists(p)), None)


def ego_run(js, timeout=180):
    exe = ego_bin()
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "nodejs"], input=js, capture_output=True, text=True, timeout=timeout)
        return (r.stdout or "") + (r.stderr or "")
    except Exception:
        return None


EXTRACT_TABLES = r"""
() => [...document.querySelectorAll('table')].map(t => [...t.querySelectorAll('tr')].map(
  tr => [...tr.querySelectorAll('th,td')].map(c => c.innerText.replace(/\s+/g,' ').trim())))
"""


def tables_ego(url):
    outf = os.path.join(tempfile.gettempdir(), f"bx_research_{os.getpid()}.json")
    js = f"""
const fs = await import("node:fs");
const task = await createTaskSpace("boxing-research");
const page = task.page("p1");
await page.goto({json.dumps(url)});
const t = await page.evaluate({EXTRACT_TABLES.strip()});
const txt = await page.evaluate(() => (document.querySelector('#mw-content-text, main, article, body') || document.body).innerText);
fs.writeFileSync({json.dumps(outf)}, JSON.stringify({{tables: t, text: txt.slice(0, 200000)}}));
console.log("@@OK@@");
"""
    out = ego_run(js)
    ego_run('const task = await useTaskSpace("boxing-research"); await task.finish({ keep: [] });', 60)
    if not out or "@@OK@@" not in out or not os.path.exists(outf):
        return None
    try:
        return json.load(open(outf))
    finally:
        os.remove(outf)


class _TP(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.row, self.cell, self.depth, self.text = [], None, None, 0, []
        self.skip = 0

    def handle_starttag(self, tag, a):
        if tag in ("script", "style", "sup"):
            self.skip += 1
        if tag == "table":
            self.depth += 1
            self.tables.append([])
        elif tag == "tr" and self.depth:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "sup") and self.skip:
            self.skip -= 1
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None and self.tables:
            self.tables[-1].append(self.row)
            self.row = None
        elif tag == "table" and self.depth:
            self.depth -= 1

    def handle_data(self, d):
        if self.skip:
            return
        if self.cell is not None:
            self.cell.append(d)
        self.text.append(d)


def tables_direct(url):
    req = urllib.request.Request(url, headers={"user-agent": UA})
    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    p = _TP()
    p.feed(raw)
    return {"tables": p.tables, "text": html.unescape(re.sub(r"\s+", " ", " ".join(p.text)))[:200000]}


def get(url):
    d = tables_ego(url)
    src = "EGO Lite"
    if not d:
        d = tables_direct(url)
        src = "direct"
    return d, src


def wiki_url(name):
    return "https://en.wikipedia.org/wiki/" + urllib.parse.quote(name.strip().replace(" ", "_"))


def cmd_record(name, ko_only):
    d, src = get(wiki_url(name))
    rec = None
    for t in d["tables"]:
        if not t:
            continue
        hdr = [h.lower() for h in t[0]]
        if any("opponent" in h for h in hdr) and any(h.startswith("type") for h in hdr) and any("date" in h for h in hdr):
            rec = t
            break
    if not rec:
        raise SystemExit(col(f"✗ '{name}' ke Wikipedia page par record table nahi mili ({src}). Naam check karo.", "r"))
    hdr = rec[0]
    rows = [dict(zip(hdr, r)) for r in rec[1:] if len(r) >= len(hdr) - 1]

    def g(r, *keys):
        for k in r:
            if any(k.lower().startswith(x) for x in keys):
                return r[k]
        return ""
    out = []
    for r in rows:
        res, typ = g(r, "res"), g(r, "type")
        item = dict(no=g(r, "no"), result=res, record=g(r, "record"), opponent=g(r, "opponent"), type=typ,
                    round=g(r, "round"), date=g(r, "date"), location=g(r, "location"), notes=g(r, "notes"))
        if ko_only and not (res.lower().startswith("win") and re.match(r"(KO|TKO|RTD)", typ)):
            continue
        out.append(item)
    ensure(OUT)
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    json.dump(dict(fighter=name, source=wiki_url(name), via=src, rows=out), open(os.path.join(OUT, f"{slug}_record.json"), "w"),
              indent=1, ensure_ascii=False)
    print(col(f"# {name} — {len(out)} {'KO wins' if ko_only else 'fights'}  (Wikipedia via {src})", "c"))
    for it in out:
        print(f"  {it['no']:>3} {it['result'][:4]:4} {it['type']:4} R{it['round']:<10} {it['date']:<14} {it['opponent'][:28]:28} {it['location'][:40]}")
    print(col(f"  ✓ {os.path.join(OUT, slug + '_record.json')}", "g"))


def cmd_page(url):
    d, src = get(url)
    ensure(OUT)
    slug = re.sub(r"[^a-z0-9]+", "-", url.lower().split("//")[-1])[:80].strip("-")
    p = os.path.join(OUT, f"{slug}.txt")
    open(p, "w").write(d["text"])
    print(d["text"][:3000])
    print(col(f"\n  ✓ {p}  ({len(d['text'])} chars, via {src})", "g"))


def _open(url, timeout=60, tries=4):
    import time
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "boxing-studio/1 (education)"}),
                                          timeout=timeout)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def cmd_photos(query, n, project):
    """Wikimedia Commons (free license) se tasveerein + CREDITS.txt. Life story / chapters ke liye."""
    # fighter ke Wikipedia page par lagi tasveerein (Commons wali, free license). en.wikipedia API har jagah khulta hai
    # (kuch networks par commons.wikimedia.org ka DNS block hota hai).
    api = ("https://en.wikipedia.org/w/api.php?action=query&format=json&generator=images&gimlimit=100&titles="
           + urllib.parse.quote(query.strip().replace(" ", "_")) +
           "&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=1600")
    pages = json.load(_open(api)).get("query", {}).get("pages", {})
    pages = {k: v for k, v in pages.items() if not re.search(r"\.(svg|gif)$|flag|logo|icon|symbol|commons-logo",
                                                             v.get("title", ""), re.I)}
    from common import project_dir
    d = ensure(os.path.join(project_dir(project), "photos")) if project else ensure(os.path.join(OUT, "photos"))
    got, credits = 0, []
    for pg in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", ""))
        if not lic or "fair use" in lic.lower() or ii.get("width", 0) < 500:
            continue
        url = ii.get("thumburl") or ii.get("url")
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", pg["title"].replace("File:", ""))[:80]
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            name += ".jpg"
        try:
            data = _open(url).read()
        except Exception:
            continue
        open(os.path.join(d, name), "wb").write(data)
        artist = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()
        credits.append(f"{name} — {artist or 'unknown'} — {lic} — https://commons.wikimedia.org/wiki/{urllib.parse.quote(pg['title'])}")
        got += 1
        print(f"  ✓ {name}  ({lic})")
        if got >= n:
            break
    open(os.path.join(d, "CREDITS.txt"), "a").write("\n".join(credits) + "\n")
    print(col(f"  {got} photos -> {d}  (CREDITS.txt: description mein credit do)", "g"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["record", "page", "photos"])
    ap.add_argument("target")
    ap.add_argument("--ko", action="store_true")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--project", default=None, help="photos: project ke photos/ folder mein")
    a = ap.parse_args()
    if a.action == "record":
        cmd_record(a.target, a.ko)
    elif a.action == "page":
        cmd_page(a.target)
    else:
        cmd_photos(a.target, a.n, a.project)
