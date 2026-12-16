#!/usr/bin/env python3
"""commentary.py — OPTIONAL (sirf jab student maange): ban chuki highlight par COMMENTARY (voice) + SFX.
Default highlight mein koi commentary/SFX nahi — ye PRO add-on hai.

STEP 1 — timeline dekho (kaunsa segment output mein kis second par):
  python3 studio/tools/commentary.py <project> timeline            # plan.json + out/LONG.mp4
  python3 studio/tools/commentary.py <project> timeline --plan plan_9x16.json
  -> <project>/commentary_timeline.txt  +  sheets (output video ke frames, second ke saath)

STEP 2 — Claude frames dekh kar <project>/commentary.json likhe (round-by-round, jo screen par ho wahi):
  [{"at": 3.0,  "text": "Ladies and gentlemen, Mike Tyson against Pinklon Thomas!"},
   {"at": 41.5, "text": "Round six — Tyson walks him down to the ropes."},
   {"at": 75.0, "text": "And it is OVER! What a left hook!"}]
  Qaide: line chhoti (3-10 words, ~1 line har 15-30s), jo dikh raha usi ki baat, koi jhooti stat/naam/record nahi,
  intro (announcer) aur KO ke lamhe par asli awaaz chalne do (wahan line mat rakho).

STEP 3 — voice + mix (+ SFX):
  python3 studio/tools/commentary.py <project> make --sfx                 # edge-tts FREE (koi key nahi)
  python3 studio/tools/commentary.py <project> make --voice en-GB-RyanNeural
  python3 studio/tools/commentary.py <project> make --engine elevenlabs    # student ki apni ELEVENLABS_API_KEY (studio/config.env)
  python3 studio/tools/commentary.py <project> make --sfx --no-voice       # sirf SFX
  -> out/<naam>_PRO.mp4   (asli fight awaaz line ke dauran halki ho jaati hai — ducking)

SFX (ffmpeg se khud banti hain, koi download/copyright nahi): bell (pehle round par), whoosh (har 4th cut, halki),
impact (decision / KO aur countdown badges par).
Voices (edge): en-US-GuyNeural (default) · en-US-ChristopherNeural · en-GB-RyanNeural · ur-PK-AsadNeural · hi-IN-MadhurNeural
"""
import argparse, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, STUDIO, col, ensure, project_dir, probe_dur, run
import templates as T


def load_env():
    env = {}
    p = os.path.join(STUDIO, "config.env")
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def timeline(plan):
    """plan ke segments -> output timeline [(out_start, out_end, seg)]."""
    sp = float(T.TEMPLATES.get(plan.get("template") or "boost", {}).get("speed", 1.0) or 1.0)
    t, out = 0.0, []
    for sg in plan["segments"]:
        d = (float(sg["e"]) - float(sg["s"])) / sp
        if d < 0.4:
            continue
        out.append((round(t, 2), round(t + d, 2), sg))
        t += d
    return out


def find_plan(pdir, name):
    for n in ([name] if name else ["plan.json", "plan_short.json"]):
        p = os.path.join(pdir, n)
        if os.path.exists(p):
            return p
    c = sorted(f for f in os.listdir(pdir) if f.startswith("plan") and f.endswith(".json"))
    if not c:
        raise SystemExit(col("✗ plan.json nahi — pehle build_long.py / build.py / compile.py chalao.", "r"))
    return os.path.join(pdir, c[0])


def cmd_timeline(pdir, plan_path):
    plan = json.load(open(plan_path))
    tl = timeline(plan)
    vid = os.path.join(pdir, plan.get("out", "out/LONG.mp4"))
    lines = [f"# {os.path.basename(plan_path)} -> {plan.get('out')}  (format {plan.get('format')})",
             "# out_start-out_end  kind     source_sec"]
    for a, b, sg in tl:
        lines.append(f"{a:7.1f}-{b:7.1f}  {sg.get('kind', 'action'):8} in{sg['in']} {sg['s']}-{sg['e']}"
                     + (f"  badge={sg['badge']}" if sg.get("badge") else ""))
    p = os.path.join(pdir, "commentary_timeline.txt")
    open(p, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:80]))
    print(col(f"\n  ✓ {p}", "g"))
    if os.path.exists(vid):
        import sheet
        tot = tl[-1][1] if tl else probe_dur(vid)
        step = max(2.0, tot / 60)
        sheet.sheet(vid, os.path.join(pdir, "sheets", f"commentary_{os.path.basename(vid)}.jpg"), 0, tot, step, 8)
    else:
        print(col(f"  ⚠️ {vid} abhi render nahi hua — pehle render karo.", "y"))


