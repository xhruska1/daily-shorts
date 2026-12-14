"""EN channel look: minimalist white stick figures on a dark textured background, meaningful colour accents,
split-screen horizontal bands with condensed headings. All drawing in skia (vector, anti-aliased)."""
import math
import numpy as np
import skia
from common import W, H, cl, lerp, ease, ss, eout, hsh, fill, stroke, font, text, col

BG = "#0d0d10"
ACC = {"anger": "#e63946", "obsession": "#b5179e", "motivation": "#ff8c1a", "discipline": "#ffd23f", "success": "#7fd3ff", "gold": "#f6c453", "fear": "#8d99ae"}
INKC = "#0a0a0c"

# ------------------------------------------------------------------ background
_NOISE = None
def noise_img():
    global _NOISE
    if _NOISE is None:
        rng = np.random.default_rng(1)
        n = rng.normal(0, 1, (480, 270))
        from scipy.ndimage import gaussian_filter, zoom
        n = gaussian_filter(n, 1.2) * 0.6 + gaussian_filter(rng.normal(0, 1, (480, 270)), 6) * 2.0
        n = (n - n.min()) / (n.max() - n.min())
        a = np.zeros((480, 270, 4), np.uint8); a[..., :3] = 255; a[..., 3] = (n * 26).astype(np.uint8)
        _NOISE = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    return _NOISE

_BGC = {}
def _bg_layer(w, h, base):
    """Base colour + film-grain noise + vignette, rendered once per size (big speed-up)."""
    key = (int(w), int(h), base)
    if key not in _BGC:
        sf = skia.Surface(int(w), int(h)); cc = sf.getCanvas()
        cc.drawRect(skia.Rect.MakeWH(w, h), fill(base))
        cc.drawImageRect(noise_img(), skia.Rect.MakeWH(w, h), skia.SamplingOptions(skia.FilterMode.kLinear))
        sh = skia.GradientShader.MakeRadial((w / 2, h / 2), max(w, h) * 0.75, [col("#000000", 0), col("#000000", 0.55)], [0.55, 1.0])
        cc.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=sh))
        _BGC[key] = sf.makeImageSnapshot()
    return _BGC[key]

def background(c, rect, glow=None, glow_col="#ffffff", glow_a=0.12, base=BG):
    x, y, w, h = rect
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.drawImage(_bg_layer(w, h, base), x, y)
    if glow:
        gx, gy, gr = glow
        sh = skia.GradientShader.MakeRadial((gx, gy), gr, [col(glow_col, glow_a), col(glow_col, 0)])
        c.drawCircle(gx, gy, gr, skia.Paint(Shader=sh))
    c.restore()

def floor(c, x0, x1, y, a=0.35, color="#ffffff"):
    sh = skia.GradientShader.MakeLinear([(x0, y), (x1, y)], [col(color, 0), col(color, a), col(color, a), col(color, 0)], [0, 0.2, 0.8, 1])
    c.drawLine(x0, y, x1, y, skia.Paint(AntiAlias=True, Shader=sh, StrokeWidth=3, Style=skia.Paint.kStroke_Style))

# ------------------------------------------------------------------ stick figure
BASE = dict(lean=0.0, hy=0.0, head=0.0, ls=0.15, le=0.15, rs=-0.15, re=0.15, lh=0.08, lk=0.0, rh=-0.08, rk=0.0)

def pose(**kw):
    p = dict(BASE); p.update(kw); return p

def mixp(a, b, k):
    return {key: lerp(a[key], b[key], k) for key in BASE}

def walk(ph, amp=1.0):
    s = math.sin(ph * 2 * math.pi)
    return pose(lean=0.06 * amp, hy=-abs(math.cos(ph * 2 * math.pi)) * 0.015 * amp, lh=0.45 * s * amp, rh=-0.45 * s * amp,
                lk=max(0, -s) * 0.6 * amp, rk=max(0, s) * 0.6 * amp, ls=-0.4 * s * amp, rs=0.4 * s * amp, le=0.3, re=0.3)

def run(ph):
    s = math.sin(ph * 2 * math.pi)
    return pose(lean=0.32, hy=-abs(math.cos(ph * 2 * math.pi)) * 0.04, lh=0.85 * s, rh=-0.85 * s, lk=0.4 + max(0, -s) * 1.3, rk=0.4 + max(0, s) * 1.3,
                ls=-0.9 * s, rs=0.9 * s, le=1.5, re=1.5)

