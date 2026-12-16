# 🖼️ Thumbnail styles — boxing highlights niche

Competitors ke viral thumbnails dekh kar 7 styles (`studio/niche/gallery.html` mein asli misaalein).
Sab **fight ke apne frame** se bante hain: `sheet.py` se acha lamha chuno → `thumbnail.py`.

| Style | Kis ka style | Kab use karo | Command |
|---|---|---|---|
| **faceoff** | Timeless Boxing, Die Hard Fighting | Ek fight ki full highlight (A vs B) | `--style faceoff --left a.jpg --right b.jpg --left-rec 29-0 --right-rec 29-1 --left-flag us --right-flag gb` |
| **ko** | Boxing Extra | Knockout / knockdown wali video | `--style ko --frame <project>:1866 --color yellow` |
| **hero** | VoteSport | Ek fighter ke KOs (compile.py --fighter) | `--style hero --frame <project>:1878 --text "KNOCKOUT\|MACHINE" --side left` |
| **bigword** | The Boxing Round Up | Lambi compilation / best rounds | `--style bigword --frame <project>:1858 --text "UNDEFEATED KO'S"` |
| **arrow** | Boxing Zone, Unique Boxing | "Fastest KO", koi khaas lamha | `--style arrow --frame <project>:1866 --point 0.5,0.6 --text "6.17\|seconds"` |
| **sticker** | V Top 10, House of Highlights | Top-10 / countdown | `--style sticker --frame <project>:250 --text "BEST KNOCKOUTS!!!" --name "MIKE TYSON"` |
| **bar** | DAZN, Matchroom (official look) | Saaf, simple highlight | `--style bar --frame <project>:1300 --text "TYSON x THOMAS" --name HIGHLIGHTS` |

Flags: koi bhi 2-letter mulk code (us, gb, mx, ph, pr, jp, gh, ua, kz, cu …) — asli flag khud aata hai.

## Qaide
- Chehra **saaf aur sharp** frame chuno (dhundla chehra = kharab thumbnail). Purani VHS fights mein
  close-up frames (intro / KO ke baad) sab se saaf hote hain.
- Text kam: 1-3 lafz (bigword/sticker) ya 2 chhoti lines (hero). Chehre par kabhi text nahi.
- Record / naam sirf **pakki** baat (fight ki on-screen graphic se). Andaza nahi.
- Zyada "real faces" wala dramatic look chahiye to: dono fighters ke clear face crops + ChatGPT
  (`@thumbnail-gpt` jaisa) — prompt: *"fighter A punching fighter B, real faces, dramatic arena, 16:9, no text"*.
- Har video par style badlo — ek hi style har baar = channel boring lagta hai.
