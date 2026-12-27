#!/usr/bin/env python3
"""story.py — TITLE wali video: "Top 5 Anthony Joshua Knockouts", "The Night Joshua Destroyed Klitschko",
VoteSport-style fighter story. Narration (commentary) + KO + slow-mo replay + cards — sab ek story.json se.

  python3 studio/tools/story.py <project> new --style countdown      # khaali story.json (template) banao
  python3 studio/tools/story.py <project> check                      # sources download + har KO ka sheet (Claude dekhe)
  python3 studio/tools/story.py <project> build --format 16:9,9:16   # video (+ narration + SFX)
  python3 studio/tools/story.py <project> build --format 9:16 --no-vo   # bina narration

STYLES (story.json "style"):
  countdown — "Top 5 X Knockouts": hook → title card → har KO: #N card → build-up (narration) → KO (asli awaaz) → slow-mo replay
  story     — VoteSport: hook → title → chapters (chronological), naam/saal lower-third, narration, KO, replay
  night     — "The Night X destroyed Y": EK fight — hook (KO teaser) → pre-fight → round-by-round chapters → KO → replay → aftermath

story.json (Claude likhta hai — facts SIRF pakke source se: Wikipedia/BoxRec record table; KO waqt sheet.py se):
{
 "title": "Top 5 Anthony Joshua Knockouts", "style": "countdown", "voice": "en-GB-RyanNeural",
 "hook_vo": "He knocked out nineteen men in a row...",          # cold open (best KOs ka tez montage ke upar)
 "title_card": {"title": "TOP 5 ANTHONY JOSHUA KNOCKOUTS", "sub": "AJ"},
 "items": [
   {"url": "https://youtu.be/...", "label": "#5", "title": "vs Charles Martin", "sub": "9 Apr 2016 · KO Round 2",
    "ko": [1210.0, 1219.0],              # SOURCE seconds: punch se girne tak (sheet.py se pakka)
    "window": [1000, 1205],              # optional: build-up clips kahan se (default KO se 4 min pehle tak)
    "vo": "Chapter narration (build-up clips ke upar)...",
    "after_vo": "Optional line (slow-mo replay ke upar)", "replay": true},
   {"url": "...", "title": "Round 5", "window": [900, 1080], "vo": "..."}      # 'ko' na ho = sirf narration chapter (night)
 ],
 "outro_vo": "Who should he face next? Comment below."
}
Qaide: narration jo screen par ho usi ki baat, koi jhooti stat/record nahi; KO lamhe par narration NAHI (asli awaaz);
music sirf student ka apna licensed track (--music file.mp3).
"""
import argparse, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import col, ensure, project_dir, probe_dur, count_video
import fetch as fetchmod
import render as R
import scene as S

