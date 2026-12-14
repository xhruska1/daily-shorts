# Denní výroba: 2 shorty (CZ + EN)

Tento soubor je kompletní návod pro denní cloudový běh. Na konci musí být na GitHubu dvě hotová, zkontrolovaná videa a texty pro TikTok, YouTube a Instagram. Uživatel je jen stáhne do telefonu a nahraje. Nic nenahráváš ani nepublikuješ ty.

Styl, délky a pravidla obou kanálů jsou v `SERIES_SPEC.md`. Přečti ho celý. Vzorové epizody jsou `daily/cz_001/episode.py` a `daily/en_001/episode.py`. Každý den stavíš novou epizodu stejným způsobem a ve stejném stylu.

## 0. Příprava (asi 2 min)
1. `bash setup.sh`. Musí vypsat `skia OK` a cestu k ffmpeg.
2. `DAY=$(TZ=Europe/Prague date +%F)`. Když už na GitHubu existuje release nebo složka pro tento den (např. ruční spuštění podruhé), přidej příponu: `DAY=$DAY-2` (pak `-3`…). Hotová videa se nikdy nepřepisují. Další číslo epizody zjistíš z existujících složek `daily/cz_NNN` a `daily/en_NNN`.
3. Přečti `topics.md`. Téma ani háček se nesmí opakovat.

## 1. Témata a scénáře
- **CZ (kanál A):** vyber téma podle SERIES_SPEC (peníze, psychologie, záhady, nebezpečí, vztahy a manipulace, technologie, „co kdyby“, temný zvrat).
  - Voiceover má 90–110 slov (max 650 znaků kvůli kreditům) česky. První věta je háček, konec je zvrat nebo otázka.
  - Čísla piš slovy.
  - Hrdina je vždy Kuba (funkce `boy()` v `cz_style.py`), každý díl v jiném prostředí.
- **EN (kanál B):** vyber psychologii nebo motivaci (disciplína, ego, strach, zvyky, odměna, samota, srovnávání…).
  - Voiceover má 70–85 slov (max 480 znaků kvůli kreditům) rodilou angličtinou, krátké úderné věty.
  - Bílé panáčky na tmavém pozadí, rozdělená obrazovka se štítky, symbolika barev podle SERIES_SPEC.
- **HÁČEK (nejdůležitější věc celého videa, rozhoduje o udržení):**
  - Úplně první věta (do 2 s) musí šokovat, být absurdní nebo vyvolat otázku „cože?!“. Žádné úvody, žádné „Věděl jsi, že…“, žádné „Dnes si povíme…“.
  - Dobré vzory: „Soused mi ukradl činku, tak jsem mu ukradl garáž.“ / „Tvůj mozek tě právě okradl o sto korun.“ / „You're not lazy. Your brain is lying to you.“ / „Four people. One locked door.“
  - První záběr musí ukazovat akci nebo konflikt hned od 1. snímku (ne prázdnou scénu, ne nadpis).
  - Napiš si 5 variant háčku a vyber nejsilnější. Pak celý text zkontroluj jako přísný kritik: „Scrolloval bych dál?“ Pokud ano, přepiš.
  - Každých 5–7 s nový zvrat nebo eskalace („Jenže…“, „A pak…“), ať divák nemá důvod odejít.
- **Fakta:** každé tvrzení musí být pravdivé a obecně doložitelné. Zdroje si zapiš do `daily/<ep>/SCRIPT.md`.
  - Nic nevymýšlej. Když si nejsi jistý číslem, použij formulaci jako „zhruba“ nebo „podle studií“, nebo číslo vynech.
- Vše musí být originální: žádné cizí postavy, značky, loga ani scénáře.

## 2. Hlas (ElevenLabs konektor, náhradní Piper)
- **Nejdřív ověř, že půjde hlas stáhnout, ať se zbytečně neutratí kredity:**
  - `curl -s https://elevenlabsusercontent.com/ | head -c 300` musí obsahovat `AccessDenied` (XML odpověď samotného úložiště = host je dosažitelný; kořen vždy vrací 403, to je v pořádku). Prázdná odpověď nebo hláška proxy = blokováno.
  - Zavolej `account_get_usage` a spočítej zbývající kredity (`character_limit - character_count`). Musí být aspoň 700.
- **Když jedno z toho neplatí → NÁHRADNÍ HLAS ZDARMA (Piper, offline):**
  - Text ulož do `daily/<ep>/script.txt`.
  - Spusť `python3 daily/lib/fallback_voice.py <cz|en> daily/<ep>/script.txt daily/<ep>`. Vznikne `voice_raw.mp3` a `words_raw.json` ve stejném formátu, dál pokračuj normálně.
  - Do `popisky.md` hned pod nadpis napiš jednu větu: „⚠️ Dnes náhradní hlas (důvod: …). Zvaž, jestli video zveřejníš.“
  - Piper mluví o něco pomaleji: drž CZ text do 100 slov a EN do 80.
- Když `creative_generate_speech` selže kvůli kreditům, použij stejný náhradní postup.
- **CZ:** voice `W8tF78AOlKZXoQ5I4JAm` (Matěj), model `eleven_flash_v2_5` (rychlejší a živější tempo než v3, cena 0,5 kreditu za znak).
- **EN:** voice `TX3LPaxmHKxFdv7VOQHJ` (Liam, americký, energický), model `eleven_flash_v2_5`. Victora už nepoužívej (zní s cizím přízvukem).
- Kredity šetři: vždy `generations_count: 1`, nikdy negeneruj znovu kvůli drobnosti, text drž v limitu znaků výše.
- Postup:
  1. Zavolej `creative_generate_speech` (generations_count 1).
  2. Opakovaně volej `creative_get_flow_run_status`, dokud není `all_completed`.
  3. Stáhni `content_url`: `curl -sfL -o daily/<ep>/voice_raw.mp3 "<url>"`.
  4. Pole `words` (text, start, end) ulož jako `daily/<ep>/words_raw.json` ve formátu `[["slovo", start, end], ...]`.