def sit():
    return pose(hy=-0.44, lh=1.45, rh=1.35, lk=1.5, rk=1.45, lean=-0.05, ls=0.5, le=0.9, rs=0.6, re=0.9)

def figure(c, x, y, Hh, p, face="normal", f=1, color="#ffffff", a=1.0, glow=0.25, veins=False, brow=0.0, mouth="flat", look=0.0, reach=None, reach_back=None):
    """x,y = feet on floor; Hh = full height; f = facing (+1 right, -1 left)."""
    sw = Hh * 0.045
    thigh, shin, uarm, farm, torso = 0.25 * Hh, 0.24 * Hh, 0.17 * Hh, 0.16 * Hh, 0.29 * Hh
    hr = 0.1 * Hh
    hip = (x, y - (thigh + shin) - p["hy"] * -Hh * -1)  # hy negative = lower
    hip = (x, y - (thigh + shin) + (-p["hy"]) * Hh)
    def limb(o, ang, ln):
        return (o[0] + f * math.sin(ang) * ln, o[1] + math.cos(ang) * ln)
    neck = (hip[0] + f * math.sin(p["lean"]) * torso, hip[1] - math.cos(p["lean"]) * torso)
    hang = p["lean"] + p["head"]
    hc = (neck[0] + f * math.sin(hang) * (hr * 1.15), neck[1] - math.cos(hang) * (hr * 1.15))
    sho = (lerp(hip[0], neck[0], 0.88), lerp(hip[1], neck[1], 0.88))
    paths = []
    for side in ("l", "r"):
        k1 = limb(hip, p[side + "h"], thigh); ft = limb(k1, p[side + "h"] - p[side + "k"], shin)
        e1 = limb(sho, p[side + "s"] + p["lean"], uarm); hd = limb(e1, p[side + "s"] + p["lean"] + p[side + "e"], farm)
        paths.append((side, [hip, k1, ft], [sho, e1, hd]))
    for side, tgt in (("r", reach), ("l", reach_back)):
        if tgt is None: continue
        dx, dy = tgt[0] - sho[0], tgt[1] - sho[1]; d = max(1e-3, min(math.hypot(dx, dy), uarm + farm - 1e-3))
        ang = math.atan2(dx, dy)  # screen angle from straight down
        al = math.acos(cl((uarm ** 2 + d ** 2 - farm ** 2) / (2 * uarm * d), -1, 1))
        a1 = ang + al * (-f)  # elbow bends downward/outward
        e1 = (sho[0] + math.sin(a1) * uarm, sho[1] + math.cos(a1) * uarm)
        hd = (sho[0] + math.sin(ang) * d, sho[1] + math.cos(ang) * d)
        i = 1 if side == "r" else 0
        paths[i] = (side, paths[i][1], [sho, e1, hd])
    def draw(paint_fn, wmul=1.0, back_dim=True):
        for side, leg, arm in paths:
            shade = 0.72 if (side == "l" and back_dim) else 1.0
            for pts in (leg, arm):
                pa = skia.Path(); pa.moveTo(*pts[0]); pa.lineTo(*pts[1]); pa.lineTo(*pts[2])
                c.drawPath(pa, paint_fn(sw * wmul, shade))
        tp = skia.Path(); tp.moveTo(*hip); tp.lineTo(*neck)
        c.drawPath(tp, paint_fn(sw * 1.25 * wmul, 1.0))
    if glow > 0:
        draw(lambda w, s: stroke(color, w * 2.2, glow * 0.5 * a, blur=Hh * 0.03), 1.0, False)
        c.drawCircle(hc[0], hc[1], hr * 1.25, fill(color, glow * 0.4 * a, blur=Hh * 0.04))
    def cpaint(w, s):
        cc = skia.Color4f(col(color)); r = skia.Color4f(cc.fR * s, cc.fG * s, cc.fB * s, a)
        return skia.Paint(AntiAlias=True, Color4f=r, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    draw(cpaint)
    c.drawCircle(hc[0], hc[1], hr, fill(color, a))
    # face
    ex = f * hr * (0.28 + 0.12 * look); ey = -hr * 0.05
    eyes = [(hc[0] + ex - hr * 0.26, hc[1] + ey), (hc[0] + ex + hr * 0.26, hc[1] + ey)]
    ink = fill(INKC, a)
    for (exx, eyy) in eyes:
        if face == "closed":
            c.drawLine(exx - hr * 0.11, eyy, exx + hr * 0.11, eyy, stroke(INKC, hr * 0.09, a))
        elif face == "tired":
            c.drawCircle(exx, eyy + hr * 0.05, hr * 0.085, ink)
            c.drawLine(exx - hr * 0.14, eyy - hr * 0.02, exx + hr * 0.14, eyy - hr * 0.02, stroke(INKC, hr * 0.08, a))
        elif face == "wide":
            c.drawCircle(exx, eyy, hr * 0.16, fill("#ffffff", a)); c.drawCircle(exx, eyy, hr * 0.16, stroke(INKC, hr * 0.05, a))
            c.drawCircle(exx + f * hr * 0.03, eyy, hr * 0.075, ink)
            if veins:
                for v in range(3):
                    an = v * 2.1 + 0.4
                    c.drawLine(exx + math.cos(an) * hr * 0.08, eyy + math.sin(an) * hr * 0.08, exx + math.cos(an) * hr * 0.15, eyy + math.sin(an) * hr * 0.15, stroke("#e63946", hr * 0.025, a))
        else:
            c.drawCircle(exx, eyy, hr * 0.1, ink)
    if brow:
        for i, (exx, eyy) in enumerate(eyes):
            inner = (i == 1) if f > 0 else (i == 0)
            dy = brow * hr * 0.12
            x0, x1 = exx - hr * 0.15, exx + hr * 0.15
            y0, y1 = (eyy - hr * 0.24 + (dy if not inner else -dy) * (1 if i == 0 else 1)), eyy - hr * 0.24
            if (i == 0) == (f > 0):
                c.drawLine(x0, eyy - hr * 0.24 - dy, x1, eyy - hr * 0.24 + dy, stroke(INKC, hr * 0.07, a))
            else:
                c.drawLine(x0, eyy - hr * 0.24 + dy, x1, eyy - hr * 0.24 - dy, stroke(INKC, hr * 0.07, a))
    mx, my = hc[0] + f * hr * 0.3, hc[1] + hr * 0.42
    if mouth == "flat":
        c.drawLine(mx - hr * 0.13, my, mx + hr * 0.13, my, stroke(INKC, hr * 0.07, a))
    elif mouth == "frown":
        pa = skia.Path(); pa.moveTo(mx - hr * 0.16, my + hr * 0.05); pa.quadTo(mx, my - hr * 0.08, mx + hr * 0.16, my + hr * 0.05); c.drawPath(pa, stroke(INKC, hr * 0.07, a))
    elif mouth == "smile":
        pa = skia.Path(); pa.moveTo(mx - hr * 0.17, my - hr * 0.04); pa.quadTo(mx, my + hr * 0.14, mx + hr * 0.17, my - hr * 0.04); c.drawPath(pa, stroke(INKC, hr * 0.07, a))
    elif mouth == "open":
        c.drawOval(skia.Rect.MakeXYWH(mx - hr * 0.1, my - hr * 0.08, hr * 0.2, hr * 0.2), ink)
    elif mouth == "shout":
        c.drawOval(skia.Rect.MakeXYWH(mx - hr * 0.14, my - hr * 0.12, hr * 0.28, hr * 0.24), ink)
    return dict(hip=hip, neck=neck, head=hc, hands=[paths[0][2][2], paths[1][2][2]], feet=[paths[0][1][2], paths[1][1][2]], hr=hr)

# ------------------------------------------------------------------ props
def door(c, x, y, w, h, open_k=0.0, light=0.4, light_col="#f6c453", scratch=0.0, shake=0.0):
    """x = left edge, y = floor. Light leaks through gaps and keyhole; open_k swings it open (perspective squash)."""
    dx = shake
    # light behind
    if light > 0:
        gcx, gcy, gr = x + dx + w / 2, y - h / 2, h * 0.75
        c.drawCircle(gcx, gcy, gr, skia.Paint(Shader=skia.GradientShader.MakeRadial((gcx, gcy), gr, [col(light_col, 0.5 * light * (0.4 + open_k)), col(light_col, 0.2 * light * (0.4 + open_k)), col(light_col, 0)], [0, 0.55, 1])))
        c.drawRect(skia.Rect.MakeXYWH(x + dx, y - h, w, h), fill(light_col, 0.25 + 0.75 * open_k))
    # frame
    c.drawRect(skia.Rect.MakeXYWH(x + dx - w * 0.07, y - h - w * 0.07, w * 1.14, h + w * 0.07), stroke("#5c5c66", w * 0.05))
    pw = w * (1 - open_k * 0.85)
    c.drawRect(skia.Rect.MakeXYWH(x + dx, y - h, pw, h), fill("#1b1b22"))
    c.drawRect(skia.Rect.MakeXYWH(x + dx, y - h, pw, h), stroke("#3a3a46", w * 0.025))
    if open_k < 0.5:
        for i in range(2):
            c.drawRect(skia.Rect.MakeXYWH(x + dx + pw * 0.14, y - h + h * (0.08 + i * 0.47), pw * 0.72, h * 0.38), stroke("#2c2c36", w * 0.02))
        # lock + keyhole glow
        lx, ly = x + dx + pw * 0.8, y - h * 0.47
        c.drawCircle(lx, ly, w * 0.11, fill("#4a4a55")); c.drawCircle(lx, ly, w * 0.11, stroke("#77778a", w * 0.015))
        c.drawCircle(lx, ly - w * 0.02, w * 0.03, fill(light_col, 0.6 + 0.4 * light))
        c.drawRect(skia.Rect.MakeXYWH(lx - w * 0.015, ly - w * 0.02, w * 0.03, w * 0.07), fill(light_col, 0.6 + 0.4 * light))
        c.drawCircle(lx, ly, w * 0.2, fill(light_col, 0.25 * light, blur=w * 0.08))
        if scratch > 0:
            for i in range(int(scratch * 14)):
                an = hsh(i) * 6.28; r0 = w * 0.06 + hsh(i + 3) * w * 0.05
                c.drawLine(lx + math.cos(an) * r0, ly + math.sin(an) * r0, lx + math.cos(an + 0.3) * (r0 + w * 0.04), ly + math.sin(an + 0.3) * (r0 + w * 0.04), stroke("#c9c9d6", w * 0.008, 0.8))
        return (lx, ly)
    return (x + dx + w * 0.5, y - h * 0.5)

def burst(c, x, y, r, k, color="#ffffff", n=10, a=1.0):
    if k <= 0 or k >= 1: return
    for i in range(n):
        an = i / n * 6.283 + 0.3
        r0, r1 = r * (0.3 + 0.7 * eout(k)), r * (0.55 + 0.9 * eout(k))
        c.drawLine(x + math.cos(an) * r0, y + math.sin(an) * r0, x + math.cos(an) * r1, y + math.sin(an) * r1, stroke(color, r * 0.07 * (1 - k) + 1, a * (1 - k)))

def particles(c, x, y, w, h, t, color, n=30, a=0.8, speed=0.25, size=4, seed=0):
    for i in range(n):
        u = (hsh(i + seed) + t * speed * (0.5 + hsh(i * 7 + seed))) % 1
        px = x + hsh(i * 3 + seed) * w + math.sin(t * 1.3 + i) * 6
        py = y + h - u * h
        c.drawCircle(px, py, size * (0.5 + hsh(i * 5 + seed)), fill(color, a * math.sin(u * math.pi), blur=size * 0.6))

def sweat(c, hd, hr, t, a=1.0):
    for i in range(3):
        u = (t * 1.6 + i / 3) % 1
        sx = hd[0] + (i - 1) * hr * 0.9; sy = hd[1] - hr * 0.6 + u * hr * 2.4
        pa = skia.Path(); pa.moveTo(sx, sy - hr * 0.22); pa.quadTo(sx + hr * 0.14, sy, sx, sy + hr * 0.08); pa.quadTo(sx - hr * 0.14, sy, sx, sy - hr * 0.22)
        c.drawPath(pa, fill("#7fd3ff", a * (1 - u)))

def speedlines(c, x0, x1, y0, y1, t, color="#ffffff", a=0.5, n=8):
    for i in range(n):
        yy = lerp(y0, y1, hsh(i))
        off = (t * 3 + hsh(i * 9)) % 1
        L = (x1 - x0) * (0.3 + 0.4 * hsh(i * 4))
        xa = lerp(x1, x0 - L, off)
        c.drawLine(xa, yy, xa + L * 0.6, yy, stroke(color, 3, a * math.sin(off * math.pi)))

def sun_moon(c, cx, cy, R, ph, r=24):
    """ph in [0,1): sun arcs over the first half, moon the second."""
    an = math.pi * (1 - (ph % 0.5) * 2)
    px, py = cx + math.cos(an) * R, cy - math.sin(an) * R
    if ph % 1 < 0.5:
        c.drawCircle(px, py, r * 1.8, fill("#ffd23f", 0.3, blur=r)); c.drawCircle(px, py, r, fill("#ffd23f"))
    else:
        c.drawCircle(px, py, r, fill("#dfe6ff")); c.drawCircle(px + r * 0.45, py - r * 0.2, r * 0.85, fill(BG))

def heading(c, s, x, y, color, size=64, a=1.0, align="left"):
    text(c, s, x, y, font("Anton-Regular.ttf", size), color, a, outline=0, align=align, shadow=True)

def band_frame(c, rect, color, a):
    x, y, w, h = rect
    c.drawRect(skia.Rect.MakeXYWH(x + 2, y + 2, w - 4, h - 4), stroke(color, 3, 0.55 * a))

# ------------------------------------------------------------------ props added for en_002 (eyes, spotlight cone, shirt)
def eye(c, x, y, r, look=0.0, a=1.0, color="#f6f1e0", pupil="#0a0a0c", lid=0.0):
    """Almond-shaped eye, width 2r. look -1..1 moves the pupil; lid 0..1 closes it."""
    h = r * 0.62 * (1 - 0.8 * lid)
    pa = skia.Path(); pa.moveTo(x - r, y); pa.quadTo(x, y - h * 1.7, x + r, y); pa.quadTo(x, y + h * 1.7, x - r, y); pa.close()
    c.drawPath(pa, fill(color, a))
    c.save(); c.clipPath(pa, doAntiAlias=True)
    c.drawCircle(x + look * r * 0.45, y, h * 0.95, fill("#c58a1c", a)); c.drawCircle(x + look * r * 0.45, y, h * 0.5, fill(pupil, a))
    c.restore()
    c.drawPath(pa, stroke("#000000", max(2, r * 0.08), 0.7 * a))

def cone(c, x, ytop, ybase, wtop, wbase, a=1.0, color="#fff3c4"):
    """Spotlight cone from (x, ytop) widening to the floor."""
    if a <= 0: return
    p = skia.Path(); p.moveTo(x - wtop / 2, ytop); p.lineTo(x + wtop / 2, ytop); p.lineTo(x + wbase / 2, ybase); p.lineTo(x - wbase / 2, ybase); p.close()
    c0 = skia.Color4f(col(color)); 
    sh = skia.GradientShader.MakeLinear([(0, ytop), (0, ybase)], [skia.Color4f(c0.fR, c0.fG, c0.fB, 0.5 * a), skia.Color4f(c0.fR, c0.fG, c0.fB, 0.12 * a)])
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))
    c.drawOval(skia.Rect.MakeXYWH(x - wbase / 2, ybase - wbase * 0.07, wbase, wbase * 0.14), fill(color, 0.22 * a))

def shirt(c, f, color="#e63946", a=1.0):
    """Silly T-shirt patch on a figure (uses figure()'s returned hip/neck)."""
    hx, hy = f["hip"]; nx, ny = f["neck"]; hr = f["hr"]
    w = hr * 0.95
    p = skia.Path(); p.moveTo(hx - w, hy); p.lineTo(hx + w, hy); p.lineTo(nx + w * 1.05, ny + hr * 0.1); p.lineTo(nx - w * 1.05, ny + hr * 0.1); p.close()
    c.drawPath(p, fill(color, a))
    mx, my = (hx + nx) / 2, (hy + ny) / 2
    c.drawCircle(mx, my, hr * 0.42, fill("#ffd23f", a)); c.drawCircle(mx - hr * 0.14, my - hr * 0.08, hr * 0.06, fill(INKC, a)); c.drawCircle(mx + hr * 0.14, my - hr * 0.08, hr * 0.06, fill(INKC, a))
    sm = skia.Path(); sm.moveTo(mx - hr * 0.2, my + hr * 0.1); sm.quadTo(mx, my + hr * 0.32, mx + hr * 0.2, my + hr * 0.1); c.drawPath(sm, stroke(INKC, hr * 0.06, a))
