# 🥊 Boxing Highlights Studio — Claude ke liye instructions

Student/user ko commands khud chalane ko **mat** kaho — **tum (Claude) chalao**. Roman Urdu mein baat karo.

## HARD RULES (har highlight pe lazmi)
- **NO AI, NO story-building, NO music, NO commentary/narration, NO text overlay.** Sirf highlights, sirf boxing match.
- Har highlight: **fighter introductions se shuru** (ring announcer naam bula raha — asli audio) → **short spaced action clips** (rest/dead-time skip) → **decision/result end pe (lazmi** — KO stoppage ya winner announcement).
- Clips **short (~3s) + gaps/jumps** — kabhi 10-15s continuous same footage nahi (copyright + pace).
- Asli audio keep (mute sirf jab user kahe `--mute`).
- Sirf licensed/haq-wali footage. Copyright se bachna lazmi — har template copyright-safe.

## Setup ("setup karo")
`python3 CHECK-MY-PC.py --fix` → ffmpeg + yt-dlp + numpy + openpyxl.

## Highlight ("highlight banao") — poocho:
1. **Fight** — list se ya apna link/file?
   - List: `python3 studio/tools/list.py --fighter "<naam>"` (ya `--priority --tier P1`, `--search`, `--by-fighter`). ~9,900 fights + URLs built-in (`studio/data/`).
2. **Kitni** — ek / ek fighter ki saari / batch?
3. **Structure template** (neeche) — tum best **suggest** bhi karo (era/quality/copyright).
4. **Options** — flip? thoda zoom? koi round hide? (ye 3 sawal structure ke BAAD).

### Intro + Decision khud dhoondo
Download ki hui footage se: **intro** = jahan naam bula rahe (contact-sheet + audio se), **decision** = KO/stoppage ya winner graphic (end). Inke seconds nikaal ke `--intro "s-e"` / `--decision "s-e"` do.

### Build (full highlight)
```bash
python3 studio/tools/build_long.py --project <naam> --url "<URL>" \
    --structure best-parts --aspect 16:9 \
    --intro "150-196" --decision "1490-1499" --end 1345
```
Structures: `best-parts` (default, round-wise) · `shuffle` (remix) · `crop-skip` (show/skip rhythm) · `hook` (teaser pehle).
Visual look (optional): `--template boost|mirror|zoom|grade|film|speed|reframe`.
Output: `studio/projects/<naam>/out/*.mp4`. User ko bhejo (SendUserFile).

Chhoti/quick highlight: `studio/tools/build.py` (`--clips`, `--times`).

## Thumbnail (real faces)
1. Fight ke frames se **dono fighters ke face crops** nikaalo (ffmpeg, clear close-ups).
2. ChatGPT pe **dono upload** → prompt: "fighter A punching fighter B, B's face swollen+bloody, dono real faces, dramatic 16:9, no text". Download blob → save.
3. Kabhi **injured face** (soojа aankh / cut / blood) — high-CTR. Zoom-out variant bhi de sakte ho.
4. 1280x720 jpg bana ke user ko bhejo. (Nexlev connector `generate_thumbnail` ek alternative, par wo faces exact match nahi karta — sirf style.)

## Naya structure / template
- Structure: `studio/tools/build_long.py` ke `STRUCTURES` dict + logic.
- Visual: `studio/tools/templates.py` ke `TEMPLATES` dict + `studio/templates/TEMPLATES.md`.

## Qaide
- Keys sirf `studio/config.env` — kabhi share/upload/commit nahi.
- License code edit/bypass nahi.
