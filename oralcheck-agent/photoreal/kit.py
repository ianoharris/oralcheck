"""Shared kit for the photoreal reels: voice, word-synced captions, real sound effects, camera moves, and the "tap the link"
ending. A reel supplies its lines, a scene(key, t, L) that returns a 1080x1920 picture, and a sound(put, S, D) that places
effects. See white_tongue.py. Sounds are public domain (CC0), Sunset Editorial / USC Cinema on archive.org, kept in
~/oralcheck-sfx, not in this repo.
"""
import difflib, functools, os, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); O = H / "out"
import align, oralcheck_agent as A
FPS, W, HT, SR = 30, 1080, 1920, 48000
TEAL, INK = (111, 214, 214), (250, 247, 240)
SFX = pathlib.Path(os.environ.get("ORALCHECK_SFX", pathlib.Path.home() / "oralcheck-sfx"))
SERIF = lambda s: ImageFont.truetype(str(H.parent / "fonts/DMSerifDisplay-Regular.ttf"), s)
SANS = lambda s: ImageFont.truetype(str(H.parent / "fonts/SourceSans3-Regular.ttf"), s)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def still(n, k=1.5): return Image.open(O / f"{n}.png").convert("RGB").resize((int(W * k), int(HT * k)), Image.LANCZOS)
def cam(im, z, fx=.5, fy=.5):
    w, h = im.width / z, im.height / z; x = min(max(fx * im.width - w / 2, 0), im.width - w); y = min(max(fy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, HT), Image.BICUBIC, box=(x, y, x + w, y + h))
def clip(name, skip=0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(skip), "-i", str(O / name), "-vf", f"fps={FPS},scale={W}:{HT}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, HT, W, 3)
def fr(V, t): return Image.fromarray(V[min(max(int(t * FPS), 0), len(V) - 1)])

# ---- sound: slices of real recordings (file part, start, end) ----
CUTS = {"dive": ("Scifi swish", 3.4, 6.0), "dive2": ("Scifi swish", 23.5, 27.5), "deep": ("Scifi swish", 0.6, 2.1), "bigdive": ("Scifi swish", 28.9, 32.8), "air": ("Scifi swish", 12.3, 14.7),
        "swish": ("Processed swishes", 5.5, 5.95), "swish2": ("Processed swishes", 7.8, 8.25), "sweep": ("Processed swishes", 16.9, 18.1), "rise": ("Processed swishes", 10.9, 14.6), "flick": ("Processed swishes", 18.2, 18.8),
        "wet": ("Slow river", 2.4, 4.0), "wet2": ("Slow river", 6.2, 7.7), "wet3": ("Slow river", 4.2, 5.2), "drop": ("Slow river", 0.05, 0.32), "stream": ("Mountain stream", 3.0, 8.0), "under": ("Swimming", 1.6, 5.6), "gush": ("Oil well", 1.0, 5.0),
        "scrape": ("Sliding metal", 5.9, 7.1), "scrape2": ("Sliding metal", 15.8, 16.95), "can": ("Opening a can", 12.25, 12.55), "cork": ("Cork", 0, .5)}
def _filt(y, lo, hi):
    X = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(y)).astype(np.float32)
@functools.lru_cache(None)
def sfx(name, d=None, speed=1.0, lo=0, hi=0):
    part, a, b = CUTS[name]; p = next(p for p in SFX.glob("*/*.wav") if part in p.name)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).copy()
    if speed != 1: y = np.interp(np.arange(0, len(y) - 1, speed), np.arange(len(y)), y).astype(np.float32)      # lower = slower and deeper
    if lo or hi: y = _filt(y, lo, hi)
    if d: y = y[: int(d * SR)]
    n = min(int(.03 * SR), len(y) // 4); y[:n] *= np.linspace(0, 1, n); m = min(int(.18 * SR), len(y) // 2); y[-m:] *= np.linspace(1, 0, m) ** 2
    return y / max(np.abs(y).max(), 1e-6)
def tone(f, d, decay): t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * decay)).astype(np.float32)

