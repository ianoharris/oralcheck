"""White tongue: "There's one white spot you can't scrape off." python3.11 photoreal/white_tongue.py
Sources: Cleveland Clinic, White Tongue (debris; mouth breathing, tobacco, alcohol; brushing or scraping);
American Cancer Society, Leukoplakia (cannot be wiped away; sides and underside; two weeks; most are not cancer).
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import FPS, HT, INK, TEAL, W, cam, clip, ease, fr, phone, render, sfx, still, tone
LINES = [("hook", "There's one white spot you can't scrape off.", {"can't", "scrape"}),
         ("dive", "The rest is usually just debris, caught between tiny bumps.", {"debris"}),
         ("build", "Mouth breathing, tobacco and alcohol build it up.", {"breathing", "tobacco", "alcohol"}),
         ("clear", "Gentle scraping helps clear it.", {"scraping"}),
         ("wont", "But this won't budge.", {"won't"}),
         ("macro", "A white patch that stays can be a warning sign.", {"stays", "warning", "sign"}),
         ("sides", "Check the sides of your tongue, and underneath.", {"sides", "underneath"}),
         ("weeks", "Still there after two weeks? Get it checked.", {"two", "weeks", "checked"}),
         ("most", "Most aren't cancer. Checking is how you know.", {"most", "checking"}),
         ("end", "Send this to a friend, then tap the link in our bio to get started.", {"send", "tap", "link"})]
IM = {n: still(n) for n in ("white", "coat", "patch", "patch_macro", "macro", "dry")}
m = np.asarray(IM["coat"].resize((W, HT)).convert("L").filter(ImageFilter.GaussianBlur(5))) > 34; cx, cy = 560, 960
def rim(a):
    d = np.arange(0, 1200); px, py = (cx + np.cos(a) * d).astype(int), (cy + np.sin(a) * d).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < HT); r = np.nonzero(m[py[ok], px[ok]])[0]
    return (cx + np.cos(a) * r[-1], cy + np.sin(a) * r[-1])
RS = [rim(a) for a in np.linspace(.02, 1.95, 90)]; RL = [rim(a) for a in np.linspace(4.05, 1.95, 90)]
def trace(im, k):
    if k <= 0: return im
    lay = Image.new("L", (W, HT)); d = ImageDraw.Draw(lay)
    for P in (RS, RL): d.line(P[: max(2, int(len(P) * k))], fill=255, width=9, joint="curve")
    im = Image.composite(Image.new("RGB", im.size, TEAL), im, lay.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5)))); return Image.composite(Image.new("RGB", im.size, (225, 252, 250)), im, lay.filter(ImageFilter.GaussianBlur(1)))
V = {"dive": clip("zoom_kling.mp4"), "hook": clip("scrape_kling.mp4", 1.35)}
CROP = (792 + 180) / 1152, (714 + 320) / 2048; ZC = 1152 / 360       # patch_macro was made from exactly this crop of patch
TAP1, TAP2 = 2.15, 3.35
def scene(k, t, L):
    u = t / L
    if k == "hook": return cam(fr(V[k], t * 1.0), 1.0 + .05 * u)
    if k == "dive": return cam(fr(V[k], t), 1 + .10 * ease((t - 3.4) / 1.2))
    if k == "build": return cam(Image.blend(IM["macro"], IM["dry"], ease((t - .2) / (L - .8))), 1.10 + .10 * u, .5, .55)
    if k == "clear":                                                # a clean edge wipes the film away, upper right to lower left
        z = 1.20 - .06 * u; a, b = np.asarray(cam(IM["dry"], z, .5, .55)).astype(np.float32), np.asarray(cam(IM["macro"], z, .5, .55)).astype(np.float32)
        g = (np.arange(HT)[:, None] / HT * .8 + (1 - np.arange(W)[None] / W) * .2); w = np.clip((ease((t - .15) / (L * .62)) * 1.2 - .1 - g) / .07 + .5, 0, 1)[..., None]; return Image.fromarray((a * (1 - w) + b * w).astype(np.uint8))
    if k == "wont":
        z = np.exp(np.log(ZC) * ease(t / (L * .92))); a = cam(IM["patch"], z, *CROP); b = ease((z / ZC - .55) / .4)
        if b > 0:
            s = z / ZC; big = IM["patch_macro"].resize((round(W * s), round(HT * s)), Image.BICUBIC); x, y = min(max(CROP[0] - .5 / z, 0), 1 - 1 / z), min(max(CROP[1] - .5 / z, 0), 1 - 1 / z)
            c = a.copy(); c.paste(big, (round((792 / 1152 - x) * z * W), round((714 / 2048 - y) * z * HT))); a = Image.blend(a, c, b)
        return a
    if k == "macro": return cam(IM["patch_macro"], 1 + .28 * ease(u), .72, .60)
    if k == "sides": return trace(cam(IM["coat"], 1.0), ease((t - .1) / (L * .62)))
    if k == "weeks":
        im = cam(IM["patch"], 1.55 + .12 * u, .84, .52); d = ImageDraw.Draw(im)
        for j in range(14): x, y = 246 + (j % 7) * 98, 1270 + (j // 7) * 98; d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=TEAL if t > .25 + j * .1 else None, outline=INK, width=3)
        return im
    if k == "most": return cam(Image.blend(IM["patch"], IM["coat"], ease((t - .2) / 1.4)), 1.18 - .16 * ease(u), .55, .5)
    return phone(cam(IM["coat"], 1.02 + .05 * u), t, TAP1, TAP2, L)
def sound(put, S, D):
    put(sfx("under", 4.0, .6, hi=260), 0, .10)
    put(sfx("scrape", None, .62, lo=300, hi=3800), S["hook"] + .05, .34); put(sfx("wet2", None, .8, hi=3500), S["hook"] + .35, .22); put(sfx("swish"), S["hook"] + 1.55, .22)
    put(sfx("dive"), S["dive"] + .55, .62); put(sfx("wet", None, .7), S["dive"] + 2.3, .26)
    put(sfx("wet3", None, .55, hi=2600), S["build"] + .3, .24); put(sfx("air", None, .8, hi=1500), S["build"] + .5, .16)
    put(sfx("scrape2", None, .7, lo=250, hi=4200), S["clear"] + .2, .30); put(sfx("wet2"), S["clear"] + .5, .26)
    put(sfx("deep"), S["wont"] + .05, .75); put(tone(58, 1.6, 2.6), S["wont"] + D["wont"] - .28, .42)
    put(sfx("rise", 1.5, .9), S["sides"] + .05, .24); put(sfx("sweep"), S["most"] - .05, .28)
    for j in range(14): put(sfx("drop", None, 1.0 + .03 * j), S["weeks"] + .25 + j * .1, .16 + .006 * j)
    put(sfx("swish2"), S["end"] + .08, .34)
    for at in (TAP1, TAP2): put(tone(1150, .05, 110), S["end"] + at, .22); put(sfx("flick"), S["end"] + at + .14, .26)
if __name__ == "__main__": render("white_tongue", LINES, scene, sound, {"dive": 3.6, "end": 5.0})
