"""Shared kit for the photoreal reels: voice, word-synced captions, real sound effects, camera moves, and the "tap the link"
ending. A reel supplies its lines, a scene(key, t, L) that returns a 1080x1920 picture, and a sound(put, S, D) that places
effects. See white_tongue.py. Sounds are public domain (CC0), Sunset Editorial / USC Cinema on archive.org, kept in
~/oralcheck-sfx, not in this repo.
"""
import difflib, functools, json, os, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); O = H / "out"
import align, oralcheck_agent as A
FPS, W, HT, SR = 30, 1080, 1920, 48000
# Brand colours (src/app/globals.css). TEAL is the site's teal for dark backgrounds, BRAND the button teal, for white pages and solid fills.
TEAL, BRAND, CORAL, INK = (79, 179, 182), (13, 115, 119), (232, 99, 74), (250, 249, 246)
SFX = pathlib.Path(os.environ.get("ORALCHECK_SFX", pathlib.Path.home() / "oralcheck-sfx"))
SERIF = lambda s: ImageFont.truetype(str(H.parent / "fonts/DMSerifDisplay-Regular.ttf"), s)
def _sans(s, w): f = ImageFont.truetype(str(H.parent / "fonts/SourceSans3-Regular.ttf"), s); f.set_variation_by_axes([w]); return f      # the file opens at its thinnest weight
SANS = functools.lru_cache(None)(lambda s: _sans(s, 500)); BOLD = functools.lru_cache(None)(lambda s: _sans(s, 800))
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def still(n, k=1.5): return Image.open(O / f"{n}.png").convert("RGB").resize((int(W * k), int(HT * k)), Image.LANCZOS)
def cam(im, z, fx=.5, fy=.5):
    w, h = im.width / z, im.height / z; x = min(max(fx * im.width - w / 2, 0), im.width - w); y = min(max(fy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, HT), Image.BICUBIC, box=(x, y, x + w, y + h))
def clip(name, skip=0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(skip), "-i", str(O / name), "-vf", f"fps={FPS},scale={W}:{HT}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, HT, W, 3)
def seq(d): return sorted((O / d).glob("*.jpg"))                                      # a Blender shot, one picture a frame
def sfr(S, t): return Image.open(S[min(max(int(t * FPS), 0), len(S) - 1)]).convert("RGB")
def slow(V, t):
    """A clip played slower than filmed: neighbouring frames are blended so it does not stutter."""
    x = min(max(t * FPS, 0), len(V) - 1.001); i = int(x); return Image.blend(Image.fromarray(V[i]), Image.fromarray(V[i + 1]), x - i)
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
@functools.lru_cache(None)
def real(name, d=None, start=0.0, speed=1.0):
    """A sound from ~/oralcheck-sfx/reels (earshot renders and CC0 recordings; licences in SOURCES.txt there), peak at 1."""
    p = next((SFX / "reels").glob(name + ".*")); r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; y = np.frombuffer(r, np.float32).copy()
    if speed != 1: y = np.interp(np.arange(0, len(y) - 1, speed), np.arange(len(y)), y).astype(np.float32)
    if d: y = y[: int(d * SR)]; m = min(int(.2 * SR), len(y) // 3); y[-m:] *= np.linspace(1, 0, m) ** 2
    return y / max(np.abs(y).max(), 1e-6)
def tone(f, d, decay): t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * decay)).astype(np.float32)

# ---- the ending: a 3D phone comes up with our page on it, a tap on the link, the site, a tap on the button ----
# Phone frames: blender/phone/phone.py into out/phone2 (216 frames, reusable). Screens: ui/shoot.py, 402 x 874 pt, drawn here at 2x.
SX, SY = 804, 1748
@functools.lru_cache(None)
def _ui(n): return Image.open(O / f"ui_{n}.png").convert("RGB").resize((SX, SY), Image.LANCZOS)
@functools.lru_cache(None)
def _pos(): return {k: [v * 2 for v in q] for k, q in json.loads((O / "ui.json").read_text()).items()}
@functools.lru_cache(None)
def _glass():
    m = Image.new("L", (SX * 2, SY * 2)); ImageDraw.Draw(m).rounded_rectangle((3, 3, SX * 2 - 4, SY * 2 - 4), 248, fill=255); return m.resize((SX, SY), Image.LANCZOS)
def _tap(im, x, y, t):
    """A press dot and a ring, no hand."""
    if t < -.3 or t > .5: return im
    lay = Image.new("RGBA", im.size); d = ImageDraw.Draw(lay)
    r = 44 - 10 * ease((t + .1) / .1) if t < 0 else 34; al = int(200 * (ease((t + .3) / .2) if t < 0 else 1 - ease(t / .3))); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, al), outline=(60, 70, 80, al), width=3)
    if t > 0: q = 34 + 130 * ease(t / .45); d.ellipse((x - q, y - q, x + q, y + q), outline=(*BRAND, int(230 * (1 - t / .5))), width=7)
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
def _persp(quad, to):
    A_, B_ = [], []
    for (x, y), (u, v) in zip(quad, to): A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B_ += [u, v]
    return np.linalg.solve(np.array(A_, float), np.array(B_, float))
