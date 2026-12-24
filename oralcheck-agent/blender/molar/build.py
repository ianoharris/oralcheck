"""Meshes and section textures for the molar, once, into blender/molar/cache/ (not committed; rebuild with
    blender -b --factory-startup -P blender/molar/build.py
"""
import bpy, numpy as np, openvdb as vdb, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shape as S
OUT = os.path.join(HERE, "cache"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- meshes ----
VOX = .09
ax = [np.arange(-8.9, 8.91, VOX, np.float32), np.arange(-8.6, 8.61, VOX, np.float32), np.arange(-16.4, 8.6, VOX, np.float32)]
G = np.meshgrid(*ax, indexing="ij")
for name in ["enamel", "dentin_shell", "pulp", "gum", "bone", "pdl"]:
    t = time.time(); d = getattr(S, name)(*G).astype(np.float32)
    g = vdb.FloatGrid(1.0); g.copyFromArray(np.clip(d, -1, 1)); g.transform = vdb.createLinearTransform(VOX)
    pts, quads = g.convertToQuads(0.0)
    pts = pts + np.array([a[0] for a in ax])
    # drop crumbs: keep pieces with many faces
    me = bpy.data.meshes.new(name); me.from_pydata(pts.tolist(), [], quads[:, ::-1].tolist()); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    print(name, len(quads), round(time.time() - t, 1), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "meshes.blend"))

# ---- section textures: fibres drawn along the true direction of tubules and rods (line integral convolution) ----
def bil(a, u, v):
    h, w = a.shape; u = np.clip(u, 0, w - 1.001); v = np.clip(v, 0, h - 1.001)
    i, j = u.astype(np.int32), v.astype(np.int32); f, g = u - i, v - j
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
def blur(a, n):
    for _ in range(n): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
def lic(field, noise, steps):
    gy, gx = np.gradient(field); m = np.hypot(gx, gy) + 1e-9; gx, gy = blur(gx / m, 6), blur(gy / m, 6)
    m = np.hypot(gx, gy) + 1e-9; gx, gy = (gx / m).astype(np.float32), (gy / m).astype(np.float32)
    h, w = field.shape; V0, U0 = np.mgrid[0:h, 0:w].astype(np.float32); acc = noise.copy()
    for sgn in (1, -1):
        u, v = U0.copy(), V0.copy()
        for _ in range(steps):
            du, dv = bil(gx, u, v), bil(gy, u, v); u += sgn * du; v += sgn * dv; acc += bil(noise, u, v)
    acc /= 2 * steps + 1; acc = (acc - acc.mean()) / acc.std()
    return np.clip(.5 + acc * .2, 0, 1)
def plane(x0, x1, z0, z1, w):
    h = int(w * (z1 - z0) / (x1 - x0)); X, Z = np.meshgrid(np.linspace(x0, x1, w, dtype=np.float32), np.linspace(z0, z1, h, dtype=np.float32))
    return X, np.full_like(X, S.CUT), Z
def save(a, name):
    h, w = a.shape[:2]; px = np.ones((h, w, 4), np.float32); px[..., :3] = a if a.ndim == 3 else a[..., None]
    im = bpy.data.images.new(name, w, h); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(px.ravel())
    im.filepath_raw = f"{OUT}/{name}.png"; im.file_format = "PNG"; im.save(); print(name, w, h, flush=True)
rng = np.random.default_rng(3)
def sect(rect, w, steps, name):
    P = plane(*rect, w); de, pu, cr = S.dentin(*P), S.pulp(*P), S.crown(*P)
    u = pu / (np.abs(pu) + np.abs(de) + .05)                       # 0 at the pulp, 1 at the enamel: tubules run up this
    n = rng.random(de.shape, dtype=np.float32)
    save(np.stack([lic(u, n, steps), lic(cr, n[::-1], steps), np.clip(u, 0, 1)], -1), name)   # R tubules, G rods, B depth
sect((-8.5, 8.5, -16.5, 8.5), 1700, 45, "sec_all")
TX, TZ = -2.86, 4.05       # the dive: dentin between the front cusp and its pulp horn
sect((TX - .8, TX + .8, TZ - 1.3, TZ + 1.3), 1500, 90, "sec_mid")