# ---------- SFX (synthesized — koi bahar ki file nahi) ----------
SFX = {
    "bell":   "aevalsrc='0.55*sin(2*PI*1320*t)*exp(-2.2*t)+0.35*sin(2*PI*2710*t)*exp(-3*t)+0.2*sin(2*PI*4100*t)*exp(-4*t)':s=48000:d=1.8",
    "impact": "aevalsrc='0.95*sin(2*PI*(55+140*exp(-30*t))*t)*exp(-7*t)+0.25*(random(0)*2-1)*exp(-35*t)':s=48000:d=0.7",
    "whoosh": "anoisesrc=d=0.5:c=pink:a=0.6:r=48000,bandpass=f=1400:w=1800,afade=t=in:d=0.22,afade=t=out:st=0.22:d=0.28",
}


def make_sfx(d):
    ensure(d)
    out = {}
    for k, src in SFX.items():
        p = os.path.join(d, f"{k}.wav")
        if not os.path.exists(p):
            run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", src, "-ac", "2", p])
        out[k] = p
    return out


def sfx_events(tl):
    ev, n = [], 0
    first_action = next((a for a, b, sg in tl if sg.get("kind") not in ("intro", "hook", "broll")), None)
    if first_action is not None:
        ev.append(("bell", first_action, 0.55))
    for a, b, sg in tl:
        k = sg.get("kind")
        if k in ("decision", "ko") or sg.get("badge"):
            ev.append(("impact", a + (0.0 if sg.get("badge") else min(2.0, (b - a) * 0.5)), 0.8))
        elif k not in ("intro", "hook", "broll"):
            n += 1
            if n % 4 == 0 and a - 0.15 > 0:
                ev.append(("whoosh", a - 0.15, 0.3))
    return ev