def _lay(im, quad):
    """Lay a screen picture into the four corners (top left, top right, bottom right, bottom left)."""
    return im.transform((W, HT), Image.PERSPECTIVE, _persp(quad, ((0, 0), (SX, 0), (SX, SY), (0, SY))), Image.BICUBIC)
@functools.lru_cache(8)
def _body(n): return Image.open(O / f"phone2/{n:04d}.png").convert("RGBA")
def phone(bg, t, tap1, tap2, end):
    """bg darkened, the phone swings up, link tapped at tap1, button tapped at tap2, screener shows until end."""
    P = _pos(); s = _ui("profile").copy(); d = ImageDraw.Draw(s, "RGBA")
    if t > .7: d.rounded_rectangle((P["box"][0], P["box"][1] - 4, P["box"][0] + 470, P["box"][3] + 4), 22, outline=(*BRAND, int(255 * ease((t - .7) / .25))), width=6)
    s = _tap(s, 260, P["link"][1], t - tap1); a = ease((t - tap1 - .16) / .30)
    if a > 0: s = s.copy(); s.paste(_tap(_ui("home").copy(), *P["cta"], t - tap2), (0, int(SY * (1 - a))))      # the in-app browser slides up, as it does on a phone
    b = ease((t - tap2 - .16) / .30)
    if b > 0: s = s.copy(); s.paste(_ui("screener").crop((0, 212, SX, SY)), (int(SX * (1 - b)), 212))             # the page changes under the browser bar
    n = min(int(t * FPS), 216); q_ = lambda i: json.loads((O / f"phone2/{i:04d}.json").read_text()); quad = q_(n); ph = _body(n if n <= 36 else max(36, round(n / 3) * 3))
    if n > 36: ph = ph.transform((W, HT), Image.PERSPECTIVE, _persp(quad, q_(max(36, round(n / 3) * 3))), Image.BICUBIC)      # nudge the nearest drawn frame onto this one
    ph = np.asarray(ph).astype(np.float32); al = ph[..., 3:] / 255
    im = np.asarray(bg.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) * (1 - .78 * ease(t / .4)); im = im * (1 - al) + ph[..., :3] * al
    g = np.asarray(_lay(_glass(), quad)).astype(np.float32)[..., None] / 255; im = im * (1 - .7 * g) + (np.asarray(_lay(s, quad)).astype(np.float32) * .97 - 8) .clip(0) * g      # lit pixels add to the reflections on the glass
    return Image.fromarray(im.clip(0, 255).astype(np.uint8))

# Words the voice gets wrong, in IPA. Ian, 24 Dec 2026: "Ozempic" is o-ZEM-pik, stress on ZEM.
SAY = {"Ozempic": "[Ozempic](/əʊzˈɛmpɪk/)", "Wegovy": "[Wegovy](/wɪɡˈəʊvi/)"}
def speak(line, voice):
    """The house voice (None), or a British one such as "bm_george" on fal's queue, which can take a minute to wake up."""
    if not voice: return A._fal_tts(line)
    import tempfile, time, urllib.request
    def req(u, b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u, json.dumps(b).encode() if b else None, {"Authorization": f"Key {A.FAL_KEY}", "Content-Type": "application/json"}), timeout=60))
    said = line
    for w, ipa in SAY.items(): said = said.replace(w, ipa)
    j = req("https://queue.fal.run/fal-ai/kokoro/british-english", {"prompt": said, "voice": voice, "speed": .95}); t = time.time()
    while req(j["status_url"])["status"] != "COMPLETED":
        if time.time() - t > 240: raise RuntimeError("the voice did not come back")
        time.sleep(1)
    f = tempfile.mktemp(suffix=".wav"); urllib.request.urlretrieve(req(j["response_url"])["audio"]["url"], f); return f

def narrate(tag, text, voice="Daniel"):
    """One whole read by ElevenLabs v4 on fal, about $0.08 per 1,000 characters: out/voices/<tag>.mp3 and .json (a time for every letter).
    Read the script in one go, so the tone stays even, then cut it with split_take. [tags] steer the delivery and /IPA/ fixes a word."""
    import time, urllib.request
    def req(u, b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u, json.dumps(b).encode() if b else None, {"Authorization": f"Key {A.FAL_KEY}", "Content-Type": "application/json"}), timeout=60))
    j = req("https://queue.fal.run/elevenlabs/tts/eleven-v4", {"text": text, "voice": voice, "stability": .35, "language_code": "en", "timestamps": True})
    while req(j["status_url"])["status"] != "COMPLETED": time.sleep(1)
    r = req(j["response_url"]); urllib.request.urlretrieve(r["audio"]["url"], O / f"voices/{tag}.mp3"); (O / f"voices/{tag}.json").write_text(json.dumps(r["timestamps"]))
