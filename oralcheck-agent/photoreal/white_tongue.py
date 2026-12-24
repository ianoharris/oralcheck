"""The white tongue reel: full cut. python3.11 photoreal/white_tongue.py [out-name]
Paid pieces are in out/ (gen.py makes them). Everything here is free: camera moves on stills, dissolves between aligned
stills, the traced line, the fourteen dots, sound effects, captions. If out/build_kling.mp4 exists it replaces the
dissolve in the "build it up" shot.
Sources: Cleveland Clinic, White Tongue (debris; mouth breathing, tobacco, alcohol; brushing or scraping);
American Cancer Society, Leukoplakia (cannot be wiped away; sides and underside; two weeks; most are not cancer).
"""
import difflib, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); O = H / "out"
import align, oralcheck_agent as A
FPS, W, HT, SR = 30, 1080, 1920, 48000
TEAL, INK = (111, 214, 214), (250, 247, 240)
SERIF = lambda s: ImageFont.truetype(str(H.parent / "fonts/DMSerifDisplay-Regular.ttf"), s)
SANS = lambda s: ImageFont.truetype(str(H.parent / "fonts/SourceSans3-Regular.ttf"), s)
F = SERIF(88); BIG = SERIF(104)
LINES = [("hook", "Why is my tongue white?", {"white"}), ("dive", "Usually, it's just debris caught between tiny bumps.", {"debris"}),
         ("build", "Mouth breathing, tobacco and alcohol can all build it up.", {"breathing", "tobacco", "alcohol"}),
         ("scrape", "Gentle scraping helps clear it.", {"scraping"}), ("wont", "But this won't scrape off.", {"won't"}),
         ("macro", "A white patch that stays can be a warning sign.", {"stays", "warning", "sign"}),
         ("sides", "Check the sides of your tongue, and underneath.", {"sides", "underneath"}),
         ("weeks", "Still there after two weeks? Get it checked.", {"two", "weeks", "checked"}),
         ("most", "Most aren't cancer. Checking is how you know.", {"most", "checking"}),
         ("end", "Send this to a friend with a white tongue.", {"send"})]
KEYS = {k: {align.norm(w) for w in ks} for k, _, ks in LINES}
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def still(n): return Image.open(O / n).convert("RGB").resize((W * 3 // 2, HT * 3 // 2), Image.LANCZOS)
IM = {n: still(n + ".png") for n in ("white", "coat", "patch", "patch_macro", "macro", "dry")}
def cam(im, z, fx=.5, fy=.5):
    w, h = im.width / z, im.height / z; x = min(max(fx * im.width - w / 2, 0), im.width - w); y = min(max(fy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, HT), Image.BICUBIC, box=(x, y, x + w, y + h))
def clip(name, skip=0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(skip), "-i", str(O / name), "-vf", f"fps={FPS},scale={W}:{HT}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, HT, W, 3)
def fr(V, t, L): return Image.fromarray(V[min(int(t * FPS), len(V) - 1)])
# the outline of the tongue, for the traced line
m = np.asarray(IM["coat"].resize((W, HT)).convert("L").filter(ImageFilter.GaussianBlur(5))) > 34; ys, xs = np.nonzero(m); cx, cy = 560, 960
def rim(a):
    d = np.arange(0, 1200); px, py = (cx + np.cos(a) * d).astype(int), (cy + np.sin(a) * d).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < HT); r = np.nonzero(m[py[ok], px[ok]])[0]
    return (cx + np.cos(a) * r[-1], cy + np.sin(a) * r[-1])
RS = [rim(a) for a in np.linspace(.02, 1.95, 90)]; RL = [rim(a) for a in np.linspace(4.05, 1.95, 90)]
def trace(im, k):
    if k <= 0: return im
    lay = Image.new("L", (W, HT)); d = ImageDraw.Draw(lay)
    for P in (RS, RL):
        p = P[: max(2, int(len(P) * k))]; d.line(p, fill=255, width=9, joint="curve")
    im = Image.composite(Image.new("RGB", im.size, TEAL), im, lay.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5)))); return Image.composite(Image.new("RGB", im.size, (225, 252, 250)), im, lay.filter(ImageFilter.GaussianBlur(1)))
