# 🧬 Channel DNA — top boxing channels kaise videos banate hain (2026-12-16)

7 viral videos frame-by-frame + audio ke saath analyze kiye (Gemini poori video dekh/sun kar + cut detection + transcripts).
Har formula ka tool mein template hai: `story.py --style <style>` (CLAUDE.md section 4b).

| Video | Views | Lambai | Median shot | Narration | Tool style |
|---|---|---|---|---|---|
| BLTV Extra — [The Punch That Terrified Everyone!](https://www.youtube.com/watch?v=kFpYU43QU4c) | 46M | 11 min | 2.6s | ~75% | `life` (Quick Hits documentary) |
| BLTV Extra — [The Legendary Power Of Tommy Morrison](https://www.youtube.com/watch?v=dcjEJ3KKIug) | 16M | 19 min | 2.8s | haan | `greatest-hits` |
| BLTV Extra — [When Speed Meets Power In Boxing!](https://www.youtube.com/watch?v=x0hPYcYY5ms) | 8.7M | 24 min | 2.2s | ~85% | `fast` / theme compilation |
| YouTube: Boxing & MMA — [Reug Reug story](https://www.youtube.com/watch?v=MgfLnz7sYEI) | 2.1M | 21 min | 4.3s | ~85% | `life` |
| VoteSport — [The Most Avoided… David Benavidez](https://www.youtube.com/watch?v=2DLoNXFSDoU) | 10M | 41 min | 3.3s | ~75% | `story` |
| VoteSport — [Inhuman Power! Chris Eubank](https://www.youtube.com/watch?v=PBbUEfUVJ0w) | 10M | 38 min | 2.2s | ~70% | `story` |
| Ali Way Boxing — [Usyk vs Joshua highlights](https://www.youtube.com/watch?v=1mn7V58rzco) | 341K | 14 min | 4.1s | nahi | `build_long.py` (fight highlight) |

Channels: BLTV Extra https://www.youtube.com/@BLTVEXTRA9 · YouTube: Boxing & MMA https://www.youtube.com/@youtube_boxing ·
VoteSport https://www.youtube.com/channel/UC5Y03h8JAslS5HEuvQNdVWw · Ali Way Boxing https://www.youtube.com/channel/UCOnJPoO9IGkGFHLUZB01lZA

---

## Screen par text (HARD — sab se aham sabaq)
**VoteSport / YouTube Boxing apni taraf se screen par text lagbhag NAHI lagate.** Na black-screen title cards, na captions.
Opponent ka naam/record = broadcast ka apna graphic. Sirf kone mein chhota channel logo. Kahani narration se chalti hai.
BLTV chapter cards = B&W **photo** par heading (black screen nahi). Countdown channels number **footage ke upar** dikhate hain.
Tool isi hisaab se: `story` = koi text nahi · `countdown/night/fast/greatest-hits` = chalti footage ke upar broadcast-style
graphic (kone mein, 3s, fade) · `life` = photo ho to B&W photo chapter card, warna footage graphic.

## Sab mein common (HAR story video mein ye karo)
1. **Cold open 10-60s**: sab se zabardast lamhe. Ya **legend ka asli quote** (Tyson: "...") bina music; ya **narrator line ↔
   commentator soundbite** ("The Mexican Terminator!", "It's all over!"); ya 3 KO lagataar sirf asli awaaz ke saath.
2. **Sting / title**: channel ka 2s logo/series card ("Quick Hits", "Greatest Hits") + whoosh/glitch.
3. **"But where did he come from?"** → paidaish (tareekh + shehar), bachpan, gareebi/mushkilein, pehli baar boxing — **photos +
   purani footage** pe aahista zoom (4-6s shots).
4. **Chronological fights**: har fight se pehle **opponent card** (naam, record, tareekh) — phir narration fight ki kahani
   (play-by-play nahi, "story"), 2-3s cuts.
5. **KO presentation (sab ka same)**: narrator stakes batata hai → **narration KO se pehle ruk jaati hai** → asli commentary +
   crowd zor se → KO real-time → **slow-motion replay** (doosra angle / zoom) + bass impact → ref rokta hai → narrator ek line.
6. **Setback chapter**: haar / scandal / injury — phir **comeback** (kahani mein utaar-chadhav = retention).
7. **Ending**: legacy ka summary + **seedha sawal** ("Canelo vs Benavidez — who wins?") + like/subscribe.

## Formula 1 — VoteSport "fighter story"  → `style: story`
- Title: `<Hype 2-3 lafz>! <kahani> - <Fighter>` ("KO Demon! Butchered Everyone...", "Inhuman Power! Savage Knockouts and Noble Heart of Chris Eubank").
- Cold open 60s: tez montage (0.5-1.5s) + narrator ki chhoti lines + commentator soundbites + nickname.
- Narration ~70-75%, gehri dramatic awaaz; punches ko "bullets, hammers, grinder" jaise lafz; "Today, we'll see why...".
- Har fight: stat card → narration → KO (asli awaaz) → replay. 25-40 min.

## Formula 2 — "Life story" (YouTube Boxing / BLTV Quick Hits)  → `style: life`
- Cold open: 3 KO/slam sirf asli commentary ke saath (commentator chillata hai: "ANOTHER SLAM. MY GOD.") — apna text nahi.
- Hook: "This <country> fighter is the most terrifying force..." → **"But where did he come from? Born on <date> in <place>"**.
- **B&W chapter cards** (film grain, bada text): "THE KING OF JAMAICA", "A SHOWDOWN WITH TYSON", "TARNISHING THE LEGACY".
- Shehar/mulk ki purani footage, family, roots, shuruati style → debut → rise → **setback** → title run → legacy. 11-21 min.

## Formula 3 — BLTV "Greatest Hits"  → `style: greatest-hits`
- Hook line + fighter/legend ka quote ("He's got a great left hook. Period.").
- Sting VO: "Welcome back to Greatest Hits here on BLTV Extra. On this series, we convert full careers ... into a short, compact video."
- Poora career fight-by-fight; har fight ki asli commentary ke **soundbites** narration ke beech. 15-20 min.

## Formula 4 — BLTV theme compilation ("When Speed Meets Power", "2000 IQ")  → `style: fast` (ya `countdown`)
- Cold open: fighter ka quote theme par (speed/power) → logo sting (glitch) → sawal: "Speed or power?"
- 20+ fights, har ek: **matchup card** (dono fighters) → chhota setup → highlights → KO → scoreboard/result.
- Intro montage 0.5-1.5s shots; fight parts 2-4s.

## Formula 5 — Ali Way Boxing "fight highlight"  → `build_long.py`
- Ring announcer intros (asli awaaz) → ref instructions → round-by-round, **sirf asli commentary**, koi narration nahi → result.
- Title: `A (Country) vs B (Country) | KNOCKOUT, Boxing Fight Highlights HD`.

## Jo hum NAHI karte (jaan boojh kar)
- **Screen shake** (kuch channels hit par lagate hain) — owner rule: smooth push only, koi shaky motion nahi.
- **Music**: tool mein koi music nahi (copyright). Student apna licensed track `--music` se de sakta hai.
- "AI upscaling" claims / jhooti stats — sirf `research.py` se pakke facts.