# ---- the ending: our page, a tap on the link, the site, a tap on the button ----
@functools.lru_cache(None)
def _ui(n): return Image.open(O / f"ui_{n}.png").convert("RGB").resize((780, 1688), Image.LANCZOS)
def _tap(im, x, y, t):
    """A press dot and a ring, no hand."""
    if t < -.3 or t > .5: return im
    lay = Image.new("RGBA", im.size); d = ImageDraw.Draw(lay)
    r = 44 - 10 * ease((t + .1) / .1) if t < 0 else 34; al = int(190 * (ease((t + .3) / .2) if t < 0 else 1 - ease(t / .3))); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, al))
    if t > 0: q = 34 + 130 * ease(t / .45); d.ellipse((x - q, y - q, x + q, y + q), outline=(*TEAL, int(230 * (1 - t / .5))), width=7)
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
def phone(bg, t, tap1, tap2, end):
    """bg darkened, the phone rises, link tapped at tap1, button tapped at tap2, screener shows until end."""
    s = _ui("profile").copy(); d = ImageDraw.Draw(s, "RGBA")
    if t > .45: d.rounded_rectangle((24, 578, 560, 668), 24, outline=(*TEAL, int(255 * ease((t - .45) / .25))), width=6)
    s = _tap(s, 290, 623, t - tap1); a = ease((t - tap1 - .16) / .30)
    if a > 0:
        n = _tap(_ui("home").copy(), 212, 1119, t - tap2); s = s.copy(); s.paste(n, (int(780 * (1 - a)), 0))
    b = ease((t - tap2 - .16) / .30)
    if b > 0: s = s.copy(); s.paste(_ui("screener"), (int(780 * (1 - b)), 0))
    z = .93 + .03 * ease(t / end); w, h = int(780 * z), int(1688 * z); s = s.resize((w, h), Image.BICUBIC); m = Image.new("L", (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), int(108 * z * 1.1), fill=255); m = m.resize((w, h), Image.LANCZOS)
    im = Image.fromarray((np.asarray(bg.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) * (1 - .72 * ease(t / .4))).astype(np.uint8))
    x, y = (W - w) // 2, 480 + int(1500 * (1 - ease(t / .55)) ** 2); d = ImageDraw.Draw(im); d.rounded_rectangle((x - 13, y - 13, x + w + 13, y + h + 13), int(108 * z * 1.1) + 13, fill=(24, 27, 31), outline=(96, 104, 112), width=3)
    im.paste(s, (x, y), m); return im

# Words the voice gets wrong, in IPA. Ian, 24 Dec 2026: "Ozempic" is o-ZEM-pik, stress on ZEM.
SAY = {"Ozempic": "[Ozempic](/əʊzˈɛmpɪk/)", "Wegovy": "[Wegovy](/wɪɡˈəʊvi/)"}
def speak(line, voice):
    """The house voice (None), or a British one such as "bm_george" on fal's queue, which can take a minute to wake up."""
    if not voice: return A._fal_tts(line)
    import json, tempfile, time, urllib.request
    def req(u, b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u, json.dumps(b).encode() if b else None, {"Authorization": f"Key {A.FAL_KEY}", "Content-Type": "application/json"}), timeout=60))
    said = line
    for w, ipa in SAY.items(): said = said.replace(w, ipa)
    j = req("https://queue.fal.run/fal-ai/kokoro/british-english", {"prompt": said, "voice": voice, "speed": .95}); t = time.time()
    while req(j["status_url"])["status"] != "COMPLETED":
        if time.time() - t > 240: raise RuntimeError("the voice did not come back")
        time.sleep(1)
    f = tempfile.mktemp(suffix=".wav"); urllib.request.urlretrieve(req(j["response_url"])["audio"]["url"], f); return f