V = {"dive": clip("zoom_kling.mp4"), "scrape": clip("scrape_kling.mp4", .95)}
if (O / "build_kling.mp4").exists(): V["build"] = clip("build_kling.mp4")
CROP = (792 + 180) / 1152, (714 + 320) / 2048; ZC = 1152 / 360       # patch_macro was made from exactly this crop of patch
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(IM["white"], 1 + .22 * (1 - ease(t / (L * .98))), .45, .52)
    if k == "dive": return cam(fr(V[k], t, L), 1 + .10 * ease((t - 3.6) / 1.2))
    if k == "build":
        if k in V: return cam(fr(V[k], t * min(1, 3.0 / (L - .6)), L), 1.10 + .06 * u)
        return cam(Image.blend(IM["macro"], IM["dry"], ease((t - .3) / (L - 1.0))), 1.10 + .14 * u, .5, .55)
    if k == "scrape": return fr(V[k], t * 1.12, L)
    if k == "wont":
        z = np.exp(np.log(ZC) * ease(t / (L * .96))); a = cam(IM["patch"], z, *CROP)
        b = ease((z / ZC - .55) / .4)
        if b > 0:                                                    # the macro sits exactly over its own crop as we arrive
            s = z / ZC; big = IM["patch_macro"].resize((round(W * s), round(HT * s)), Image.BICUBIC); x = (CROP[0] * 1 - .5 / z); y = CROP[1] - .5 / z
            x, y = min(max(x, 0), 1 - 1 / z), min(max(y, 0), 1 - 1 / z); ox, oy = ((792 / 1152) - x) * z * W, ((714 / 2048) - y) * z * HT
            c = a.copy(); c.paste(big, (round(ox), round(oy))); a = Image.blend(a, c, b)
        return a
    if k == "macro": return cam(IM["patch_macro"], 1 + .28 * ease(u), .72, .60)
    if k == "sides": return trace(cam(IM["coat"], 1.0), ease((t - .1) / (L * .62)))
    if k == "weeks": return cam(IM["patch"], 1.55 + .12 * u, .84, .52)
    if k == "most": return cam(Image.blend(IM["patch"], IM["coat"], ease((t - .2) / 1.4)), 1.18 - .16 * ease(u), .55, .5)
    return cam(IM["white"], 1.0 + .06 * u, .5, .5)
# ---- voice ----
plan, t0, vo = [], 0.0, []
for i, (k, line, _) in enumerate(LINES):
    wav = O / f"wt_{k}.wav"
    if not wav.exists(): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", A._fal_tts(line), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", str(SR), "-ac", "1", str(wav)], check=True)
    with wave.open(str(wav)) as f: x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    d = len(x) / SR; heard = align._heard(str(wav)); ws = line.split(); tm = [None] * len(ws)
    for a, b, n in difflib.SequenceMatcher(None, [align.norm(w) for w in ws], [h[2] for h in heard], autojunk=False).get_matching_blocks():
        for j in range(n): tm[a + j] = heard[b + j][0]
    known = [(-1, 0.0)] + [(j, v) for j, v in enumerate(tm) if v is not None] + [(len(ws), d)]
    tm = [v if v is not None else float(np.interp(j, *zip(*known))) for j, v in enumerate(tm)]
    ch, cur = [], []
    for w, s in zip(ws, tm):
        cur.append((w, s))
        if len(cur) == 3 or w[-1] in ".?,": ch.append(cur); cur = []
    if cur: ch.append(cur)
    if len(ch) > 1 and len(ch[-1]) < 3 and len(ch[-2]) == 3 and ch[-2][-1][0][-1] not in '.?,': ch[-1].insert(0, ch[-2].pop())     # no stranded last word
    L = max(d + .12 + .28, {"dive": 3.7, "end": 3.2, "scrape": 2.6}.get(k, 0)); L += .5 if k == "end" else 0
    plan.append((k, ch, t0, L)); vo.append((x, t0 + .12)); t0 += L
