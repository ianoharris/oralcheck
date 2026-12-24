"""The lower first molar as maths: signed distance functions in millimetres (x mesial to distal, y buccal to lingual,
z up, z = 0 at the neck of the tooth). Negative is inside. Every layer comes from the same functions, so enamel, dentin
and pulp nest correctly wherever the tooth is cut. Stylized from textbook proportions of a mandibular first molar:
crown about 11 x 10.5 x 7.5 mm, five cusps, two roots about 14 mm long, enamel about 2 to 2.5 mm over the cusps and
thinning to nothing at the neck. Not a scan of a real tooth.
"""
import numpy as np

CUT = -1.9          # the section runs through the buccal cusps, so cusps, pulp horns and both roots all show

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def lerp(z, zs, vs, soft=.55):
    """Interpolation with the corners rounded off (sigma `soft` mm), so no profile shows a kink."""
    t = np.linspace(-20, 12, 1601); v = np.interp(t, zs, vs)
    k = np.exp(-.5 * (np.arange(-150, 151) * .02 / soft) ** 2); k /= k.sum()
    v = np.convolve(np.pad(v, 150, mode="edge"), k, "valid")
    return np.interp(z, t, v).astype(np.float32)
def ell(px, py, a, b):
    """Near-true distance to an ellipse."""
    k0 = np.sqrt((px / a) ** 2 + (py / b) ** 2) + 1e-6; k1 = np.sqrt((px / a ** 2) ** 2 + (py / b ** 2) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# x, y, height of each cusp tip, slope
CUSPS = [(-3.0, -2.5, 7.35, .74), (0.55, -2.75, 7.2, .74), (3.55, -1.35, 6.75, .8), (-2.6, 2.75, 7.75, .78), (2.0, 2.8, 7.5, .76)]

def occlusal(x, y):
    h = None
    for cx, cy, cz, s in CUSPS:
        r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + 0.38 ** 2) - 0.38
        a = np.arctan2(y - cy, x - cx)
        c = cz - s * r * (1 + 0.10 * np.cos(3 * a + cx * 2)) + 0.05 * r * np.sin(5 * a + cy)
        h = c if h is None else smax(h, c, 0.22)
    # marginal ridges, front and back
    for sx in (-1, 1):
        ridge = 6.0 - 1.1 * np.abs(x - sx * 4.35) - 0.07 * y ** 2
        h = smax(h, ridge, 0.5)
    return h

def crown(x, y, z):
    a = lerp(z, [-4, -1, 0, 2, 4.6, 6.5, 8], [4.3, 4.4, 4.55, 5.1, 5.5, 5.1, 4.5])
    b = lerp(z, [-4, -1, 0, 2.2, 4.6, 6.5, 8], [4.2, 4.35, 4.5, 5.25, 5.05, 4.4, 3.7])
    yc = lerp(z, [0, 2, 8], [0, 0, 0.35])
    p = 2.7
    q = (np.abs(x / a) ** p + np.abs((y - yc) / b) ** p) ** (1 / p)
    side = (q - 1) * np.minimum(a, b) * 0.96
    # shallow developmental grooves down the cheek side
    for gx in (-1.2, 2.3):
        side = side + 0.28 * np.exp(-((x - gx) / 0.45) ** 2) * smooth(-y, 2, 4) * smooth(z, 2.2, 5.5)
    top = (z - occlusal(x, y)) / 1.22
    return smax(smax(side, top, 1.0), -z - 0.6, 0.3)

def root_paths(z):
    m = lerp(z, [-14, -11, -7, -3, 0], [-2.35, -2.95, -3.15, -2.65, -2.2])
    d = lerp(z, [-13, -10, -6, -3, 0], [3.65, 3.55, 3.1, 2.6, 2.2])
    return m, d

def roots(x, y, z):
    m, d = root_paths(z)
    def one(cx, zs, ax, by):
        a, b = lerp(z, zs, ax), lerp(z, zs, by)
        return ell(x - cx, y, a, b)
    mr = one(m, [-14.2, -13.4, -10, -5, 0], [.25, .85, 1.35, 1.8, 2.3], [1.9, 2.3, 3.1, 3.9, 4.3])
    dr = one(d, [-13.2, -12.4, -9, -5, 0], [.25, .85, 1.35, 1.8, 2.3], [1.9, 2.2, 2.8, 3.5, 4.1])
    r = smin(smax(mr, -14.0 - z, .5), smax(dr, -13.0 - z, .5), 0.5)
    a = lerp(z, [-4, -1, 0, 1], [4.2, 4.3, 4.35, 4.35]); b = lerp(z, [-4, -1, 0, 1], [3.9, 4.3, 4.45, 4.4])
    q = (np.abs(x / a) ** 2.6 + np.abs(y / b) ** 2.6) ** (1 / 2.6)
    # the trunk ends in an arch between the roots (the furcation)
    trunk = smax((q - 1) * 4.2, -(z + 3.1 - 0.32 * np.minimum(np.abs(x), 3) ** 2 * 0.9), 0.5)
    return smax(smin(r, trunk, 0.9), z + .1, 0.5)

