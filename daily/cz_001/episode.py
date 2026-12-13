"""CZ #001 - "Tvůj telefon je automat" (barevný kreslený příběh, hrdina Kuba)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import skia
from common import *
from cz_style import *

words_raw = json.load(open(os.path.join(HERE, "words_raw.json"), encoding="utf8"))
WORDS, VDUR = prep_voice(os.path.join(HERE, "voice_raw.mp3"), words_raw, os.path.join(HERE, "voice.wav"), max_gap=0.24,
                         keep={"nic", "proč", "miluje", "a", "zadarmo", "z"})
json.dump(WORDS, open(os.path.join(HERE, "words.json"), "w", encoding="utf8"), ensure_ascii=False)
Wd = Words(WORDS); A = Wd.at
END = WORDS[-1][2]
T_Q = END + 0.3
DUR = END + 2.4

KEY = {"kasinu": PAL["yellow"], "automat": PAL["yellow"], "automaty": PAL["yellow"], "nic": PAL["red"], "noci": PAL["cyan"],
       "odemkneš": PAL["cyan"], "znovu": PAL["orange"], "proč": PAL["yellow"], "odměnu": PAL["pink"], "nejistotu": PAL["yellow"],
       "lajk": PAL["red"], "zpráva": PAL["teal"], "dopamin": PAL["yellow"], "čekání": PAL["yellow"], "páku": PAL["red"], "páka": PAL["red"],
       "výhra": PAL["green"], "stokrát": PAL["yellow"], "zadarmo": PAL["green"], "sám": PAL["orange"], "vteřinu": PAL["yellow"], "video": PAL["cyan"]}
CHUNKS = chunk_words(WORDS, 4)

# ------------------------------------------------------------------ shot list: (start, draw_fn)
def t_(tok, n=1, d=0.0): return A(tok, n) + d

def lock_screen(txt, sub=None, tumble=0.0):
    def scr(c, w, h, on):
        text(c, "01:00", w / 2, 110, font("Montserrat-Black.ttf", 62), "#ffffff", on)
        text(c, "neděle 14. prosince", w / 2, 145, font("Montserrat-Bold.ttf", 15), "#ffffff", 0.8 * on)
        if txt:
            c.drawRoundRect(skia.Rect.MakeXYWH(12, 190, w - 24, 70), 16, 16, fill("#ffffff", 0.25 * on))
            text(c, txt, w / 2, 222, font("Montserrat-Bold.ttf", 15), "#ffffff", on)
            if sub: text(c, sub, w / 2, 245, font("Montserrat-Bold.ttf", 13), "#ffffff", 0.75 * on)
        if tumble > 0:
            tx = -30 + (w + 60) * (tumble % 1); ty = 320 - abs(math.sin(tumble * 18)) * 30
            c.save(); c.translate(tx, ty); c.rotate(tumble * 900)
            for k in range(6): c.drawCircle(0, 0, 9 + k * 3, stroke("#c79a5a", 2.5, on))
            c.restore()
    return scr

def reels_screen(t, spin=1.0):
    def scr(c, w, h, on):
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), shp(lg(0, 0, 0, h, ["#5a1470", "#b0123a"]), on))
        for i, kind in enumerate(("heart", "bubble", "cross")):
            cx = 30 + i * 58
            for k in (-1, 0, 1):
                off = (t * 900 * spin + i * 40) % 90
                cy = h / 2 + k * 90 + off - 45
                kk = ("heart", "bubble", "cross", "seven")[(int(t * 12 * spin) + k + i) % 4] if spin > 0.3 else kind
                if kk == "heart": heart(c, cx, cy, 18, a=on, ow=3)
                elif kk == "bubble": bubble(c, cx, cy, 20, a=on, ow=3)
                elif kk == "cross": cross(c, cx, cy, 14, a=on)
                else: text(c, "7", cx, cy + 18, font("Montserrat-Black.ttf", 50), PAL["yellow"], on, outline=4, ocolor=INK)
        bulbs_frame(c, 6, 6, w - 12, h - 12, t, 26, 4)
    return scr

def feed_screen(t, pull):
    def scr(c, w, h, on):
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), fill("#f4f1fb", on))
        sp = pull * 110
        if pull > 0.05:
            c.save(); c.translate(w / 2, 40 + sp * 0.4); c.rotate(t * 600)
            for k in range(8): c.drawLine(0, 10, 0, 18, stroke("#6a3cc0", 4, on * (0.3 + 0.7 * k / 8))); c.rotate(45)
            c.restore()
        for i in range(4):
            y = 60 + sp + i * 120
            c.drawRoundRect(skia.Rect.MakeXYWH(10, y, w - 20, 108), 14, 14, fill("#ffffff", on)); c.drawRoundRect(skia.Rect.MakeXYWH(10, y, w - 20, 108), 14, 14, stroke("#d8d0ee", 2, on))
            c.drawCircle(32, y + 24, 12, fill([PAL["orange"], PAL["teal"], PAL["pink"], PAL["violet"]][i], on))
            c.drawRect(skia.Rect.MakeXYWH(52, y + 18, 80, 10), fill("#c9c2de", on)); c.drawRect(skia.Rect.MakeXYWH(20, y + 48, w - 40, 46), fill("#e8e2f6", on))
    return scr

def lie_boy(c, t, x=330, y=1180, s=1.0, **kw):
    """Head on the pillow (head only), blanket drawn by caller."""
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 250 * s, y - 120 * s, 420 * s, 170 * s), 70 * s, 70 * s, fill("#ffffff"))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 250 * s, y - 120 * s, 420 * s, 170 * s), 70 * s, 70 * s, stroke(INK, 6))
    boy(c, x, y + 730 * 0.75 * s - 40 * s, 0.75 * s, body="head", head_tilt=kw.pop("tilt", -0.35), **kw)

def blink_at(t, period=3.1, off=0.0):
    u = (t + off) % period
    return 1.0 if u < 0.12 else 0.0

# ---- shots
def s_hook(c, t, u, d):
    with Cam(c, 540, 960, 1.0 + 0.05 * u):
        bedroom(c, t, screen_glow=1.0, glow_xy=(540, 900))
        c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#05031a", 0.55))
        k = ss(A("kasinu") - 0.25, A("kasinu") + 0.1, t)
        glow(c, 540, 900, 760, PAL["pink"], 0.35 * k)
        hands = None
        # big hand holding the phone
        c.save(); c.translate(540, 980); c.rotate(-4 + 2 * math.sin(t * 1.5))
        c.drawRoundRect(skia.Rect.MakeXYWH(-250, 300, 220, 500), 90, 90, fill(HOOD)); c.drawRoundRect(skia.Rect.MakeXYWH(-250, 300, 220, 500), 90, 90, stroke(INK, 8))
        phone(c, 0, 0, 2.2, on=1.0, screen=reels_screen(t, 1.0 - 0.7 * k), t=t)
        for i in range(4):
            c.drawRoundRect(skia.Rect.MakeXYWH(-250 + i * 6, -60 + i * 80, 90, 70), 34, 34, fill(SKIN)); c.drawRoundRect(skia.Rect.MakeXYWH(-250 + i * 6, -60 + i * 80, 90, 70), 34, 34, stroke(INK, 6))
        c.drawRoundRect(skia.Rect.MakeXYWH(190, 120, 80, 150), 36, 36, fill(SKIN)); c.drawRoundRect(skia.Rect.MakeXYWH(190, 120, 80, 150), 36, 36, stroke(INK, 6))
        c.restore()
        if k > 0: bulbs_frame(c, 280, 470, 520, 1020, t, 52, 12)
        sparkles(c, 200, 300, 680, 1300, t, PAL["yellow"], 14, 0.8 * k, seed=4)

def s_room(c, t, u, d):
    with Cam(c, 520, 1000, 0.95 + 0.04 * u):
        bedroom(c, t, screen_glow=0.0)
        lie_boy(c, t, 330, 1180, 1.0, expr="neutral", blink=blink_at(t), look=(0.6, -0.3))
        blanket(c, 200, 1150, 700, t)
        c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#05031a", 0.25))
        # phone on the nightstand, buzzing
        bz = math.sin(t * 60) * 4 if (u % 1.2) < 0.35 else 0
        phone(c, 900 + bz, 1100, 0.35, on=0.0, rot=90)

def s_reach(c, t, u, d):
    k = ss(0.0, d * 0.8, u)
    with Cam(c, lerp(520, 640, k), 1130, 1.15 + 0.05 * u):
        bedroom(c, t, screen_glow=0.0)
        hx, hy = lerp(560, 880, eout(k)), lerp(1180, 1095, eout(k))
        pa = P(); pa.moveTo(440, 1230); pa.quadTo(620, 1120, hx, hy)
        c.drawPath(pa, stroke(INK, 70)); c.drawPath(pa, stroke(HOOD, 56))
        lie_boy(c, t, 330, 1180, 1.0, expr="tired", look=(1, 0), blink=blink_at(t, 2.5), tilt=-0.25)
        blanket(c, 200, 1150, 700, t)
        phone(c, 900, 1100, 0.35, on=0.0, rot=90)
        c.drawCircle(hx, hy, 34, stroke(INK, 6)); c.drawCircle(hx, hy, 34, fill(SKIN))
        c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#05031a", 0.3))

def face_closeup(c, t, u, on, expr="neutral", look=(0, 0.6), scr=None, mouth=None, brow=0.0, zoom=1.0, push=0.04, phone_y=1450, sweat=False):
    with Cam(c, 540, 960, zoom + push * u):
        bedroom(c, t, screen_glow=on, glow_xy=(540, 1200))
        c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#05031a", 0.45 - 0.2 * on))
        boy(c, 540, 1000 + 730 * 1.6, 1.6, body="head", expr=expr, look=look, blink=blink_at(t, 2.7), light="#7ff6ff", light_a=0.6 * on, mouth=mouth, brow=brow, sweat=sweat)
        c.drawRoundRect(skia.Rect.MakeXYWH(250, 1300, 580, 900), 200, 200, fill(HOOD)); c.drawRoundRect(skia.Rect.MakeXYWH(250, 1300, 580, 900), 200, 200, stroke(INK, 8))
        if on > 0: glow(c, 760, phone_y - 260, 520, "#8ff8ff", 0.25 * on)
        c.drawRoundRect(skia.Rect.MakeXYWH(700, phone_y + 120, 150, 420), 70, 70, fill(HOOD)); c.drawRoundRect(skia.Rect.MakeXYWH(700, phone_y + 120, 150, 420), 70, 70, stroke(INK, 8))
        phone(c, 760, phone_y, 1.2, on=on, screen=scr, rot=-14)
        c.drawCircle(735, phone_y + 140, 62, fill(SKIN)); c.drawCircle(735, phone_y + 140, 62, stroke(INK, 7))

def s_unlock(c, t, u, d):
    on = ss(0.05, 0.3, u)
    face_closeup(c, t, u, on, expr="wide" if u < 0.6 else "neutral", look=(0, 0.8), scr=lock_screen(None), zoom=1.0)

def s_nothing(c, t, u, d):
    with Cam(c, 540, 960, 1.0 + 0.03 * u):
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), fill("#05031a"))
        glow(c, 540, 960, 900, "#3fe0ff", 0.25)
        phone(c, 540, 960, 3.6, on=1.0, screen=lock_screen("Žádná nová oznámení", None, tumble=u / d * 1.1))

def s_lock(c, t, u, d):
    on = 1 - ss(0.0, 0.18, u)
    face_closeup(c, t, u, on, expr="tired", look=(0, 0.8), scr=lock_screen(None), mouth="flat", zoom=1.05)

def s_later(c, t, u, d):
    with Cam(c, 540, 960, 1.0 + 0.04 * u):
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(lg(0, 0, 0, 1920, ["#2a1b6b", "#141a46"])))
        sparkles(c, 0, 0, 1080, 1920, t, "#ffffff", 26, 0.5, seed=2, speed=0.1, size=8)
        cx, cy = 540, 760
        c.drawCircle(cx, cy, 300, stroke(INK, 16)); c.drawCircle(cx, cy, 300, shp(rg(cx - 80, cy - 90, 380, ["#ffffff", "#e8e2f6"])))
        for i in range(12):
            an = i / 12 * 6.283
            c.drawLine(cx + math.sin(an) * 250, cy - math.cos(an) * 250, cx + math.sin(an) * 275, cy - math.cos(an) * 275, stroke(INK, 10))
        sec = cl(u / max(d, 0.1)) * 10
        an = sec / 60 * 6.283 * 6  # exaggerated sweep
        c.drawLine(cx, cy, cx, cy - 150, stroke(INK, 18)); c.drawLine(cx, cy, cx + math.sin(an) * 240, cy - math.cos(an) * 240, stroke(PAL["red"], 9))
        c.drawCircle(cx, cy, 16, fill(INK))
        caption_box(c, "O 10 VTEŘIN POZDĚJI…", 540, 1210, 66, PAL["yellow"], PAL["violet"])

def s_again(c, t, u, d):
    on = ss(0.1, 0.25, u)
    sx, sy = shake(t, 10 * (1 - ss(0, 0.3, u)))
    c.save(); c.translate(sx, sy)
    face_closeup(c, t, u, on, expr="hypno" if u > 0.4 else "wide", look=(0, 0.8), scr=lock_screen("1 nová zpráva", "Spotřebitelský průzkum"), mouth="open", zoom=1.12)
    c.restore()

def s_why(c, t, u, d):
    face_closeup(c, t, 0.0, 1.0, expr="hypno", look=(0, 0.8), scr=lock_screen("1 nová zpráva", "Spotřebitelský průzkum"), mouth="open", zoom=1.12)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#1c0a40", 0.55))
    k = eout(cl(u / 0.25))
    c.save(); c.translate(540, 760); c.scale(0.4 + 0.6 * k, 0.4 + 0.6 * k); c.rotate(math.sin(t * 5) * 6)
    text(c, "?", 0, 220, font("Montserrat-Black.ttf", 620), PAL["yellow"], 1.0, outline=26, ocolor=INK)
    c.restore()

def brain_bg(c, t, hue=("#3b1f6e", "#141a46")):
    c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(rg(540, 800, 1300, [hue[0], hue[1]])))
    for i in range(14):
        an = i / 14 * 6.283 + t * 0.15
        p = P(); p.moveTo(540, 800); p.lineTo(540 + math.cos(an) * 1800, 800 + math.sin(an) * 1800); p.lineTo(540 + math.cos(an + 0.2) * 1800, 800 + math.sin(an + 0.2) * 1800); p.close()
        c.drawPath(p, fill("#ffffff", 0.03))

def gift(c, x, y, s, a=1.0, wobble=0.0, q=False):
    c.save(); c.translate(x, y); c.rotate(wobble); c.scale(s, s)
    b = rrect(-110, -100, 220, 200, 14); ofill(c, b, fill(PAL["teal"] if not q else PAL["violet"], a), 7, a=a)
    lid = rrect(-125, -140, 250, 60, 12); ofill(c, lid, fill(PAL["cyan"] if not q else "#8a5ce0", a), 7, a=a)
    c.drawRect(skia.Rect.MakeXYWH(-18, -140, 36, 240), fill(PAL["yellow"], a))
    if q: text(c, "?", 0, 70, font("Montserrat-Black.ttf", 150), "#ffffff", a, outline=10, ocolor=INK)
    c.restore()

def s_brain_reward(c, t, u, d):
    k = ss(0, 0.25, u)
    with Cam(c, 540, 820, lerp(2.0, 1.0, eout(k)) + 0.03 * u):
        brain_bg(c, t)
        brain(c, 540, 720, 300, t, "bored")
        gift(c, 540, 1230, 1.0, wobble=0)
        c.drawLine(380, 1040, 450, 1110, stroke("#ffffff", 0, 0))

def s_brain_unknown(c, t, u, d):
    with Cam(c, 540, 820, 1.0 + 0.04 * u):
        brain_bg(c, t, ("#6a3cc0", "#1a1652"))
        brain(c, 540, 720, 300, t, "love", glow_a=0.5)
        gift(c, 540, 1230, 1.1, q=True, wobble=math.sin(t * 22) * 6)
        sparkles(c, 200, 900, 680, 500, t, PAL["yellow"], 12, 0.9, seed=7)

def s_three(c, t, u, d):
    with Cam(c, 540, 900, 1.0 + 0.03 * u):
        brain_bg(c, t, ("#2a1b6b", "#0b0f3a"))
        brain(c, 540, 460, 190, t, "star", glow_a=0.3)
        items = [("lajk", "heart", PAL["red"]), ("zpráva", "bubble", PAL["teal"]), ("nic", "cross", "#9aa0b5")]
        for i, (tok, kind, colr) in enumerate(items):
            t0 = A(tok, 2) if tok == "nic" else A(tok)
            k = eout(cl((t - t0 + 0.1) / 0.25))
            if k <= 0: continue
            x = 200 + i * 340; y = 1080
            c.save(); c.translate(x, y); c.scale(k, k); c.rotate((1 - k) * 30)
            card = rrect(-140, -190, 280, 380, 34); ofill(c, card, shp(lg(0, -190, 0, 190, ["#ffffff", "#e8e2f6"])), 8)
            if kind == "heart": heart(c, 0, -10, 90)
            elif kind == "bubble": bubble(c, 0, -20, 100)
            else: cross(c, 0, -10, 70)
            label = {"heart": "LAJK", "bubble": "ZPRÁVA", "cross": "NIC"}[kind]
            text(c, label, 0, 150, font("Montserrat-Black.ttf", 46), colr, 1.0, outline=8, ocolor=INK)
            c.restore()

def s_dopamine(c, t, u, d):
    k = ss(0, d * 0.9, u)
    with Cam(c, 540, 820, 1.05 + 0.06 * u):
        brain_bg(c, t, ("#ff8a2a", "#3b1f6e"))
        sparkles(c, 0, 0, 1080, 1920, t, PAL["yellow"], 50, 0.9, seed=11, speed=0.6, size=22)
        brain(c, 540, 700, 330 + 10 * math.sin(t * 10), t, "star", glow_a=0.6 + 0.4 * k)
        text(c, "DOPAMIN", 540, 300, font("Montserrat-Black.ttf", 130), PAL["yellow"], ss(0, 0.2, u), outline=16, ocolor=INK)
        bx, by, bw = 190, 1040, 700
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, 80), 40, 40, fill("#1c1230")); c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, 80), 40, 40, stroke("#ffffff", 6))
        c.drawRoundRect(skia.Rect.MakeXYWH(bx + 10, by + 10, (bw - 20) * (0.1 + 0.85 * k), 60), 30, 30, shp(lg(bx, 0, bx + bw, 0, [PAL["orange"], PAL["yellow"]])))
        text(c, "ČEKÁNÍ…", 540, by + 140, font("Montserrat-Black.ttf", 60), "#ffffff", ss(A("čekání") - 0.3, A("čekání"), t), outline=10, ocolor=INK)

def s_casino(c, t, u, d):
    k = ss(0, d, u)
    with Cam(c, 540, lerp(500, 900, eout(k)), lerp(1.4, 1.0, eout(k))):
        casino_bg(c, t)
        slot_machine(c, 540, 1600, 1.05, t, spin=(1, 1, 1))
        sparkles(c, 0, 0, 1080, 1700, t, PAL["yellow"], 20, 0.7, seed=3)

def slot_scene(c, t, u, d, lever, spin, reels, expr, mouth=None, zoom=1.0, coins=0.0, shk=0.0):
    sx, sy = shake(t, shk)
    with Cam(c, 600 + sx, 1000 + sy, zoom + 0.03 * u):
        casino_bg(c, t)
        hx, hy = slot_machine(c, 400, 1650, 0.95, t, reels=reels, spin=spin, lever=lever)
        # Kuba stands right, pulling the lever with his left hand
        bx, by = 900, 1720
        s = 0.85
        tgt = ((hx - (bx - 92 * s)) / (230 * s) * -1, (hy - (by - (560 + -45) * s)) / (230 * s))
        boy(c, bx, by, s, f=-1, expr=expr, mouth=mouth, look=(-0.2 if expr != "hypno" else 0, -0.5), blink=blink_at(t, 2.9),
            arm_r=(cl(tgt[0], -1.2, 1.2), cl(tgt[1], -1.2, 1.2)), arm_l=None, brow=0.3 if mouth == "frown" else 0.0)
        if coins > 0:
            for i in range(26):
                ph = hsh(i) * 6.283; sp = 500 + hsh(i + 3) * 900
                tt = coins
                x = 400 + math.cos(ph) * sp * tt * 0.8; y = 900 - math.sin(abs(ph)) * sp * tt + 1600 * tt * tt
                coin(c, x, y, 34, spin=t * 9 + i)

def s_pull(c, t, u, d):
    lever = math.sin(cl(u / 0.5) * math.pi)
    spin = tuple(1.0 if u > 0.25 else 0.0 for _ in range(3))
    slot_scene(c, t, u, d, lever, spin, ("heart", "bubble", "cross"), "wide", "o", 1.0)

def s_win(c, t, u, d):
    st = [ss(0.0 + i * 0.12, 0.05 + i * 0.12, u) for i in range(3)]
    spin = tuple(1 - s for s in st)
    slot_scene(c, t, u, d, 0, spin, ("heart", "heart", "heart"), "happy", "grin", 1.04, coins=cl((u - 0.35) / 1.2) if u > 0.35 else 0)

def s_lose(c, t, u, d):
    st = [ss(0.0 + i * 0.12, 0.05 + i * 0.12, u) for i in range(3)]
    spin = tuple(1 - s for s in st) if u < 0.4 else (0, 0, 0)
    slot_scene(c, t, u, d, 0, (1, 1, 1) if u < 0.1 else spin, ("heart", "bubble", "cross"), "tired", "frown", 1.06)

def s_again_pull(c, t, u, d):
    lever = abs(math.sin(u * 5.5))
    slot_scene(c, t, u, d, lever, (1, 1, 1), ("heart", "bubble", "cross"), "hypno", "open", 1.12 + 0.05 * u, shk=6)

def phone_big(c, t, u, d, lever_k=0.0, show_lever=False):
    pull = abs(math.sin(u * 2.6)) if u > 0.15 else 0
    with Cam(c, 540, 960, 1.0 + 0.03 * u):
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(rg(540, 900, 1300, ["#3b1f6e", "#0b0f3a"])))
        if show_lever:
            casino_bg(c, t); c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#0b0f3a", 0.4))
        if show_lever:
            # lever bolted to the phone's side, moving with the finger
            an = 0.5 + pull * 1.6
            bx, by = 540 + 270, 760
            ex, ey = bx + math.sin(an) * 300, by - math.cos(an) * 300
            c.drawLine(bx, by, ex, ey, stroke(INK, 40)); c.drawLine(bx, by, ex, ey, stroke("#d8dce8", 28))
            c.drawCircle(ex, ey, 62, stroke(INK, 8)); c.drawCircle(ex, ey, 62, shp(rg(ex - 15, ey - 18, 66, ["#ff9aa8", "#ff3b5c", "#b0123a"])))
        phone(c, 540, 960, 3.3 if not show_lever else 2.7, on=1.0, screen=feed_screen(t, pull) if not show_lever else reels_screen(t, 1.0))
        if show_lever:
            c.drawRoundRect(skia.Rect.MakeXYWH(790, 700, 70, 120), 14, 14, fill("#9aa0b5")); c.drawRoundRect(skia.Rect.MakeXYWH(790, 700, 70, 120), 14, 14, stroke(INK, 7))
        # finger
        fy = 520 + pull * 420
        c.drawRoundRect(skia.Rect.MakeXYWH(470, fy - 60, 140, 800), 70, 70, fill(SKIN)); c.drawRoundRect(skia.Rect.MakeXYWH(470, fy - 60, 140, 800), 70, 70, stroke(INK, 8))
        c.drawRoundRect(skia.Rect.MakeXYWH(500, fy - 40, 80, 70), 30, 30, fill("#ffe2d0"))
        if not show_lever:
            for k in range(3):
                c.drawLine(380 - k * 30, 600 + k * 40, 380 - k * 30, 760 + k * 40, stroke("#ffffff", 8, 0.6 * pull))

def s_refresh(c, t, u, d): phone_big(c, t, u, d)
def s_lever(c, t, u, d): phone_big(c, t, u, d, show_lever=True)

def s_hundred(c, t, u, d):
    n = int(cl(u / (d * 0.85)) * 100)
    with Cam(c, 540, 960, 1.0 + 0.02 * u):
        c.drawRect(skia.Rect.MakeXYWH(-300, -300, 1700, 2500), shp(lg(0, 0, 0, 1920, ["#141a46", "#3b1f6e"])))
        for i in range(n):
            gx, gy = i % 10, i // 10
            x, y = 135 + gx * 90, 380 + gy * 92
            k = cl((u - (i / 100) * d * 0.85) / 0.15)
            phone(c, x, y, 0.2 * eout(k), on=1.0)
        text(c, f"{n}×", 540, 1330, font("Montserrat-Black.ttf", 210), PAL["yellow"], 1.0, outline=18, ocolor=INK)

def s_relax(c, t, u, d):
    with Cam(c, 540, 1000, 1.0 + 0.03 * u):
        casino_bg(c, t)
        c.save(); c.translate(540, 1650); c.rotate(math.sin(t * 1.5) * 3); c.translate(-540, -1650)
        slot_machine(c, 540, 1650, 0.95, t, reels=("seven", "seven", "seven"), spin=(0, 0, 0), face="cool")
        c.restore()
        for i in range(3):
            zz = (t * 0.6 + i / 3) % 1
            text(c, "z", 860 + zz * 80, 600 - zz * 260, font("Montserrat-Black.ttf", 60 + 40 * zz), "#ffffff", math.sin(zz * math.pi), outline=6, ocolor=INK)

def s_bed_casino(c, t, u, d):
    k = ss(0, 0.6, u)
    with Cam(c, 540, 1000, lerp(1.25, 0.9, eout(cl(u / d)))):
        bedroom(c, t, screen_glow=1.0, glow_xy=(560, 1050), neon=k)
        c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), fill("#05031a", 0.3))
        lie_boy(c, t, 330, 1180, 1.0, expr="hypno", look=(0.5, 0.6), light="#7ff6ff", light_a=1.0, mouth="open", tilt=-0.2)
        blanket(c, 200, 1150, 700, t)
        phone(c, 560, 1060, 0.55, on=1.0, screen=reels_screen(t, 1.0), rot=-15)
        if t > A("zadarmo") - 0.2:
            kk = eout(cl((t - A("zadarmo") + 0.2) / 0.25))
            c.save(); c.translate(780, 650); c.rotate(-12); c.scale(kk, kk)
            tag = P(); tag.moveTo(-170, -80); tag.lineTo(130, -80); tag.lineTo(200, 0); tag.lineTo(130, 80); tag.lineTo(-170, 80); tag.close()
            ofill(c, tag, fill(PAL["green"]), 8); c.drawCircle(120, 0, 14, fill(INK))
            text(c, "0 Kč", -30, 32, font("Montserrat-Black.ttf", 92), "#ffffff", 1.0, outline=8, ocolor=INK)
            c.restore()

def s_end(c, t, u, d):
    k = ss(A("chtěl") - 0.3, A("chtěl") + 0.2, t)
    face_closeup(c, t, u, 1.0, expr="sus" if k > 0.5 else "neutral", look=(0, lerp(0.8, -0.1, k)), scr=reels_screen(t, 1.0),
                 mouth="side" if k > 0.5 else "flat", brow=0.6 * k, zoom=1.0, push=0.05, phone_y=1500)
    if t >= T_Q:
        q = ss(T_Q, T_Q + 0.3, t)
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#0b0f3a", 0.55 * q))
        s = 0.85 + 0.15 * eout(cl((t - T_Q) / 0.3))
        c.save(); c.translate(540, 820); c.scale(s, s)
        text(c, "KOLIKRÁT", 0, 0, font("Montserrat-Black.ttf", 130), "#ffffff", q, outline=14, ocolor=INK)
        text(c, "UŽ DNES?", 0, 150, font("Montserrat-Black.ttf", 130), PAL["yellow"], q, outline=14, ocolor=INK)
        c.restore()

SHOTS = [
    (0.0, s_hook), (A("je"), s_room), (A("chceš"), s_reach), (A("odemkneš", 1), s_unlock), (A("nic", 1) - 0.05, s_nothing),
    (A("zamkneš"), s_lock), (A("o") - 0.05, s_later), (A("ho"), s_again), (A("proč"), s_why), (A("protože"), s_brain_reward),
    (A("miluje"), s_brain_unknown), (A("když"), s_three), (A("mozek", 2), s_dopamine), (A("přesně"), s_casino),
    (A("zatáhneš") - 0.1, s_pull), (A("někdy"), s_win), (A("většinou"), s_lose), (A("a", 1), s_again_pull),
    (A("stáhnout"), s_refresh), (A("to", 1) - 0.05, s_lever), (A("průměrný"), s_hundred), (A("a", 3), s_relax),
    (A("hraješ"), s_bed_casino), (A("a", 4), s_end), (DUR + 1, None)]

def draw(c, t):
    c.clear(col("#0b0f3a"))
    for i in range(len(SHOTS) - 1):
        t0, fn = SHOTS[i]; t1 = SHOTS[i + 1][0]
        if t0 <= t < t1:
            fn(c, t, t - t0, t1 - t0)
            # flash/whip on every cut (first 3 frames)
            if i > 0 and t - t0 < 0.1:
                c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#ffffff", 0.35 * (1 - (t - t0) / 0.1)))
            break
    vignette(c, 0.45)
    if t < T_Q:
        draw_caption(c, CHUNKS, t, KEY, y=1520, size=76, fname="Montserrat-ExtraBold.ttf", upper=True)

def sound():
    m = Mix(DUR)
    m.bright_bed([[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], bpm=100, v=0.1)
    for t0, fn in SHOTS[1:-1]: m.whoosh(t0, 0.35, 0.18)
    m.chime(A("kasinu"), (79, 84, 88), 0.12)
    m.notif(A("chceš") + 0.3, 0.12); m.pop(A("odemkneš", 1), 0.2); m.tick(A("zamkneš"), 0.3)
    for i in range(10): m.tick(A("o") + i * 0.12, 0.12)
    m.pop(A("ho"), 0.25); m.boom(A("proč"), 0.35)
    m.pop(A("lajk"), 0.2); m.pop(A("zpráva"), 0.2); m.thud(A("nic", 2), 0.3, 90)
    m.riser(A("čekání") + 0.2, 1.4, 0.2)
    m.chime(A("přesně"), (72, 76, 79, 84), 0.1)
    m.click(A("zatáhneš") + 0.1, 0.4); m.riser(A("někdy"), 0.6, 0.12)
    for i in range(10): m.add(m.sfx, m.tone(1800 + i * 120, 0.06, "sin", 0.1, 0.002, 0.05), A("výhra") + 0.3 + i * 0.07)
    m.chime(A("výhra"), (84, 88, 91), 0.12)
    m.add(m.sfx, m.tone(110, 0.45, "saw", 0.12, 0.01, 0.2), A("nic", 3) - 0.1)
    for i in range(4): m.click(A("táhneš") + i * 0.29, 0.25)
    m.scratch(A("stáhnout") + 0.3, 0.4, 0.1); m.click(A("páka") - 0.1, 0.4)
    for i in range(20): m.pop(A("průměrný") + i * 0.14, 0.06)
    m.chime(A("hraješ"), (67, 71, 74), 0.08); m.pop(A("zadarmo"), 0.25)
    m.boom(T_Q, 0.4); m.chime(T_Q + 0.1, (76, 83, 88), 0.1)
    m.master(os.path.join(HERE, "voice.wav"), os.path.join(HERE, "mix.wav"), music_db=-14, sfx_db=-6, gaps=[(A("proč") - 0.1, A("protože"))])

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