TEMPLATE = {
    "countdown": {
        "title": "Top 5 <Fighter> Knockouts", "style": "countdown", "voice": "en-GB-RyanNeural",
        "hook_vo": "<2-3 punchy lines: who he is + what you will see>",
        "title_card": {"title": "TOP 5 <FIGHTER> KNOCKOUTS", "sub": ""},
        "items": [{"url": "", "label": f"#{n}", "title": "vs <Opponent>", "sub": "<date> · KO Round <n>",
                   "ko": [0, 0], "vo": "<build-up narration, 2-3 sentences, pakki baatein>", "after_vo": "",
                   "replay": True} for n in (5, 4, 3, 2, 1)],
        "outro_vo": "<1 line: question for comments>"},
    "story": {
        "title": "<Hype words>! <Fighter story>", "style": "story", "voice": "en-US-GuyNeural",
        "hook_vo": "<cold open: 3-4 short lines>", "title_card": {"title": "<FIGHTER>", "sub": "<nickname>"},
        "items": [{"url": "", "title": "vs <Opponent>", "sub": "<year> · <result>", "ko": [0, 0],
                   "vo": "<chapter narration>", "replay": True}],
        "outro_vo": ""},
    "life": {
        "title": "<Fighter>: The Full Story", "style": "life", "voice": "en-GB-RyanNeural",
        "hook_vo": ["<line 1>", "<line 2>", "This is the full story of <Fighter>."],      # list = line ↔ asli soundbite
        "sting": {"title": "THE FULL STORY", "sub": "<Fighter>"}, "title_card": {},
        "items": [{"title": "Early Life", "sub": "<town · year>", "photos": ["photos/<x>.jpg"], "vo": "<pakke facts>"},
                  {"url": "", "title": "<chapter>", "sub": "<year>", "ko": [0, 0], "vo": "", "caption": "BRUTAL KNOCKOUT"}],
        "outro_vo": ""},
    "greatest-hits": {
        "title": "The Legendary Power Of <Fighter>", "style": "greatest-hits", "voice": "en-US-GuyNeural",
        "hook_vo": "<hook line about his power>",
        "sting": {"title": "GREATEST HITS", "sub": "<channel>", "vo": "Welcome back to Greatest Hits. Today: <Fighter>."},
        "title_card": {},
        "items": [{"url": "", "title": "vs <Opponent>", "sub": "<year> · <result>", "ko": [0, 0], "soundbites": [],
                   "vo": "<what made this fight special>"}],
        "outro_vo": ""},
    "fast": {
        "title": "When Speed Meets Power", "style": "fast",
        "hook_vo": "", "title_card": {"title": "WHEN SPEED MEETS POWER"},
        "items": [{"url": "", "title": "<Fighter>", "sub": "vs <Opponent>", "ko": [0, 0], "build": 5}],
        "outro_vo": ""},
    "night": {
        "title": "The Night <Fighter> Destroyed <Opponent>", "style": "night", "voice": "en-GB-RyanNeural",
        "hook_vo": "<teaser: what happened that night>", "title_card": {"title": "THE NIGHT <FIGHTER> DESTROYED <OPPONENT>", "sub": "<date · venue>"},
        "items": [{"url": "", "title": "The build-up", "window": [0, 0], "vo": "<pre-fight context>"},
                  {"url": "", "title": "Round <n>", "window": [0, 0], "vo": "<what happens this round>"},
                  {"url": "", "title": "Round <n>", "ko": [0, 0], "vo": "<the finish>", "after_vo": "<aftermath line>",
                   "replay": True}],
        "outro_vo": ""},
}


def src_path(pdir, it):
    if not it.get("file") and not it.get("url"):
        return None                                # sirf photos wala chapter (bachpan / early life)
    if it.get("file"):
        f = it["file"]
        return f if os.path.isabs(f) else os.path.join(pdir, f)
    h = hashlib.sha1(it["url"].encode()).hexdigest()[:10]
    return os.path.join(pdir, "src", f"{h}.mp4")


def ensure_sources(pdir, story, h=720):
    ensure(os.path.join(pdir, "src"))
    for it in story["items"]:
        p = src_path(pdir, it)
        if p is None:
            if not it.get("photos"):
                raise SystemExit(col(f"✗ item '{it.get('title')}' mein na url/file na photos.", "r"))
            continue
        if not os.path.exists(p):
            if not it.get("url"):
                raise SystemExit(col(f"✗ item '{it.get('title')}' ka url/file nahi.", "r"))
            fetchmod.download(it["url"], p, None, h)


