"""The water that cost a man his jaw. python3.11 photoreal/radium.py   Script, sources and the other side: radium_script.md
Voice: Daniel, one take. Bottles, jaw and coffin move in Blender (blender/radium/shots.py), the rest is stills and two or three Kling clips.
"""
LINES = [("hook", "This water cost a man his jaw.", {"jaw"}),
         ("what", "It was called Radithor: radium, dissolved in water. A dollar a bottle.", {"radium", "radithor"}),
         ("byers", "In 1927, a doctor suggested it to Eben Byers for a sore arm. He drank about 1,400 bottles.", {"1400", "bottles"}),
         ("bone", "But radium behaves like calcium. Your body builds it into bone, and it keeps firing from the inside.", {"calcium", "bone", "firing"}),
         ("teeth", "His teeth fell out. Then most of his jaw was removed.", {"teeth", "jaw", "removed"}),
         ("lead", "He was buried in a coffin lined with lead.", {"lead"}),
         ("maker", "The maker had promised it was \u201charmless in every respect.\u201d", {"harmless"}),
         ("jug", "A few months ago, an influencer drank from a radioactive jug and called it \u201cperfectly harmless.\u201d", {"radioactive", "harmless"}),
         ("before", "We\u2019ve heard that one before.", {"before"}),
         ("check", "And if a tooth ever loosens for no clear reason, get it looked at.", {"loosens", "looked"}),
         ("end", "What\u2019s the worst health advice you\u2019ve ever been given? Comment, then tap the link in our bio.", {"worst", "comment", "tap", "link"})]
CUES = dict(hook="This water", what="It was called", byers="In 1927", bone="But radium", teeth="His teeth", lead="He was buried", maker="The maker", jug="A few months", before="We've heard", check="And if a tooth", end="What's the worst")
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import BRAND, CORAL, FPS, HT, INK, O, SANS, SERIF, TEAL, W, _filt, cam, clip, ease, phone, render, seq, sfr, sfx, slow, split_take, still, tone, SR
LINES = [(k, l, {"get": TEAL, "looked": TEAL, "at": TEAL, "loosens": CORAL} if k == "check" else {w: CORAL if w == "worst" else TEAL for w in ks} if k == "end" else ks) for k, l, ks in LINES]
IM = {n: still("radium_" + n) for n in ("hook", "bottle", "bone", "jug")}; V = {n: clip(f"radium_{n}_k.mp4") for n in ("hook", "bottle", "bone")}; S = {n: seq("radium_" + n) for n in ("jaw", "coffin", "rows", "loose")}
def mix(a, b, w): return Image.blend(a, b, float(min(max(w, 0), 1)))
def glowdot(lay, x, y, r, c, a): ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=(*c, int(255 * a)))
def add(im, lay, blur):                                               # light adds, it does not cover
    a = np.asarray(im).astype(np.float32); g = np.asarray(lay.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32); h = np.asarray(lay).astype(np.float32)
    return Image.fromarray((a + g[..., :3] * g[..., 3:] / 255 * 1.6 + h[..., :3] * h[..., 3:] / 255).clip(0, 255).astype(np.uint8))
