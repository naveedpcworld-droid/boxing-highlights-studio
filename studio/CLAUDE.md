# 🥊 Boxing Highlights Studio — Claude ke liye instructions

Student/user ko commands khud chalane ko **mat** kaho — **tum (Claude) chalao**. Roman Urdu mein baat karo.

## Setup ("setup karo")
1. `python3 CHECK-MY-PC.py --fix` chalao → ffmpeg + yt-dlp + numpy install.
2. (Optional) license: `python3 tools/license.py activate <KEY>`.

## Highlight ("highlight banao")
User se poocho (agar na bataye to default):
- **Fight**: YouTube link + action `--section` (e.g. `27:00-36:00`), ya local file.
- **Template**: default `reframe`. Options: mirror, zoom, grade, film, speed, reframe.
- **Clips / length**: default 11 clips × 3s.
- **Aspect**: default `16:9`. 9:16 = Shorts.

Phir chalao:
```bash
python3 studio/tools/build.py --project <naam> --url "<link>" --section <mm:ss-mm:ss> \
    --template reframe --aspect 16:9 --clips 11 --clip-len 3
```
Output: `studio/projects/<naam>/out/FINAL.mp4`. User ko ye file bhej do (SendUserFile).

## Behtar action-picking
- Default `action.py` crowd-loudness se moments chunta hai — theek, par KO exact miss ho sakta hai.
- Behtar highlight ke liye: pehle source ka contact-sheet dekho (ffmpeg `fps=1/… ,tile`), KO/knockdown ke exact seconds nikaalo, phir `--times 95,120,448,456,459` do.

## Qaide
- Koi music/commentary ADD nahi karna — sirf visual editing. Asli audio keep (mute tabhi jab user kahe `--mute`).
- Sirf licensed/haq-wali footage. Copyright README ke qaide user ko sach-sach batao — ye edits legal nahi banate, sirf match kam karte hain.
- License code edit/bypass nahi.
- Keys sirf `studio/config.env` — kabhi share/upload nahi.

## Naya template
`studio/tools/templates.py` ke `TEMPLATES` dict mein naya entry daalo (flip/zoom/rotate/grade/grain/vignette/speed) + `studio/templates/TEMPLATES.md` mein likho.