T = t0; print("total", round(T, 1), [(p[0], round(p[3], 1)) for p in plan])
# ---- sound: soft air, whooshes on the dives, a scrape, small ticks ----
rng = np.random.default_rng(5); N = int(T * SR) + SR; fx = np.zeros(N, np.float32)
def band(n, lo, hi):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-(np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / np.log(hi / lo) * 1.6) ** 2 * 2); y = np.fft.irfft(X, n); return (y / np.abs(y).max()).astype(np.float32)
def put(y, at): i = int(max(at, 0) * SR); fx[i:i + len(y)] += y[: N - i]
def whoosh(at, d, g): n = int(d * SR); e = np.sin(np.linspace(0, np.pi, n)) ** 2.2; put(band(n, 180, 900) * e * g, at)
S0 = {p[0]: p[2] for p in plan}; LN = {p[0]: p[3] for p in plan}
put(band(N, 60, 220) * .018, 0); whoosh(S0["dive"] + .6, 2.6, .16); whoosh(S0["wont"] + .2, 1.6, .16); whoosh(S0["sides"] + .3, 1.4, .07); whoosh(S0["most"] - .1, 1.0, .06)
n = int(1.7 * SR); put(band(n, 1800, 5200) * np.sin(np.linspace(0, np.pi, n)) ** .7 * (.75 + .25 * np.sin(np.linspace(0, 160, n))) * .05, S0["scrape"] + .55)
for j in range(14): q = int(.05 * SR); put(np.sin(2 * np.pi * (520 + 14 * j) * np.arange(q) / SR) * np.exp(-np.arange(q) / SR * 90) * .07, S0["weeks"] + .25 + j * .1)
q = int(1.4 * SR); put(np.sin(2 * np.pi * 196 * np.arange(q) / SR) * np.exp(-np.arange(q) / SR * 3) * .12, S0["end"] + .05)
mix = fx.copy()
for x, s in vo: i = int(s * SR); mix[i:i + len(x)] += x * .9
mix = mix[: int(T * SR)]; k = int(.4 * SR); mix[-k:] *= np.linspace(1, 0, k)
with wave.open(str(O / "wt_mix.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
# ---- picture ----
out = O / f"{(sys.argv[1:] or ['white_tongue_draft'])[0]}.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(FPS), "-i", "-", "-i", str(O / "wt_mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
    "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
shade = np.clip((790 - np.arange(HT)) / 430, 0, 1)[:, None, None]
def words(dr, ch, t, keys, full, font, y):
    i = max([j for j, c in enumerate(ch) if c[0][1] - .06 <= t] or [0]); c = ch[i] if not full else sum(ch, []); sp = font.getlength(" ")
    rows = [c] if not full or len(c) < 4 else [c[: len(c) // 2 + 1], c[len(c) // 2 + 1:]]
    for r, row in enumerate(rows):
        x = (W - sum(font.getlength(w) for w, _ in row) - sp * (len(row) - 1)) / 2
        for w, s in row:
            if full or t >= s - .06: dr.text((x, y + r * font.size * 1.16), w, font=font, fill=TEAL if align.norm(w) in keys else INK, stroke_width=2, stroke_fill=(20, 12, 12))
            x += font.getlength(w) + sp
for k, ch, s, L in plan:
    for n in range(round((s + L) * FPS) - round(s * FPS)):
        t = n / FPS; im = scene(k, t, L); a = np.asarray(im).astype(np.float32) * (1 - .74 * shade)
        if k == "end": a *= 1 - .45 * ease(t / .5)
        im = Image.fromarray(a.astype(np.uint8)); dr = ImageDraw.Draw(im)
        if k == "hook": words(dr, ch, t, KEYS[k], True, BIG, 290)
        else: words(dr, ch, t - .12, KEYS[k], False, F, 330)
        if k == "weeks":
            for j in range(14):
                x, y = 246 + (j % 7) * 98, 1270 + (j // 7) * 98; on = t > .25 + j * .1
                dr.ellipse((x - 26, y - 26, x + 26, y + 26), fill=TEAL if on else None, outline=INK, width=3)
        if k == "end":
            e = ease((t - .3) / .5); f1 = SERIF(118)
            if e > .02: dr.text((W / 2, 1010), "OralCheck", font=f1, fill=INK, anchor="mm"); dr.text((W / 2, 1110), "oralcheck.org", font=SERIF(56), fill=TEAL, anchor="mm"); dr.text((W / 2, 1390), "Sources: Cleveland Clinic, American Cancer Society", font=SANS(32), fill=INK, anchor="mm")
        dr.text((64, 1470), "AI illustration", font=SANS(32), fill=(236, 232, 224), stroke_width=2, stroke_fill=(60, 30, 30)); ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print("wrote", out)