# The bone still already has its specks. Take them out, then let each one fly in and stick where it belongs.
_b = np.asarray(IM["bone"]).astype(np.float32); _m = (_b[..., 0] > 200) & (_b[..., 0] - _b[..., 2] > 125) & (_b[..., 0] - _b[..., 1] > 55)
_mi = Image.fromarray((_m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)); _small = _mi.resize((_mi.width // 8, _mi.height // 8), Image.BOX); SPOTS = []
_q = np.asarray(_small).astype(int).copy()
while len(SPOTS) < 44 and _q.max() > 40: y, x = np.unravel_index(_q.argmax(), _q.shape); SPOTS.append((x * 8 + 4, y * 8 + 4)); _q[max(y - 5, 0):y + 6, max(x - 5, 0):x + 6] = 0
CLEAN = Image.composite(IM["bone"].filter(ImageFilter.MedianFilter(3)).resize((W // 4, HT // 4), Image.BOX).filter(ImageFilter.MedianFilter(9)).resize(IM["bone"].size, Image.BICUBIC), IM["bone"], _mi.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6)))
rng = np.random.default_rng(3); FROM = rng.uniform((-300, -700), (1900, 500), (len(SPOTS), 2)); LAND = np.sort(rng.uniform(.5, 2.7, len(SPOTS)))
def settle(t):
    """Radium settling into the bone, then the clip takes over: its first frame is this same picture."""
    im = CLEAN.copy(); hot = Image.new("L", im.size); d = ImageDraw.Draw(hot); lay = Image.new("RGBA", im.size)
    for (x, y), (fx, fy), l in zip(SPOTS, FROM, LAND):
        k = min(max((t - l + .9) / .9, 0), 1)
        if k >= 1: d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=255); glowdot(lay, x, y, 10, CORAL, .9 * max(0, 1 - (t - l) / .5))
        elif k > 0:
            for j in range(5): e = ease(max(k - j * .035, 0)) ** 1.3; glowdot(lay, fx + (x - fx) * e, fy + (y - fy) * e + 60 * np.sin(e * 3.14), 11 - 1.6 * j, CORAL, .95 - j * .17)
    return add(Image.composite(IM["bone"], im, hot.filter(ImageFilter.GaussianBlur(8))), lay, 14)
# ---- the two promises, on old paper ----
_n = np.asarray(Image.fromarray((np.random.default_rng(1).random((60, 100)) * 255).astype(np.uint8)).resize((940, 330), Image.BICUBIC)).astype(np.float32) / 255; _f = np.random.default_rng(2).normal(0, 1, (330, 940))
def card(quote, who, t, times, mark):
    """times: when each word of the quote is said. mark: the word that gets the highlighter."""
    a = (np.array([232, 220, 192]) * (.90 + .10 * _n[..., None]) + 3 * _f[..., None]).clip(0, 255).astype(np.uint8); im = Image.fromarray(a); m = Image.new("L", im.size); ImageDraw.Draw(m).rounded_rectangle((3, 3, 936, 326), 10, fill=255); d = ImageDraw.Draw(im, "RGBA")
    F = SERIF(82); ws = quote.split(); rows = [[]]
    for i, w in enumerate(ws):
        if sum(F.getlength(q + " ") for _, q in rows[-1] + [(i, w)]) > 860: rows.append([])
        rows[-1].append((i, w))
    for r, row in enumerate(rows):
        x = 46; y = 42 + r * 92
        for i, w in row:
            q = ease((t - times[i] + .05) / .16); wd = F.getlength(w)
            if mark in w.lower() and q > 0: h = ease((t - times[i] - .25) / .35); d.rectangle((x - 8, y + 12, x - 8 + (wd + 16) * h, y + 96), fill=(*CORAL, 175))
            if q > 0: d.text((x, y), w, font=F, fill=tuple(int(p + (i_ - p) * q) for p, i_ in zip((221, 209, 183), (36, 28, 24))))
            x += wd + F.getlength(" ")
    d.text((48, 262), who, font=SANS(36), fill=(92, 78, 64)); im.putalpha(m); return im
Q1, Q2 = "\u201cHarmless in every respect.\u201d", "\u201cPerfectly harmless.\u201d"; W1, W2 = "The maker of Radithor, 1920s", "An influencer, September 2026"
def lay_card(im, c, cy, ang, a, s=1.0):
    if a <= 0: return im
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True); al = c.getchannel("A").point(lambda v: int(v * a)); x, y = (W - c.width) // 2, int(cy - c.height / 2)
    sh = Image.new("L", (W, HT)); sh.paste(al, (x + 6, y + 22)); im = Image.composite(Image.new("RGB", (W, HT)), im, sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .7))); im.paste(c, (x, y), al); return im
# ---- the Geiger dial, on the still at 1.5x: centre and reach of the needle ----
DIAL = (816 * 1.4063, 1424 * 1.4063)
def geiger(t):
    im = IM["jug"].copy(); k = ease((t - 1.6) / .9); a = -54 + 100 * k + (3.5 * np.sin(t * 31) + 3 * np.sin(t * 47)) * k; r = np.radians(a + 4); n = 4; big = Image.new("RGBA", (260 * n, 260 * n)); d = ImageDraw.Draw(big); cx, cy = 130 * n, 150 * n
    d.line((cx, cy, cx + 138 * n * np.sin(r), cy - 138 * n * np.cos(r)), fill=(*CORAL, 255), width=5 * n); d.ellipse((cx - 9 * n, cy - 9 * n, cx + 9 * n, cy + 9 * n), fill=(38, 32, 28, 255)); big = big.resize((260, 260), Image.LANCZOS)
    sh = Image.new("RGBA", big.size); sh.putalpha(big.getchannel("A").filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * .4))); p = (int(DIAL[0] - 130), int(DIAL[1] - 150)); im.paste(sh, (p[0] + 5, p[1] + 7), sh); im.paste(big, p, big); return im
