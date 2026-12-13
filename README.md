# daily-shorts

Každý den 2 originální vertikální shorty (1080×1920): český barevný kreslený příběh a anglické minimalistické psychologické video. Vyrábí je denní cloudová úloha podle `DAILY.md`. Hotová videa a texty pro TikTok, YouTube a Instagram se objeví v **Releases** (v aplikaci GitHub v telefonu).

- `SERIES_SPEC.md`: pevný styl obou kanálů
- `DAILY.md`: postup denního běhu
- `daily/lib/`: kreslení, hlas, titulky, zvuk, render (Python + skia + ffmpeg)
- `daily/<cz|en>_NNN/episode.py`: jednotlivé epizody
- `tools/qa.py`: kontrola hotového videa
- `.github/workflows/publish.yml`: z doručovací větve udělá Release
