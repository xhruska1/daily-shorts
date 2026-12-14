"""EN #002 - "Nobody Is Watching" (spotlight effect, minimalist psychology, split screen)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import skia
from common import *
from en_style import *

words_raw = json.load(open(os.path.join(HERE, "words_raw.json")))
WORDS, VDUR = prep_voice(os.path.join(HERE, "voice_raw.mp3"), words_raw, os.path.join(HERE, "voice.wav"), max_gap=0.26,
                         keep={"they", "only", "psychologists", "your", "so", "but"})
json.dump(WORDS, open(os.path.join(HERE, "words.json"), "w"))
Wd = Words(WORDS); A = Wd.at
END = WORDS[-1][2]
DUR = END + 2.2

T_SPLIT = A("famous") - 0.25
T_FULL = A("psychologists") - 0.35
T_BUT = A("but") - 0.1
T_STUM = A("your") - 0.1
T_SO = A("so") - 0.1
T_END = END + 0.25
FADE = 0.3

KEY = {"watching": ACC["anger"], "aren't": ACC["fear"], "embarrassing": ACC["anger"], "half": ACC["gold"], "quarter": ACC["success"],
       "spotlight": ACC["discipline"], "effect": ACC["discipline"], "stage": ACC["gold"], "huge": ACC["anger"], "own": ACC["motivation"],
       "forgotten": ACC["success"], "nobody": ACC["gold"], "try": ACC["motivation"], "hot": ACC["anger"]}
CHUNKS = chunk_words(WORDS, 4)

BANDS = [("THE SHIRT", "anger"), ("WHAT YOU GUESS", "discipline"), ("WHAT'S REAL", "success")]
BY0, BH, BG_ = 70, 440, 10
FLOOR, FH = 400, 250
NSTR = 8
def band_rect(i): return (0, BY0 + i * (BH + BG_), W, BH)
STR_X = [430 + i * 80 for i in range(NSTR)]

def room(c, t, n_look, show_eyes, wearer_a=1.0, eye_t0=0.0):
    """8 strangers facing the shirt wearer; the first n_look look at him (gold eyes)."""
    for i in range(NSTR):
        looks = i < n_look
        p = pose(head=0.0)
        f = figure(c, STR_X[i], FLOOR, FH * 0.9, p, f=-1, glow=0.12, face="wide" if looks else "normal", look=0.9 if looks else -0.9, mouth="flat", a=0.9)
        if looks and show_eyes > 0:
            k = ss(eye_t0 + i * 0.07, eye_t0 + i * 0.07 + 0.25, t)
            eye(c, f["head"][0] - 8, f["head"][1] - f["hr"] * 2.0, 20 * k, look=-0.8, a=k)
            c.drawCircle(f["head"][0], f["head"][1], f["hr"] * 1.3, fill(ACC["gold"], 0.18 * k, blur=14))
        elif not looks and show_eyes > 0:
            # busy with own thoughts: tiny cloud with a dot
            k = ss(eye_t0 + 0.3 + i * 0.05, eye_t0 + 0.6 + i * 0.05, t)
            c.drawCircle(f["head"][0] + 6, f["head"][1] - f["hr"] * 2.0, 9 * k, fill("#8d99ae", 0.7 * k))

def wearer(c, t, x, a=1.0, shy=False):
    u = ss(A("wore") - 0.1, A("wore") + 0.9, t)
    xx = lerp(-40, x, u)
    p = walk(t * 1.1, 0.8) if u < 1 else pose()
    f = figure(c, xx, FLOOR, FH, p, glow=0.25, mouth="flat" if not shy else "frown", face="normal" if not shy else "wide", brow=0.0 if not shy else 0.8, a=a)
    if shy: sweat(c, f["head"], f["hr"], t)
    shirt(c, f, a=a)
    return f

def band_shirt(c, t, act):
    wearer(c, t, 200)
    # strangers glance once the wearer arrives
    for i in range(NSTR):
        figure(c, STR_X[i], FLOOR, FH * 0.9, pose(), f=-1, glow=0.1, a=0.55 * ss(A("wore") + 0.3, A("wore") + 0.7, t) + 0.0, look=0.5)
    k = ss(A("embarrassing") - 0.1, A("embarrassing") + 0.4, t)
    if k > 0: heading(c, "EMBARRASSING", 34, 135, ACC["anger"], 62, 0.9 * k)

def band_guess(c, t, act):
    wearer(c, t, 200, shy=True)
    room(c, t, 4, 1, eye_t0=A("half") - 0.2)
    k = ss(A("half"), A("half") + 0.3, t)
    heading(c, "50%", 1030, 110, ACC["gold"], 110 * (0.8 + 0.2 * eout(k)), k, align="right")

def band_real(c, t, act):
    wearer(c, t, 200)
    room(c, t, 2, 1, eye_t0=A("quarter") - 0.2)
    k = ss(A("quarter"), A("quarter") + 0.3, t)
    heading(c, "25%", 1030, 110, ACC["success"], 110 * (0.8 + 0.2 * eout(k)), k, align="right")

BAND_FN = [band_shirt, band_guess, band_real]
ACT = [(T_SPLIT, A("they", 2) - 0.1), (A("they", 2) - 0.1, A("only") - 0.1), (A("only") - 0.1, T_FULL)]

def draw_split(c, t):
    out = ss(T_FULL - 0.35, T_FULL, t)
    for i, (name, key) in enumerate(BANDS):
        x, y, w, h = band_rect(i)
        slide = ss(T_SPLIT + i * 0.07, T_SPLIT + 0.4 + i * 0.07, t) * (1 - ss(T_FULL - 0.35 + i * 0.05, T_FULL + i * 0.05, t))
        off = (1 - slide) * W * (1 if i % 2 else -1)
        a0, a1 = ACT[i]
        act = ss(a0 - 0.1, a0 + 0.2, t) * (1 - ss(a1 - 0.1, a1 + 0.2, t)) if i < 2 else ss(a0 - 0.1, a0 + 0.2, t)
        c.save(); c.translate(off, 0)
        c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
        background(c, (x, y, w, h), glow=(200, y + 280, 300), glow_col=ACC["gold"], glow_a=0.06)
        c.save(); c.translate(x, y)
        floor(c, 40, 1040, FLOOR, 0.3)
        BAND_FN[i](c, t, act)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fill("#000000", 0.45 * (1 - act) * ss(T_SPLIT, T_SPLIT + 0.3, t)))
        heading(c, name, x + 34, y + 70, ACC[key], 58, 0.55 + 0.45 * act)
        band_frame(c, (x, y, w, h), ACC[key], act)
        c.restore()

# ------------------------------------------------------------------ full-screen scenes
FL = 1330
def eye_ring(c, t, t0, n, rx, ry, cx, cy, look_at=None, away_t=None, size=34, a=1.0):
    for i in range(n):
        an = i / n * 6.283 + 0.3
        x = cx + math.cos(an) * rx * (0.82 + 0.18 * hsh(i)); y = cy + math.sin(an) * ry * (0.82 + 0.18 * hsh(i + 4))
        k = ss(t0 + i * 0.06, t0 + i * 0.06 + 0.3, t)
        if k <= 0: continue
        lk = cl((look_at[0] - x) / 300, -1, 1) if look_at else 0
        lid = 0.0; aa = k * a
        if away_t is not None and t > away_t:
            u = ss(away_t, away_t + 0.5, t); lk = lk * (1 - u) + (1 if x < cx else -1) * u * -1 * -1; aa *= 1 - 0.8 * u
        eye(c, x, y, size, look=lk, a=aa)

def intro(c, t):
    background(c, (0, 0, W, H), glow=(540, FL - 300, 700), glow_col=ACC["gold"], glow_a=0.08)
    cone(c, 540, 60, FL, 160, 700, 1.0)
    floor(c, 0, W, FL, 0.35)
    f = figure(c, 540, FL, 560, pose(ls=0.2, rs=-0.2), glow=0.35, mouth="flat", face="wide" if t < A("aren't") else "normal", look=0.0)
    if t < A("aren't") + 0.2: sweat(c, f["head"], f["hr"], t)
    eye_ring(c, t, 0.15, 14, 420, 560, 540, 760, look_at=(540, 0), away_t=A("aren't"), size=38)

def stage(c, t):
    hot = ss(A("lights") - 0.1, A("hot") + 0.2, t)
    background(c, (0, 0, W, H), glow=(540, FL - 300, 800), glow_col="#ffb36b", glow_a=0.08 + 0.12 * hot)
    cone(c, 540, 40, FL, 200 + 80 * hot, 760 + 120 * hot, 0.9 + 0.3 * hot, "#fff3c4" if hot < 0.4 else "#ffd9a0")
    floor(c, 0, W, FL, 0.4)
    f = figure(c, 540, FL, 600, pose(ls=0.2, rs=-0.2), glow=0.35, face="wide", mouth="flat", brow=0.6 * hot)
    if t > A("lights"): sweat(c, f["head"], f["hr"], t)
    k1 = ss(A("spotlight") - 0.15, A("spotlight") + 0.25, t); k2 = ss(A("effect") - 0.15, A("effect") + 0.25, t)
    heading(c, "THE SPOTLIGHT", W / 2, 360, "#ffffff", 120, k1, align="center")
    heading(c, "EFFECT", W / 2, 520, ACC["discipline"], 150, k2, align="center")
    eye_ring(c, t, A("crowd") - 0.1, 22, 470, 640, 540, 780, look_at=(540, 0), size=40)

GRID = [(200, 640), (540, 640), (880, 640), (200, 940), (540, 940), (880, 940), (200, 1240), (540, 1240), (880, 1240)]
def grid(c, t):
    background(c, (0, 0, W, H), glow=(540, 800, 900), glow_col=ACC["gold"], glow_a=0.05)
    for i, (x, fy) in enumerate(GRID):
        k = ss(T_BUT + 0.1 + i * 0.12, T_BUT + 0.5 + i * 0.12, t)
        if k <= 0: continue
        keys = [ACC["gold"], ACC["motivation"], ACC["success"], ACC["discipline"], ACC["gold"], ACC["motivation"], ACC["success"], ACC["discipline"], ACC["gold"]]
        cone(c, x, fy - 250, fy, 60, 240, k, "#fff3c4")
        floor(c, x - 140, x + 140, fy, 0.3 * k)
        wob = math.sin(t * 2 + i) * 0.04
        f = figure(c, x, fy, 210, pose(head=wob, ls=0.4, le=1.2, rs=-0.4, re=1.2 * (1 if i % 2 else 0.6), lean=0.05), glow=0.3 * k, a=k, brow=0.8, mouth="frown" if i % 3 else "flat", look=-0.8 if i % 2 else 0.8, face="wide" if i % 4 == 0 else "normal")
        if t > A("worried") and i % 2 == 0: sweat(c, f["head"], f["hr"], t + i, a=k)
        c.drawCircle(f["head"][0], f["head"][1], f["hr"] * 1.4, fill(keys[i], 0.22 * k, blur=14))
    if t > A("own", 1):
        k = ss(A("own", 1), A("own", 1) + 0.4, t)
        heading(c, "OWN SHOW", W / 2, 330, ACC["motivation"], 120, k, align="center")

def stumble(c, t, ):
    ts = A("stumble"); tf = A("forgotten"); tfar = A("far"); tth = A("think")
    background(c, (0, 0, W, H), glow=(540, 800, 800), glow_col=ACC["gold"], glow_a=0.06)
    floor(c, 0, W, FL, 0.4)
    ph = ss(tfar - 0.1, tth + 0.2, t) * 3.0
    if t > tfar - 0.1:
        a = ss(tfar - 0.1, tfar + 0.2, t) * (1 - ss(tth, tth + 0.4, t))
        sun_moon(c, W / 2, 800, 340, ph % 1, r=26)
    x = lerp(150, 520, ss(T_STUM, ts + 0.1, t))
    if t < ts:
        p = walk(t * 1.3, 0.9)
    elif t < ts + 0.7:
        u = (t - ts) / 0.7; k = math.sin(u * math.pi)
        p = pose(lean=0.55 * k, ls=-1.6 * k, rs=-1.4 * k, le=0.3, re=0.3, rh=-0.9 * k, rk=0.8 * k, hy=-0.02)
        x += 30 * u
    else:
        p = pose()
        x += 30
    f = figure(c, x, FL, 600, p, glow=0.3, face="wide" if ts <= t < ts + 0.9 else "normal", brow=0.8 if ts <= t < ts + 0.9 else 0)
    if ts <= t < ts + 0.5:
        burst(c, x - 40, FL - 10, 70, (t - ts) / 0.5, "#ffffff", 10)
    if t > tf:
        # the moment fades into nothing
        k = 1 - ss(tfar, tth, t)
        heading(c, "FORGOTTEN", W / 2, 330, ACC["success"], 130, ss(tf, tf + 0.3, t) * (0.25 + 0.75 * k), align="center")

def finale(c, t):
    tn = A("nobody"); free = ss(tn - 0.05, tn + 0.6, t)
    background(c, (0, 0, W, H), glow=(540, FL - 300, 900), glow_col=ACC["gold"], glow_a=0.08 + 0.3 * free)
    off = 1 - ss(T_SO - 0.1, A("try"), t)
    cone(c, 540, 40, FL, 200, 760, 0.9 * off, "#fff3c4")
    floor(c, 0, W, FL, 0.4)
    if free > 0:
        particles(c, 100, 400, 880, 900, t, ACC["gold"], n=40, a=0.9 * free, speed=0.4, size=6, seed=5)
    if t < tn - 0.05:
        p = pose(ls=0.2, rs=-0.2); face = "normal"
    else:
        s = math.sin((t - tn) * 6)
        p = pose(ls=2.6 + 0.2 * s, le=0.2, rs=2.8 - 0.2 * s, re=0.2, hy=0.03 * abs(s), lean=0.02)
    figure(c, 540, FL, 600, p, glow=0.35 + 0.4 * free, mouth="smile" if free > 0.5 else "flat", brow=-0.5 * free, color="#ffffff")
    if free > 0: c.drawCircle(540, FL - 560, 150, fill(ACC["gold"], 0.2 * free, blur=40))

def end_card(c, t):
    k = ss(T_END, T_END + 0.35, t)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), fill("#000000", 0.7 * k))
    s = 0.9 + 0.1 * eout(cl((t - T_END) / 0.35))
    c.save(); c.translate(W / 2, 470); c.scale(s, s)
    heading(c, "WHAT WOULD", 0, 0, "#ffffff", 150, k, align="center")
    heading(c, "YOU TRY?", 0, 180, ACC["motivation"], 170, k, align="center")
    c.restore()

SCENES = [(0.0, intro), (T_SPLIT, draw_split), (T_FULL, stage), (T_BUT, grid), (T_STUM, stumble), (T_SO, finale)]

def draw(c, t):
    c.clear(col(BG))
    idx = 0
    for i, (t0, fn) in enumerate(SCENES):
        if t >= t0: idx = i
    t0, fn = SCENES[idx]
    k = ss(t0, t0 + FADE, t) if idx > 0 else 1.0
    if idx > 0 and k < 1.0 and idx - 1 != 1:
        SCENES[idx - 1][1](c, t)
    elif idx > 0 and k < 1.0:
        SCENES[idx - 1][1](c, t)
    if k < 1.0:
        c.saveLayerAlpha(None, int(255 * k)); fn(c, t); c.restore()
    else:
        fn(c, t)
    if t < T_END:
        draw_caption(c, CHUNKS, t, KEY, y=1610 if T_SPLIT + 0.4 <= t < T_FULL - 0.2 else 1530, size=80, fname="Montserrat-ExtraBold.ttf", upper=True)
    else:
        end_card(c, t)

def sound():
    m = Mix(DUR)
    m.dark_pad([[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]], bar=3.6, v=0.12)
    m.thud(A("aren't"), 0.4, 90); m.whoosh(T_SPLIT + 0.2, 0.5, 0.35)
    m.steps(A("wore"), 4, 0.3, 0.12)
    m.pop(A("half"), 0.2); m.pop(A("quarter"), 0.2)
    m.whoosh(T_FULL, 0.5, 0.35); m.chime(A("spotlight"), (76, 83, 88), 0.1)
    m.riser(A("lights"), 1.2, 0.18); m.thud(A("crowd"), 0.35, 70)
    m.whoosh(T_BUT, 0.4, 0.3)
    for i in range(9): m.pop(T_BUT + 0.1 + i * 0.12, 0.1)
    m.crack(A("stumble"), 0.35); m.whoosh(A("far"), 0.9, 0.2)
    m.click(A("nobody"), 0.5); m.boom(A("nobody") + 0.05, 0.45); m.chime(A("nobody") + 0.1, (76, 83, 88, 95), 0.12)
    m.whoosh(T_END + 0.1, 0.5, 0.3); m.pop(T_END + 0.3, 0.15)
    m.master(os.path.join(HERE, "voice.wav"), os.path.join(HERE, "mix.wav"), music_db=-13, sfx_db=-5, gaps=[(A("nobody") - 0.6, A("nobody"))])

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
