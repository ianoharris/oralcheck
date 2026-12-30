"""Can blood pressure pills dry out your mouth? python3.11 photoreal/bp.py   Script, sources and the other side: bp_script.md
A $1 Thursday: house voice, two stills and one Kling clip. The pill box, papers and glass move in Blender (blender/bp/shots.py).
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bp_lines import LINES
from kit import BOLD, BRAND, CORAL, HT, INK, SANS, SERIF, SR, TEAL, W, cam, clip, ease, phone, render, seq, sfr, sfx, slow, still, tone
SAFE = {"keep", "taking", "water", "gum", "tell", "send", "tap", "link", "spit"}      # teal for the thing to do, and for what protects you
LINES = [(k, l, {w: TEAL if w in SAFE else CORAL for w in ks}) for k, l, ks in LINES]
V = clip("bp_dry_k.mp4"); DRY, WET = still("bp_dry"), still("bp_wet"); OZ = {n: still("oz_" + n) for n in ("wet", "dry")}; S = {n: seq("bp_" + n) for n in ("box", "papers", "glass")}
YY, XX = np.mgrid[0:HT, 0:W].astype(np.float32); BLACK = Image.new("RGB", (W, HT))
def mix(a, b, w): return Image.blend(a, b, float(min(max(w, 0), 1)))
def wipe(a, b, w): w = w[..., None]; return Image.fromarray((np.asarray(a).astype(np.float32) * (1 - w) + np.asarray(b).astype(np.float32) * w).clip(0, 255).astype(np.uint8))
def shadowed(im, lay, blur=18, k=.8): im.paste((0, 0, 0), (0, 0), lay.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * k))); im.paste(lay, (0, 0), lay); return im
# NIDCR's own sentence, shortened where the dots are, drawn as a card
ROWS = [["\u201c\u2026medicines", "for", "high"], ["blood", "pressure", "\u2026"], ["often", "cause", "dry", "mouth\u2026\u201d"]]
def card(t):
    im = Image.new("RGBA", (900, 520)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 899, 519), 34, fill=(250, 249, 246, 255)); F = SERIF(70); d.rectangle((56, 58, 64, 330), fill=(*BRAND, 255))
    for r, row in enumerate(ROWS):
        x = 96; y = 52 + r * 98
        for w in row:
            wd = F.getlength(w)
            if w == "often": h = ease((t - 1.88) / .35); d.rectangle((x - 8, y + 14, x - 8 + (wd + 16) * h, y + 96), fill=(*CORAL, 255)) if h > 0 else None
            d.text((x, y), w, font=F, fill=(250, 249, 246, 255) if w == "often" and t > 2.05 else (26, 32, 32, 255)); x += wd + F.getlength(" ")
    d.text((58, 392), "National Institutes of Health", font=BOLD(40), fill=(*BRAND, 255)); d.text((58, 442), "Dental and Craniofacial Research, Dry Mouth page", font=SANS(33), fill=(84, 92, 92, 255)); return im
def big(im, top, sub, a, y=560, col=CORAL):
    if a <= 0: return im
    lay = Image.new("RGBA", (W, HT)); d = ImageDraw.Draw(lay); d.text((W // 2, y), top, font=SERIF(210), fill=(*col, int(255 * a)), anchor="mm"); d.text((W // 2, y + 140), sub, font=SANS(46), fill=(*INK, int(255 * a)), anchor="mm"); return shadowed(im, lay)
TAP1, TAP2 = 3.05, 4.05
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(slow(V, .12 + t * 2.75 / L), 1.02 + .12 * ease(u), .5, .66)
    if k == "four": return big(sfr(S["box"], t), "1 in 4", "US adults take blood pressure medicine", ease((t - .15) / .3), y=300)
    if k == "nih":
        im = mix(BLACK, cam(DRY, 1.30 + .10 * u, .5, .55), .38); e = ease((t + .1) / .4); c = card(t); s = .985 + .035 * u; c = c.resize((int(900 * s), int(520 * s)), Image.LANCZOS).rotate(-1.4 + 1.0 * u, Image.BICUBIC, expand=True); lay = Image.new("RGBA", (W, HT)); lay.paste(c, ((W - c.width) // 2, int(960 - c.height / 2 + 160 * (1 - e)))); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * e))); return shadowed(im, lay, 30)
    if k == "proof": return sfr(S["papers"], t)
    if k == "spit":
        z = 1.35 + .30 * ease(u); a, b = cam(OZ["wet"], z, .34, .42), cam(OZ["dry"], z, .34, .42); q = ease((t - 2.35) / 1.3) * 1.5 - .25; return wipe(a, b, np.clip((q - (YY / HT + .05 * np.sin(XX / 90 + 2) + .03 * np.sin(XX / 37))) / .10 + .5, 0, 1))
    if k == "keep":                                                    # the water comes back: the same clip, run backwards
        im = cam(slow(V, 2.95 - min(t * 1.35, 2.85)), 1.16 - .08 * u, .5, .66); q = ease((t - .35) / .5)
        if q > 0:
            z = 1.16 - .08 * u; x0 = min(max(.5 * W - W / z / 2, 0), W - W / z); y0 = min(max(.66 * HT - HT / z / 2, 0), HT - HT / z); cx, cy = (PILL[0] - x0) * z, (PILL[1] - y0) * z; r = (430 + 120 * (1 - q)) * z; lay = Image.new("RGBA", (W, HT)); ImageDraw.Draw(lay).arc((cx - r, cy - r * .98, cx + r, cy + r * .98), -90, -90 + 360 * q, fill=(*TEAL, 255), width=12); im.paste(Image.new("RGB", (W, HT), TEAL), (0, 0), lay.getchannel("A").filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .7))); im.paste(lay, (0, 0), lay)
        return im
    if k == "do": return sfr(S["glass"], t)
    return phone(cam(WET, 1.05), t, TAP1, TAP2, L)
PILL = (590, 1395)
def ping(f, d=.4): return tone(f, d, 14) * .6 + tone(f * 2.71, d, 22) * .35
def paper(seed, d=.22): g = np.random.default_rng(seed); n = int(d * SR); y = np.convolve(g.normal(0, 1, n), [1, -.9], "same") * np.exp(-np.arange(n) / SR * 16) * (1 + .6 * np.sin(np.arange(n) / 900)); return (y / np.abs(y).max()).astype(np.float32)
def sound(put, S_, D):
    end = S_["end"] + D["end"]
    for j in range(int(end / 3.4) + 1): put(sfx("under", 4.0, .5, hi=220), j * 3.4, .08)
    put(sfx("gush", 1.6, .8, hi=2600), S_["hook"], .22); put(sfx("deep"), S_["hook"] + .1, .28)
    for i, a in enumerate((.9, 1.15, 1.32, 1.6, 1.78, 1.95)): put(paper(i, .10) * .8 + 0, S_["hook"] + a, .16); put(tone(150 + 20 * i, .10, 50), S_["hook"] + a, .16)
    for i in range(7): put(tone(980 + 60 * i, .05, 120) + .6 * tone(2500, .05, 200), S_["four"] + .32 + i * .11, .24)
    put(sfx("swish2"), S_["nih"] + .02, .24); put(sfx("sweep", .5, 1.4, lo=1200), S_["nih"] + 1.86, .14)
    for i in range(13): put(paper(20 + i), S_["proof"] + .55 + i * .16 + .30, .15); put(tone(95, .10, 40), S_["proof"] + .55 + i * .16 + .45, .16)
    put(sfx("air", None, 1.0, hi=3000), S_["proof"] + 3.5, .22)
    for i in range(9): put(paper(50 + i, .3), S_["proof"] + 3.7 + i * .13, .12)
    put(sfx("wet", None, .8), S_["spit"] + .9, .20); put(sfx("air", None, .7, hi=1500), S_["spit"] + 2.4, .18)
    put(sfx("wet2", None, .7), S_["keep"] + .1, .20); put(ping(1200, .8), S_["keep"] + .6, .14); put(sfx("stream", 2.0, .9, hi=3000), S_["keep"] + .3, .08)
    put(sfx("stream", 1.45, 1.1, lo=500, hi=7000), S_["do"], .30); put(sfx("drop", None, .8), S_["do"] + 1.4, .22); put(tone(330, .12, 45) + .5 * tone(1400, .12, 90), S_["do"] + 2.03, .30); put(tone(360, .08, 60), S_["do"] + 2.32, .14)
    put(sfx("swish2"), S_["end"] + .08, .30)
    for a in (TAP1, TAP2): put(tone(1150, .05, 110), S_["end"] + a, .22); put(sfx("flick"), S_["end"] + a + .14, .26)
if __name__ == "__main__":
    if "test" in sys.argv:
        D = dict(hook=2.31, four=2.83, nih=3.04, proof=6.25, spit=4.19, keep=3.14, do=4.04, end=5.9); out = sys.argv[-1]
        for a in sys.argv[2:-1]: k, t = a.split("@"); scene(k, float(t), D[k]).resize((360, 640)).save(f"{out}/{list(D).index(k)}_{k}_{float(t):05.2f}.jpg")
    else: render("bp", LINES, scene, sound, {"end": 5.4}, plain=("end", "four"), mute={"four": 0})
