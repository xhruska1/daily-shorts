"""CZ channel look: colourful 2.5D cartoon story. One recurring hero ("Kuba": brown messy hair, orange hoodie),
rich gradient environments, soft rim light, dark plum outlines. Glows use gradient shaders (cheap), not blur."""
import math
import skia
from common import W, H, cl, lerp, ease, ss, eout, hsh, fill, stroke, font, text, col

INK = "#1c1230"
SKIN, SKIN_SH = "#f6c9a4", "#d9946f"
HAIR, HAIR_HI = "#5a3521", "#8a5634"
HOOD, HOOD_SH, HOOD_HI = "#ff8a2a", "#d2561c", "#ffc06a"
JEANS, JEANS_SH = "#3757a8", "#23397a"
PAL = dict(navy="#141a46", purple="#3b1f6e", violet="#6a3cc0", teal="#19d3c5", cyan="#6ff3ff", orange="#ff8a2a",
           yellow="#ffd23f", red="#ff3b5c", pink="#ff7bb0", green="#4be38a", white="#ffffff")

def P(): return skia.Path()

def lg(x0, y0, x1, y1, cols, pos=None):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(c) if isinstance(c, str) else col(*c) for c in cols], pos)

def rg(x, y, r, cols, pos=None):
    return skia.GradientShader.MakeRadial((x, y), max(1, r), [col(c) if isinstance(c, str) else col(*c) for c in cols], pos)

def shp(shader, a=1.0):
    p = skia.Paint(AntiAlias=True, Shader=shader); p.setAlphaf(cl(a)); return p

def glow(c, x, y, r, color, a=0.6):
    """Soft glow via radial gradient (fast)."""
    c.drawCircle(x, y, r, shp(rg(x, y, r, [(color, a), (color, a * 0.35), (color, 0)], [0, 0.4, 1])))

def ofill(c, path, paint, ow=5, ink=INK, a=1.0):
    c.drawPath(path, stroke(ink, ow, a))
    c.drawPath(path, paint)

def rrect(x, y, w, h, r):
    p = P(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p

def circ(x, y, r):
    p = P(); p.addCircle(x, y, r); return p

def oval(x, y, w, h):
    p = P(); p.addOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h)); return p

# ------------------------------------------------------------------ camera
class Cam:
    """2D camera: focus point (world coords), zoom, roll. Use as context: with cam(c, fx, fy, z, roll): draw world."""
    def __init__(self, c, fx, fy, z=1.0, roll=0.0, sx=W / 2, sy=H / 2):
        self.c, self.a = c, (fx, fy, z, roll, sx, sy)
    def __enter__(self):
        fx, fy, z, roll, sx, sy = self.a
        self.c.save(); self.c.translate(sx, sy); self.c.rotate(roll); self.c.scale(z, z); self.c.translate(-fx, -fy)
    def __exit__(self, *e): self.c.restore()

def shake(t, amt, freq=31):
    return (math.sin(t * freq) * amt, math.cos(t * freq * 1.3) * amt)

