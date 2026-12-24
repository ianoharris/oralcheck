"""First sip: what one sip of liquor starts in the mouth. python3.11 photoreal/first_sip.py
Sources: Food and Chemical Toxicology 2011;49(9):2103-6 (eight volunteers: carcinogenic concentrations of acetaldehyde in
saliva instantly after a small sip of 40% alcohol, lasting at least 10 minutes); National Cancer Institute, Alcohol and
Cancer Risk (acetaldehyde can damage DNA and proteins; risk rises with amount; alcohol and tobacco multiply); IARC Handbook 20A, 2023 (drinking less or
stopping lowers oral cancer risk).
Acetaldehyde is drawn as coral three-bead clusters; sizes and numbers are not to scale.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import FPS, HT, INK, SERIF, TEAL, W, cam, clip, ease, fr, phone, render, sfx, still, tone
LINES = [("hook", "This starts after one sip of liquor.", {"one", "sip"}),
         ("bugs", "Bacteria in your mouth turn alcohol into acetaldehyde.", {"bacteria", "acetaldehyde"}),
         ("ten", "Almost instantly, for at least ten minutes.", {"instantly", "ten", "minutes"}),
         ("cell", "That puts it right on the cells lining your mouth.", {"cells"}),
         ("dna", "And it can damage their DNA.", {"damage", "dna"}),
         ("more", "The more you drink, the higher the risk. Smoking multiplies it.", {"more", "higher", "multiplies"}),
         ("less", "Drink less, and that risk goes down.", {"less", "down"}),
         ("end", "Send this to your New Year's crew, then tap the link in our bio.", {"send", "tap", "link"})]
IM = {n: still(n) for n in ("coat", "sip", "macro", "bugs", "dna_hit2")}; V = {"cell": clip("cell_kling.mp4"), "dna": clip("dna_kling.mp4")}
# The liquid is the difference between the two aligned stills. It slides down the tongue; the tongue under it never moves.
A0 = np.asarray(IM["coat"].resize((W, HT))).astype(np.float32); LIQ = np.asarray(IM["sip"].resize((W, HT))).astype(np.float32) - A0
_m = Image.fromarray(((A0.max(-1) > 38) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(7))
MASK = np.asarray(_m).astype(np.float32)[..., None] / 255; LIQ *= MASK                                  # liquid only on the tongue, clear of its edge
P0, P1 = np.array((1010., 400.)), np.array((250., 1190.)); AX = (P1 - P0) / np.linalg.norm(P1 - P0); LEN = np.linalg.norm(P1 - P0)
YY, XX = np.mgrid[0:HT, 0:W].astype(np.float32); SS = (XX - P0[0]) * AX[0] + (YY - P0[1]) * AX[1]
def wave(k, amt=1.0):
    """k 0..1: how far the sheet has rolled from the back of the tongue to where the still has it."""
    if k <= .02: return Image.fromarray(A0.astype(np.uint8))
    s = SS / max(k, .05); sh = s - SS; sx, sy = XX + sh * AX[0] + 5 * np.sin(YY / 46 + k * 9), YY + sh * AX[1] + 5 * np.sin(XX / 52 - k * 8)
    ok = (sx >= 0) & (sx < W - 1) & (sy >= 0) & (sy < HT - 1); i, j = np.clip(sy, 0, HT - 1).astype(int), np.clip(sx, 0, W - 1).astype(int)
    return Image.fromarray(np.clip(A0 + LIQ[i, j] * ok[..., None] * MASK * amt, 0, 255).astype(np.uint8))
TAP1, TAP2 = 2.35, 3.5
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(wave(.18 + .82 * ease((t + .25) / (L * .9))), 1.02 + .08 * u, .5, .5)
    if k == "bugs":                                                 # the liquid floods in, then the chemistry lights up
        a, b = (np.asarray(cam(IM[n], 1.02 + .16 * u, .5, .55)).astype(np.float32) for n in ("macro", "bugs")); g = np.arange(HT)[:, None] / HT + .035 * np.sin(np.arange(W)[None] / 60 + t * 6)
        w = np.clip((ease((t + .15) / 1.1) * 1.25 - .1 - g) / .10 + .5, 0, 1)[..., None]; return Image.fromarray((a * (1 - w) + b * w * (1 + .10 * np.sin(t * 7))).clip(0, 255).astype(np.uint8))
    if k == "ten":
        im = cam(IM["bugs"], 1.35 + .20 * u, .42, .50); im = Image.fromarray((np.asarray(im) * .62).astype(np.uint8)); d = ImageDraw.Draw(im); c, y, r = W // 2, 1010, 235; f = ease((t - .15) / (L - .75))
        d.ellipse((c - r, y - r, c + r, y + r), outline=(90, 90, 92), width=16); d.arc((c - r, y - r, c + r, y + r), -90, -90 + 360 * f, fill=(255, 140, 96), width=22); d.text((c, y - 16), f"{10 * f:.0f}", font=SERIF(210), fill=INK, anchor="mm"); d.text((c, y + 118), "minutes", font=SERIF(56), fill=INK, anchor="mm"); return im
    if k == "cell": return fr(V[k], max(0, t - max(0, L - 3.0)) if L > 3.0 else t) if t > L - 3.0 else cam(fr(V[k], 0), 1.0)
    if k == "dna": return cam(fr(V[k], t), 1.0 + .06 * u, .55, .55)
    if k == "more": q = (t / L * 3) % 1; n = int(t / L * 3); return cam(wave(.15 + .85 * ease(q * 1.25), 1.0 + .22 * n), 1.06 + .05 * n + .03 * q, .5, .5)
    if k == "less": return cam(wave(1 - ease((t - .1) / (L * .72)), 1.4 - .4 * u), 1.18 - .14 * ease(u), .5, .5)
    return phone(cam(IM["coat"], 1.02 + .05 * u), t, TAP1, TAP2, L)
def sound(put, S, D):
    put(sfx("under", 4.0, .6, hi=260), 0, .10)
    put(sfx("cork"), S["hook"] + .02, .55); put(sfx("wet2", None, .75), S["hook"] + .25, .42); put(sfx("wet", None, .9), S["hook"] + 1.0, .30)
    put(sfx("stream", 3.2, .8, hi=2800), S["bugs"], .22); put(sfx("wet3", None, .6), S["bugs"] + .05, .30); put(sfx("rise", 1.8, .75), S["bugs"] + 1.2, .16)
    for j in range(10): put(tone(620 + 22 * j, .05, 95), S["ten"] + .3 + j * (D["ten"] - 1.0) / 10, .10)
    put(sfx("bigdive", 3.2), S["cell"] + max(0, D["cell"] - 3.0), .66); put(tone(52, 1.5, 2.4), S["cell"] + D["cell"] - .75, .38)
    for at in (.62, 1.38, 2.15):
        if at < D["dna"] + .2: put(tone(74, .7, 6), S["dna"] + at, .55); put(sfx("flick", None, .8), S["dna"] + at - .16, .36); put(tone(1480, .12, 34), S["dna"] + at, .10)
    for j in range(3): put(sfx(("wet2", "wet", "wet3")[j], None, .85 - .08 * j), S["more"] + j * D["more"] / 3 + .05, .30 + .06 * j)
    put(sfx("sweep", None, .8), S["less"] + .1, .26)
    put(sfx("swish2"), S["end"] + .08, .34)
    for at in (TAP1, TAP2): put(tone(1150, .05, 110), S["end"] + at, .22); put(sfx("flick"), S["end"] + at + .14, .26)
if __name__ == "__main__": render("first_sip", LINES, scene, sound, {"cell": 3.0, "dna": 2.9, "end": 5.0, "ten": 2.6})
