"""The gum germ in Alzheimer's brains. python3.11 photoreal/gums.py   Script, sources and the other side: gums_script.md
Voice: Daniel, one take. Three Kling clips; the slide trays, the scale and the tooth move in Blender (blender/gums/shots.py).
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gums_lines import CUES, LINES
from kit import CORAL, FPS, HT, INK, SANS, SERIF, SR, TEAL, W, cam, clip, ease, phone, real, render, seq, sfr, sfx, slow, split_take, still, tone
SAFE = {("bleed", "dentist"), ("end", "comment"), ("end", "tap"), ("end", "link"), ("half", "without")}
LINES = [(k, l, {w: TEAL if (k, w) in SAFE else CORAL for w in ks}) for k, l, ks in LINES]
V = {n: clip(f"gums_{n}_k.mp4") for n in ("hook", "line", "vessel")}; S = {n: seq("gums_" + n) for n in ("trayad", "trayno", "scale", "drop")}; GUM = still("oz_wet"); BLACK = Image.new("RGB", (W, HT))
def mix(a, b, w): return Image.blend(a, b, float(min(max(w, 0), 1)))
def lay(im, items, a):
    """Text on the picture with a soft shadow: (words, y, font, colour, x)."""
    if a <= 0: return im
    l = Image.new("RGBA", (W, HT)); d = ImageDraw.Draw(l); [d.text((x, y), s, font=f, fill=(*c, int(255 * a)), anchor="mm") for s, y, f, c, x in items]; im.paste((0, 0, 0), (0, 0), l.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .8))); im.paste(l, (0, 0), l); return im
def count(im, t, t0, t1, n, of, who, on):
    """The number climbs with the slides: same clock as blender/gums/shots.py."""
    k = max(t - t0, 0) / (t1 - t0); m = 0 if t < t0 else min(n, 1 + int((n - 1) * min(k, 1) ** 1.25 + 1e-6)); return lay(im, [(f"{m} of {of}", 350, SERIF(180), CORAL, W // 2), (who, 478, SANS(48), INK, W // 2)], ease((t - on) / .25))
TAP1, TAP2 = 3.1, 4.1
def scene(k, t, L):
    u = t / L
    if k == "hook":                                                    # the brain sits lower than filmed, clear of the four-line headline
        im = Image.new("RGB", (W, HT)); im.paste(cam(slow(V[k], t * 2.9 / L), 1.10 - .10 * ease(u), .5, .60), (0, 190)); return im
    if k == "germ":
        z = 1.0 + .85 * ease(u) ** 1.2; return cam(slow(V["line"], t * 2.95 / L), z, .5 + .02 * u, .70)
    if k == "nine": return count(sfr(S["trayad"], t), t, .95, 2.95, 49, 54, "samples with Alzheimer\u2019s", 2.2)
    if k == "mice": return cam(slow(V["vessel"], t * 2.95 / L), 1.0 + .12 * u, .55, .42)
    if k == "half": return count(sfr(S["trayno"], t), t, 1.9, 3.1, 26, 50, "samples without dementia", 2.38)
    if k == "drug": return lay(sfr(S["scale"], t), [("Drug", 1580, SERIF(76), CORAL, 250), ("Placebo", 1580, SERIF(76), INK, 830)], ease((t - .9) / .35))
    if k == "link": return mix(BLACK, cam(slow(V["hook"], 2.95 - t * 2.9 / L), 1.02 + .16 * ease(u), .5, .60), 1 - .45 * ease((t - 1.4) / 1.2))
    if k == "teeth": return sfr(S["drop"], t)
    if k == "bleed":
        z = 1.55 - .16 * ease(u); im = cam(GUM, z, .52, .44); q = ease((t - 1.45) / .7)
        if q > 0:                                                    # a teal line runs along the gum edge of the middle tooth
            l = Image.new("RGBA", (W, HT)); x0 = min(max(.52 * W - W / z / 2, 0), W - W / z); y0 = min(max(.44 * HT - HT / z / 2, 0), HT - HT / z); P = [((x - x0) * z, (y - y0) * z) for x, y in EDGE]; n = max(2, int(len(P) * q)); d = ImageDraw.Draw(l); d.line(P[:n], fill=(*TEAL, 255), width=13, joint="curve"); im.paste(Image.new("RGB", (W, HT), TEAL), (0, 0), l.getchannel("A").filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .8))); im.paste(l, (0, 0), l)
        return im
    return phone(cam(slow(V["hook"], 1.5), 1.2, .5, .6), t, TAP1, TAP2, L)
_e = np.array([(235, 905), (262, 970), (305, 1035), (345, 1085), (440, 1108), (560, 1115), (650, 1105), (690, 1072), (740, 1018), (800, 972), (828, 925)], float); _q = np.linspace(0, 10, 160); EDGE = [tuple(np.convolve(np.pad(np.interp(_q, range(11), _e[:, a]), 6, "edge"), np.ones(13) / 13, "valid")[i] for a in (0, 1)) for i in range(160)]      # the gum edge in oz_wet, at 1080 x 1920
def ping(f, d=.4): return tone(f, d, 14) * .6 + tone(f * 2.71, d, 22) * .35 + tone(f * 5.1, d, 40) * .2
def sound(put, S_, D):
    end = S_["end"] + D["end"]; g = np.random.default_rng(4)
    for j in range(int(end / 3.4) + 1): put(sfx("under", 4.0, .5, hi=220), j * 3.4, .09)
    put(sfx("deep"), S_["hook"] + .05, .34); put(ping(1700, .9), S_["hook"] + .1, .10); put(tone(50, 1.4, 3), S_["hook"] + 2.85, .45)
    put(sfx("bigdive", 3.0), S_["germ"], .28); [put(sfx("wet3", None, .6 + .1 * (j % 3), hi=2400), S_["germ"] + 1.3 + j * .9, .10) for j in range(8)]
    for n, k, t0, t1 in ((49, "nine", .95, 2.95), (26, "half", 1.9, 3.1)):
        for i in range(n): put(ping(1500 + 700 * g.random(), .22), S_[k] + t0 + (t1 - t0) * (i / (n - 1)) ** .8, .07 if n == 49 else .09)
    put(sfx("dive2", 3.4, .8, hi=2600), S_["mice"], .28); [put(tone(48, .28, 12), S_["mice"] + .2 + a, .55) for b in range(4) for a in (b * .9, b * .9 + .22)]
    for i in range(32): put(tone(900 + 500 * g.random(), .07, 80), S_["drug"] + .55 + (i // 2) * .085 + (i % 2) * .22, .11)
    put(sfx("scrape", None, .5, hi=1800), S_["drug"] + 1.1, .10); put(tone(180, .5, 9) + .4 * tone(730, .5, 14), S_["drug"] + 6.35, .30)
    put(sfx("rise", 2.4, .7), S_["link"] + .1, .12); [put(tone(210, .08, 60), S_["teeth"] + a, .16) for a in (.5, .8, 1.08)]; put(sfx("wet2", None, .7), S_["teeth"] + 1.2, .20); put(tone(560, .10, 50) + .5 * tone(1900, .10, 100), S_["teeth"] + 2.75, .25)
    put(ping(1200, .8), S_["bleed"] + 1.5, .13); put(sfx("sweep", .6, 1.2, lo=900), S_["bleed"] + 1.45, .10); put(sfx("swish2"), S_["end"] + .08, .30)
    for a in (TAP1, TAP2): put(tone(1150, .05, 110), S_["end"] + a, .22); put(sfx("flick"), S_["end"] + a + .14, .26)
def sound2(put, S_, D):
    """Version two, 30 Dec 2026: earshot effects, a real heartbeat, CC0 music (bed). Fewer, clearer hits."""
    g = np.random.default_rng(4); key = lambda i, sp=1.0: real(f"key_{1 + i % 8}", None, 0, sp)
    put(real("sack"), S_["hook"], .55); put(real("tick_1", None, 0, .5), S_["hook"] + .05, .10); put(real("sweep_1", None, 0, .55), S_["germ"] - .42, .34)
    for j, a in enumerate((.9, 2.0, 3.1, 4.3, 5.6, 6.7, 7.7)): put(real(f"mud_{1 + j % 5}", None, 0, .62), S_["germ"] + a, .13 + .015 * j)
    for n, k, t0, t1 in ((49, "nine", .95, 2.95), (26, "half", 1.9, 3.1)):
        for i in range(n): put(key(i, .92 + .02 * (i % 9)), S_[k] + t0 + (t1 - t0) * (i / (n - 1)) ** .8, .20 * (.75 + .5 * g.random()))
        put(real("sack"), S_[k] + t1 + .1, .34)
    put(real("sweep_2", None, 0, .5), S_["mice"] - .3, .30); put(real("heartbeat60", D["mice"]), S_["mice"] + .1, .60); put(real("water", D["mice"]), S_["mice"], .14)
    for i in range(32): put(real(f"knock_{1 + i % 3}", None, 0, 1.5 + .5 * g.random()), S_["drug"] + .55 + (i // 2) * .085 + (i % 2) * .22, .13)
    put(real("creak", 1.6, 1.0), S_["drug"] + 1.3, .07); put(real("sack", None, 0, .8), S_["drug"] + 6.35, .34)
    put(real("heartbeat60", 4.2), S_["link"] + .3, .26); [put(real("knock_1", None, 0, 1.2), S_["teeth"] + a, .22) for a in (.5, .8, 1.08)]; put(real("cork_1", None, 0, .8), S_["teeth"] + 1.86, .40); put(real("knock_2", None, 0, 1.7), S_["teeth"] + 2.75, .30)
    put(real("sweep_3", None, 0, .8), S_["bleed"] + 1.4, .16); put(real("swish"), S_["end"] + .08, .24)
    for a in (TAP1, TAP2): put(real("click_1"), S_["end"] + a, .40); put(real("swish"), S_["end"] + a + .14, .20)
def bed(N):
    y = real("music_texture_gsharp", None, 4.0); y = np.resize(y, N).copy(); t = np.arange(N) / SR; e = np.clip(t / 2.0, 0, 1) * np.clip((N / SR - t) / 2.5, 0, 1); hush = 1 - .8 * np.exp(-((t - 21.9) / .55) ** 2)      # the music ducks out for a breath on "But look"
    return (y / np.sqrt((y ** 2).mean()) * .050 * e * hush).astype(np.float32)
if __name__ == "__main__":
    if "test" in sys.argv:
        D = dict(hook=3.84, germ=9.09, nine=4.51, mice=4.21, half=4.24, drug=8.26, link=5.37, teeth=3.33, bleed=4.87, end=6.0); out = sys.argv[-1]
        for a in sys.argv[2:-1]: k, t = a.split("@"); scene(k, float(t), D[k]).resize((360, 640)).save(f"{out}/{list(D).index(k)}_{k}_{float(t):05.2f}.jpg")
    else:
        split_take("gums", LINES, "gums_daniel", CUES); two = "remix" in sys.argv      # python3.11 photoreal/gums.py remix: only the sound, onto the finished picture
        render("gums", LINES, scene, sound2 if two else sound, {"end": 5.5}, plain=("end", "nine", "half"), voice="Daniel", mute={"nine": 6, "half": 7}, bed=bed if two else None, remix="gums2" if two else None)