def when(i): return 0 if i == 0 else .5 + 5.4 * (i / 9) ** .8 if i < 10 else 5.95 + 1.75 * (np.log(i / 9) / np.log(1399 / 9)) ** 1.15       # same clock as blender/radium/shots.py
WHEN = np.array([when(i) for i in range(1400)]); TAP1, TAP2 = 4.45, 5.45
T1 = [1.24, 1.94, 2.38, 2.82]; T2 = [4.54, 5.30]                        # when the quoted words are said
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(slow(V[k], t), 1.10 + .07 * ease(u), .5, .70)
    if k == "what":
        if t < 3.75: return cam(slow(V["bottle"], t * 2.7 / 3.75), 1.14 + .19 * ease(t / 3.75), .5, .76)
        q = t - 3.75; return cam(slow(V["bottle"], 2.7 + q * .15), 2.75 - .30 * ease(q / 1.7), .47 + .05 * q, .78)      # cut in on the label for the price
    if k == "byers":
        im = sfr(S["rows"], t); n = int((WHEN <= t).sum())
        if t > 5.9:
            a = ease((t - 5.9) / .25); im = Image.fromarray((np.asarray(im) * (1 - .72 * a * np.clip((900 - np.arange(HT)) / 260, 0, 1))[:, None, None]).astype(np.uint8)); d = Image.new("RGBA", (W, 330)); ImageDraw.Draw(d).text((W // 2, 280), "bottles", font=SERIF(84), fill=(*INK, int(255 * a)), anchor="mm"); ImageDraw.Draw(d).text((W // 2, 130), f"{n:,}", font=SERIF(210), fill=(*CORAL, int(255 * a)), anchor="mm"); s = d.getchannel("A").filter(ImageFilter.GaussianBlur(18)); im.paste((0, 0, 0), (0, 500), s); im.paste(d, (0, 500), d)
        return im
    if k == "bone":
        if t < 1.5: z = 1.26 * (9 ** (ease(t / 1.5) ** 1.6)); a = cam(IM["hook"], z, .5 + .265 * ease(t / .9), .66 + .035 * ease(t / .9))      # into the jaw
        if t < 1.15: return a
        q = t - 1.15; b = cam(settle(q), 1.0 + .55 * (1 - ease(q / 3.2)), .5, .70) if q < 3.35 else cam(slow(V["bone"], (q - 3.35) * 3.0 / (L - 4.5)), 1.0, .5, .70)
        return mix(a, b, (t - 1.15) / .35) if t < 1.5 else b
    if k == "teeth": return sfr(S["jaw"], t)
    if k == "lead": return sfr(S["coffin"], t)
    if k == "maker": return lay_card(mix(Image.new("RGB", (W, HT)), cam(slow(V["bottle"], 2.95), 1.30 + .12 * u, .5, .72), .62), card(Q1, W1, t, T1, "harmless"), 650 - 26 * u, -2 + .8 * u, ease((t - .75) / .3))
    if k == "jug":
        im = cam(geiger(t), 1.0 + .16 * ease(u), .60 + .12 * ease(t / 2), .72); a = ease((t - 4.05) / .3)
        return lay_card(im, card(Q2, W2, t, T2, "harmless"), 560 - 20 * u, 1.6 - .6 * u, a)
    if k == "before":
        im = mix(Image.new("RGB", (W, HT)), cam(geiger(t + 6), 1.16, .72, .72), .22); e = ease(t / .45); im = lay_card(im, card(Q1, W1, 9, T1, "harmless"), 760 + 60 * (1 - e), -1.2, e); return lay_card(im, card(Q2, W2, 9, T2, "harmless"), 560 + 610 * e, 1.0, 1)
    if k == "check":
        x = t * FPS / 2; i = int(x); Z = S["loose"]; j = min(i, len(Z) - 1); im = mix(Image.open(Z[j]).convert("RGB"), Image.open(Z[min(j + 1, len(Z) - 1)]).convert("RGB"), x - i)
        q = ease((t - 3.0) / .45)
        if q > 0: d = Image.new("RGBA", (W, HT)); r = 300 - 90 * q; cx, cy = RING; ImageDraw.Draw(d).ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*TEAL, int(255 * q)), width=9); im = add(im, d, 16)
        return im
    return phone(cam(slow(V["hook"], 2.9), 1.2, .5, .66), t, TAP1, TAP2, L)