# ------------------------------------------------------------------ hero
def boy(c, x, y, s=1.0, f=1, expr="neutral", look=(0.0, 0.0), blink=0.0, brow=0.0, mouth=None,
        arm_r=None, arm_l=None, body="stand", lean=0.0, light=None, light_a=0.0, phone_hand=None, head_tilt=0.0, sweat=False):
    """x,y = feet (or hips for body='lie'/'sit'). s = scale (1 => ~760 px tall standing).
    arm_r / arm_l: hand target (dx, dy) relative to shoulder in units, or None for relaxed.
    light: rim/screen light colour on face (phone glow)."""
    c.save(); c.translate(x, y); c.scale(s * f, s); c.rotate(lean)
    ow = 6
    sit = body == "sit"
    # ---- legs
    if body == "stand":
        for dx, sh in ((-38, JEANS_SH), (38, JEANS)):
            leg = rrect(dx - 30, -300, 60, 270, 26); ofill(c, leg, fill(sh), ow)
            shoe = P(); shoe.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(dx - 36, -44, 92, 46), 22, 22)); ofill(c, shoe, fill("#f2f2f7"), ow)
            c.drawRect(skia.Rect.MakeXYWH(dx - 34, -14, 88, 10), fill("#ff3b5c"))
    elif sit:
        for dx, sh in ((-30, JEANS_SH), (30, JEANS)):
            th = rrect(dx - 30, -300, 170, 60, 28); ofill(c, th, fill(sh), ow)
            sn = rrect(dx + 110, -300, 60, 230, 26); ofill(c, sn, fill(sh), ow)
            shoe = rrect(dx + 100, -90, 100, 46, 22); ofill(c, shoe, fill("#f2f2f7"), ow)
    # ---- torso (hoodie)
    if body != "head":
        tor = P(); tor.moveTo(-105, -300); tor.cubicTo(-120, -420, -110, -520, -70, -560); tor.lineTo(70, -560)
        tor.cubicTo(110, -520, 120, -420, 105, -300); tor.close()
        ofill(c, tor, shp(lg(-110, 0, 110, 0, [HOOD_SH, HOOD, HOOD_HI], [0, 0.55, 1])), ow)
        pk = P(); pk.moveTo(-60, -350); pk.lineTo(60, -350); pk.lineTo(48, -400); pk.lineTo(-48, -400); pk.close()
        c.drawPath(pk, fill(HOOD_SH)); c.drawPath(pk, stroke(INK, 3))
        for sx in (-22, 22):
            c.drawLine(sx, -545, sx + (4 if sx > 0 else -4), -470, stroke("#ffe2b8", 6))
    # ---- arms: shoulder (±95, -520)
    def arm(side, tgt):
        sx0, sy0 = side * 92, -515
        if tgt is None: tgt = (side * 0.35, 1.0)
        L = 230
        hx, hy = sx0 + tgt[0] * L, sy0 + tgt[1] * L
        mx, my = (sx0 + hx) / 2 + side * 30, (sy0 + hy) / 2 + 10
        pa = P(); pa.moveTo(sx0, sy0); pa.quadTo(mx, my, hx, hy)
        c.drawPath(pa, stroke(INK, 66)); c.drawPath(pa, stroke(HOOD if side > 0 else HOOD_SH, 54))
        c.drawCircle(hx, hy, 30, stroke(INK, ow)); c.drawCircle(hx, hy, 30, fill(SKIN))
        return hx, hy
    hands = {}
    if body != "head":
        hands["l"] = arm(-1, arm_l)
    # ---- head
    c.save(); c.translate(0, -560); c.rotate(head_tilt)
    hx, hy = 0, -170
    # neck
    c.drawRect(skia.Rect.MakeXYWH(-30, -40, 60, 50), fill(SKIN_SH))
    # back hair
    hb = P(); hb.addOval(skia.Rect.MakeXYWH(-175, -365, 350, 330)); c.drawPath(hb, stroke(INK, ow)); c.drawPath(hb, fill(HAIR))
    # ears
    for ex in (-158, 158):
        c.drawCircle(ex, hy + 10, 36, stroke(INK, ow)); c.drawCircle(ex, hy + 10, 36, fill(SKIN_SH))
    face = P(); face.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-160, -330, 320, 320), 150, 150))
    ofill(c, face, shp(rg(-50, -220, 300, [SKIN, SKIN, SKIN_SH], [0, 0.55, 1])), ow)
    if light and light_a > 0:
        c.save(); c.clipPath(face, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(-170, -340, 340, 340), shp(lg(0, 0, 0, -340, [(light, 0.75 * light_a), (light, 0.25 * light_a), (light, 0.0)], [0, 0.5, 1])))
        c.restore()
    # fringe
    fr = P(); fr.moveTo(-170, -200)
    pts = [(-150, -330), (-110, -260), (-80, -365), (-30, -275), (10, -380), (45, -280), (95, -370), (115, -270), (165, -320), (172, -200)]
    for i in range(0, len(pts) - 1, 2):
        fr.quadTo(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    fr.lineTo(175, -330); fr.quadTo(0, -420, -175, -330); fr.close()
    ofill(c, fr, shp(lg(0, -400, 0, -220, [HAIR_HI, HAIR])), ow)
    c.drawLine(-60, -350, -20, -300, stroke(HAIR_HI, 8, 0.7))
    # eyes
    lx, ly = look
    open_ = 1 - cl(blink)
    eh = {"neutral": 1.0, "wide": 1.25, "tired": 0.55, "happy": 0.3, "sus": 0.6, "hypno": 1.15}.get(expr, 1.0) * open_
    for i, ex in enumerate((-62, 62)):
        ey = -175
        if eh < 0.12 or expr == "happy":
            pa = P(); pa.moveTo(ex - 34, ey + 6); pa.quadTo(ex, ey - 30 if expr == "happy" else ey + 6, ex + 34, ey + 6)
            c.drawPath(pa, stroke(INK, 9)); continue
        c.drawOval(skia.Rect.MakeXYWH(ex - 40, ey - 50 * eh, 80, 100 * eh), stroke(INK, ow))
        c.drawOval(skia.Rect.MakeXYWH(ex - 40, ey - 50 * eh, 80, 100 * eh), fill("#ffffff"))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(ex - 40, ey - 50 * eh, 80, 100 * eh))
        ix, iy = ex + lx * 16, ey + ly * 18 + 6
        if expr == "hypno":
            for k in range(4):
                c.drawCircle(ix, iy, 30 - k * 7, stroke(PAL["violet"] if k % 2 == 0 else PAL["pink"], 4))
        else:
            c.drawCircle(ix, iy, 30, fill("#6b3d1f")); c.drawCircle(ix, iy, 30, shp(rg(ix, iy + 10, 32, ["#a8693a", "#4a2410"])))
            c.drawCircle(ix, iy, 15, fill("#140a08"))
            c.drawCircle(ix - 10, iy - 12, 9, fill("#ffffff")); c.drawCircle(ix + 9, iy + 8, 4, fill("#ffffff", 0.8))
            if light and light_a > 0: c.drawCircle(ix + 2, iy - 2, 5, fill(light, 0.9 * light_a))
        c.restore()
        if expr in ("tired", "sus"):
            c.drawLine(ex - 42, ey - 50 * eh + 2, ex + 42, ey - 50 * eh + 2, stroke(INK, 8))
    # brows
    for i, ex in enumerate((-62, 62)):
        side = -1 if i == 0 else 1
        by = -248 - (12 if expr == "wide" else 0)
        c.drawLine(ex - 34, by + side * brow * 12, ex + 34, by - side * brow * 12, stroke(HAIR, 13))
    # nose + cheeks
    c.drawOval(skia.Rect.MakeXYWH(-14, -132, 28, 20), fill(SKIN_SH))
    for ex in (-100, 100): c.drawCircle(ex, -112, 24, fill("#ff8a8a", 0.25))
    # mouth
    m = mouth or {"neutral": "flat", "wide": "o", "tired": "flat", "happy": "grin", "sus": "side", "hypno": "open"}.get(expr, "flat")
    my = -82
    if m == "flat": c.drawLine(-26, my, 26, my, stroke(INK, 8))
    elif m == "smile":
        pa = P(); pa.moveTo(-40, my - 8); pa.quadTo(0, my + 26, 40, my - 8); c.drawPath(pa, stroke(INK, 8))
    elif m == "grin":
        pa = P(); pa.moveTo(-50, my - 12); pa.quadTo(0, my + 50, 50, my - 12); pa.close(); ofill(c, pa, fill("#7a1f2b"), 6)
        c.drawRect(skia.Rect.MakeXYWH(-38, my - 10, 76, 12), fill("#ffffff"))
    elif m == "o": c.drawOval(skia.Rect.MakeXYWH(-20, my - 20, 40, 46), fill("#7a1f2b")); c.drawOval(skia.Rect.MakeXYWH(-20, my - 20, 40, 46), stroke(INK, 6))
    elif m == "open": c.drawOval(skia.Rect.MakeXYWH(-30, my - 14, 60, 36), fill("#7a1f2b")); c.drawOval(skia.Rect.MakeXYWH(-30, my - 14, 60, 36), stroke(INK, 6))
    elif m == "frown":
        pa = P(); pa.moveTo(-34, my + 10); pa.quadTo(0, my - 18, 34, my + 10); c.drawPath(pa, stroke(INK, 8))
    elif m == "side":
        pa = P(); pa.moveTo(-30, my + 4); pa.quadTo(10, my + 4, 36, my - 10); c.drawPath(pa, stroke(INK, 8))
    if sweat:
        d = P(); d.moveTo(150, -300); d.quadTo(175, -250, 150, -235); d.quadTo(125, -250, 150, -300); ofill(c, d, fill("#8fe6ff"), 4)
    c.restore()
    if body != "head":
        hands["r"] = arm(1, arm_r)
        if phone_hand:
            hx_, hy_ = hands[phone_hand]
            phone(c, hx_ - 5, hy_ - 70, 0.55, on=light_a)
    c.restore()
    return hands