def tts(text, voice, path, engine="edge"):
    import commentary as C
    if engine == "auto":
        import audio_pro as AP
        engine = "elevenlabs" if AP.key() else "edge"
    if engine == "elevenlabs":
        import audio_pro as AP
        AP.tts(text, path)
        return probe_dur(path)
    if engine == "elevenlabs-old":
        env = C.load_env()
        if not env.get("ELEVENLABS_API_KEY"):
            raise SystemExit(col("✗ studio/config.env mein ELEVENLABS_API_KEY (student ki APNI key).", "r"))
        C.tts_eleven(text, env.get("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB", env["ELEVENLABS_API_KEY"], path)
    else:
        C.tts_edge(text, voice, path, rate="+4%")
    return probe_dur(path)


def pick_clips(src, lo, hi, need, clip=2.6, gap=2.0):
    """[lo,hi] window mein sab se zabardast action clips jab tak kul `need` second na ho jaye (chronological)."""
    dur = probe_dur(src)
    lo, hi = max(0.0, lo), min(dur, hi)
    if hi - lo < clip:
        return [(max(0, hi - need), hi)]
    n_try = need
    for _ in range(4):
        cl = S.find_action_clips(src, clip_len=clip, gap=gap, target_sec=n_try * 1.15, head_sec=lo, end_sec=hi,
                                 floor_pct=20) or []
        tot = sum(e - s for s, e, _ in cl)
        if tot >= need or n_try > need * 3:
            break
        n_try *= 1.6
    if not cl:
        return [(lo, min(hi, lo + need))]
    out, t = [], 0.0
    for s, e, _ in cl:
        out.append((s, e))
        t += e - s
        if t >= need:
            break
    if t < need:                                   # kam pade to aakhri clip lamba
        s, e = out[-1]
        out[-1] = (s, min(hi, e + (need - t)))
    return out


STYLE = {   # har template ki defaults (competitor analysis 2026-12-16 se)
    # card: "overlay" = chalti footage ke upar broadcast-style graphic (koi black screen NAHI) · "chapter" = B&W photo card
    # (sirf jab photo ho) · None = koi text nahi (VoteSport: screen par apna text bilkul nahi, sirf narration + footage)
    "countdown":     dict(card="overlay", lower=False, clip=2.6, vo=True, replay=True),   # Boxing Extra / V Top 10
    "night":         dict(card="overlay", lower=False, clip=2.6, vo=True, replay=True),   # ek fight ki kahani
    "story":         dict(card=None, lower=False, clip=2.4, vo=True, replay=True),        # VoteSport fighter story
    "life":          dict(card="chapter", lower=False, clip=3.2, vo=True, replay=True),   # YouTube Boxing / BLTV life story
    "greatest-hits": dict(card="overlay", lower=False, clip=2.6, vo=True, replay=False),  # BLTV "Greatest Hits" career
    "fast":          dict(card="overlay", lower=False, clip=1.5, vo=False, replay=True),  # BLTV speed/power compilation
}


def build(pdir, story, fmt, args):
    style = story.get("style", "countdown")
    st = STYLE.get(style, STYLE["countdown"])
    voice = args.voice or story.get("voice") or "en-US-GuyNeural"
    vdir = ensure(os.path.join(pdir, "vo"))
    inputs, segs, vo, sfx_ev = [], [], [], []
    no_vo = args.no_vo or (not st["vo"] and not story.get("hook_vo") and not any(i.get("vo") for i in story["items"]))

    def inp(path):
        rel = os.path.relpath(path, pdir)
        if rel not in inputs:
            inputs.append(rel)
        return inputs.index(rel)

    t = 0.0

    def add(sg, d):
        nonlocal t
        segs.append(sg)
        t += d
        return t - d

    def say(text, key):
        if not text or no_vo:
            return None, 0.0
        p = os.path.join(vdir, f"{key}_{hashlib.sha1((voice + args.engine + text).encode()).hexdigest()[:8]}.mp3")
        d = probe_dur(p) if os.path.exists(p) else tts(text, voice, p, args.engine)
        return p, d

    def peak(it):
        a, b = it["ko"]
        return S.find_ko_peak(src_path(pdir, it), a, b) or (a + (b - a) * 0.4)

    items = story["items"]
    kos = [it for it in items if src_path(pdir, it) and it.get("ko") and it["ko"][1] > it["ko"][0]]
    order = kos[::-1] if style == "countdown" else kos

    # ---- 1) COLD OPEN
    hv = story.get("hook_vo", "")
    if isinstance(hv, list) and kos:
        # VoteSport: narrator line (montage neeche) -> asli commentator soundbite (2.5s, narration nahi) -> agli line ...
        for j, line in enumerate(hv):
            it = order[j % len(order)]
            pk = peak(it)
            p, d = say(line, f"hook{j}")
            s0 = add({"in": inp(src_path(pdir, it)), "s": max(it["ko"][0], pk - d - 1.2), "e": max(it["ko"][0], pk - d - 1.2) + d + 0.6,
                      "kind": "hook"}, d + 0.6)
            if p:
                vo.append((s0 + 0.2, p, d))
            sb = add({"in": inp(src_path(pdir, it)), "s": pk - 0.6, "e": pk + 2.0, "kind": "hook",
                      "caption": it.get("caption", "")}, 2.6)
            sfx_ev.append(("impact", sb + 0.6, 0.6))
    else:
        hp, hd = say(hv if isinstance(hv, str) else " ".join(hv), "hook")
        if kos:
            need = max(hd + 0.8, 1.9 * min(len(kos), 5))
            chunk = max(1.4 if style == "fast" else 1.6, need / max(1, len(kos)))
            start = t
            for it in order:
                pk = peak(it)
                a, b = it["ko"]
                s0 = min(max(a, pk - chunk * 0.6), max(a, b - chunk))
                h0 = add({"in": inp(src_path(pdir, it)), "s": s0, "e": s0 + chunk, "kind": "hook"}, chunk)
                if style == "fast":
                    sfx_ev.append(("impact", h0 + chunk * 0.6, 0.5))
            if hp:
                vo.append((start + 0.3, hp, hd))

    first = next((x for x in items if src_path(pdir, x)), items[0])
    fs = src_path(pdir, first)
    bg = (first.get("ko") or first.get("window") or [60, 70])[0]
    # ---- 2) STING (BLTV: "Welcome back to Greatest Hits") + TITLE CARD
    if story.get("sting") or (story.get("title_card") or {}).get("title"):
        # sting / title = chalti footage (hook ka aakhri lamha) ke upar — black screen nahi
        sg_ = story.get("sting") or {}
        tc = story.get("title_card") or {}
        sp, sd = say(sg_.get("vo", ""), "sting")
        dur_s = max(3.0, sd + 0.8)
        src_t = src_path(pdir, order[-1]) if kos else fs
        tb = (order[-1]["ko"][1] + 1) if kos else bg
        s_at = add({"in": inp(src_t), "s": tb, "e": tb + dur_s, "kind": "title",
                    "ovtitle": {"title": tc.get("title") or sg_.get("title", ""), "sub": tc.get("sub") or sg_.get("sub", ""),
                                "dur": dur_s - 0.2}}, dur_s)
        sfx_ev.append(("boom", s_at + 0.1, 0.7))
        if sp:
            vo.append((s_at + 0.3, sp, sd))

    # ---- 3) CHAPTERS
    for k, it in enumerate(items):
        src = src_path(pdir, it)
        ii = inp(src) if src else None
        dur = probe_dur(src) if src else 0
        ko = it.get("ko") if src and it.get("ko") and it["ko"][1] > it["ko"][0] else None
        photos = [os.path.join(pdir, x) if not os.path.isabs(x) else x for x in it.get("photos", [])]
        photos = [x for x in photos if os.path.exists(x)]
        card = it.get("card", st["card"])
        if card == "chapter" and not photos:
            card = "overlay"                           # photo nahi -> footage ke upar graphic (black card nahi)
        ovc = None
        if card == "overlay" and (it.get("label") or it.get("title")):
            ovc = {"big": it.get("label", "") if style == "countdown" else "", "title": it.get("title", ""),
                   "sub": it.get("sub", ""), "dur": 3.6}
            sfx_ev.append(("whoosh", t - 0.1, 0.4))
            card = None
        if card and (it.get("label") or it.get("title")):
            if card == "chapter":                      # black-white photo/frame + laal heading (BLTV / life story)
                if photos:
                    c = {"in": inp(photos[0]), "s": 0, "e": 2.4}
                else:
                    cbg = (ko or it.get("window") or [60, 70])[0]
                    c = {"in": ii, "s": max(0, cbg - 25), "e": max(0, cbg - 25) + 2.4}
                c.update(kind="card", style="chapter", title=it.get("title", ""), sub=it.get("sub", ""))
            elif src:
                cbg = (ko or it.get("window") or [60, 70])[0]
                c = {"in": ii, "s": max(0, cbg - 20), "e": max(0, cbg - 20) + 2.2, "kind": "card",
                     "big": it.get("label", "") if style == "countdown" else "",
                     "title": it.get("title", ""), "sub": it.get("sub", "")}
            else:
                c = None
            if c:
                c_at = add(c, c["e"] - c["s"])
                sfx_ev.append(("whoosh", c_at - 0.1, 0.5))
                sfx_ev.append(("impact", c_at + 0.05, 0.7))
        p, d = say(it.get("vo", ""), f"ch{k}")
        base = 5.0 if ko else 4.0
        if style == "fast":
            base = float(it.get("build", 5.0))
        need = max(d + 0.8, base)
        if it.get("window") and it["window"][1] > it["window"][0]:
            lo, hi = it["window"]
        elif ko:
            lo, hi = ko[0] - 240, ko[0] - 1.0
        else:
            lo, hi = 0, dur
        start = t
        if photos:
            per = max(3.5, min(5.0, (need if not src else need * 0.5) / len(photos)))
            for j, ph in enumerate(photos[1:] if card == "chapter" and len(photos) > 1 else photos):
                sg = {"in": inp(ph), "s": 0, "e": per, "kind": "photo"}
                if j == 0 and st["lower"] and (it.get("title") or it.get("sub")):
                    sg["lower"] = {"title": it.get("title", ""), "sub": it.get("sub", "")}
                add(sg, per)
                need -= per
        clips = pick_clips(src, lo, hi, need, clip=st["clip"]) if (src and need > 0.5) else []
        for j, (a, b) in enumerate(clips):
            sg = {"in": ii, "s": round(a, 2), "e": round(b, 2)}
            if j == 0 and ovc:
                sg["ovcard"] = ovc
                ovc = None
            if j == 0 and not photos and st["lower"] and (it.get("title") or it.get("sub")):
                sg["lower"] = {"title": it.get("title", ""), "sub": it.get("sub", "")}
            c0 = add(sg, b - a)
            if style == "fast":
                sfx_ev.append(("whoosh", c0 - 0.08, 0.25))
        if p:
            vo.append((start + 0.25, p, d))
        for a, b in it.get("soundbites", []) if src else []:     # asli commentary / fighter quote (narration nahi)
            add({"in": ii, "s": a, "e": b, "kind": "soundbite", "caption": it.get("sb_caption", "")}, b - a)
        if ko:
            ksg = {"in": ii, "s": ko[0], "e": ko[1], "kind": "ko", "caption": it.get("caption", "")}
            if ovc:
                ksg["ovcard"] = ovc
                ovc = None
            k_at = add(ksg, ko[1] - ko[0])
            kp = S.find_ko_peak(src, ko[0], ko[1]) or (ko[0] + (ko[1] - ko[0]) * 0.5)
            pk_out = k_at + max(0.5, kp - ko[0])
            sfx_ev.append(("riser", pk_out - 2.0, 0.45))
            sfx_ev.append(("impact", pk_out, 0.75))
            sfx_ev.append(("crowd", pk_out + 0.3, 0.35))
            if it.get("replay", st["replay"]):
                rs = max(ko[0], ko[1] - (2.5 if style == "fast" else 4.0))
                ap, ad = say(it.get("after_vo", ""), f"af{k}")
                sl = 0.6 if style == "fast" else 0.5
                rlen = (ko[1] - rs) / sl + (0.4 if style == "fast" else 0.8)
                r_at = add({"in": ii, "s": rs, "e": ko[1], "slow": sl, "zoom": 1.3,
                            "freeze": 0.4 if style == "fast" else 0.8, "kind": "replay"}, rlen)
                sfx_ev.append(("whoosh", r_at - 0.1, 0.45))
                if ap:
                    if ad > rlen - 0.4:
                        for a, b in pick_clips(src, ko[1] + 1, min(dur, ko[1] + 90), ad - rlen + 1.0):
                            add({"in": ii, "s": a, "e": b, "kind": "after"}, b - a)
                    vo.append((r_at + 0.3, ap, ad))

    # ---- 4) OUTRO
    op, od = say(story.get("outro_vo", ""), "outro")
    if op:
        last = next((x for x in reversed(items) if src_path(pdir, x)), items[-1])
        src = src_path(pdir, last)
        a0 = (last.get("ko") or last.get("window") or [0, 30])[1]
        start = t
        for a, b in pick_clips(src, a0 + 1, min(probe_dur(src), a0 + 180), od + 1.2):
            add({"in": inp(src), "s": a, "e": b, "kind": "after"}, b - a)
        vo.append((start + 0.3, op, od))

    tag = "" if fmt == "16:9" else "_" + fmt.replace(":", "x")
    plan = dict(project=story.get("title"), format=fmt, template=args.template, mute=False, zoom_slow=1.0,
                inputs=inputs, segments=segs, out=f"out/STORY{tag}_raw.mp4")
    R.save_plan(plan, os.path.join(pdir, f"plan_story{tag or '_16x9'}.json"))
    raw = R.render(plan, pdir)
    out = os.path.join(pdir, f"out/STORY{tag}.mp4")
    import commentary as C
    import audio_pro as AP
    files = {}
    if not args.no_sfx:
        files = C.make_sfx(os.path.join(pdir, "sfx"))
        files.update(AP.sfx_pack())                        # ElevenLabs key ho to premium SFX (impact/whoosh/bell/riser/boom/crowd)
        files.setdefault("riser", files.get("whoosh")); files.setdefault("boom", files.get("impact"))
        files.setdefault("crowd", None)
    sfx = [(files[k], at, v) for k, at, v in sfx_ev if files.get(k) and 0 <= at < probe_dur(raw) - 0.3]
    music = args.music
    if music == "auto":
        music = None
        if AP.key():                                       # ElevenLabs music bed (student ki key) — style ke hisaab se
            mp = os.path.join(ensure(os.path.join(pdir, "music")), f"bed_{style}.mp3")
            if not os.path.exists(mp):
                try:
                    print(col("  🎵 music bed (ElevenLabs) ...", "c"))
                    AP.music(story.get("music_prompt") or AP.MUSIC_PROMPTS.get(style, AP.MUSIC_PROMPTS["story"]),
                             probe_dur(raw) + 2, mp)
                except Exception as e:
                    print(col(f"  ⚠️ music nahi bani ({e}) — bina music", "y"))
            music = mp if os.path.exists(mp) else None
    if vo or sfx or music:
        C.mix(raw, vo, sfx, out, 1.7, music, 0.20)
        os.remove(raw)
    else:
        os.replace(raw, out)
    count_video(out, style)
    print(col(f"  ✓ STORY ({style}): {out}  ({probe_dur(out):.0f}s · {len(vo)} narration lines · {len(sfx)} SFX)", "g"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("action", choices=["new", "check", "build"])
    ap.add_argument("--style", default="countdown", choices=list(STYLE))
    ap.add_argument("--format", default=None)
    ap.add_argument("--template", default="boost")
    ap.add_argument("--voice", default=None)
    ap.add_argument("--engine", default="edge", choices=["edge", "elevenlabs"])
    ap.add_argument("--music", default=None, help="sirf APNA licensed music track (optional)")
    ap.add_argument("--no-vo", action="store_true", dest="no_vo")
    ap.add_argument("--no-sfx", action="store_true", dest="no_sfx")
    ap.add_argument("--h", type=int, default=720)
    a = ap.parse_args()
    if a.music == "none":
        a.music = None
    pdir = project_dir(a.project)
    sp = os.path.join(pdir, "story.json")
    if a.action == "new":
        if os.path.exists(sp):
            raise SystemExit(col(f"✗ {sp} pehle se hai.", "r"))
        json.dump(TEMPLATE[a.style], open(sp, "w"), indent=1, ensure_ascii=False)
        print(col(f"  ✓ {sp} — ab facts (Wikipedia/BoxRec) + sources (sources.py) + KO waqt (check) bharo.", "g"))
        return
    if not os.path.exists(sp):
        raise SystemExit(col(f"✗ {sp} nahi — pehle: story.py {a.project} new --style countdown", "r"))
    story = json.load(open(sp))
    ensure_sources(pdir, story, a.h)
    if a.action == "check":
        import sheet
        for k, it in enumerate(story["items"]):
            src = src_path(pdir, it)
            d = probe_dur(src)
            if it.get("ko") and it["ko"][1] > it["ko"][0]:
                s0, s1, ev = it["ko"][0] - 6, it["ko"][1] + 4, 1.0
            else:
                pk = S.find_ko_peak(src, d * 0.55, d)
                print(col(f"  [{k}] {it.get('title')}: andaza KO ~{pk}s (aakhri 45% ka sab se zor ka lamha) — sheet dekho", "y"))
                s0, s1, ev = max(0, (pk or d) - 60), min(d, (pk or d) + 30), 3.0
            sheet.sheet(src, os.path.join(pdir, "sheets", f"item{k}_{int(s0)}-{int(s1)}.jpg"), s0, s1, ev, 8)
        return
    if not a.format:
        print(col("\n❓ Format chuno — --format do:", "y"))
        print(R.formats_help())
        sys.exit(2)
    for fmt in [R.fmt_key(f) for f in a.format.split(",")]:
        build(pdir, story, fmt, a)


if __name__ == "__main__":
    main()
