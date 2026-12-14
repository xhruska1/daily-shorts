"""CZ #002 - "Ta sleva si s tebou hraje" (efekt kotvy, hrdina Kuba v obchodě)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import skia
from common import *
from cz_style import *

words_raw = json.load(open(os.path.join(HERE, "words_raw.json"), encoding="utf8"))
WORDS, VDUR = prep_voice(os.path.join(HERE, "voice_raw.mp3"), words_raw, os.path.join(HERE, "voice.wav"), max_gap=0.24,
                         keep={"přeškrtnuto", "jenže", "kolikrát", "zapnul", "nově", "původní"})
json.dump(WORDS, open(os.path.join(HERE, "words.json"), "w", encoding="utf8"), ensure_ascii=False)
Wd = Words(WORDS); A = Wd.at
END = WORDS[-1][2]
T_Q = END + 0.3
DUR = END + 2.4

KEY = {"sleva": PAL["yellow"], "hraje": PAL["red"], "třicet": PAL["red"], "tisíc": PAL["red"], "přeškrtnuto": PAL["red"], "dvacet": PAL["green"],
       "vyhrál": PAL["green"], "kotva": PAL["yellow"], "mozku": PAL["pink"], "mozek": PAL["pink"], "devítkou": PAL["yellow"], "dražší": PAL["red"],
       "výprodej": PAL["orange"], "zítra": PAL["orange"], "nachytat": PAL["red"], "devatenáct": PAL["yellow"], "devět": PAL["yellow"],
       "první": PAL["cyan"], "obchodníci": PAL["orange"], "zapnul": PAL["cyan"]}
CHUNKS = chunk_words(WORDS, 4)
DARK = "#05031a"

def blink_at(t, period=3.1, off=0.0): return 1.0 if (t + off) % period < 0.12 else 0.0
def brain_bg(c, t, hue=("#3b1f6e", "#141a46")):
    c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(rg(540, 800, 1300, [hue[0], hue[1]])))
    for i in range(14):
        an = i / 14 * 6.283 + t * 0.15
        p = P(); p.moveTo(540, 800); p.lineTo(540 + math.cos(an) * 1800, 800 + math.sin(an) * 1800); p.lineTo(540 + math.cos(an + 0.2) * 1800, 800 + math.sin(an + 0.2) * 1800); p.close()
        c.drawPath(p, fill("#ffffff", 0.03))
def dim(c, a): c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill(DARK, a))

def tv_screen_sale(t):
    def scr(c, w, h, on):
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), shp(lg(0, 0, w, h, ["#ff3b5c", "#ff8a2a"]), on))
        for i in range(6): c.drawRect(skia.Rect.MakeXYWH(((i * 140 + t * 80) % (w + 140)) - 140, 0, 60, h), fill("#ffffff", 0.12))
        text(c, "SLEVA", w / 2, h / 2 + 30, font("Montserrat-Black.ttf", 130), "#ffffff", on, outline=10, ocolor=INK)
    return scr
def tv_screen_ad(t):
    def scr(c, w, h, on):
        flash = 0.5 + 0.5 * math.sin(t * 9)
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), shp(lg(0, 0, w, h, ["#b0123a", "#6a1470"]), on))
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), fill(PAL["yellow"], 0.12 * flash))
        text(c, "VELKÝ", w / 2, h * 0.30, font("Montserrat-Black.ttf", 120), "#ffffff", on, outline=10, ocolor=INK)
        text(c, "VÝPRODEJ", w / 2, h * 0.58, font("Montserrat-Black.ttf", 120), PAL["yellow"], on, outline=10, ocolor=INK)
        text(c, "ZÍTRA!", w / 2, h * 0.86, font("Montserrat-Black.ttf", 120), "#ffffff", on, outline=10, ocolor=INK)
    return scr
def tv_screen_bars(c, w, h, on):
    for i, cc in enumerate(["#ffffff", PAL["yellow"], PAL["cyan"], PAL["green"], PAL["pink"], PAL["red"], PAL["violet"]]):
        c.drawRect(skia.Rect.MakeXYWH(i * w / 7, 0, w / 7 + 1, h), fill(cc, on))

def face_closeup(c, t, u, bg, expr="neutral", look=(0, 0.2), mouth=None, brow=0.0, zoom=1.0, push=0.04, light=None, light_a=0.0, sweat=False):
    with Cam(c, 540, 960, zoom + push * u):
        bg(c, t)
        dim(c, 0.25)
        boy(c, 540, 1000 + 730 * 1.6, 1.6, body="head", expr=expr, look=look, blink=blink_at(t, 2.7), light=light, light_a=light_a, mouth=mouth, brow=brow, sweat=sweat)
        c.drawRoundRect(skia.Rect.MakeXYWH(250, 1300, 580, 900), 200, 200, fill(HOOD)); c.drawRoundRect(skia.Rect.MakeXYWH(250, 1300, 580, 900), 200, 200, stroke(INK, 8))

# ---- shots
def s_hook(c, t, u, d):
    k = eout(cl(u / 0.4))
    with Cam(c, 540, 900, 1.0 + 0.08 * u):
        shop_bg(c, t)
        dim(c, 0.3)
        glow(c, 540, 820, 700, PAL["pink"], 0.35 * k)
        price_tag(c, 540, 820, 1.7 * (0.4 + 0.6 * k), "-33 %", "SLEVA", PAL["red"], rot=math.sin(t * 3) * 6, tcol="#ffffff", size=150)
        sparkles(c, 100, 250, 880, 1200, t, PAL["yellow"], 16, 0.8, seed=4)

def s_shop(c, t, u, d):
    with Cam(c, lerp(480, 560, u / d), 960, 1.0 + 0.06 * u):
        shop_bg(c, t)
        tv(c, 700, 700, 780, 470, screen=tv_screen_sale(t), t=t)
        glow(c, 700, 700, 600, "#ffb0c0", 0.25)
        bob = math.sin(t * 2) * 4
        boy(c, 300, 1590 + bob, 0.82, expr="wide" if u < 0.6 else "happy", look=(0.7, -0.5), blink=blink_at(t), arm_r=(0.9, -0.5), arm_l=None)

def s_tag_old(c, t, u, d, strike=0.0, extra=False):
    with Cam(c, 540, 900, 1.05 + 0.07 * u):
        shop_bg(c, t); dim(c, 0.45)
        glow(c, 540, 860, 700, "#fff3c4", 0.3)
        sx, sy = shake(t, 8 * (1 - ss(0, 0.25, strike)) if strike > 0 and strike < 1 else 0)
        price_tag(c, 540 + sx, 850 + sy, 1.9, "30 000 Kč", "původní cena", "#fff8dc", rot=math.sin(t * 2.4) * 2.5, strike=strike, size=76)
        if strike >= 1: sparkles(c, 150, 500, 780, 700, t, PAL["red"], 12, 0.8, seed=2, speed=0.6)
def s_old(c, t, u, d): s_tag_old(c, t, u, d, 0.0)
def s_strike(c, t, u, d): s_tag_old(c, t, u, d, cl(u / 0.35))

def s_new(c, t, u, d):
    k = eout(cl(u / 0.3))
    with Cam(c, 540, 900, 1.0 + 0.05 * u):
        shop_bg(c, t); dim(c, 0.4)
        glow(c, 540, 900, 760, PAL["green"], 0.3 * k)
        price_tag(c, 300, 430, 0.8, "30 000", None, "#fff8dc", rot=-8, strike=1.0, size=76)
        price_tag(c, 560, 900, 1.9 * (0.5 + 0.5 * k), "20 000 Kč", "NOVĚ", PAL["green"], rot=math.sin(t * 3) * 3, size=76)
        sparkles(c, 100, 400, 880, 1000, t, PAL["yellow"], 22, 0.9 * k, seed=9, speed=0.6)

def s_happy(c, t, u, d):
    face_closeup(c, t, u, shop_bg, expr="happy", look=(0, -0.1), mouth="grin", zoom=1.05)
    sparkles(c, 150, 200, 780, 900, t, PAL["yellow"], 14, 0.8, seed=5)

def s_brain_tag(c, t, u, d):
    with Cam(c, 540, 820, 1.0 + 0.04 * u):
        brain_bg(c, t, ("#6a3cc0", "#1a1652"))
        brain(c, 540, 560, 260, t, "bored")
        sw = math.sin(t * 2.2) * 5
        price_tag(c, 540, 1180, 1.3, "30 000 Kč", None, PAL["yellow"], rot=sw, size=76)
        text(c, "?", 860, 380, font("Montserrat-Black.ttf", 220), PAL["pink"], ss(0, 0.3, u), outline=14, ocolor=INK)

def s_anchor(c, t, u, d):
    with Cam(c, 540, 900, 1.0 + 0.05 * u):
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(lg(0, 0, 0, 1920, ["#1e6fa8", "#0b2a5e", "#06103a"])))
        for i in range(24):
            by = (1900 - ((t * 120 * (0.5 + hsh(i)) + hsh(i + 7) * 1900) % 2100)) 
            c.drawCircle(80 + hsh(i + 3) * 920 + math.sin(t * 2 + i) * 14, by, 6 + hsh(i + 5) * 16, stroke("#bff0ff", 3, 0.5))
        sink = ss(0, d * 0.9, u)
        ay = lerp(300, 560, sink)
        anchor(c, 540, ay, 1.7)
        c.drawLine(540, ay + 340, 540, ay + 520, stroke("#cfd6ea", 10))
        price_tag(c, 540, ay + 730, 0.6, "30 000", None, PAL["yellow"], rot=math.sin(t * 3) * 4, size=76)
        k = ss(A("kotva") - 0.2, A("kotva") + 0.1, t)
        text(c, "KOTVA", 540, 250, font("Montserrat-Black.ttf", 190), PAL["yellow"], k, outline=18, ocolor=INK)

def s_stuck(c, t, u, d):
    with Cam(c, 540, 820, 1.0 + 0.04 * u):
        brain_bg(c, t, ("#2a1b6b", "#0b0f3a"))
        brain(c, 540, 480, 230, t, "star", glow_a=0.2)
        k = eout(cl(u / 0.3))
        price_tag(c, 540, 1000, 1.5 * (0.5 + 0.5 * k), "30 000", "PRVNÍ ČÍSLO", PAL["yellow"], size=110)
        anchor(c, 930, 780, 0.55, a=k)
        kk = ss(A("všechno") - 0.1, A("všechno") + 0.3, t)
        for i, (lab, an) in enumerate((("12 000", -0.9), ("20 000", 0.0), ("45 000", 0.9))):
            x = 540 + math.sin(an + t * 0.3) * 380; y = 1230 + math.cos(an) * 40 - 20 * i
            price_tag(c, x, y, 0.5 * kk, lab, None, "#fff8dc", rot=an * 8, a=kk, size=76)

def s_merchant(c, t, u, d):
    with Cam(c, 540, 860, 1.0 + 0.2 * u):
        shop_bg(c, t); dim(c, 0.55)
        glow(c, 540, 900, 700, PAL["orange"], 0.25)
        merchant(c, 540, 930 + math.sin(t * 2) * 6, 1.45, grin=0.7 + 0.3 * ss(0, 0.5, u), t=t)

def s_watches(c, t, u, d):
    k2 = ss(A("ještě") - 0.15, A("ještě") + 0.25, t)
    with Cam(c, lerp(380, 700, ss(0.2, d * 0.9, u)), 940, 1.15):
        shop_bg(c, t); dim(c, 0.3)
        for x, w_, gold in ((380, 0, False), (900, 1, True)):
            if gold and k2 <= 0: continue
            a = 1.0 if not gold else k2
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 190, 1180, 380, 330), 24, 24, fill("#d8c9f5", a)); c.drawRoundRect(skia.Rect.MakeXYWH(x - 190, 1180, 380, 330), 24, 24, stroke(INK, 7, a))
            sc = 1.55 if gold else 1.2
            watch(c, x, 1010, sc, a=a, gold=gold, band="#4a2a12" if gold else "#7a4a2a", t=t)
            if gold: glow(c, x, 1010, 420, PAL["yellow"], 0.35 * k2)
            price_tag(c, x, 640 + (-40 if gold else 0), 0.62 if not gold else 0.75, "200 000" if gold else "20 000", None, PAL["yellow"] if gold else "#fff8dc", a=a, size=76, rot=math.sin(t * 2 + x) * 3)

def s_nines(c, t, u, d):
    k = ss(A("devítkou") - 0.15, A("devítkou") + 0.2, t)
    with Cam(c, 540, 900, 1.0 + 0.04 * u):
        shop_bg(c, t); dim(c, 0.45)
        text(c, "9", 540, 1060, font("Montserrat-Black.ttf", 900), PAL["yellow"], 0.28 * k + 0.0, outline=0)
        labs = ["199", "49", "999", "1 499", "299", "89"]
        for i, lab in enumerate(labs):
            x = 270 + (i % 2) * 540; y = 420 + (i // 2) * 330
            kk = eout(cl((t - (A("a", 2) + 0.1 + i * 0.13)) / 0.25))
            if kk <= 0: continue
            price_tag(c, x, y, 0.62 * kk, lab + " Kč", None, "#fff8dc", rot=((i * 7) % 9 - 4), size=92)

def s_read(c, t, u, d):
    k_ne = ss(A("ne") - 0.1, A("ne") + 0.2, t)
    with Cam(c, 540, 820, 1.0 + 0.03 * u):
        brain_bg(c, t, ("#ff8a2a", "#3b1f6e"))
        brain(c, 540, 400, 190, t, "star", glow_a=0.6)
        text(c, "19,99", 540, 1000, font("Montserrat-Black.ttf", 250), "#ffffff", 1.0, outline=20, ocolor=INK)
        text(c, "19", 330, 1000, font("Montserrat-Black.ttf", 250), PAL["yellow"], ss(A("devatenáct", 2) - 0.2, A("devatenáct", 2), t), outline=20, ocolor=INK)
        if k_ne > 0:
            text(c, "20", 540, 1290, font("Montserrat-Black.ttf", 170), PAL["red"], k_ne, outline=14, ocolor=INK)
            c.drawLine(380, 1230, 700, 1290 - 100 * 0, stroke(PAL["red"], 0, 0))

def s_walk(c, t, u, d):
    x = lerp(160, 760, ss(0, 1, u / d))
    bob = abs(math.sin(u * 7)) * 14
    with Cam(c, lerp(480, 600, u / d), 1000, 1.0 + 0.04 * u):
        street(c, t)
        by = 1600 - bob
        boy(c, x, by, 0.8, expr="happy", look=(0.3, 0), blink=blink_at(t), mouth="smile")
        bx, byy = x + 70, by - 270
        c.drawRoundRect(skia.Rect.MakeXYWH(bx - 190, byy - 150, 380, 320), 14, 14, fill("#d9a066")); c.drawRoundRect(skia.Rect.MakeXYWH(bx - 190, byy - 150, 380, 320), 14, 14, stroke(INK, 7))
        c.drawRect(skia.Rect.MakeXYWH(bx - 20, byy - 150, 40, 320), fill("#f0d6a8", 0.9))
        text(c, "TV", bx - 100, byy + 70, font("Montserrat-Black.ttf", 80), INK, 1.0)
        for sx in (-190, 190):
            c.drawCircle(bx + sx, byy + 20, 34, fill(SKIN)); c.drawCircle(bx + sx, byy + 20, 34, stroke(INK, 6))

def s_living(c, t, u, d):
    on = ss(A("zapnul") + 0.25, A("zapnul") + 0.35, t)
    with Cam(c, 540, 900, 1.0 + 0.05 * u):
        livingroom(c, t, tv_glow=on)
        tv(c, 540, 780, 780, 460, screen=tv_screen_bars, on=on, t=t)
        c.drawRoundRect(skia.Rect.MakeXYWH(270, 1030, 540, 90), 20, 20, fill("#3a2012")); c.drawRoundRect(skia.Rect.MakeXYWH(270, 1030, 540, 90), 20, 20, stroke(INK, 6))
        boy(c, 220, 1600, 0.8, expr="wide", look=(0.8, -0.6), blink=blink_at(t), arm_r=(0.8, -0.2))
        if on > 0 and t - A("zapnul") < 0.5: c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#ffffff", 0.4 * (1 - (t - A("zapnul") - 0.25) / 0.25)))

def s_ad(c, t, u, d):
    with Cam(c, 540, 820, 1.0 + 0.12 * u):
        livingroom(c, t, tv_glow=1.0)
        dim(c, 0.35)
        tv(c, 540, 800, 960, 560, screen=tv_screen_ad(t), t=t)
        glow(c, 540, 800, 800, PAL["red"], 0.25)

def s_end(c, t, u, d):
    k = ss(A("kolikrát") - 0.1, A("kolikrát") + 0.3, t)
    face_closeup(c, t, u, lambda c, t: (livingroom(c, t, tv_glow=1.0, glow_xy=(540, 700))), expr="sus", look=(0.6, -0.2), mouth="side", brow=0.6, zoom=1.0, push=0.05, light="#7ff6ff", light_a=0.5)
    if t >= T_Q:
        q = ss(T_Q, T_Q + 0.3, t)
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#0b0f3a", 0.6 * q))
        s = 0.85 + 0.15 * eout(cl((t - T_Q) / 0.3))
        c.save(); c.translate(540, 420); c.scale(s, s)
        text(c, "KOLIKRÁT", 0, 0, font("Montserrat-Black.ttf", 140), "#ffffff", q, outline=14, ocolor=INK)
        text(c, "TĚ SLEVA", 0, 160, font("Montserrat-Black.ttf", 140), PAL["yellow"], q, outline=14, ocolor=INK)
        text(c, "NACHYTALA?", 0, 320, font("Montserrat-Black.ttf", 140), PAL["red"], q, outline=14, ocolor=INK)
        c.restore()

SHOTS = [
    (0.0, s_hook), (A("kuba", 1) - 0.05, s_shop), (A("původní"), s_old), (A("přeškrtnuto"), s_strike), (A("nově"), s_new),
    (A("kuba", 2), s_happy), (A("jenže"), s_brain_tag), (A("psychologové"), s_anchor), (A("první"), s_stuck),
    (A("obchodníci"), s_merchant), (A("proto", 1), s_watches), (A("a", 2) - 0.05, s_nines), (A("devatenáct", 2) - 0.1, s_read),
    (A("kuba", 3), s_walk), (A("zapnul") - 0.05, s_living), (A("obrazovce"), s_ad), (A("kolikrát") - 0.1, s_end), (DUR + 1, None)]

def draw(c, t):
    c.clear(col("#0b0f3a"))
    for i in range(len(SHOTS) - 1):
        t0, fn = SHOTS[i]; t1 = SHOTS[i + 1][0]
        if t0 <= t < t1:
            fn(c, t, t - t0, t1 - t0)
            if i > 0 and t - t0 < 0.1:
                c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#ffffff", 0.35 * (1 - (t - t0) / 0.1)))
            break
    vignette(c, 0.45)
    if t < T_Q:
        draw_caption(c, CHUNKS, t, KEY, y=1520, size=76, fname="Montserrat-ExtraBold.ttf", upper=True)

def sound():
    m = Mix(DUR)
    m.bright_bed([[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], bpm=104, v=0.1)
    for t0, fn in SHOTS[1:-1]: m.whoosh(t0, 0.35, 0.18)
    m.chime(0.0, (79, 84, 88), 0.12)
    m.pop(A("původní"), 0.2); m.crack(A("přeškrtnuto") + 0.05, 0.3)
    m.chime(A("nově"), (84, 88, 91), 0.14); m.pop(A("dvacet", 1), 0.2)
    m.pop(A("jenže"), 0.2); m.boom(A("jenže") + 0.05, 0.3)
    m.chime(A("kotva"), (60, 55, 48), 0.14); m.thud(A("kotva") + 0.2, 0.4, 80)
    m.pop(A("první"), 0.25)
    m.thud(A("obchodníci"), 0.3, 90); m.scratch(A("obchodníci") + 0.3, 0.3, 0.08)
    m.chime(A("ještě"), (72, 79, 84), 0.1)
    for i in range(6): m.pop(A("a", 2) + 0.1 + i * 0.13, 0.12)
    m.chime(A("devítkou"), (81, 88), 0.1)
    m.pop(A("devatenáct", 2), 0.2); m.scratch(A("ne") - 0.05, 0.3, 0.1)
    m.steps(A("kuba", 3) + 0.2, 6, 0.4, 0.1)
    m.click(A("zapnul"), 0.5); m.chime(A("zapnul") + 0.25, (79, 84, 88), 0.12)
    m.notif(A("obrazovce") + 0.2, 0.14); m.riser(A("kolikrát") - 0.9, 0.9, 0.15)
    m.boom(T_Q, 0.4); m.chime(T_Q + 0.1, (76, 83, 88), 0.1)
    m.master(os.path.join(HERE, "voice.wav"), os.path.join(HERE, "mix.wav"), music_db=-14, sfx_db=-6, gaps=[(A("obchodníci") - 0.1, A("proto", 1))])

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    print("voice", round(VDUR, 2), "dur", round(DUR, 2))
    if mode == "stills":
        fr = [int(float(x) * FPS) for x in sys.argv[2].split(",")]
        render(os.path.join(HERE, "stills"), DUR, draw, frames=fr, scale=0.5)
    elif mode == "shots":
        fr = [int(((SHOTS[i][0] + SHOTS[i + 1][0]) / 2) * FPS) for i in range(len(SHOTS) - 1)]
        render(os.path.join(HERE, "stills"), DUR, draw, frames=fr, scale=0.5)
    else:
        sound()
        render(os.path.join(HERE, "video.mp4"), DUR, draw)
        mux(os.path.join(HERE, "video.mp4"), os.path.join(HERE, "mix.wav"), os.path.join(HERE, "final.mp4"))
        print("done")
