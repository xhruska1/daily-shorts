"""Shared helpers for the daily shorts (both channels): voice prep, timings, captions, frame pipe, audio mix.
Pure Python + numpy + skia-python + ffmpeg, so it runs on a PC or in a cloud container without a GPU."""
import json, math, os, shutil, subprocess, wave
import numpy as np
import skia

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # C:/shorts
FONTS = os.path.join(ROOT, "assets", "fonts")
W, H, FPS, SR = 1080, 1920, 30, 48000


def ffmpeg_bin():
    for c in [os.environ.get("FFMPEG"), shutil.which("ffmpeg"),
              r"C:/ffmpeg/bin/ffmpeg.exe"]:
        if c and os.path.exists(c):
            return c
    try:  # pip install imageio-ffmpeg ships a static binary (works in cloud containers)
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    raise RuntimeError("ffmpeg not found (apt-get install ffmpeg, or pip install imageio-ffmpeg)")


FF = ffmpeg_bin()

# ------------------------------------------------------------------ math
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def ease(u):
    u = cl(u); return u * u * u * (u * (6 * u - 15) + 10)
def ss(a, b, x): return ease((x - a) / (b - a)) if b != a else float(x >= b)
def eout(u): u = cl(u); return 1 - (1 - u) ** 3
def hsh(n): x = math.sin(n * 127.1) * 43758.5453; return x - math.floor(x)

# ------------------------------------------------------------------ fonts / paints
_TF = {}
def tf(name):
    if name not in _TF:
        _TF[name] = skia.Typeface.MakeFromFile(os.path.join(FONTS, name))
    return _TF[name]
def font(name, size):
    f = skia.Font(tf(name), size); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); return f
def col(hexs, a=1.0):
    h = hexs.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * cl(a)))