# ------------------------------------------------------------------ props
def phone(c, x, y, s=1.0, on=1.0, screen=None, t=0.0, rot=0.0):
    """Phone centred at x,y; size 200x400 * s. screen(c, w, h) draws UI in local coords if given."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    body = rrect(-100, -200, 200, 400, 34); ofill(c, body, fill("#1d1f2b"), 6)
    sc = skia.Rect.MakeXYWH(-88, -186, 176, 372)
    c.drawRRect(skia.RRect.MakeRectXY(sc, 24, 24), fill("#05060a"))
    if on > 0:
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(sc, 24, 24), doAntiAlias=True)
        c.drawRect(sc, shp(lg(0, -186, 0, 186, ["#2b3cff", "#19d3c5"]), on))
        if screen: c.translate(-88, -186); screen(c, 176, 372, on)
        c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-30, -180, 60, 14), 7, 7), fill("#000000"))
    c.restore()

def heart(c, x, y, r, color=PAL["red"], a=1.0, ow=5):
    p = P(); p.moveTo(x, y + r * 0.9); p.cubicTo(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
    p.cubicTo(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9); p.close()
    ofill(c, p, fill(color, a), ow, a=a)

def bubble(c, x, y, r, color=PAL["teal"], a=1.0, ow=5):
    p = P(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - r, y - r * 0.75, r * 2, r * 1.5), r * 0.5, r * 0.5))
    p.moveTo(x - r * 0.4, y + r * 0.7); p.lineTo(x - r * 0.7, y + r * 1.15); p.lineTo(x, y + r * 0.7)
    ofill(c, p, fill(color, a), ow, a=a)
    for k in (-1, 0, 1): c.drawCircle(x + k * r * 0.45, y, r * 0.13, fill("#ffffff", a))

def cross(c, x, y, r, color="#9aa0b5", a=1.0):
    c.drawLine(x - r, y - r, x + r, y + r, stroke(INK, r * 0.5, a)); c.drawLine(x + r, y - r, x - r, y + r, stroke(INK, r * 0.5, a))
    c.drawLine(x - r, y - r, x + r, y + r, stroke(color, r * 0.32, a)); c.drawLine(x + r, y - r, x - r, y + r, stroke(color, r * 0.32, a))

def coin(c, x, y, r, spin=0.0, a=1.0):
    w = abs(math.cos(spin)) * r * 2 + 4
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - r, w, r * 2), stroke(INK, 5, a))
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - r, w, r * 2), shp(lg(x - r, y - r, x + r, y + r, ["#fff1a0", "#ffc21a", "#e08a00"]), a))

def star(c, x, y, r, color, a=1.0, rot=0.0):
    p = P()
    for i in range(10):
        an = rot + i * math.pi / 5 - math.pi / 2; rr = r if i % 2 == 0 else r * 0.45
        (p.moveTo if i == 0 else p.lineTo)(x + math.cos(an) * rr, y + math.sin(an) * rr)
    p.close(); c.drawPath(p, fill(color, a))

def sparkles(c, x, y, w, h, t, color, n=20, a=1.0, seed=0, speed=0.4, size=14):
    for i in range(n):
        u = (hsh(i + seed) + t * speed * (0.6 + hsh(i * 3 + seed))) % 1
        px = x + hsh(i * 7 + seed) * w; py = y + h - u * h
        star(c, px, py, size * (0.5 + hsh(i * 5 + seed)) * math.sin(u * math.pi), color, a, rot=t * 2 + i)

def bulbs_frame(c, x, y, w, h, t, step=46, r=9, cols=(PAL["yellow"], PAL["red"])):
    n = 0
    per = 2 * (w + h)
    k = 0.0
    while k < per:
        if k < w: px, py = x + k, y
        elif k < w + h: px, py = x + w, y + k - w
        elif k < 2 * w + h: px, py = x + w - (k - w - h), y + h
        else: px, py = x, y + h - (k - 2 * w - h)
        on = (n + int(t * 8)) % 3 == 0
        cc = cols[n % len(cols)]
        if on: glow(c, px, py, r * 3.2, cc, 0.5)
        c.drawCircle(px, py, r, fill(cc if on else "#5a4a3a"))
        n += 1; k += step

# ------------------------------------------------------------------ environments (world coords, 1080 wide)
def sky_night(c, x, y, w, h, t):
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), shp(lg(0, y, 0, y + h, ["#0b0f3a", "#2a1b6b", "#6a3cc0"], [0, 0.6, 1])))
    for i in range(40):
        sx, sy = x + hsh(i) * w, y + hsh(i + 50) * h * 0.7
        tw = 0.5 + 0.5 * math.sin(t * 3 + i)
        c.drawCircle(sx, sy, 1.5 + 2 * hsh(i + 9), fill("#ffffff", 0.4 + 0.5 * tw))

def city(c, x, y, w, h, t, seed=0):
    """Skyline silhouettes with lit windows; y = ground line."""
    for layer, (colr, sc, dark) in enumerate([("#2b2470", 0.7, 0.4), ("#1a1450", 1.0, 0.7)]):
        bx = x - 20
        i = 0
        while bx < x + w:
            bw = 60 + hsh(i + seed + layer * 33) * 90
            bh = (120 + hsh(i * 3 + seed + layer * 17) * 260) * sc
            c.drawRect(skia.Rect.MakeXYWH(bx, y - bh, bw - 6, bh), fill(colr))
            for wy in range(int(bh // 28) - 1):
                for wx in range(int(bw // 22) - 1):
                    if hsh(i * 91 + wy * 7 + wx * 13 + layer) > 0.62:
                        c.drawRect(skia.Rect.MakeXYWH(bx + 8 + wx * 22, y - bh + 14 + wy * 28, 10, 14), fill(PAL["yellow"], 0.75 * (1 - dark * 0.3)))
            bx += bw; i += 1

def bedroom(c, t, lamp=0.0, screen_glow=0.0, glow_xy=(560, 980), clock_txt="01:00", neon=0.0):
    """Night bedroom, world space 1080 x 1920. Bed along the bottom, window top-left, nightstand right."""
    c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2900), shp(lg(0, 0, 0, 1920, ["#1a1652", "#2c1f6e", "#3a2378"])))
    # wallpaper stripes
    for i in range(-12, 30):
        c.drawRect(skia.Rect.MakeXYWH(i * 90, -400, 40, 1900), fill("#ffffff", 0.025))
    # window
    wx, wy, ww, wh = 90, 260, 470, 560
    c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh))
    sky_night(c, wx, wy, ww, wh, t)
    c.drawCircle(wx + 340, wy + 130, 56, fill("#fff3c4")); glow(c, wx + 340, wy + 130, 160, "#fff3c4", 0.3)
    city(c, wx, wy + wh, ww, wh, t)
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), stroke("#0d0a2a", 26))
    c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, stroke("#0d0a2a", 14)); c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, stroke("#0d0a2a", 14))
    # moonlight beam on the floor / wall
    beam = P(); beam.moveTo(wx, wy + wh); beam.lineTo(wx + ww, wy + wh); beam.lineTo(wx + ww + 420, 1700); beam.lineTo(wx + 160, 1700); beam.close()
    c.drawPath(beam, shp(lg(0, wy + wh, 0, 1700, [("#9fb4ff", 0.16), ("#9fb4ff", 0.0)])))
    # poster
    c.save(); c.translate(780, 330); c.rotate(3)
    c.drawRect(skia.Rect.MakeXYWH(-120, -150, 240, 300), fill("#ff3b5c")); c.drawRect(skia.Rect.MakeXYWH(-120, -150, 240, 300), stroke(INK, 6))
    c.drawCircle(0, -20, 70, fill(PAL["yellow"])); star(c, 0, -20, 46, "#ff3b5c")
    text(c, "GAME", 0, 110, font("Montserrat-Black.ttf", 50), "#ffffff")
    c.restore()
    # shelf with toys
    c.drawRect(skia.Rect.MakeXYWH(640, 640, 380, 22), fill("#7a4a2a")); c.drawRect(skia.Rect.MakeXYWH(640, 640, 380, 22), stroke(INK, 5))
    for i, cc in enumerate(["#19d3c5", "#ffd23f", "#ff7bb0", "#6a3cc0"]):
        c.drawRect(skia.Rect.MakeXYWH(660 + i * 50, 640 - 80 - i * 6, 38, 80 + i * 6), fill(cc)); c.drawRect(skia.Rect.MakeXYWH(660 + i * 50, 640 - 80 - i * 6, 38, 80 + i * 6), stroke(INK, 4))
    c.drawCircle(940, 600, 38, fill("#ff8a2a")); c.drawCircle(940, 600, 38, stroke(INK, 5))
    # floor
    c.drawRect(skia.Rect.MakeXYWH(-600, 1500, 2280, 1000), shp(lg(0, 1500, 0, 1920, ["#4a2a5e", "#2a1640"])))
    c.drawRect(skia.Rect.MakeXYWH(-600, 1490, 2280, 16), fill("#1a0f30"))
    # nightstand + clock
    nx, ny = 830, 1120
    c.drawRect(skia.Rect.MakeXYWH(nx, ny, 240, 380), shp(lg(nx, 0, nx + 240, 0, ["#8a5634", "#6a3d22"])))
    c.drawRect(skia.Rect.MakeXYWH(nx, ny, 240, 380), stroke(INK, 6))
    c.drawRect(skia.Rect.MakeXYWH(nx + 20, ny + 60, 200, 120), stroke(INK, 4)); c.drawCircle(nx + 120, ny + 120, 10, fill(INK))
    c.drawRoundRect(skia.Rect.MakeXYWH(nx + 20, ny - 90, 170, 90), 18, 18, fill("#111322")); c.drawRoundRect(skia.Rect.MakeXYWH(nx + 20, ny - 90, 170, 90), 18, 18, stroke(INK, 5))
    glow(c, nx + 105, ny - 45, 120, PAL["red"], 0.25)
    text(c, clock_txt, nx + 105, ny - 24, font("Anton-Regular.ttf", 58), "#ff4d6a")
    # lamp
    c.drawRect(skia.Rect.MakeXYWH(nx + 196, ny - 150, 14, 150), fill("#d8d0c0"))
    lp = P(); lp.moveTo(nx + 150, ny - 150); lp.lineTo(nx + 256, ny - 150); lp.lineTo(nx + 236, ny - 240); lp.lineTo(nx + 170, ny - 240); lp.close()
    ofill(c, lp, fill("#ffd23f" if lamp > 0.5 else "#a08a5a"), 5)
    # bed
    bx, by = -80, 1120
    c.drawRoundRect(skia.Rect.MakeXYWH(bx - 40, by - 260, 70, 640), 20, 20, fill("#6a3d22")); c.drawRoundRect(skia.Rect.MakeXYWH(bx - 40, by - 260, 70, 640), 20, 20, stroke(INK, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(bx, by + 140, 900, 220), 30, 30, fill("#6a3d22")); c.drawRoundRect(skia.Rect.MakeXYWH(bx, by + 140, 900, 220), 30, 30, stroke(INK, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(bx + 20, by + 60, 870, 140), 40, 40, fill("#f0ecf8")); c.drawRoundRect(skia.Rect.MakeXYWH(bx + 20, by + 60, 870, 140), 40, 40, stroke(INK, 6))
    # neon (casino mode at the end)
    if neon > 0:
        bulbs_frame(c, 30, 160, 1020, 1380, t, 60, 11)
    # screen glow pools
    if screen_glow > 0:
        gx, gy = glow_xy
        glow(c, gx, gy, 700, "#3fe0ff", 0.33 * screen_glow)
        glow(c, gx, gy, 260, "#bff8ff", 0.25 * screen_glow)

def blanket(c, x, y, w, t, breathe=True):
    """Duvet over a lying body, drawn after the boy (covers his legs/torso). x,y = top-left of duvet edge."""
    b = 6 * math.sin(t * 2.2) if breathe else 0
    p = P(); p.moveTo(x, y + 40); p.cubicTo(x + w * 0.2, y - 30 - b, x + w * 0.5, y - 10 - b, x + w * 0.65, y + 10)
    p.cubicTo(x + w * 0.8, y + 30, x + w, y + 10, x + w + 20, y + 40); p.lineTo(x + w + 20, y + 330); p.lineTo(x - 10, y + 330); p.close()
    ofill(c, p, shp(lg(0, y - 30, 0, y + 330, ["#4f7dff", "#2a3fb0"])), 6)
    for i in range(5):
        c.drawCircle(x + 80 + i * w / 5, y + 150 + (i % 2) * 60, 22, fill("#ffd23f", 0.85))

def brain(c, x, y, r, t, mood="bored", glow_a=0.0):
    if glow_a > 0: glow(c, x, y, r * 2.2, PAL["yellow"], 0.45 * glow_a)
    p = P()
    lobes = 9
    for i in range(lobes + 1):
        an = math.pi + i / lobes * math.pi
        rr = r * (1.0 + 0.06 * math.sin(i * 2.3))
        px, py = x + math.cos(an) * rr, y + math.sin(an) * rr * 0.8
        if i == 0: p.moveTo(px, py)
        else:
            pan = math.pi + (i - 0.5) / lobes * math.pi
            p.quadTo(x + math.cos(pan) * rr * 1.18, y + math.sin(pan) * rr * 0.95, px, py)
    p.quadTo(x + r * 1.1, y + r * 0.6, x + r * 0.5, y + r * 0.62); p.quadTo(x, y + r * 0.8, x - r * 0.5, y + r * 0.62)
    p.quadTo(x - r * 1.1, y + r * 0.6, x - r, y); p.close()
    ofill(c, p, shp(rg(x - r * 0.3, y - r * 0.4, r * 1.6, ["#ffc0d8", "#ff7bb0", "#d94a8a"])), 8)
    for i in range(6):
        sx = x - r * 0.7 + i * r * 0.28
        pa = P(); pa.moveTo(sx, y - r * 0.55); pa.quadTo(sx + r * 0.25, y - r * 0.2, sx, y + r * 0.1); pa.quadTo(sx - r * 0.15, y + r * 0.3, sx + r * 0.1, y + r * 0.45)
        c.drawPath(pa, stroke("#b03a74", 7))
    c.drawLine(x, y - r * 0.75, x, y + r * 0.6, stroke("#b03a74", 8))
    # face
    ey = y - r * 0.05
    if mood == "bored":
        for ex in (x - r * 0.32, x + r * 0.32):
            c.drawCircle(ex, ey, r * 0.13, fill("#ffffff")); c.drawCircle(ex, ey, r * 0.13, stroke(INK, 5)); c.drawCircle(ex, ey + r * 0.04, r * 0.06, fill(INK))
            c.drawLine(ex - r * 0.15, ey - r * 0.04, ex + r * 0.15, ey - r * 0.04, stroke(INK, 7))
        c.drawLine(x - r * 0.15, y + r * 0.3, x + r * 0.15, y + r * 0.3, stroke(INK, 7))
    else:
        for ex in (x - r * 0.32, x + r * 0.32):
            heart(c, ex, ey, r * 0.15, PAL["red"]) if mood == "love" else star(c, ex, ey, r * 0.2, PAL["yellow"], rot=t * 3)
        pa = P(); pa.moveTo(x - r * 0.25, y + r * 0.22); pa.quadTo(x, y + r * 0.55, x + r * 0.25, y + r * 0.22); pa.close(); ofill(c, pa, fill("#7a1f2b"), 6)

def slot_machine(c, x, y, s, t, reels=("heart", "bubble", "cross"), spin=(0, 0, 0), lever=0.0, face=None):
    """x,y = bottom centre. spin[i] in [0,1]: 1 = spinning blur. lever 0..1 pulled."""
    c.save(); c.translate(x, y); c.scale(s, s)
    body = rrect(-300, -900, 600, 900, 60); ofill(c, body, shp(lg(-300, 0, 300, 0, ["#b0123a", "#ff3b5c", "#b0123a"])), 8)
    top = P(); top.moveTo(-300, -840); top.cubicTo(-300, -1080, 300, -1080, 300, -840); top.close(); ofill(c, top, shp(lg(0, -1060, 0, -840, ["#ffd23f", "#ff8a2a"])), 8)
    text(c, "JACKPOT", 0, -905, font("Montserrat-Black.ttf", 74), "#ffffff", outline=10, ocolor=INK)
    bulbs_frame(c, -270, -820, 540, 760, t, 54, 9)
    win = skia.Rect.MakeXYWH(-240, -760, 480, 300)
    c.drawRoundRect(win, 26, 26, fill("#fff9ea")); c.drawRoundRect(win, 26, 26, stroke(INK, 8))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(win, 26, 26), doAntiAlias=True)
    for i, kind in enumerate(reels):
        cx = -160 + i * 160
        sp = spin[i]
        off = (t * 2400 * sp) % 200 if sp > 0 else 0
        for k in (-1, 0, 1):
            cy = -610 + k * 200 + off
            kk = kind if (k == 0 and sp < 0.5) else ("heart", "bubble", "cross", "seven")[(int(t * 20 * sp) + k + i) % 4]
            a = 1.0 if sp < 0.5 else 0.6
            if kk == "heart": heart(c, cx, cy, 52, a=a)
            elif kk == "bubble": bubble(c, cx, cy, 60, a=a)
            elif kk == "cross": cross(c, cx, cy, 42, a=a)
            else: text(c, "7", cx, cy + 45, font("Montserrat-Black.ttf", 130), PAL["red"], a, outline=8, ocolor=INK)
        if i < 2: c.drawLine(cx + 80, -760, cx + 80, -460, stroke(INK, 5, 0.4))
    c.restore()
    if face:
        c.save(); c.translate(0, -300)
        for ex in (-110, 110):
            c.drawCircle(ex, 0, 50, fill("#ffffff")); c.drawCircle(ex, 0, 50, stroke(INK, 7)); c.drawCircle(ex + 10, 6, 22, fill(INK))
        if face == "cool":
            g = rrect(-190, -40, 380, 70, 30); ofill(c, g, fill("#111111"), 6)
            c.drawLine(-150, -20, -90, -20, stroke("#ffffff", 6, 0.6))
        pa = P(); pa.moveTo(-90, 110); pa.quadTo(0, 190, 90, 110); c.drawPath(pa, stroke(INK, 12))
        c.restore()
    else:
        c.drawRoundRect(skia.Rect.MakeXYWH(-200, -380, 400, 120), 20, 20, fill("#7a0c25")); c.drawRoundRect(skia.Rect.MakeXYWH(-200, -380, 400, 120), 20, 20, stroke(INK, 6))
        c.drawRoundRect(skia.Rect.MakeXYWH(-120, -200, 240, 60), 16, 16, fill("#2a0a14"))
    # lever
    an = -0.35 + lever * 1.9
    bx, by = 300, -620
    ex, ey = bx + 60 + math.sin(an) * 30, by - math.cos(an) * 300
    c.drawRect(skia.Rect.MakeXYWH(bx - 4, by - 30, 70, 90), fill("#9aa0b5")); c.drawRect(skia.Rect.MakeXYWH(bx - 4, by - 30, 70, 90), stroke(INK, 6))
    ex, ey = bx + 30 + math.sin(an) * 300, by + 10 - math.cos(an) * 300
    c.drawLine(bx + 30, by + 10, ex, ey, stroke(INK, 30)); c.drawLine(bx + 30, by + 10, ex, ey, stroke("#d8dce8", 20))
    c.drawCircle(ex, ey, 46, stroke(INK, 7)); c.drawCircle(ex, ey, 46, shp(rg(ex - 12, ey - 14, 50, ["#ff9aa8", "#ff3b5c", "#b0123a"])))
    c.restore()
    return (x + (ex) * s, y + (ey) * s)

def casino_bg(c, t, x0=-600, w=2280):
    c.drawRect(skia.Rect.MakeXYWH(x0, -400, w, 2900), shp(lg(0, 0, 0, 1920, ["#2a0a3e", "#5a1470", "#2a0a3e"])))
    for i in range(10):
        bx = x0 + 120 + i * 240
        c.drawRect(skia.Rect.MakeXYWH(bx, -400, 90, 2900), fill("#ffffff", 0.03))
    # spotlights
    for i, cc in enumerate([PAL["pink"], PAL["teal"], PAL["yellow"]]):
        an = math.sin(t * 0.9 + i * 2) * 0.35
        p = P(); sx = 200 + i * 340; p.moveTo(sx, -100); p.lineTo(sx + math.sin(an) * 900 - 220, 1900); p.lineTo(sx + math.sin(an) * 900 + 220, 1900); p.close()
        c.drawPath(p, shp(lg(0, -100, 0, 1900, [(cc, 0.22), (cc, 0.0)])))
    # floor carpet
    c.drawRect(skia.Rect.MakeXYWH(x0, 1500, w, 1000), shp(lg(0, 1500, 0, 1920, ["#7a0c25", "#3a0614"])))
    for i in range(-6, 26):
        star(c, i * 110 + 55, 1600 + (i % 2) * 120, 18, PAL["yellow"], 0.35)

def caption_box(c, s, x, y, size=64, color="#ffffff", bg=PAL["navy"], a=1.0, fname="Montserrat-Black.ttf"):
    f = font(fname, size); w = f.measureText(s)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 - 30, y - size * 0.95, w + 60, size * 1.35), 24, 24, fill(bg, 0.92 * a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 - 30, y - size * 0.95, w + 60, size * 1.35), 24, 24, stroke(INK, 6, a))
    text(c, s, x, y, f, color, a)

def vignette(c, a=0.5):
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), shp(rg(W / 2, H / 2, H * 0.75, [("#000000", 0), ("#000000", 0), ("#000000", a)], [0, 0.55, 1])))

# ------------------------------------------------------------------ props added for cz_002 (shop, price tags, anchor, watch, living room, street)
def shop_bg(c, t, x0=-600, w=2280):
    """Bright electronics shop: violet wall, shelves of boxes, ceiling lights, bunting, tiled floor."""
    c.drawRect(skia.Rect.MakeXYWH(x0, -400, w, 2000), shp(lg(0, 0, 0, 1500, ["#4a2fb8", "#7a4fe0", "#9a6cf0"])))
    for i in range(int(w / 120)):
        c.drawRect(skia.Rect.MakeXYWH(x0 + i * 120, -400, 50, 2000), fill("#ffffff", 0.03))
    # ceiling lights
    c.drawRect(skia.Rect.MakeXYWH(x0, -400, w, 460), fill("#2a1b6b"))
    for i in range(int(w / 300)):
        lx = x0 + 150 + i * 300
        glow(c, lx, 90, 260, "#fff3c4", 0.35)
        c.drawRoundRect(skia.Rect.MakeXYWH(lx - 110, 50, 220, 36), 14, 14, fill("#fff8dc")); c.drawRoundRect(skia.Rect.MakeXYWH(lx - 110, 50, 220, 36), 14, 14, stroke(INK, 5))
    # bunting
    cols = [PAL["red"], PAL["yellow"], PAL["teal"], PAL["pink"]]
    rope = P(); rope.moveTo(x0, 190); rope.quadTo(x0 + w / 2, 330, x0 + w, 190)
    c.drawPath(rope, stroke(INK, 5))
    for i in range(int(w / 70)):
        u = (i + 0.5) / (w / 70); bx = x0 + u * w; by = lerp(190, 190, u) + 140 * (1 - (2 * u - 1) ** 2) * 0.78 + 4
        sw = math.sin(t * 2 + i) * 4
        fl = P(); fl.moveTo(bx - 26, by); fl.lineTo(bx + 26, by); fl.lineTo(bx + sw, by + 70); fl.close()
        ofill(c, fl, fill(cols[i % 4]), 4)
    # shelves with boxes
    for sy in (520, 880, 1240):
        for i in range(int(w / 105)):
            bx = x0 + 10 + i * 105; bh = 90 + hsh(i * 3 + sy) * 120; bw = 80 + hsh(i + sy) * 12
            cc = [PAL["orange"], PAL["teal"], PAL["pink"], PAL["yellow"], "#e8e2f6", PAL["cyan"]][int(hsh(i + sy * 0.1) * 6)]
            c.drawRect(skia.Rect.MakeXYWH(bx, sy - bh, bw, bh), fill(cc, 0.85)); c.drawRect(skia.Rect.MakeXYWH(bx, sy - bh, bw, bh), stroke(INK, 4))
            c.drawRect(skia.Rect.MakeXYWH(bx + 10, sy - bh + 12, bw - 20, 14), fill("#ffffff", 0.7))
        c.drawRect(skia.Rect.MakeXYWH(x0, sy, w, 24), fill("#d8c9f5")); c.drawRect(skia.Rect.MakeXYWH(x0, sy, w, 24), stroke(INK, 5))
    # floor tiles
    c.drawRect(skia.Rect.MakeXYWH(x0, 1500, w, 700), shp(lg(0, 1500, 0, 1920, ["#f4f1fb", "#cfc6ea"])))
    for i in range(-4, int(w / 160) + 2):
        c.drawLine(x0 + i * 160, 1500, x0 + i * 160 + (i - 8) * 22, 2200, stroke("#b4a8dc", 4))
    for k in range(4):
        c.drawLine(x0, 1500 + k * k * 30 + k * 40, x0 + w, 1500 + k * k * 30 + k * 40, stroke("#b4a8dc", 4))
    c.drawRect(skia.Rect.MakeXYWH(x0, 1492, w, 14), fill(INK, 0.6))

def tv(c, x, y, w, h, screen=None, on=1.0, t=0.0):
    """TV centred at x,y with width w, height h (screen fn gets (c, sw, sh, on))."""
    c.save(); c.translate(x, y)
    # stand
    c.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.18, h / 2 - 6, w * 0.36, h * 0.12), 10, 10, fill("#2b2f45")); c.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.18, h / 2 - 6, w * 0.36, h * 0.12), 10, 10, stroke(INK, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.04, h / 2 - 16, w * 0.08, 30), 6, 6, fill("#2b2f45"))
    body = rrect(-w / 2, -h / 2, w, h, 22); ofill(c, body, fill("#14161f"), 8)
    sc = skia.Rect.MakeXYWH(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36)
    c.drawRect(sc, fill("#05060a"))
    if on > 0:
        c.save(); c.clipRect(sc)
        c.drawRect(sc, shp(lg(0, -h / 2, 0, h / 2, ["#3b4bff", "#19d3c5"]), on))
        c.translate(-w / 2 + 18, -h / 2 + 18)
        if screen: screen(c, w - 36, h - 36, on)
        c.restore()
        c.drawRect(sc, shp(lg(-w / 2, -h / 2, w / 2, h / 2, [("#ffffff", 0.18), ("#ffffff", 0.0)]), 1.0))
    c.restore()

def price_tag(c, x, y, s, label, sub=None, color=PAL["yellow"], rot=0.0, a=1.0, tcol=INK, strike=0.0, size=96):
    """Hanging price tag. strike 0..1 draws a red slash across the label."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawLine(0, -300, 0, -110, stroke(INK, 5, a))
    tag = P(); tag.moveTo(-250, -110); tag.lineTo(250, -110); tag.lineTo(250, 130); tag.lineTo(-250, 130); tag.close()
    tag = rrect(-250, -110, 500, 240, 30)
    ofill(c, tag, fill(color, a), 8, a=a)
    c.drawCircle(0, -80, 14, fill(INK, a))
    text(c, label, 0, 40, font("Montserrat-Black.ttf", size), tcol, a)
    if sub: text(c, sub, 0, 100, font("Montserrat-Bold.ttf", 34), tcol, 0.8 * a)
    if strike > 0:
        k = eout(strike)
        c.drawLine(-230, 90 - 150 * k * 0 + 40, -230 + 460 * k, 90 - 130 * k + 40 - 110 * 0, stroke(PAL["red"], 20, a))
        c.drawLine(-230, 100, -230 + 460 * k, 100 - 150 * k, stroke(PAL["red"], 16, a))
    c.restore()

