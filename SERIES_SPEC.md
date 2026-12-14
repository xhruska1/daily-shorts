# Denní série shortů: zadání od uživatele (2026-12-13)

Každý den 2 různá videa. Každý kanál má **pevný vizuální styl**, mění se jen téma.
Komunikace s uživatelem: česky. Doručení: telefonní stránka (stažení MP4 + kolonky ke kopírování: kanál – TikTok / YouTube / Instagram).

## Kanál A: CZ „animovaný příběh“ (zdroj: uživatelův PROMPT 1+2, obrázek 2)
- Délka 45–60 s, 1080×1920, 30 fps, H.264 yuv420p, AAC.
- Jazyk videa: **čeština** (v promptu omylem stálo „ANGLIČTINA“, protože byl zkopírovaný z EN verze; ověřit s uživatelem).
- Témata: peníze a nečekané události, psychologie, záhady, nebezpečné situace, vztahy a manipulace, technologie a telefon, hypotetické scénáře, temné příběhy se zvratem. Fikce bez skutečných značek a osob.
- Styl: stylizované kreslené 2D/2.5D postavy (kulaté hlavy, velké oči, obočí, výrazná mimika, tenké končetiny, vlastní oblečení), **jedna stálá hlavní postava** napříč epizodami + vedlejší postavy. Barevná propracovaná prostředí, každá epizoda jiné (obchod, kancelář, ulice, pokoj…), perspektiva, měkké stíny, rozostřené pozadí. Filmová kamera: detaily obličejů, reakce, přiblížení. Paleta modrá/fialová/tyrkysová/oranžová/žlutá/červená; napínavé scény tmavší. Jednotný kreslený svět pro vtipné, zajímavé, psychologické i hororové příběhy.
- Voiceover 110–150 slov, 2. osoba, první věta = háček, každé 4–6 s nový detail, konec se zvratem nebo otázkou. Čísla slovy.
- Záběry 1–3 s, vizuál přesně odpovídá tomu, co se říká; ne jen mluvící hlava.
- Titulky: bílé tučné (Inter/Montserrat), černý obrys, klíčová slova žlutá/oranžová/červená, 2–5 slov, max 2 řádky, y ≈ 1390–1580, bez přehnaného karaoke.
- Zvuk: hlas nejhlasitější, hudba −10 až −15 dB, swoosh, kroky, notifikace, údery, ticho před odhalením.
- Konec: zvrat / cliffhanger / velká otázka pro komentáře; „Part 2“ jen když má pokračování.

## Kanál B: EN „minimalistická psychologie“ (zdroj: MASTER PROMPT + PROMPT 2, obrázek 1)
- Délka 30–45 s, 1080×1920, 30 fps, vše anglicky (rodilá angličtina).
- Témata: psychologie, disciplína a motivace, úspěch a neúspěch, peníze, rozdíly mezi lidmi, zvyky, strach/hněv/posedlost/sebeovládání, vztahy, síla vůle. Příklady: „Four Types of People Who Never Give Up“, „What Are You Willing to Sacrifice for Success?“, „Motivation vs Discipline“, „How Different People React to Money“.
- Styl: bílé minimalistické postavičky (jednoduchá hlava, tenké končetiny, minimalistické oči), tmavé až černé pozadí s jemnou texturou a tlumeným světlem, symbolické objekty (diamanty, dveře, schody, hodiny, peníze, hory, světlo). Barvy střídmě a s významem: motivace oranžová/žlutá, hněv červená, disciplína žlutá, úspěch světle modrá/zlatá.
- **Rozdělená obrazovka**: 1–4 horizontální pásy s nadpisy (Anger / Obsession / Discipline / Motivation), každý pás vlastní animace, stejný cíl, jiný přístup; jen když to dává smysl.
- Voiceover 75–110 slov, úderné věty, silná první věta, konec = silná myšlenka nebo otázka.
- Texty: velké tučné úzké písmo, bílé + barevná klíčová slova, titulky synchronizované podle slov (faster-whisper).
- Zvuk: hudba −10 až −15 dB pod hlasem, ambient, efekty pohybu, údery, ticho před závěrem.

## Společná výroba
- Python + Pillow + NumPy + FFmpeg (podle uživatelova PROMPTU 2). Běží i v cloudu bez GPU.
- faster-whisper pro časování slov, přepis se opraví podle schváleného textu.
- Kontrola před exportem: synchronizace, titulky, konzistence postav, žádné černé snímky, hlasitost, formát.
- Hlas: **ElevenLabs flash v2.5** (změněno 14. 12. 2026 na přání uživatele: v3 bylo moc pomalé, Victor zněl s ruským přízvukem). CZ = Matěj `W8tF78AOlKZXoQ5I4JAm`, EN = Liam `TX3LPaxmHKxFdv7VOQHJ`. Šetřit kredity. Časování slov vrací přímo ElevenLabs (není potřeba whisper).
- Kód: `C:\shorts\daily\lib\` (common.py = hlas/titulky/zvuk/paralelní render, en_style.py, cz_style.py), epizody `daily/<jazyk>_<nnn>/episode.py`. Render: `python episode.py full` (WORKERS=n), náhledy `python episode.py stills 1,5,9`.
- Piloty 13. 12. 2026: EN #001 „Four People. One Locked Door.“, CZ #001 „Tvůj telefon je automat“ (postava Kuba).