def render(name, lines, scene, sound, minlen={}, corner="AI illustration", tail=.5, plain=("end",), voice=None):
    """lines: (key, spoken line, teal words). The first line is the hook: whole on screen from frame 0."""
    keys = {k: {align.norm(w) for w in ks} for k, _, ks in lines}; plan, vo, t0 = [], [], 0.0
    for n_, (k, line, _) in enumerate(lines):
        tag = f"{name}_{k}"; wav = O / f"v_{tag}.wav"; txt = O / f"v_{tag}.txt"
        mark = f"{voice}: {line}" if voice else line
        if not wav.exists() or not txt.exists() or txt.read_text() != mark:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", speak(line, voice), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", str(SR), "-ac", "1", str(wav)], check=True); txt.write_text(mark)
        with wave.open(str(wav)) as f: x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
        d = len(x) / SR; heard = align._heard(str(wav)); ws = line.split(); tm = [None] * len(ws)
        for a, b, n in difflib.SequenceMatcher(None, [align.norm(w) for w in ws], [h[2] for h in heard], autojunk=False).get_matching_blocks():
            for j in range(n): tm[a + j] = heard[b + j][0]
        known = [(-1, 0.0)] + [(j, v) for j, v in enumerate(tm) if v is not None] + [(len(ws), d)]
        tm = [v if v is not None else float(np.interp(j, *zip(*known))) for j, v in enumerate(tm)]; ch, cur = [], []
        for w, s in zip(ws, tm):
            cur.append((w, s))
            if len(cur) == 3 or w[-1] in ".?,": ch.append(cur); cur = []
        if cur: ch.append(cur)
        if len(ch) > 1 and len(ch[-1]) == 1 and len(ch[-2]) == 3 and ch[-2][-1][0][-1] not in ".?,": ch[-1].insert(0, ch[-2].pop())
        L = max(d + .40, minlen.get(k, 0)) + (tail if n_ + 1 == len(lines) else 0); plan.append((k, ch, t0, L)); vo.append((x, t0 + .12)); t0 += L
    T = t0; print("total", round(T, 1), [(p[0], round(p[3], 1)) for p in plan])
    N = int(T * SR); fx = np.zeros(N + SR * 6, np.float32)
    def put(y, at, g=1.0): i = int(max(at, 0) * SR); y = y[: max(0, len(fx) - i)]; fx[i:i + len(y)] += y * g
    sound(put, {p[0]: p[2] for p in plan}, {p[0]: p[3] for p in plan}); fx = fx[:N]
    v = np.zeros(N, np.float32)
    for x, s in vo: i = int(s * SR); x = x[: N - i]; v[i:i + len(x)] += x * (.9 / np.abs(x).max())
    env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); mix = v + fx * (1 - .5 * np.clip(env / .10, 0, 1)); q = int(.35 * SR); mix[-q:] *= np.linspace(1, 0, q)      # effects dip under the voice
    with wave.open(str(O / f"{name}_mix.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.tanh(mix) * 32000).astype(np.int16).tobytes())
    out = O / f"{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(FPS), "-i", "-", "-i", str(O / f"{name}_mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
        "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    shade = np.clip((790 - np.arange(HT)) / 430, 0, 1)[:, None, None]; F, BIG, TINY = SERIF(88), SERIF(104), SANS(22)
    def words(dr, ch, t, ks, full, font, y):
        i = max([j for j, c in enumerate(ch) if c[0][1] - .06 <= t] or [0]); c = ch[i] if not full else sum(ch, []); sp = font.getlength(" "); rows, row = [], []
        for w in c:
            if row and sum(font.getlength(a) + sp for a, _ in row + [w]) > 900: rows.append(row); row = []
            row.append(w)
        for r, row in enumerate(rows + [row]):
            x = (W - sum(font.getlength(w) for w, _ in row) - sp * (len(row) - 1)) / 2
            for w, s in row:
                if full or t >= s - .06: dr.text((x, y + r * font.size * 1.14), w, font=font, fill=TEAL if align.norm(w) in ks else INK, stroke_width=2, stroke_fill=(20, 12, 12))
                x += font.getlength(w) + sp
    for k, ch, s, L in plan:
        for n in range(round((s + L) * FPS) - round(s * FPS)):
            t = n / FPS; im = scene(k, t, L); im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - (0 if k in plain else .74) * shade)).astype(np.uint8)); dr = ImageDraw.Draw(im); hook = k == plan[0][0]
            words(dr, ch, t if hook else t - .12, keys[k], hook, BIG if hook else F, 270 if hook else 330)
            dr.text((40, 40), corner, font=TINY, fill=(214, 210, 204), stroke_width=1, stroke_fill=(30, 24, 24)); ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print("wrote", out)