def anchor(c, x, y, s, a=1.0, color="#cfd6ea"):
    c.save(); c.translate(x, y); c.scale(s, s)
    ring = circ(0, -250, 40)
    c.drawPath(ring, stroke(INK, 36, a)); c.drawPath(ring, stroke(color, 22, a))
    for wd, cc in ((36, INK), (22, color)):
        sh = P(); sh.moveTo(0, -210); sh.lineTo(0, 190); c.drawPath(sh, stroke(cc, wd, a))
        cb = P(); cb.moveTo(-90, -150); cb.lineTo(90, -150); c.drawPath(cb, stroke(cc, wd, a))
        arc = P(); arc.moveTo(-190, 40); arc.quadTo(-170, 220, 0, 200); arc.quadTo(170, 220, 190, 40); c.drawPath(arc, stroke(cc, wd, a))
    for sx in (-1, 1):
        tip = P(); tip.moveTo(sx * 190, 40); tip.lineTo(sx * 240, 90); tip.lineTo(sx * 150, 100); tip.close()
        ofill(c, tip, fill(color, a), 6, a=a)
    c.restore()

def watch(c, x, y, s, a=1.0, face="#fff8dc", band="#7a4a2a", gold=False, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sy in (-1, 1):
        c.drawRoundRect(skia.Rect.MakeXYWH(-50, sy * 120 - (60 if sy < 0 else 0) - (0 if sy < 0 else 0), 100, 120), 20, 20, fill(band, a))
        c.drawRoundRect(skia.Rect.MakeXYWH(-50, sy * 120 - (60 if sy < 0 else 0), 100, 120), 20, 20, stroke(INK, 6, a))
    c.drawCircle(0, 0, 100, fill("#ffd23f" if gold else "#c9cfdc", a)); c.drawCircle(0, 0, 100, stroke(INK, 8, a))
    c.drawCircle(0, 0, 76, fill(face, a)); c.drawCircle(0, 0, 76, stroke(INK, 4, a))
    for i in range(12):
        an = i / 12 * 6.283
        c.drawLine(math.sin(an) * 60, -math.cos(an) * 60, math.sin(an) * 70, -math.cos(an) * 70, stroke(INK, 4, a))
    c.drawLine(0, 0, 0, -44, stroke(INK, 7, a)); c.drawLine(0, 0, math.sin(t * 0.5 + 1) * 56, -math.cos(t * 0.5 + 1) * 56, stroke(PAL["red"], 4, a))
    c.restore()

def merchant(c, x, y, s=1.0, grin=1.0, t=0.0):
    """Sly shopkeeper: round head, top hat, coin eyes, wide grin, mustache."""
    c.save(); c.translate(x, y); c.scale(s, s)
    body = rrect(-170, 60, 340, 420, 80); ofill(c, body, fill("#2b1f6e"), 7)
    tie = P(); tie.moveTo(-30, 80); tie.lineTo(30, 80); tie.lineTo(20, 220); tie.lineTo(0, 250); tie.lineTo(-20, 220); tie.close(); ofill(c, tie, fill(PAL["red"]), 5)
    ofill(c, circ(0, -60, 150), fill("#f0c7a0"), 8)
    hat = rrect(-120, -330, 240, 190, 20); ofill(c, hat, fill("#1c1230"), 7)
    c.drawRect(skia.Rect.MakeXYWH(-120, -190, 240, 26), fill(PAL["red"]))
    brim = rrect(-190, -160, 380, 36, 16); ofill(c, brim, fill("#1c1230"), 7)
    for sx in (-1, 1):
        ex = sx * 56
        c.drawCircle(ex, -60, 38, fill("#ffffff")); c.drawCircle(ex, -60, 38, stroke(INK, 6))
        c.drawCircle(ex, -60, 26, fill(PAL["yellow"])); text(c, "K", ex, -49, font("Montserrat-Black.ttf", 34), INK, 1.0)
        lid = P(); lid.moveTo(ex - 44, -90); lid.lineTo(ex + 44, -78 if sx > 0 else -102); c.drawPath(lid, stroke(INK, 10))
    mus = P(); mus.moveTo(0, 8); mus.quadTo(-70, -10, -110, 30); mus.quadTo(-60, 30, 0, 24); mus.quadTo(60, 30, 110, 30); mus.quadTo(70, -10, 0, 8)
    ofill(c, mus, fill("#3a2214"), 5)
    g = P(); g.moveTo(-100, 50); g.quadTo(0, 50 + 90 * grin, 100, 50); g.close(); ofill(c, g, fill("#7a1230"), 6)
    for i in range(7): c.drawRect(skia.Rect.MakeXYWH(-90 + i * 26, 56, 20, 20 * grin), fill("#ffffff"))
    c.restore()

def livingroom(c, t, tv_glow=0.0, glow_xy=(540, 800)):
    c.drawRect(skia.Rect.MakeXYWH(-600, -400, 2280, 2000), shp(lg(0, 0, 0, 1500, ["#1f1a5e", "#3b2a8a", "#52349a"])))
    for i in range(-6, 22):
        c.drawRect(skia.Rect.MakeXYWH(i * 100, -400, 44, 1900), fill("#ffffff", 0.03))
    # window with night city
    wx, wy, ww, wh = 760, 160, 330, 420
    c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh)); sky_night(c, wx, wy, ww, wh, t); city(c, wx, wy + wh, ww, wh, t, seed=5); c.restore()
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), stroke("#0d0a2a", 22)); c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, stroke("#0d0a2a", 12))
    # plant
    c.drawRoundRect(skia.Rect.MakeXYWH(-30, 1230, 150, 260), 24, 24, fill("#e07a4a")); c.drawRoundRect(skia.Rect.MakeXYWH(-30, 1230, 150, 260), 24, 24, stroke(INK, 6))
    for i in range(7):
        an = -1.2 + i * 0.4; lf = P(); lf.moveTo(45, 1235); lf.quadTo(45 + math.sin(an) * 160 + math.sin(t * 1.5 + i) * 6, 1100 - abs(an) * 40, 45 + math.sin(an) * 230, 1000 + abs(an) * 80); lf.quadTo(45 + math.sin(an) * 100, 1150, 45, 1235)
        ofill(c, lf, fill(PAL["green"] if i % 2 else "#2fbf74"), 5)
    # floor + rug
    c.drawRect(skia.Rect.MakeXYWH(-600, 1490, 2280, 700), shp(lg(0, 1490, 0, 1920, ["#6a3d22", "#3a2012"])))
    c.drawOval(skia.Rect.MakeXYWH(120, 1560, 840, 220), fill(PAL["violet"], 0.8)); c.drawOval(skia.Rect.MakeXYWH(120, 1560, 840, 220), stroke(INK, 6))
    # sofa (back)
    sf = rrect(100, 1180, 880, 330, 60); ofill(c, sf, fill("#e0457a"), 8)
    for i in range(2):
        cu = rrect(130 + i * 420, 1230, 400, 230, 40); ofill(c, cu, fill("#f06a98"), 6)
    if tv_glow > 0:
        gx, gy = glow_xy
        glow(c, gx, gy, 900, "#6ff3ff", 0.28 * tv_glow); glow(c, gx, gy + 300, 500, "#bff8ff", 0.15 * tv_glow)

