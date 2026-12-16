#!/usr/bin/env python3
"""menu.py — student ke liye START MENU (Claude tool khulte hi ye chalata hai aur yehi sawal poochta hai).

  python3 studio/tools/menu.py            # poora menu
  python3 studio/tools/menu.py formats    # sirf formats
  python3 studio/tools/menu.py channels   # competitor channels (links)
  python3 studio/tools/menu.py thumbs     # thumbnail styles
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NICHE = os.path.join(os.path.dirname(HERE), "niche")

FORMATS = [
    ("16:9", "YouTube long video", "~6-10 min full highlight"),
    ("9:16", "YouTube Shorts / Reels / TikTok", "~55s highlight reel"),
    ("4:3", "Instagram", "~90s"),
    ("1:1", "Facebook / Instagram square", "~2 min"),
    ("4:5", "Facebook / Instagram portrait feed", "~2 min"),
]

TYPES = [
    ("1", "Full fight highlight", "BEGINNER", "ek fight -> intro + best action + KO/decision", "build_long.py --structure best-parts"),
    ("2", "Quick highlight", "BEGINNER", "ek fight -> 10-15 best clips, sab se aasaan", "build.py --clips 12"),
    ("3", "Best rounds", "PRO", "sirf sab se zabardast 2-4 rounds (+ 'ROUND 7' badge)", "build_long.py --structure best-rounds --badges"),
    ("4", "Fighter ke KOs (auto, bina narration)", "BEGINNER", "list se fighter ki fights, KO khud dhoondo, #10 -> #1 badges", "compile.py --fighter \"<naam>\" --style countdown"),
    ("5", "Best KOs compilation", "BEGINNER/PRO", "alag fights ke KOs ek video mein", "compile.py --urls \"URL@s-e,...\""),
    ("6", "Shorts / Reels", "BEGINNER", "kisi bhi upar wale ko --format 9:16", "--format 9:16"),
    ("7", "Top N countdown", "PRO", "'Top 5 Anthony Joshua Knockouts' — #5..#1 cards, narration, slow-mo replay", "story.py countdown"),
    ("8", "The Night X destroyed Y", "PRO", "ek fight ki kahani, round cards, narration", "story.py night"),
    ("9", "Fighter story (VoteSport)", "PRO", "hook: narrator line <-> commentator soundbite, chronological KOs", "story.py story"),
    ("10", "Life story (full career)", "PRO", "bachpan se aaj tak: B&W chapter cards, photos, CAPS captions (YouTube Boxing / BLTV)", "story.py life"),
    ("11", "Greatest Hits (BLTV)", "PRO", "'The Legendary Power Of X' — sting + har fight ek chapter + asli commentary", "story.py greatest-hits"),
    ("12", "Fast-paced compilation", "BEGINNER", "'When Speed Meets Power' — narration nahi, tez cuts, SFX, replays", "story.py fast"),
]

ADDONS = [
    ("Commentary (voice)", "OPTIONAL · PRO", "round-by-round chhoti lines, free voice (edge-tts) ya apni ElevenLabs key", "commentary.py <p> timeline / make"),
    ("SFX", "OPTIONAL", "bell, whoosh, impact — tool khud banata hai, koi copyright nahi", "commentary.py <p> make --sfx"),
    ("B-roll", "OPTIONAL · PRO (commentary ke saath)", "walkout / crowd / press conference 3-6s", "broll.py <p> add ..."),
]


def show_formats():
    print("\n❓ 1) FORMAT — kis platform ke liye? (ek ya kai: 16:9,9:16)")
    for i, (k, name, length) in enumerate(FORMATS, 1):
        print(f"   {i}. {k:5}  {name:36} {length}")


def show_types():
    print("\n❓ 2) VIDEO TYPE")
    for n, name, lvl, what, cmd in TYPES:
        print(f"   {n}. {name:38} [{lvl}]  {what}")
    print("\n   ➕ Add-ons (sirf agar student chahe — default mein koi commentary/music/SFX nahi):")
    for name, lvl, what, cmd in ADDONS:
        print(f"      • {name:20} [{lvl}]  {what}")


def show_channels():
    p = os.path.join(NICHE, "COMPETITORS.md")
    print("\n📺 COMPETITOR CHANNELS (verified) — idea lo, unki video source kabhi nahi:")
    for ln in open(p, encoding="utf-8"):
        ln = ln.replace("\\|", "¦")
        m = re.match(r"\|\s*\*\*(.+?)\*\*\s*(\(.*?\))?\s*\|\s*(https://\S+)\s*\|\s*(.+?)\s*\|", ln)
        if m:
            desc = m.group(4).replace("¦", "|").replace("**", "").replace("`", "")
            print(f"   • {m.group(1)} {m.group(2) or ''}\n     {m.group(3)}\n     {desc[:110]}")
        m2 = re.match(r"\|\s*([A-Z][^|]+?)\s*\|\s*(https://www\.youtube\.com/\S+)\s*\|\s*$", ln)
        if m2:
            print(f"   • {m2.group(1)} (official)  {m2.group(2)}")
    print("   Poori list: studio/niche/COMPETITORS.md")


def show_thumbs():
    sys.path.insert(0, HERE)
    print("\n🖼️  THUMBNAIL STYLES (asli misaalein: studio/niche/gallery.html browser mein kholo)")
    styles = {
        "faceoff": "Do chehre aamne-saamne + flags + record (Timeless Boxing)",
        "ko": "Asli knockdown lamha, koi text nahi (Boxing Extra)",
        "hero": "Ek fighter + 2 chhoti lines (VoteSport)",
        "bigword": "Bada lafz neeche 'UNDEFEATED KO'S' (Boxing Round Up)",
        "arrow": "Laal arrow + number '6.17 seconds' (Boxing Zone)",
        "sticker": "'BEST KNOCKOUTS!!!' sticker + naam (V Top 10)",
        "bar": "'A x B HIGHLIGHTS' broadcast patti (DAZN / Matchroom)",
    }
    for k, v in styles.items():
        print(f"   • {k:8} {v}")


if __name__ == "__main__":
    a = sys.argv[1:]
    print("🥊 BOXING HIGHLIGHTS STUDIO")
    if not a or a[0] == "formats":
        show_formats()
    if not a:
        show_types()
    if not a or a[0] == "thumbs":
        show_thumbs()
    if not a or a[0] == "channels":
        show_channels()
    if not a:
        print("\n➡️  Fight: `list.py --fighter \"<naam>\"` (9,900+ fights) ya apna YouTube link.\n")