- Tempo: pauzy zkracuje `prep_voice` (max_gap 0,18–0,22). Hlas nesmí znít pomalu; uživatel chce svižné tempo.
- Cílová délka: CZ 35–48 s, EN 28–40 s. Když je hlas delší, zkrať pauzy, ne generuj znovu.

## 3. Animace (`daily/<ep>/episode.py`)
- Zkopíruj strukturu vzorové epizody stejného jazyka: prep_voice → `Words.at()` časy → shoty → `draw()` → `sound()` → `__main__`.
- Používej knihovny `daily/lib/common.py` + `cz_style.py` / `en_style.py`. Nové rekvizity nebo prostředí přidej do příslušného `*_style.py`, aby byly k dispozici i dalším dnům.
- **CZ:**
  - Nový záběr každé 1–3 s, který přesně odpovídá mluvenému slovu.
  - Kamera se pořád hýbe: pomalé přiblížení, jízda, občas otřes.
  - Pozadí musí být detailní a barevné. Kubův obličej a ruce nesmí zakrývat telefon ani titulky.
- **EN:**
  - 3–4 vodorovné pásy se štítky, aktivní pás svítí a ostatní jsou ztlumené.
  - Na vyvrcholení přepni na celou obrazovku a na konci dej velkou otázku nebo myšlenku.
- **Titulky:** `draw_caption` (2–4 slova, VELKÁ PÍSMENA, klíčová slova barevně), pás y 1470–1620.
  - Jiný velký text nesmí ležet v pásu titulků (y 1350–1700).
- **Zvuk:** `Mix` (hudební podklad + efekty na každý střih nebo událost, ticho před odhalením), hudba −13 až −15 dB pod hlasem.
- Pozor na shodu tokenů v `Words.at()`: slova se opakují (např. „day“ v „all day“). Vždy ověř, že index (`n`) míří na správné slovo.

## 4. Kontrola: povinná, nic nepřeskakuj
1. `python3 daily/<ep>/episode.py shots` (CZ; vyrenderuje střed každého záběru). U EN použij `stills 1,4,8,...` po zhruba 3 s.
2. Ze stills udělej kontaktní arch (Pillow) a **prohlédni ho nástrojem Read**. Zkontroluj:
   - Nic se nepřekrývá s titulky.
   - Postava není useknutá okrajem.
   - Žádný záběr není prázdný nebo černý.
   - Text je čitelný a záběr sedí k tomu, co se říká.
   - Oprav vše, co najdeš, a zkontroluj znovu.
3. `python3 daily/<ep>/episode.py full`: paralelní render (WORKERS si určí sám), výsledek je `daily/<ep>/final.mp4`.
4. `python3 tools/qa.py daily/<ep>/final.mp4 30 60`. Musí skončit `OK`. Prohlédni i `qa_sheet.jpg`.
5. Nikdy netvrď, že je video hotové, pokud skutečně neprošlo body 1–4.

## 5. Texty pro sítě: `out/$DAY/popisky.md`
Pro každé video piš jazykem videa, bez lží a clickbaitu, který video nesplní. Každé pole dej do vlastního bloku ``` ``` , aby šlo v telefonu zkopírovat jedním klepnutím:

```
# Shorty <DAY>

## 🇨🇿 CZ: <název tématu>   → soubor cz.mp4
### TikTok
(popisek 1–2 věty + 4–6 hashtagů)
### YouTube Shorts
Název (max 70 znaků, končí #shorts) / Popis (2–3 věty + hashtagy)
### Instagram Reels
(popisek s háčkem, výzva ke komentáři, 5–8 hashtagů)

## 🇬🇧 EN: <title>   → soubor en.mp4
(stejná struktura anglicky)

> Při nahrávání zapni u obou videí štítek „AI-generated / Vytvořeno pomocí AI“ (hlas je syntetický).
```

## 6. Doručení
1. `mkdir -p out/$DAY && cp daily/cz_NNN/final.mp4 out/$DAY/cz.mp4 && cp daily/en_NNN/final.mp4 out/$DAY/en.mp4`.
2. Doplň dva řádky do `topics.md`.
3. Commitni kód nové epizody (episode.py, words_raw.json, SCRIPT.md, úpravy lib, topics.md) i `out/$DAY/`.
   - `.gitignore` drží mp3, wav a mp4 mimo repo. Soubory v `out/` přidej přes `git add -f`.
4. Pushni na větev `claude/videa-$DAY`. GitHub Action `publish.yml` z ní udělá Release `den-$DAY` (videa + popisky), smaže větev a uživatel dostane notifikaci.
5. Kód epizody (bez `out/`) zároveň pushni do hlavní větve, je-li to dovoleno, aby další den navázal. Pokud to dovoleno není, kód zůstane v releasové větvi, což nevadí.

## Když něco selže
- Jedno video se nepovede → doruč to druhé a v `popisky.md` nahoře napiš jednou větou, co selhalo.
- Selže hlas nebo stahování (síť) → stejně vytvoř `out/$DAY/popisky.md` s popisem chyby a pushni ho, ať se to uživatel dozví.
- Nikdy nic nepublikuj na YouTube, TikTok ani Instagram a nikomu nic neposílej.