def fill(c, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if blur > 0: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def stroke(c, w, a=1.0, blur=0.0, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Color=col(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join)
    if blur > 0: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def text(c, s, x, y, fnt, color="#ffffff", a=1.0, outline=0, ocolor="#000000", align="center", shadow=False):
    w = fnt.measureText(s)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    if shadow:
        c.drawString(s, x0 + 4, y + 6, fnt, fill("#000000", 0.45 * a, 6))
    if outline:
        p = stroke(ocolor, outline, a); p.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawString(s, x0, y, fnt, p)
    c.drawString(s, x0, y, fnt, fill(color, a))
    return w

# ------------------------------------------------------------------ voice
def load_audio(path, sr=SR):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def save_wav(path, x, sr=SR):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())

def prep_voice(mp3, words, out_wav, max_gap=0.28, keep=()):
    """Shorten pauses between words to max_gap (words in `keep` keep up to 0.5 s before them).
    words: [[text, start, end], ...]. Returns remapped words (same shape). Lead-in 0.15 s."""
    a = load_audio(mp3)
    segs, out, t = [], [], 0.15
    pieces = [np.zeros(int(0.15 * SR), np.float32)]
    prev_end = 0.0
    for i, (w, s, e) in enumerate(words):
        gap = s - prev_end
        lim = 0.5 if w.lower().strip(".,!?…") in keep else max_gap
        if i == 0:
            g0 = max(0.0, s - 0.02)
            pieces.append(a[int(g0 * SR):int(s * SR)]); t += s - g0
        elif gap > lim:
            # keep lim of silence: half after previous word, half before this one
            h = lim / 2
            pieces.append(a[int(prev_end * SR):int((prev_end + h) * SR)])
            pieces.append(a[int((s - h) * SR):int(s * SR)])
            t += lim
        else:
            pieces.append(a[int(prev_end * SR):int(s * SR)]); t += gap
        pieces.append(a[int(s * SR):int(e * SR)])
        out.append([w, round(t, 3), round(t + e - s, 3)])
        t += e - s
        prev_end = e
    pieces.append(a[int(prev_end * SR):int((prev_end + 0.4) * SR)])
    y = np.concatenate(pieces)
    # tiny fades at every splice are implicit (cuts fall in silence); normalise peak
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.9
    save_wav(out_wav, y)
    return out, len(y) / SR

class Words:
    def __init__(self, words): self.w = words
    def at(self, token, n=1):
        k = 0
        for w, s, e in self.w:
            if w.lower().strip(".,!?…\"'") == token.lower():
                k += 1
                if k == n: return s
        raise KeyError(f"{token}#{n}")
    def end(self, token, n=1):
        k = 0
        for w, s, e in self.w:
            if w.lower().strip(".,!?…\"'") == token.lower():
                k += 1
                if k == n: return e
        raise KeyError(f"{token}#{n}")

# ------------------------------------------------------------------ captions
def chunk_words(words, max_words=4):
    """2-5 word caption chunks, broken at punctuation."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        punct = w[0].rstrip()[-1:] in ".,!?…" or w[0].endswith("...")
        if (punct and len(cur) >= 2) or len(cur) >= max_words or (punct and w[0][-1:] in ".!?…"):
            chunks.append(cur); cur = []
    if cur:
        if chunks and len(cur) == 1: chunks[-1] += cur
        else: chunks.append(cur)
    return [(c, c[0][1], c[-1][2]) for c in chunks]

def draw_caption(c, chunks, t, keywords, y=1470, size=78, fname="Montserrat-ExtraBold.ttf", hl=("#ffd23f",), upper=False, maxw=960):
    """Pop-in chunk captions, white with black outline, keywords coloured (dict word->colour or set)."""
    cur = None
    for i, (ws, s, e) in enumerate(chunks):
        nxt = chunks[i + 1][1] if i + 1 < len(chunks) else e + 0.6
        if s - 0.05 <= t < min(nxt, e + 0.6):
            cur = (ws, s); break
    if not cur: return
    ws, s = cur
    k = cl((t - s + 0.05) / 0.12)
    sc = 0.86 + 0.14 * eout(k) + 0.04 * math.sin(k * math.pi)
    f = font(fname, size)
    toks = [(w[0].upper() if upper else w[0]) for w in ws]
    space = f.measureText(" ")
    widths = [f.measureText(x) for x in toks]
    # wrap into max 2 lines
    lines, line, lw = [], [], 0
    for tok, wd, wrd in zip(toks, widths, ws):
        if line and lw + space + wd > maxw:
            lines.append((line, lw)); line, lw = [], 0
        lw = lw + (space if line else 0) + wd; line.append((tok, wd, wrd))
    lines.append((line, lw))
    c.save(); c.translate(W / 2, y); c.scale(sc, sc)
    for li, (line, lw) in enumerate(lines):
        x = -lw / 2; yy = (li - (len(lines) - 1) / 2) * size * 1.12 + size * 0.36
        for tok, wd, wrd in line:
            key = wrd[0].lower().strip(".,!?…\"'")
            colr = keywords.get(key) if isinstance(keywords, dict) else (hl[0] if key in keywords else None)
            # active word slightly brighter: subtle, no karaoke bouncing
            text(c, tok, x, yy, f, colr or "#ffffff", 1.0, outline=size * 0.16, align="left", shadow=True)
            x += wd + space
    c.restore()

# ------------------------------------------------------------------ video pipe
class Pipe:
    def __init__(self, path, w=W, h=H, fps=FPS):
        self.p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                                   "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
                                  stdin=subprocess.PIPE)
    def write(self, surface):
        arr = surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        self.p.stdin.write(arr.tobytes())
    def close(self):
        self.p.stdin.close(); self.p.wait()

def mux(video, audio, out):
    subprocess.run([FF, "-v", "error", "-y", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)

def render(path, dur, draw, frames=None, scale=1.0):
    """draw(canvas, t) per frame. frames: optional list of frame numbers (stills mode -> jpgs)."""
    surf = skia.Surface(int(W * scale), int(H * scale))
    c = surf.getCanvas()
    if frames is not None:
        os.makedirs(path, exist_ok=True)
        for fi in frames:
            c.save(); c.scale(scale, scale); draw(c, fi / FPS); c.restore()
            surf.makeImageSnapshot().save(os.path.join(path, f"f{fi:05d}.png"), skia.kPNG)
        return
    n = int(math.ceil(dur * FPS))
    workers = int(os.environ.get("WORKERS", max(1, min(8, (os.cpu_count() or 2) - 1))))
    if workers <= 1:
        _render_range((path, draw, 0, n)); return
    import multiprocessing as mp
    step = math.ceil(n / workers)
    jobs = [(f"{path}.part{i:02d}.mp4", draw, i * step, min(n, (i + 1) * step)) for i in range(workers) if i * step < n]
    with mp.get_context("spawn").Pool(len(jobs)) as pool:
        pool.map(_render_range, jobs)
    lst = path + ".txt"
    with open(lst, "w") as f:
        for j in jobs: f.write(f"file '{os.path.abspath(j[0]).replace(os.sep, '/')}'\n")
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", path], check=True)
    for j in jobs: os.remove(j[0])
    os.remove(lst)

def _render_range(job):
    path, draw, a, b = job
    surf = skia.Surface(W, H); c = surf.getCanvas()
    pipe = Pipe(path)
    for fi in range(a, b):
        c.save(); draw(c, fi / FPS); c.restore()
        pipe.write(surf)
        if (fi - a) % 150 == 0: print(f"frame {fi} ({a}-{b})", flush=True)
    pipe.close()

# ------------------------------------------------------------------ audio synthesis
class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR); self.music = np.zeros(self.n); self.sfx = np.zeros(self.n); self.rng = np.random.default_rng(5)
    def add(self, buf, s, at):
        i = int(at * SR)
        if i >= self.n: return
        if i < 0: s = s[-i:]; i = 0
        j = min(self.n, i + len(s)); buf[i:j] += s[: j - i]
    @staticmethod
    def env(n, a=0.005, r=0.1):
        e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
    @staticmethod
    def lp(x, k=0.1):
        # one-pole low-pass (vectorised via lfilter-like recursion using scipy if present)
        try:
            from scipy.signal import lfilter
            return lfilter([k], [1, -(1 - k)], x)
        except Exception:
            y = np.zeros_like(x); acc = 0.0
            for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
            return y
    def tone(self, f, d, kind="sin", v=0.2, a=0.01, r=0.1):
        t = np.arange(int(d * SR)) / SR; ph = f * t
        w = {"sin": np.sin(2 * np.pi * ph), "saw": 2 * (ph % 1) - 1, "tri": 2 / np.pi * np.arcsin(np.sin(2 * np.pi * ph)), "sq": np.sign(np.sin(2 * np.pi * ph))}[kind]
        return w * v * self.env(len(t), a, min(r, d * 0.5))
    def noise(self, d, v=0.3, decay=4.0):
        n = int(d * SR); return self.rng.standard_normal(n) * v * np.exp(-np.linspace(0, decay, n))
    # ---- sfx
    def whoosh(self, at, d=0.5, v=0.3):
        x = self.lp(self.rng.standard_normal(int(d * SR)), 0.06); x = x / (np.abs(x).max() + 1e-9)
        self.add(self.sfx, x * v * np.sin(np.linspace(0, np.pi, len(x))) ** 2, at - d * 0.6)
    def thud(self, at, v=0.6, f0=110):
        n = int(0.25 * SR); self.add(self.sfx, np.sin(2 * np.pi * np.cumsum(np.linspace(f0, 35, n)) / SR) * np.exp(-np.linspace(0, 6, n)) * v, at)
        self.add(self.sfx, self.lp(self.noise(0.08, v * 0.5, 8), 0.3), at)
    def crack(self, at, v=0.45): self.add(self.sfx, self.lp(self.noise(0.18, v, 10), 0.7), at); self.thud(at, v * 0.6, 180)
    def tick(self, at, v=0.18):
        self.add(self.sfx, self.tone(2400, 0.03, "sin", v, 0.001, 0.025), at); self.add(self.sfx, self.lp(self.noise(0.02, v, 10), 0.5), at)
    def scratch(self, at, d=0.4, v=0.12):
        x = self.rng.standard_normal(int(d * SR)); m = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * np.arange(len(x)) / SR))
        self.add(self.sfx, (x - self.lp(x, 0.2)) * m * v * self.env(len(x), 0.02, 0.05), at)
    def click(self, at, v=0.5):
        self.add(self.sfx, self.tone(3200, 0.05, "sin", v * 0.6, 0.001, 0.04), at); self.add(self.sfx, self.lp(self.noise(0.04, v, 12), 0.6), at)
        self.add(self.sfx, self.tone(1600, 0.08, "sin", v * 0.4, 0.001, 0.07), at + 0.07)
    def riser(self, at, d=1.5, v=0.25):
        n = int(d * SR); tt = np.arange(n) / SR; f = 200 + 900 * (tt / d) ** 2
        x = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + self.lp(self.rng.standard_normal(n), 0.15) * 0.6) * (tt / d) ** 2 * v
        self.add(self.sfx, x, at - d)
    def boom(self, at, v=0.7):
        n = int(2.2 * SR); self.add(self.sfx, np.sin(2 * np.pi * np.cumsum(np.linspace(70, 28, n)) / SR) * np.exp(-np.linspace(0, 3.5, n)) * v, at)
        self.add(self.sfx, self.lp(self.noise(1.2, v * 0.3, 4), 0.05), at)
    def chime(self, at, notes=(76, 83, 88), v=0.14):
        for i, m in enumerate(notes): self.add(self.sfx, self.tone(440 * 2 ** ((m - 69) / 12), 1.4, "sin", v, 0.003, 1.2), at + i * 0.06)
    def pop(self, at, v=0.2): n = int(0.07 * SR); self.add(self.sfx, np.sin(2 * np.pi * np.cumsum(np.linspace(400, 900, n)) / SR) * np.linspace(1, 0, n) * v, at)
    def steps(self, at, n, gap=0.32, v=0.2):
        for i in range(n): self.add(self.sfx, self.lp(self.noise(0.06, v, 9), 0.25), at + i * gap)
    def notif(self, at, v=0.16):
        for i, m in enumerate((84, 91)): self.add(self.sfx, self.tone(440 * 2 ** ((m - 69) / 12), 0.18, "sin", v, 0.002, 0.15), at + i * 0.09)
    # ---- music beds
    def dark_pad(self, chords, bar=3.2, v=0.12, pulse=True):
        t, i = 0.0, 0
        while t < self.n / SR:
            ch = chords[i % len(chords)]
            for m in ch:
                f = 440 * 2 ** ((m - 69) / 12)
                x = self.lp(self.tone(f, bar + 0.6, "saw", v / len(ch), 0.8, 0.8) + self.tone(f * 1.005, bar + 0.6, "saw", v / len(ch), 0.8, 0.8), 0.02)
                self.add(self.music, x, t)
            if pulse:
                for b in range(4):
                    n = int(0.3 * SR); k = np.sin(2 * np.pi * np.cumsum(np.linspace(60, 40, n)) / SR) * np.exp(-np.linspace(0, 7, n)) * v * 1.6
                    self.add(self.music, k, t + b * bar / 4)
            t += bar; i += 1
    def bright_bed(self, chords, bpm=96, v=0.1):
        beat = 60 / bpm; t, i = 0.0, 0
        while t < self.n / SR:
            ch = chords[i % len(chords)]
            for b in range(4):
                for j, m in enumerate(ch):
                    self.add(self.music, self.lp(self.tone(440 * 2 ** ((m - 69) / 12), beat * 0.9, "tri", v / 3, 0.01, 0.3), 0.3), t + b * beat + j * 0.02)
                self.add(self.music, self.lp(self.tone(440 * 2 ** ((ch[0] - 12 - 69) / 12), beat * 0.8, "sin", v * 1.2, 0.01, 0.2), 0.2), t + b * beat)
                if b % 2 == 1: self.add(self.music, self.lp(self.noise(0.05, v * 0.4, 10), 0.6), t + b * beat)
            t += 4 * beat; i += 1
    def master(self, voice_wav, out_wav, music_db=-13.0, sfx_db=-4.0, gaps=()):
        v = load_audio(voice_wav); vb = np.zeros(self.n); vb[:min(self.n, len(v))] = v[:self.n]
        def rms(x): return np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) + 1e-9
        vr = rms(vb)
        m = self.music / rms(self.music) * vr * 10 ** (music_db / 20) if np.any(self.music) else self.music
        s = self.sfx / (np.abs(self.sfx).max() + 1e-9) * 10 ** (sfx_db / 20) * np.abs(vb).max() if np.any(self.sfx) else self.sfx
        lev = np.convolve(np.abs(vb), np.ones(4800) / 4800, mode="same"); duck = 1 - 0.45 * np.clip(lev / (lev.max() * 0.3 + 1e-9), 0, 1)
        g = np.ones(self.n)
        for a, b in gaps:  # musical silence windows (before reveals)
            i, j = int(a * SR), int(b * SR); g[i:j] = 0.05
        g = np.convolve(g, np.ones(2400) / 2400, mode="same")
        mix = vb + m * duck * g + s
        fade = np.ones(self.n); fade[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR)); mix *= fade
        mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
        save_wav(out_wav, mix)