def enamel_t(x, y, z): return lerp(z, [-.6, 0, 1, 2.5, 5, 7], [-.02, .04, .55, 1.15, 1.7, 2.15], .3)

def dentin(x, y, z):
    return smin(crown(x, y, z) + enamel_t(x, y, z), roots(x, y, z), 0.3)

def tooth(x, y, z): return np.minimum(crown(x, y, z), dentin(x, y, z))

def seg(x, y, z, a, b, ra, rb, sy=1.0):
    a, b = np.array(a, float), np.array(b, float); d = b - a
    px, py, pz = x - a[0], (y - a[1]) / sy, z - a[2]; d2 = d * np.array([1, 1 / sy, 1])
    h = np.clip((px * d2[0] + py * d2[1] + pz * d2[2]) / (d2 @ d2), 0, 1)
    return np.sqrt((px - h * d2[0]) ** 2 + (py - h * d2[1]) ** 2 + (pz - h * d2[2]) ** 2) - (ra + (rb - ra) * h)

HORNS = [((-2.0, -1.8, 1.2), (-2.65, -2.05, 3.55)), ((.4, -1.9, 1.2), (.5, -2.1, 3.2)), ((1.9, -1.7, 1.1), (3.0, -1.75, 3.2)),
         ((-1.9, 1.7, 1.2), (-2.3, 2.1, 3.7)), ((1.6, 1.7, 1.2), (1.8, 2.1, 3.4))]
def canal_pts(which):
    zs = np.linspace(.3, -14.6 if which == "m" else -13.6, 22)
    m, d = root_paths(zs)
    y = np.interp(zs, [-14, -8, 0], [-1.75, -1.9, -1.9]) if which == "m" else np.interp(zs, [-14, -8, 0], [-1.75, -1.8, -1.8])
    return np.stack([m if which == "m" else d, y, zs], 1)

def pulp(x, y, z):
    qx, qy, qz = np.abs(x) - 1.75, np.abs(y) - 1.9, np.abs(z - .6) - .35
    s = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - .5
    for a, b in HORNS: s = smin(s, seg(x, y, z, a, b, .55, .12), .4)
    for w in "md":
        P = canal_pts(w); R = np.linspace(.42, .13, len(P))
        c = seg(x, y, z, P[0], P[1], R[0], R[1], 1.5)
        for i in range(1, len(P) - 1): c = np.minimum(c, seg(x, y, z, P[i], P[i + 1], R[i], R[i + 1], 1.5))
        s = smin(s, c, .7)
    m, _ = root_paths(z)
    s = smin(s, np.maximum(np.sqrt((x - m) ** 2 + (y - 1.9) ** 2) - lerp(z, [-13.5, 0], [.13, .4]), np.maximum(-13.4 - z, z - .5)), .25)
    return s

def rbox(x, y, z, c, h, r):
    q = [np.abs(v - cc) - hh + r for v, cc, hh in zip((x, y, z), c, h)]
    return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - r

XH, ZB = 8.0, -15.8
def gum_top(x, y): return 1.0 + 1.5 * smooth(np.abs(x), 3.5, 6.8) - .5 * smooth(np.abs(y), 4, 8) + .06 * np.sin(x * 2.1) * np.cos(y * 1.7)
def block(x, y, z):
    """Gum and bone together, before the tooth is taken out."""
    b = rbox(x, y, z, (0, 0, ZB / 2 + 2), (XH, 7.6, -ZB / 2 + 2), .5)
    b = smax(b, (z - gum_top(x, y)) * .9, 1.3)
    # the soft edge rolls down to the tooth
    return smax(b, -(tooth(x, y, z) - .02), .35)
def bone_core(x, y, z):
    crest = -1.3 + .9 * smooth(np.abs(x), 3.5, 7) - .35 * smooth(np.abs(y), 4, 7)
    return smax(np.abs(y) - 6.2, (z - crest) * .9, 1.0)
PDL = .28
def bone(x, y, z):
    return np.maximum(np.maximum(bone_core(x, y, z), rbox(x, y, z, (0, 0, ZB / 2 + 2), (XH, 9, -ZB / 2 + 2), .5)), -(tooth(x, y, z) - PDL))
def gum(x, y, z): return np.maximum(block(x, y, z), -bone_core(x, y, z))
def pdl(x, y, z): return np.maximum(np.maximum(tooth(x, y, z) - PDL, -tooth(x, y, z)), bone_core(x, y, z))
def enamel(x, y, z): return np.maximum(crown(x, y, z), -dentin(x, y, z))
def dentin_shell(x, y, z): return np.maximum(dentin(x, y, z), -pulp(x, y, z))