RING = (545, 1340)
def ping(f, d=.5): return tone(f, d, 14) * .6 + tone(f * 2.71, d, 22) * .35 + tone(f * 5.1, d, 40) * .2          # glass
def click(seed): g = np.random.default_rng(seed); y = g.normal(0, 1, int(.006 * SR)) * np.exp(-np.arange(int(.006 * SR)) / 60); return (y / np.abs(y).max()).astype(np.float32)
def sound(put, S_, D):
    end = S_["end"] + D["end"]; g = np.random.default_rng(5)
    for j in range(int(end / 3.4) + 1): put(sfx("under", 4.0, .5, hi=220), j * 3.4, .09)
    put(sfx("deep"), S_["hook"] + .05, .34); put(ping(1500), S_["hook"] + .02, .12); put(sfx("wet2", None, .7), S_["hook"] + 1.1, .16); put(tone(52, 1.2, 3), S_["hook"] + 1.78, .5)
    put(sfx("stream", 2.4, 1.2, lo=900), S_["what"] + .5, .14); put(sfx("wet", None, .8), S_["what"] + 1.7, .20); put(sfx("cork"), S_["what"] + 3.75, .30)
    for i, w in enumerate(WHEN):
        if i < 10 or (i < 1400 and i % (3 if i < 90 else 31) == 0): put(ping(1500 + 900 * g.random(), .3), S_["byers"] + w + .10, .16 if i < 10 else .07)
    put(sfx("rise", 2.2, .9), S_["byers"] + 5.8, .20); put(tone(48, 1.4, 3), S_["byers"] + 7.7, .55)
    put(sfx("bigdive", 3.0), S_["bone"], .40)
    for l in LAND[::2]: put(ping(2600 + 900 * g.random(), .12), S_["bone"] + 1.15 + l, .05)
    for a in np.sort(g.uniform(4.6, D["bone"], 34)): put(click(int(a * 999)), S_["bone"] + a, .5); 
    for a in (4.9, 5.6, 6.3, 6.9): put(sfx("swish", .3, 1.4), S_["bone"] + a, .10)
    for i in range(14): put(tone(620 + 260 * g.random(), .09, 60) + .5 * tone(1900 + 500 * g.random(), .09, 110), S_["teeth"] + .28 + i * .11 + .85, .20)
    put(sfx("scrape2", None, .5, hi=1800), S_["teeth"] + 2.1, .16); put(sfx("deep", None, .7), S_["teeth"] + 2.2, .30)
    put(sfx("scrape", None, .55, hi=2400), S_["lead"] + .1, .30); put(tone(44, 1.3, 4) + .4 * tone(97, 1.3, 9), S_["lead"] + 2.25, .95)
    put(sfx("swish2"), S_["maker"] + .7, .24); put(sfx("sweep", .5, 1.4, lo=1200), S_["maker"] + 1.5, .12)
    k = 0.0
    while k < D["jug"]: put(click(int(k * 1e4)), S_["jug"] + k, .55); k += g.exponential(.5 if k < 1.6 else .075 if k < 4.0 else .16)
    put(sfx("swish2"), S_["jug"] + 4.0, .24); put(sfx("sweep", .5, 1.4, lo=1200), S_["jug"] + 5.5, .12); put(sfx("swish"), S_["before"], .24)
    for a in np.arange(.55, 3.0, .36): put(tone(210, .08, 60), S_["check"] + a, .16)
    put(ping(1200, .8), S_["check"] + 3.05, .14); put(sfx("swish2"), S_["end"] + .08, .30)
    for a in (TAP1, TAP2): put(tone(1150, .05, 110), S_["end"] + a, .22); put(sfx("flick"), S_["end"] + a + .14, .26)
if __name__ == "__main__":
    if "test" in sys.argv:
        D = dict(hook=2.89, what=5.5, byers=8.89, bone=7.61, teeth=4.15, lead=2.47, maker=3.87, jug=6.59, before=1.58, check=4.24, end=6.9); out = sys.argv[-1]
        for a in sys.argv[2:-1]: k, t = a.split("@"); scene(k, float(t), D[k]).resize((360, 640)).save(f"{out}/{k}_{float(t):05.2f}.jpg")
    else:
        split_take("radium", LINES, "radium_daniel_draft", CUES); render("radium", LINES, scene, sound, {"end": 6.7}, plain=("end", "byers", "teeth", "lead", "maker", "jug", "before"), voice="Daniel", mute={"byers": 16, "maker": 6, "jug": 12})