def street(c, t, x0=-600, w=2280):
    """Evening street with shop fronts (Kuba walks home)."""
    c.drawRect(skia.Rect.MakeXYWH(x0, -400, w, 1900), shp(lg(0, 0, 0, 1500, ["#2a1b6b", "#7a3c9a", "#ff8a6a"], [0, 0.7, 1])))
    for i in range(30): c.drawCircle(x0 + hsh(i) * w, 80 + hsh(i + 9) * 500, 2.5, fill("#ffffff", 0.6))
    city(c, x0, 0 + 1000, w, 1000, t, seed=3)
    # shop fronts
    for i in range(5):
        bx = x0 + i * 460 - 40
        c.drawRect(skia.Rect.MakeXYWH(bx, 760, 440, 740), shp(lg(0, 760, 0, 1500, [["#4a2fb8", "#c0392b", "#19a3a0", "#8a3fb8", "#d68a1c"][i % 5], "#1c1230"])))
        c.drawRect(skia.Rect.MakeXYWH(bx, 760, 440, 740), stroke(INK, 7))
        c.drawRect(skia.Rect.MakeXYWH(bx + 30, 1020, 380, 420), fill("#ffe9a8", 0.85)); c.drawRect(skia.Rect.MakeXYWH(bx + 30, 1020, 380, 420), stroke(INK, 6))
        glow(c, bx + 220, 1230, 260, "#fff3c4", 0.3)
        aw = P(); aw.moveTo(bx - 10, 900); aw.lineTo(bx + 450, 900); aw.lineTo(bx + 480, 1010); aw.lineTo(bx - 40, 1010); aw.close()
        ofill(c, aw, fill([PAL["red"], PAL["yellow"], PAL["teal"], PAL["pink"], PAL["orange"]][i % 5]), 6)
        text(c, ["SLEVA", "OBCHOD", "-50 %", "NOVINKA", "OTEVŘENO"][i], bx + 220, 975, font("Montserrat-Black.ttf", 52), "#ffffff", 1.0, outline=7, ocolor=INK)
    c.drawRect(skia.Rect.MakeXYWH(x0, 1500, w, 700), shp(lg(0, 1500, 0, 1920, ["#4a4560", "#2a2640"])))
    c.drawRect(skia.Rect.MakeXYWH(x0, 1490, w, 22), fill("#8a84a8")); c.drawRect(skia.Rect.MakeXYWH(x0, 1490, w, 22), stroke(INK, 5))
    for i in range(int(w / 260)): c.drawRect(skia.Rect.MakeXYWH(x0 + i * 260 + 40, 1740, 150, 22), fill("#ffffff", 0.35))