def split_take(name, lines, tag, cues, voice="Daniel"):
    """Cut one narrate() read into the lines render() wants. cues: line key -> the first words of that line, as spoken."""
    c = [(a, b) for s in json.loads((O / f"voices/{tag}.json").read_text()) for a, b in zip(s["characters"], s["character_start_times_seconds"])]; txt = "".join(a for a, _ in c); at, i = [], 0
    for k, _, _ in lines: i = txt.index(cues[k], i); at.append(c[i][1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(O / f"voices/{tag}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; y = np.frombuffer(raw, np.float32); h = SR // 100
    e = np.convolve([np.abs(y[j:j + h]).mean() for j in range(0, len(y), h)], np.ones(6) / 6, "same")       # the letter times run a little late, so cut in the quiet just before each line
    at = [0] + [int((lo := max(int(v * 100) - 70, 0)) + np.argmin(e[lo:int(v * 100) + 4])) * h for v in at[1:]] + [len(y)]
    for (k, line, _), a, b in zip(lines, at, at[1:]):
        w = O / f"v_{name}_{k}.wav"; trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"{trim},{trim}", str(w)], input=y[a:b].tobytes(), check=True); w.with_suffix(".txt").write_text(f"{voice}: {line}")

def render(name, lines, scene, sound, minlen={}, corner="AI illustration", tail=.5, plain=("end",), voice=None, mute={}, bed=None, remix=None):
    """lines: (key, spoken line, words to stress). The first line is the hook: whole on screen from frame 0. Stressed words are coral, or
    teal if given as {word: TEAL}: coral for the danger, teal for the thing to do. mute: line key -> caption words from here on stay off, because the picture shows them.
    bed(N): the music, N samples long, ducked under the voice. remix: only mix the sound again and lay it on the finished picture, as out/<remix>.mp4."""
    keys = {k: {align.norm(w): (ks[w] if isinstance(ks, dict) else CORAL) for w in ks} for k, _, ks in lines}; plan, vo, t0 = [], [], 0.0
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
    env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); mix = v + fx * (1 - .5 * np.clip(env / .10, 0, 1))
    if bed: slow_ = np.convolve(np.clip(env / .06, 0, 1), np.ones(SR // 3) / (SR // 3), "same"); mix = mix + bed(N) * (1 - .55 * slow_)
    q = int(.35 * SR); mix[-q:] *= np.linspace(1, 0, q)      # effects dip under the voice
    with wave.open(str(O / f"{name}_mix.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.tanh(mix) * 32000).astype(np.int16).tobytes())
    if remix:
        out = O / f"{remix}.mp4"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(O / f"{name}.mp4"), "-i", str(O / f"{name}_mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True); print("wrote", out); return
    out = O / f"{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(FPS), "-i", "-", "-i", str(O / f"{name}_mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
        "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    shade = np.clip((790 - np.arange(HT)) / 430, 0, 1)[:, None, None]; TINY = SANS(22)
    def words(im, ch, t, ks, full, size, y, stop):
        """DM Serif, with the stressed words in heavy Source Sans in a brand colour. Each word rises in as it is said."""
        F, B = SERIF(size), BOLD(round(size * 1.02)); pick = lambda w: B if align.norm(w) in ks else F
        i = max([j for j, c in enumerate(ch) if c[0][1] - .06 <= t] or [0]); base = sum(len(c) for c in ch[:i]); c = ch[i] if not full else sum(ch, []); sp = F.getlength(" "); rows, row = [], []
        for w in c[: max(stop - base, 0)]:
            if row and sum(pick(a).getlength(a) + sp for a, _ in row + [w]) > 900: rows.append(row); row = []
            row.append(w)
        lay = Image.new("RGBA", (W, 520)); dr = ImageDraw.Draw(lay)
        for r, row in enumerate(rows + [row]):
            x = (W - sum(pick(w).getlength(w) for w, _ in row) - sp * (len(row) - 1)) / 2
            for w, s in row:
                q = 1 if full else min(max((t - s + .08) / .13, 0), 1); q = 1 - (1 - q) ** 3
                if q > 0: dr.text((x, 40 + size * .9 + r * size * 1.16 + 22 * (1 - q)), w, font=pick(w), fill=(*ks.get(align.norm(w), INK), int(255 * q)), anchor="ls", stroke_width=2, stroke_fill=(16, 12, 12, int(255 * q)))
                x += pick(w).getlength(w) + sp
        sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(14)); im.paste((0, 0, 0), (0, y - 40), sh.point(lambda v: int(v * .7))); im.paste(lay, (0, y - 40), lay)
    for k, ch, s, L in plan:
        for n in range(round((s + L) * FPS) - round(s * FPS)):
            t = n / FPS; im = scene(k, t, L); im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - (0 if k in plain else .74) * shade)).astype(np.uint8)); dr = ImageDraw.Draw(im); hook = k == plan[0][0]
            words(im, ch, t if hook else t - .12, keys[k], hook, 108 if hook else 92, 270 if hook else 330, mute.get(k, 999))
            dr.text((40, 40), corner, font=TINY, fill=(214, 210, 204), stroke_width=1, stroke_fill=(30, 24, 24)); ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print("wrote", out)
