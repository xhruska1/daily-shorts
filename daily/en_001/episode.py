"""EN #001 - "Four People. One Locked Door." (minimalist psychology, split screen)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import skia
from common import *
from en_style import *

words_raw = json.load(open(os.path.join(HERE, "words_raw.json")))
WORDS, VDUR = prep_voice(os.path.join(HERE, "voice_raw.mp3"), words_raw, os.path.join(HERE, "voice.wav"), max_gap=0.26,
                         keep={"nothing", "click", "day", "the", "it"})
json.dump(WORDS, open(os.path.join(HERE, "words.json"), "w"))
Wd = Words(WORDS)
A = Wd.at
DAYS = [s for w, s, e in WORDS if w == "Day"]
END = WORDS[-1][2]
DUR = END + 2.2

T_SPLIT = A("first") - 0.45
T_A, T_O, T_M, T_D = A("first") - 0.2, A("second") - 0.2, A("third") - 0.2, A("fourth") - 0.2
T_FULL = DAYS[0] - 0.3
T_CLICK = A("click")
T_END = END + 0.25

KEY = {"angry": ACC["anger"], "kicks": ACC["anger"], "breaks": ACC["anger"], "obsessed": ACC["obsession"], "eat": ACC["obsession"], "sleep": ACC["obsession"],
       "motivated": ACC["motivation"], "sprints": ACC["motivation"], "tired": ACC["motivation"], "special": ACC["discipline"], "once": ACC["discipline"],
       "minutes": ACC["discipline"], "click": ACC["gold"], "back": ACC["discipline"], "felt": ACC["anger"], "door": None}
CHUNKS = chunk_words(WORDS, 4)

BANDS = [("ANGER", "anger"), ("OBSESSION", "obsession"), ("MOTIVATION", "motivation"), ("DISCIPLINE", "discipline")]
BY0, BH, BG_ = 70, 330, 10
FLOOR, FH, DX, DW, DH = 292, 192, 830, 100, 212   # band-local layout

def band_rect(i): return (0, BY0 + i * (BH + BG_), W, BH)

# ------------------------------------------------------------------ band scenes (local coords 0..1080 x 0..300)
def band_anger(c, t, act):
    k0 = A("kicks"); kb = A("breaks"); kc = A("care")
    shake = 0.0
    lock = door(c, DX, FLOOR, DW, DH, light=0.35, shake=0)
    x = DX - 80
    if t < k0:
        p = pose(lean=0.08, ls=0.35, le=1.6, rs=0.35, re=1.6); figure(c, x - 40, FLOOR, FH, p, brow=1.2, mouth="frown")
    elif t < kb:
        u = ((t - k0) / 0.42) % 1
        kk = math.sin(u * math.pi) if u < 1 else 0
        p = pose(lean=-0.18 * kk, rh=-0.5 + 2.0 * kk, rk=0.9 * (1 - kk), lh=0.1, ls=-0.6 * kk, le=1.2, rs=0.9, re=1.3)
        shake = 4 * math.sin(t * 60) * max(0, 1 - abs(u - 0.5) * 6)
        figure(c, x, FLOOR, FH, p, brow=1.6, mouth="shout")
        if abs(u - 0.5) < 0.12: burst(c, DX + 4, FLOOR - 40, 30, (u - 0.38) / 0.24, ACC["anger"], 8)
    elif t < kc:
        hop = abs(math.sin((t - kb) * 9)) * 0.06
        p = pose(hy=hop, rh=0.3, rk=2.4, lh=0.05, ls=1.0, le=0.6, rs=0.7, re=0.9, lean=0.25)
        f = figure(c, x - 30 - (t - kb) * 40, FLOOR, FH, p, face="closed", brow=1.5, mouth="shout")
        burst(c, f["feet"][1][0], f["feet"][1][1], 40, (t - kb) / 0.5, ACC["anger"], 9)
    else:
        f = figure(c, x - 70, FLOOR, FH, sit(), face="tired", brow=1.0, mouth="frown", glow=0.12)
    if kb <= t < kb + 0.25:
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, BH), fill(ACC["anger"], 0.25 * (1 - (t - kb) / 0.25)))

def band_obsession(c, t, act):
    ts = A("stares"); te = A("eat"); tsl = A("sleep")
    door(c, DX, FLOOR, DW, DH, light=0.35)
    if t > ts:
        sun_moon(c, 420, 210, 170, ((t - ts) * 0.55) % 1, r=16)
    x = 560
    tremble = math.sin(t * 40) * 1.5 if t > tsl else 0
    f = figure(c, x + tremble, FLOOR, FH, sit(), face="wide", veins=t > tsl, look=0.6, mouth="flat", glow=0.15)
    if t > te - 0.2:
        k = ss(te - 0.2, te + 0.3, t); rot = cl((t - te) / 6)
        px, py = x - 90, FLOOR - 4
        c.drawOval(skia.Rect.MakeXYWH(px - 34, py - 8, 68, 14), fill("#cfd3dc", k))
        foodc = ACC["anger"] if rot < 0.5 else "#6a8f3a"
        c.drawCircle(px, py - 14, 12 * k, fill(foodc, k))
        if rot > 0.3:
            for i in range(3):
                fx = px + math.sin(t * 7 + i * 2) * 20; fy = py - 40 + math.cos(t * 9 + i) * 10
                c.drawCircle(fx, fy, 2.5, fill("#dddddd", k))
    if t > tsl - 0.2:
        k = ss(tsl - 0.2, tsl + 0.3, t)
        c.drawRoundRect(skia.Rect.MakeXYWH(150, FLOOR - 34, 150, 34), 8, 8, fill("#2b2b36", k)); c.drawRoundRect(skia.Rect.MakeXYWH(150, FLOOR - 46, 50, 16), 6, 6, fill("#cfd3dc", k))
        text(c, "Z", 250 + math.sin(t * 2) * 6, FLOOR - 60 - ((t * 20) % 30), font("Anton-Regular.ttf", 28), "#dfe6ff", 0.6 * k)

def band_motivation(c, t, act):
    tm = A("motivated"); tsp = A("sprints"); thas = A("has"); ttir = A("tired"); tgo = A("goes")
    door(c, DX, FLOOR, DW, DH, light=0.35, shake=(5 * math.sin(t * 70) * max(0, 1 - (t - thas) * 5) if t > thas else 0))
    xs, xd = 140, DX - 55
    if t < tsp:
        k = ss(tm - 0.1, tm + 0.3, t)
        p = mixp(pose(), pose(ls=2.6, le=0.3, rs=2.8, re=0.2, hy=0.03 * abs(math.sin(t * 8))), k)
        f = figure(c, xs, FLOOR, FH, p, mouth="smile" if k > 0.5 else "flat", brow=-0.6 * k, color="#ffffff", glow=0.25 + 0.35 * k)
        if k > 0: c.drawCircle(f["head"][0], f["head"][1], 70, fill(ACC["motivation"], 0.22 * k, blur=30))
    elif t < thas + 0.05:
        u = (t - tsp) / (thas - tsp + 0.05)
        x = lerp(xs, xd, eout(u) * 0.3 + u * 0.7)
        speedlines(c, x - 300, x - 40, FLOOR - 150, FLOOR - 20, t, ACC["motivation"], 0.6, 7)
        f = figure(c, x, FLOOR, FH, run(t * 3.2), mouth="shout", brow=-0.8, glow=0.4)
        c.drawCircle(f["hip"][0] - 30, f["hip"][1], 60, fill(ACC["motivation"], 0.25, blur=26))
    elif t < ttir:
        k = cl((t - thas) / 0.3)
        x = xd - 40 * eout(k)
        p = pose(lean=-0.35 * (1 - k), ls=-0.8, le=0.5, rs=-0.6, re=0.4, hy=-0.05 * k)
        figure(c, x, FLOOR, FH, p, face="closed" if k < 0.6 else "normal", mouth="open")
        burst(c, DX, FLOOR - 120, 36, (t - thas) / 0.5, "#ffffff", 9)
    elif t < tgo:
        p = pose(lean=0.55, head=0.3, ls=0.1, le=0.1, rs=0.0, re=0.1, hy=-0.04)
        f = figure(c, xd - 40, FLOOR, FH, p, face="tired", mouth="open")
        sweat(c, f["head"], f["hr"], t)
    else:
        u = t - tgo
        x = xd - 40 - u * 85
        if x > -60:
            p = walk(u * 1.0, 0.6); p["lean"] = 0.35; p["head"] = 0.25
            f = figure(c, x, FLOOR, FH, p, f=-1, face="tired", mouth="frown", glow=0.12)

def band_discipline(c, t, act, local_scratch=0.0):
    tsp = A("special"); tmo = A("morning"); tsc = A("scratches"); tj = A("just"); tfm = A("five")
    lock = door(c, DX, FLOOR, DW, DH, light=0.35, scratch=local_scratch)
    if t > tmo - 0.2:
        k = ss(tmo - 0.2, tmo + 0.6, t)
        c.drawCircle(120, 150 - 60 * k, 22, fill("#ffd23f", 0.9 * k)); c.drawCircle(120, 150 - 60 * k, 44, fill("#ffd23f", 0.25 * k, blur=18))
    tx = lock[0] - 70
    if t < T_D + 0.2:
        figure(c, 150, FLOOR, FH, pose(), glow=0.15, a=0.8)
    elif t < tsc:
        u = cl((t - T_D - 0.2) / (tsc - T_D - 0.2))
        x = lerp(150, tx, u)
        p = walk((t - T_D) * 1.3, 0.8) if u < 1 else pose()
        figure(c, x, FLOOR, FH, p, glow=0.15)
    else:
        sc = math.sin(t * 22) * 0.5
        f = figure(c, tx, FLOOR, FH, pose(lean=0.12, hy=-0.06, ls=0.4, le=0.6, lh=0.2, rh=-0.15), reach=(lock[0] - 4 + sc * 5, lock[1] + 2), glow=0.2, brow=0.5)
        for i in range(4):
            an = hsh(int(t * 30) + i) * 6.28
            c.drawCircle(lock[0] + math.cos(an) * 12, lock[1] + math.sin(an) * 12, 2, fill("#ffd23f", 0.8))
    if t > tfm - 0.15:
        k = ss(tfm - 0.15, tfm + 0.25, t); cx, cy = 560, 80
        c.drawCircle(cx, cy, 34 * k, stroke("#ffd23f", 5, k)); c.drawLine(cx, cy, cx, cy - 22 * k, stroke("#ffd23f", 4, k))
        an = (t - tfm) * 3
        c.drawLine(cx, cy, cx + math.sin(an) * 26 * k, cy - math.cos(an) * 26 * k, stroke("#ffffff", 3, k))

BAND_FN = [band_anger, band_obsession, band_motivation, band_discipline]
ACT = [(T_A, T_O), (T_O, T_M), (T_M, T_D), (T_D, T_FULL)]

def draw_split(c, t, zoom_d=0.0):
    for i, (name, key) in enumerate(BANDS):
        x, y, w, h = band_rect(i)
        slide = ss(T_SPLIT + i * 0.06, T_SPLIT + 0.4 + i * 0.06, t)
        off = (1 - slide) * W * (1 if i % 2 else -1)
        a0, a1 = ACT[i]
        act = ss(a0 - 0.1, a0 + 0.2, t) * (1 - ss(a1 - 0.1, a1 + 0.2, t)) if i < 3 else ss(a0 - 0.1, a0 + 0.2, t)
        c.save(); c.translate(off, 0)
        c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
        background(c, (x, y, w, h), glow=(DX + DW / 2, y + FLOOR - DH / 2, 260), glow_col=ACC["gold"], glow_a=0.08)
        c.save(); c.translate(x, y)
        z = 1 + 0.06 * act
        c.translate(W / 2, BH / 2); c.scale(z, z); c.translate(-W / 2, -BH / 2)
        floor(c, 40, 1040, FLOOR, 0.3)
        BAND_FN[i](c, t, act)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fill("#000000", 0.5 * (1 - act) * ss(T_A, T_A + 0.3, t)))
        heading(c, name, x + 34, y + 70, ACC[key], 58, 0.55 + 0.45 * act)
        band_frame(c, (x, y, w, h), ACC[key], act)
        c.restore()

# ------------------------------------------------------------------ full-screen scenes
FL, FHH, FDX, FDW, FDH = 1290, 430, 560, 270, 540

def intro(c, t):
    background(c, (0, 0, W, H), glow=(FDX + FDW / 2, FL - FDH / 2, 700), glow_col=ACC["gold"], glow_a=0.10 + 0.08 * ss(A("behind"), A("wanted"), t))
    z = 1 + 0.22 * ss(A("one", 1) - 0.2, A("door", 1) + 0.6, t) + 0.01 * t
    fx, fy = FDX + FDW * 0.55, FL - FDH * 0.5
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    floor(c, 0, W, FL, 0.35)
    light = 0.3 + 0.7 * ss(A("behind"), A("wanted") + 0.3, t)
    rattle = 3 * math.sin(t * 50) * (1 if A("locked") < t < A("door", 1) + 0.3 else 0)
    door(c, FDX, FL, FDW, FDH, light=light, shake=rattle)
    if t > A("behind"):
        particles(c, FDX - 40, FL - 120, FDW + 80, 120, t, ACC["gold"], n=26, a=0.7 * light, speed=0.35, size=5)
        # light spill on the floor
        c.drawOval(skia.Rect.MakeXYWH(FDX - 160, FL - 20, FDW + 320, 60), fill(ACC["gold"], 0.16 * light, blur=30))
    keys = ["anger", "obsession", "motivation", "discipline"]
    for i in range(4):
        tin = 0.05 + i * 0.12
        u = ss(tin, tin + 1.3, t)
        x = lerp(-120 - i * 120, 90 + i * 115, u)
        p = walk(t * 1.2 + i * 0.3, 0.9) if u < 1 else pose(ls=0.15 + 0.05 * math.sin(t * 2 + i))
        f = figure(c, x, FL, FHH * 0.62, p, glow=0.3, look=0.5)
        c.drawCircle(f["head"][0], f["head"][1], 46, fill(ACC[keys[i]], 0.25 * ss(T_SPLIT - 1.2, T_SPLIT - 0.4, t), blur=22))
    c.restore()

def full_discipline(c, t):
    t100, t200, t300 = A("hundred", 1), A("hundred", 2), A("hundred", 3)
    k_open = ss(T_CLICK, T_CLICK + 0.9, t)
    background(c, (0, 0, W, H), glow=(FDX + FDW / 2, FL - FDH / 2, 600 + 900 * k_open), glow_col=ACC["gold"], glow_a=0.08 + 0.35 * k_open)
    # day / night flicker while time passes
    if t < T_CLICK:
        ph = (t - T_FULL) * 1.4
        sun_moon(c, W / 2, 760, 420, ph % 1, r=30)
    push = ss(A("three") - 0.2, T_CLICK, t) * 0.25 - ss(T_CLICK, T_CLICK + 1.2, t) * 0.32
    fx, fy = FDX + FDW * 0.8, FL - FDH * 0.47
    z = 1 + 0.008 * (t - T_FULL) + push
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    floor(c, 0, W, FL, 0.35)
    scratch = 0.25 + 0.75 * ss(T_FULL, T_CLICK, t)
    lock = door(c, FDX, FL, FDW, FDH, open_k=k_open, light=0.3 + 0.7 * k_open, scratch=scratch)
    if k_open > 0:
        particles(c, FDX - 80, FL - FDH - 100, FDW + 160, FDH + 100, t, ACC["gold"], n=50, a=0.9 * k_open, speed=0.3, size=6, seed=3)
        c.drawOval(skia.Rect.MakeXYWH(FDX - 300, FL - 30, FDW + 600, 90), fill(ACC["gold"], 0.3 * k_open, blur=40))
    nothing = (A("nothing", 1) - 0.1 < t < DAYS[1]) or (A("nothing", 2) - 0.1 < t < DAYS[2])
    if t < T_CLICK:
        tx = lock[0] - 150
        if nothing:
            f = figure(c, tx - 10, FL, FHH, pose(ls=0.9, le=-1.2, rs=0.9, re=-1.2, head=-0.1), glow=0.25, mouth="flat", look=-0.3)
        else:
            sc = math.sin(t * 20) * 0.5
            f = figure(c, tx, FL, FHH, pose(lean=0.12, hy=-0.05, ls=0.4, le=0.6, lh=0.2, rh=-0.15), reach=(lock[0] - 8 + sc * 10, lock[1] + 4), glow=0.25, brow=0.5)
            for i in range(5):
                an = hsh(int(t * 30) + i) * 6.28
                c.drawCircle(lock[0] + math.cos(an) * 30, lock[1] + math.sin(an) * 30, 4, fill("#ffd23f", 0.9))
    else:
        u = t - T_CLICK
        p = pose(ls=0.3 + 0.2 * ss(0.3, 1.0, u), rs=0.3) if u < 1.3 else walk((u - 1.3) * 1.1, 0.8)
        x = lock[0] - 150 + max(0, u - 1.3) * 60
        a = 1 - ss(T_END - 1.2, T_END - 0.3, t)
        figure(c, x, FL, FHH, p, color="#ffffff", glow=0.5, mouth="smile", a=a)
        burst(c, lock[0], lock[1], 70, u / 0.6, ACC["gold"], 12)
    c.restore()
    # day counter
    if t < T_CLICK + 0.6:
        if t < t100: d = int(lerp(1, 100, ss(T_FULL, t100 + 0.3, t)))
        elif t < DAYS[1]: d = 100
        elif t < t200 + 0.3: d = int(lerp(100, 200, ss(DAYS[1] - 0.2, t200 + 0.3, t)))
        elif t < DAYS[2]: d = 200
        else: d = int(lerp(200, 300, ss(DAYS[2] - 0.2, t300 + 0.3, t)))
        a = 1 - ss(T_CLICK + 0.2, T_CLICK + 0.6, t)
        heading(c, "DAY", W / 2, 300, "#ffffff", 70, a, align="center")
        heading(c, str(d), W / 2, 450, ACC["discipline"], 170, a, align="center")
        if nothing:
            heading(c, "NOTHING.", W / 2, 540, "#8d99ae", 64, a, align="center")
    # the other three, watching from the dark at the end
    if t > A("door", 3) - 0.2:
        k = ss(A("door", 3) - 0.2, A("felt") + 0.2, t) * (1 - ss(T_END - 0.6, T_END, t))
        for i, key in enumerate(["anger", "obsession", "motivation"]):
            x = 110 + i * 120
            f = figure(c, x, FL + 120, 230, pose(head=0.1), glow=0.15, a=0.55 * k, face="wide" if i == 1 else "normal", mouth="flat", look=0.6)
            c.drawCircle(f["head"][0], f["head"][1], 34, fill(ACC[key], 0.35 * k, blur=18))

def end_card(c, t):
    k = ss(T_END, T_END + 0.35, t)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#000000", 0.72 * k))
    s = 0.9 + 0.1 * eout(cl((t - T_END) / 0.35))
    c.save(); c.translate(W / 2, 760); c.scale(s, s)
    heading(c, "WHICH ONE", 0, 0, "#ffffff", 150, k, align="center")
    heading(c, "ARE YOU?", 0, 170, ACC["discipline"], 150, k, align="center")
    c.restore()
    for i, (name, key) in enumerate(BANDS):
        kk = ss(T_END + 0.2 + i * 0.1, T_END + 0.5 + i * 0.1, t)
        x = 135 + i * 270
        f = figure(c, x, 1260, 190, pose(), glow=0.3, a=kk, face="wide" if i == 1 else "normal",
                   brow=1.4 if i == 0 else (0.5 if i == 3 else 0), mouth="frown" if i == 0 else "flat")
        c.drawCircle(f["head"][0], f["head"][1], 40, fill(ACC[key], 0.4 * kk, blur=20))
        heading(c, name, x, 1330, ACC[key], 40, kk, align="center")

def draw(c, t):
    c.clear(col(BG))
    if t < T_SPLIT + 0.4:
        intro(c, t)
    if t >= T_SPLIT and t < T_FULL + 0.4:
        if t >= T_FULL:  # zoom the discipline band into full screen
            k = ss(T_FULL, T_FULL + 0.4, t)
            x, y, w, h = band_rect(3)
            c.save(); cy = y + h / 2
            c.translate(W / 2, lerp(cy, H / 2, k)); c.scale(1 + 2.5 * k, 1 + 2.5 * k); c.translate(-W / 2, -cy)
            draw_split(c, t); c.restore()
        else:
            draw_split(c, t)
    if t >= T_FULL + 0.25:
        a = ss(T_FULL + 0.25, T_FULL + 0.4, t)
        c.saveLayerAlpha(None, int(255 * a)); full_discipline(c, t); c.restore()
    if T_CLICK <= t < T_CLICK + 0.12:
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#fff6d8", 0.8 * (1 - (t - T_CLICK) / 0.12)))
    if t < T_END:
        draw_caption(c, CHUNKS, t, KEY, y=1610 if T_SPLIT <= t < T_FULL else 1530, size=80, fname="Montserrat-ExtraBold.ttf", upper=True)
    if t >= T_END:
        end_card(c, t)

def sound():
    m = Mix(DUR)
    m.dark_pad([[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]], bar=3.6, v=0.12)
    m.steps(0.1, 6, 0.3, 0.15); m.thud(A("door", 1), 0.3, 90)
    m.whoosh(T_SPLIT + 0.2, 0.5, 0.35)
    k0, kb = A("kicks"), A("breaks")
    t = k0 + 0.21
    while t < kb: m.thud(t, 0.55); t += 0.42
    m.crack(kb + 0.05)
    for i in range(int((A("third") - A("stares")) * 6)): m.tick(A("stares") + i / 6, 0.08)
    m.notif(A("eat"), 0.1)
    m.whoosh(A("sprints") + 0.3, 0.6, 0.35); m.steps(A("sprints"), 6, 0.2, 0.18); m.thud(A("has"), 0.8, 140)
    m.steps(A("goes"), 4, 0.45, 0.1)
    m.steps(T_D + 0.2, 5, 0.38, 0.12)
    for i in range(6): m.scratch(A("scratches") + i * 0.42, 0.3, 0.1)
    m.chime(A("five"), (81,), 0.08)
    m.whoosh(T_FULL + 0.2, 0.5, 0.4)
    for seg in ((T_FULL, A("hundred", 1) + 0.3), (DAYS[1], A("hundred", 2) + 0.3), (DAYS[2], A("hundred", 3) + 0.3)):
        n = int((seg[1] - seg[0]) * 12)
        for i in range(n): m.tick(seg[0] + i / 12, 0.07)
    for i in range(10): m.scratch(T_FULL + 0.5 + i * 0.6, 0.25, 0.07)
    m.riser(T_CLICK - 0.35, 1.6, 0.22)
    m.click(T_CLICK, 0.7); m.boom(T_CLICK + 0.05, 0.6); m.chime(T_CLICK + 0.15, (76, 83, 88, 95), 0.12)
    m.whoosh(T_END + 0.15, 0.5, 0.3); m.pop(T_END + 0.3, 0.15)
    m.master(os.path.join(HERE, "voice.wav"), os.path.join(HERE, "mix.wav"), music_db=-13, sfx_db=-5, gaps=[(T_CLICK - 1.1, T_CLICK)])

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    print("voice", round(VDUR, 2), "dur", round(DUR, 2))
    if mode == "stills":
        fr = [int(float(x) * FPS) for x in sys.argv[2].split(",")]
        render(os.path.join(HERE, "stills"), DUR, draw, frames=fr, scale=0.5)
    else:
        sound()
        render(os.path.join(HERE, "video.mp4"), DUR, draw)
        mux(os.path.join(HERE, "video.mp4"), os.path.join(HERE, "mix.wav"), os.path.join(HERE, "final.mp4"))
        print("done")