# ---------- TTS ----------
def tts_edge(text, voice, path, rate="+8%"):
    exe = shutil.which("edge-tts")
    cmd = [exe] if exe else [sys.executable, "-m", "edge_tts"]
    r = subprocess.run(cmd + ["--voice", voice, f"--rate={rate}", "--text", text, "--write-media", path],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(path):
        raise SystemExit(col("✗ edge-tts fail — `python3 -m pip install edge-tts` (setup karo) aur internet check karo.\n"
                             + (r.stderr or "")[-300:], "r"))


def tts_eleven(text, voice_id, key, path):
    import urllib.request
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.6}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}", data=body,
                                 headers={"xi-api-key": key, "content-type": "application/json",
                                          "accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def mix(vid, vo, sfx, out, vo_gain=1.6, music=None, music_gain=0.10):
    """vid ki asli awaaz + VO lines [(at, file, dur)] (ducking) + SFX [(file, at, vol)] (+ optional music) -> out."""
    if not vo and not sfx and not music:
        raise SystemExit(col("✗ na voice lines na SFX.", "r"))
    cmd = [FFMPEG, "-y", "-v", "error", "-stats", "-i", vid]
    for _, p, _ in vo:
        cmd += ["-i", p]
    for p, _, _ in sfx:
        cmd += ["-i", p]
    if music:
        cmd += ["-stream_loop", "-1", "-i", music]
    duck = "+".join(f"between(t,{at - 0.15:.2f},{at + d + 0.25:.2f})" for at, _, d in vo) or "0"
    g = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.28:enable='{duck}'[orig]"]
    mixl = ["[orig]"]
    k = 1
    for j, (at, p, d) in enumerate(vo):
        ms = int(at * 1000)
        g.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vo_gain},adelay={ms}|{ms}[vo{j}]")
        mixl.append(f"[vo{j}]")
        k += 1
    for j, (p, t, v) in enumerate(sfx):
        ms = int(max(0, t) * 1000)
        g.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[sx{j}]")
        mixl.append(f"[sx{j}]")
        k += 1
    if music:                                          # music: narration ke neeche dab jati hai, KO/montage par ubharti hai
        g.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={music_gain},"
                 f"volume=0.35:enable='{duck}',afade=t=out:st={max(0, probe_dur(vid) - 3):.2f}:d=3[mu]")
        mixl.append("[mu]")
    g.append("".join(mixl) + f"amix=inputs={len(mixl)}:duration=first:normalize=0,alimiter=limit=0.95[a]")
    cmd += ["-filter_complex", ";".join(g), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    run(cmd, quiet=False)
    return out


def cmd_make(pdir, plan_path, a):
    plan = json.load(open(plan_path))
    tl = timeline(plan)
    vid = os.path.join(pdir, plan.get("out", "out/LONG.mp4"))
    if not os.path.exists(vid):
        raise SystemExit(col(f"✗ {vid} nahi — pehle render karo.", "r"))
    total = probe_dur(vid)
    lines = []
    if not a.no_voice:
        cp = os.path.join(pdir, a.script)
        if not os.path.exists(cp):
            raise SystemExit(col(f"✗ {cp} nahi — pehle commentary lines likho (timeline step).", "r"))
        lines = sorted(json.load(open(cp)), key=lambda x: float(x["at"]))
    vdir = ensure(os.path.join(pdir, "vo"))
    env = load_env()
    eng = a.engine
    if eng == "elevenlabs" and not env.get("ELEVENLABS_API_KEY"):
        raise SystemExit(col("✗ ElevenLabs ke liye studio/config.env mein ELEVENLABS_API_KEY=... (student ki APNI key).", "r"))
    vo = []
    for i, ln in enumerate(lines):
        text = str(ln["text"]).strip()
        if not text:
            continue
        p = os.path.join(vdir, f"l{i:03d}.mp3")
        print(col(f"  🎙  {float(ln['at']):6.1f}s  {text[:70]}", "c"))
        if eng == "elevenlabs":
            tts_eleven(text, ln.get("voice") or env.get("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB",
                       env["ELEVENLABS_API_KEY"], p)
        else:
            tts_edge(text, ln.get("voice") or a.voice, p)
        vo.append((float(ln["at"]), p, probe_dur(p)))
    # overlap check: line agli line se takraye to aage khiska do
    fixed, last_end = [], 0.0
    for at, p, d in vo:
        at = max(at, last_end + 0.2)
        if at + d > total:
            print(col(f"  ⚠️ line {at:.1f}s video ke baad khatam hoti — chhoti karo. skip", "y"))
            continue
        fixed.append((at, p, d))
        last_end = at + d
    vo = fixed
    sfx = []
    if a.sfx:
        files = make_sfx(os.path.join(pdir, "sfx"))
        sfx = [(files[k], t, v) for k, t, v in sfx_events(tl) if t < total - 0.3]

    out = os.path.splitext(vid)[0] + "_PRO.mp4"
    mix(vid, vo, sfx, out, a.vo_gain)
    print(col(f"  ✓ {out}  ({len(vo)} commentary lines, {len(sfx)} SFX)", "g"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("action", choices=["timeline", "make"])
    ap.add_argument("--plan", default=None, help="plan file (default plan.json)")
    ap.add_argument("--script", default="commentary.json")
    ap.add_argument("--engine", default="edge", choices=["edge", "elevenlabs"])
    ap.add_argument("--voice", default="en-US-GuyNeural")
    ap.add_argument("--vo-gain", type=float, default=1.6, dest="vo_gain")
    ap.add_argument("--sfx", action="store_true")
    ap.add_argument("--no-voice", action="store_true", dest="no_voice")
    a = ap.parse_args()
    pdir = project_dir(a.project)
    pp = find_plan(pdir, a.plan)
    if a.action == "timeline":
        cmd_timeline(pdir, pp)
    else:
        cmd_make(pdir, pp, a)
