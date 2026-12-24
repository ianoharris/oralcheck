"""What is Ozempic doing to your mouth? python3.11 photoreal/ozempic.py   Script, sources and the counterargument: ozempic_script.md
Voice: George (British, Ian's pick, 24 Dec 2026). The enamel dive is a drawing of the idea, not a micrograph, and not to scale.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import FPS, HT, INK, SANS, SERIF, W, cam, clip, ease, fr, phone, render, sfx, still, tone
CORAL = (255, 140, 96)
LINES = [("hook", "What is Ozempic doing to your mouth?", {"ozempic"}),
         ("dry", "Some people report a dry mouth, or food tasting off.", {"dry", "tasting", "off"}),
         ("spit", "Spit protects your teeth from acid. Less of it, less protection.", {"protects", "less"}),
         ("pens", "In Wegovy's trials, same drug, higher dose, about 1 in 4 people threw up.", {"1", "4"}),
         ("acid", "That's stomach acid on your enamel.", {"stomach", "acid"}),
         ("brush", "So don't brush right after. Rinse with water first.", {"don't", "rinse"}),
         ("unproven", "Nobody's proven it ruins teeth. The long-term studies aren't done yet.", {"proven", "aren't"}),
         ("tell", "So don't stop it on your own. Just tell your dentist.", {"tell", "dentist"}),
         ("end", "Should doctors warn people about this? Comment, then tap the link in our bio.", {"comment", "tap", "link"})]
IM = {n: still("oz_" + n) for n in ("drop", "wet", "dry", "pens2", "etched", "rinse2")}; V = {"dry": clip("oz_dry_k.mp4"), "acid": clip("oz_acid_k.mp4"), "scrub": clip("oz_scrub_k.mp4")}
def mix(a, b, w): w = w[..., None] if getattr(w, "ndim", 0) == 2 else w; return Image.fromarray((np.asarray(a).astype(np.float32) * (1 - w) + np.asarray(b).astype(np.float32) * w).clip(0, 255).astype(np.uint8))
YY, XX = np.mgrid[0:HT, 0:W].astype(np.float32)
# The fourth pen is lifted out of the still so it can fall. The gap it leaves is filled from the empty floor beside it.
P = IM["pens2"].resize((W, HT), Image.LANCZOS); A = np.asarray(P).astype(np.float32); lum = A[600:1500].max(-1).mean(0) > 60; xs = np.flatnonzero(lum); runs = np.split(xs, np.flatnonzero(np.diff(xs) > 20) + 1)
runs = [r for r in runs if len(r) > 60]; assert len(runs) == 4, [(r[0], r[-1]) for r in runs]
X0, X1 = runs[3][0] - 8, runs[3][-1] + 9; rows = np.flatnonzero(A[:, X0 + 30:X1 - 30].max((1, 2)) > 60); TOP = rows[0] - 4
col = A[:1700, X0 + 30:X1 - 30].max(-1).mean(1); BOT = next(y for y in range(1300, 1690) if col[y] < 45 or y == 1689)
PEN = P.crop((X0, TOP, X1, BOT)).convert("RGBA"); pm = Image.fromarray((np.asarray(PEN.convert("L")) > 26).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.2)); PEN.putalpha(pm)
gap = (runs[2][-1] + X0) // 2; F = A.copy(); F[:, X0 - 4:X1 + 4] = A[:, gap - 3:gap + 3].mean(1, keepdims=True); FLOOR = Image.fromarray(F.astype(np.uint8))
def pens(t, L):
    k = max(0, t - (L - 1.75)); a = min(88, 210 * k * k + 6 * min(k * 8, 1)) if k > 0 else 0                  # falls as "one in four" lands
    z = .64; ox, oy = 6, HT - int(HT * z) - 170; sm = FLOOR.resize((int(W * z), int(HT * z)), Image.LANCZOS); out = Image.new("RGB", (W, HT)); m = Image.new("L", sm.size, 0); ImageDraw.Draw(m).rectangle((0, 90, sm.width, sm.height - 90), fill=255); m = m.filter(ImageFilter.GaussianBlur(28)); out.paste(sm, (ox, oy), m)
    pen = PEN.resize((int(PEN.width * z), int(PEN.height * z)), Image.LANCZOS); x, y = ox + int(X0 * z), oy + int(TOP * z); lay = Image.new("RGBA", (W, HT)); lay.alpha_composite(pen, (x, y))
    lay = lay.rotate(-a, Image.BICUBIC, center=(x + pen.width - 4, y + pen.height)); out.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(out); f = ease((t - (L - 1.9)) / .35)
    if f > 0:
        c = lambda q: tuple(int(v * f) for v in q)
        d.text((W // 2, 610), "24%", font=SERIF(190), fill=c(CORAL), anchor="mm"); d.text((W // 2, 742), "vs 6% on placebo", font=SANS(50), fill=c(INK), anchor="mm"); d.text((W // 2, 800), "Vomiting, Wegovy 2.4 mg, FDA label", font=SANS(34), fill=c((214, 210, 204)), anchor="mm")
    return out
TAP1, TAP2 = 2.75, 3.95
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(IM["drop"], 1.02 + .30 * ease(u) , .5, .47)
    if k == "dry": return cam(fr(V[k], t * 2.95 / L), 1.0 + .05 * u, .5, .45)
    if k == "spit":                                                   # close on one tooth: wet, then the film pulls back
        z = 1.75 + .20 * u; a, b = cam(IM["wet"], z, .5, .42), cam(IM["dry"], z, .5, .42); q = ease((t - L * .48) / (L * .42)) * 1.5 - .25
        return mix(a, b, np.clip((q - (YY / HT + .05 * np.sin(XX / 90 + 2) + .03 * np.sin(XX / 37))) / .10 + .5, 0, 1))
    if k == "pens": return pens(t, L)
    if k == "acid": return cam(fr(V[k], t * 2.95 / L), 1.0 + .22 * ease(u), .5, .55)
    if k == "brush":
        r = L * .52; a = cam(fr(V["scrub"], t * 1.25), 1.12 + .10 * u, .5, .40)      # real strokes, a little quicker than filmed
        if t < r - .1: return a
        b = cam(IM["rinse2"], 1.12 + .10 * u, .5, .40); q = ease((t - r + .1) / .65) * 1.3 - .15; return mix(a, b, np.clip((q - XX / W - .04 * np.sin(YY / 70 + t * 9)) / .08 + .5, 0, 1))
    if k == "unproven": return mix(Image.new("RGB", (W, HT)), cam(IM["wet"], 1.45 - .20 * u, .40 + .20 * u, .42), .52)
    if k == "tell": return mix(Image.new("RGB", (W, HT)), cam(IM["wet"], 1.25 - .20 * ease(u), .5, .44), .52 + .48 * ease(t / (L * .7)))
    return phone(cam(IM["wet"], 1.05), t, TAP1, TAP2, L)
def sound(put, S, D):
    put(sfx("under", 4.0, .6, hi=260), 0, .10)
    put(sfx("drop", None, .8), S["hook"] + .05, .40); put(sfx("deep"), S["hook"] + .15, .30); put(sfx("drop", None, .65), S["hook"] + D["hook"] - .25, .36)
    put(sfx("wet3", None, .55, hi=2600), S["dry"] + .2, .26); put(sfx("air", None, .8, hi=1800), S["dry"] + 1.3, .20)
    put(sfx("wet", None, .8), S["spit"] + .1, .24); put(sfx("air", None, .7, hi=1500), S["spit"] + D["spit"] * .5, .20)
    at = S["pens"] + D["pens"] - 1.75; put(sfx("sweep", None, .8), at, .24); put(tone(66, .6, 7), at + .63, .60); put(sfx("can", None, .7, hi=2600), at + .62, .30)
    put(sfx("bigdive", 3.0), S["acid"] + .05, .50); put(sfx("stream", 2.6, .8, hi=2600), S["acid"] + .4, .18)
    for j in range(int((D["brush"] * .52) / .2)): put(sfx("stream", .17, 1.5 if j % 2 else 1.25, lo=1800, hi=9000), S["brush"] + .06 + j * .2, .30)      # bristles, one per half stroke
    put(sfx("gush", 2.0, 1.0, hi=3600), S["brush"] + D["brush"] * .5 - .1, .34); put(sfx("wet2"), S["brush"] + D["brush"] * .5 + .5, .26)
    put(sfx("rise", 2.0, .75), S["tell"] + .1, .16); put(sfx("swish2"), S["end"] + .08, .34)
    for a in (TAP1, TAP2): put(tone(1150, .05, 110), S["end"] + a, .22); put(sfx("flick"), S["end"] + a + .14, .26)
if __name__ == "__main__":
    import sys
    if "test" in sys.argv:
        for k, ts in {"hook": (.1, 2.4), "dry": (.2, 3.8), "spit": (.5, 3.2, 4.4), "pens": (1, 4.0, 4.3, 5.2), "acid": (.1, 2.8), "brush": (.5, 2.2, 3.6), "unproven": (2,), "tell": (3,), "end": (1.5,)}.items():
            for t in ts: scene(k, t, {"hook": 2.87, "dry": 4.1, "spit": 4.58, "pens": 5.53, "acid": 2.96, "brush": 4.05, "unproven": 5.17, "tell": 3.66, "end": 5.83}[k]).resize((270, 480)).save(f"{sys.argv[-1]}/ozt_{k}_{t}.png")
    else: render("ozempic", LINES, scene, sound, {"end": 5.4}, plain=("end", "pens"), voice="bm_george")
