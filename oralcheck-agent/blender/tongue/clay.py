"""Clay blueprints of the tongue for the photoreal reels: the anatomy is decided here, the look is added later.
    blender -b --factory-startup -P blender/tongue/clay.py -- <view> out.png      view: coated | patch | macro | under
Tongue (cm): the front two thirds, middle groove, mushroom-shaped (fungiform) bumps mostly at the tip and edges, a V of
nine vallate papillae at the back pointing to the throat. Macro (mm): cone-shaped filiform papillae with a few larger
round fungiform ones, food debris and dead cells caught between them (Mayo Clinic on what a white tongue is).
Colours are a tissue key, not a look: pink tongue, cream coating, white patch.
"""
import bpy, bmesh, math, sys, random
import numpy as np
from mathutils import Vector
view, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; random.seed(4); rng = np.random.default_rng(4)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = "Standard"; sc.eevee.taa_render_samples = 48
sc.eevee.use_raytracing = True
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
def mat(name, c, vcol=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = .55
    if vcol:
        a = m.node_tree.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; m.node_tree.links.new(a.outputs[0], p.inputs["Base Color"])
    return m
PINK, DPINK, CREAM, WHITE = (.62, .22, .22), (.55, .13, .14), (.80, .70, .52), (.92, .90, .86)
def light(loc, e, size, at=(0, 0, 0)):
    d = bpy.data.lights.new("a", "AREA"); d.energy = e; d.size = size; o = bpy.data.objects.new("a", d); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
def camera(loc, at, lens):
    d = bpy.data.cameras.new("c"); d.lens = lens; d.sensor_fit = "VERTICAL"; o = bpy.data.objects.new("c", d); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o; return d
def add(name, me, m, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); o.location = loc; sc.collection.objects.link(o)
    if not me.materials: me.materials.append(m)
    return o
def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(x, y, f, seed):
    r = np.random.default_rng(seed); n = 0
    for k in range(10):
        a, p = r.uniform(0, 6.28, 2); g = f * r.uniform(.5, 1.5); n = n + np.sin((x * np.cos(a) + y * np.sin(a)) * g + p)
    return n / 10

if view in ("coated", "patch"):
    # s: 0 at the back, 1 at the tip. Halfwidth and thickness along it; the tongue bends down over the lip at the tip.
    def hw(s): return 2.55 * np.sqrt(np.clip(1 - np.clip((s - .52) / .48, 0, 1) ** 2.3, 0, 1)) * (.93 + .07 * ss(s, 0, .5))
    def th(s): return 1.25 * np.sqrt(np.clip(1 - np.clip((s - .3) / .7, 0, 1) ** 3, 0, 1)) + .02
    def axis(s): return 7.4 * (.5 - s), -2.1 * np.clip(s - .45, 0, 1) ** 1.8 * 1.6 - .9 * np.clip(.2 - s, 0, 1) * 1.5      # y, z
    NS, NT = 1100, 900
    s = 1 - (1 - np.linspace(0, 1, NS)) ** 1.35; a = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    Sg, A = np.meshgrid(s, a, indexing="ij")
    c, q = np.cos(A), np.sin(A)
    X = np.sign(c) * np.abs(c) ** .8 * hw(Sg); up = q > 0
    Z = np.where(up, np.abs(q) ** .75 * th(Sg) * .55, -np.abs(q) ** .9 * th(Sg) * .75)
    u = X / 2.55
    Z -= np.where(up, .20 * np.exp(-(u / .10) ** 2) * ss(Sg, .03, .3) * (1 - ss(Sg, .78, .97)), 0)      # middle groove
    Z += np.where(up, .10 * np.exp(-((np.abs(u) - .45) / .3) ** 2), 0)
    y0, z0 = axis(Sg); Y = y0; Z = Z + z0
    top = ss(q, .05, .4)
    grain = noise(X, Y, 55, 1) * noise(X, Y, 48, 2); Z = Z + top * grain * .035 + .02 * noise(X, Y, 3, 5)
    # scalloped sides are common but not needed; keep the edge smooth
    coat = ss(noise(X, Y, 3.2, 7) * .35 + noise(X, Y, 12, 8) * .22 + 1.15 - 1.05 * np.abs(u) ** 2 - 1.25 * ss(Sg, .52, .95), .45, .62) * top
    col = np.empty(X.shape + (3,)); col[:] = PINK
    mix = lambda m, k: col * (1 - m[..., None]) + np.array(k) * m[..., None]
    if view == "coated":
        col = mix(coat, CREAM); Z = Z + coat * (.03 + .02 * grain)
    else:
        # one flat, sharp-edged white patch on the side of the tongue, the place the exam cares about
        d = np.sqrt(((Sg - .56) / .105) ** 2 + ((A - .22) / .36) ** 2) + .28 * noise(Sg * 60, A * 9, 1, 11) + .10 * noise(Sg * 200, A * 30, 1, 12)
        p = 1 - ss(d, .86, .96); col = mix(p, WHITE); Z = Z + p * .035; X = X + p * .035
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(NS - 1)[:, None] * NT; j = np.arange(NT)[None]; j2 = (j + 1) % NT
    f = np.stack([i + j, i + j2, i + NT + j2, i + NT + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("tongue"); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); rgba = np.ones((len(v), 4), np.float32); rgba[:, :3] = col.reshape(-1, 3)
    ca.data.foreach_set("color", rgba.ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    add("tongue", me, mat("t", PINK, True))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1); dot = bpy.data.meshes.new("dot"); bm.to_mesh(dot); bm.free()
    dot.polygons.foreach_set("use_smooth", np.ones(len(dot.polygons), bool)); DM = mat("f", DPINK); dot.materials.append(DM)
    V = v.reshape(NS, NT, 3); n = 0
    while n < 210:                                                # fungiform: many at the tip and edges, few in the middle
        ss_, aa = random.random(), random.uniform(.0, math.pi); uu = abs(math.cos(aa))
        if random.random() > .12 + .8 * max(ss_ - .45, 0) * 1.6 + .5 * max(uu - .55, 0): continue
        ii, jj = min(int(np.searchsorted(s, ss_)), NS - 2), int(aa / (2 * math.pi) * NT)
        if view == "coated" and coat[ii, jj] > .5 and random.random() < .75: continue
        if view == "patch" and p[ii, jj] > .3: continue
        o = add("fung", dot, DM, V[ii, jj]); r = random.uniform(.026, .042); o.scale = (r, r, r * .8); n += 1
    for k in range(9):                                            # vallate V, point toward the throat
        t = k - 4; ss_ = .055 + .028 * abs(t); aa = math.pi / 2 - t * .235
        ii, jj = int(np.searchsorted(s, ss_)), int(aa / (2 * math.pi) * NT); o = add("vall", dot, DM, V[ii, jj]); o.scale = (.12, .12, .06)
    light((-5, -6, 8), 700, 4); light((6, -3, 4), 350, 3); light((0, 7, 5), 500, 4)
    camera((6.6, -11.0, 8.6), (.05, -.35, -.55), 34)
elif view == "under":
    # The underside, tip lifted: smooth and shiny, a midline fold (lingual frenulum) down to the floor of the mouth, a deep
    # lingual vein each side of it, a fringed fold outside each vein, and the two small salivary openings at its foot.
    def grid(x, y, z, col, m, name):
        n, k = x.shape; v = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * k; j = np.arange(k - 1)[None]
        f = np.stack([i + j, i + j + 1, i + k + j + 1, i + k + j], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c = np.ones((len(v), 4), np.float32); c[:, :3] = col.reshape(-1, 3); ca.data.foreach_set("color", c.ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); add(name, me, m)
    TM = mat("t", PINK, True); BLUE = np.array((.16, .10, .30)); P = np.array((.66, .22, .22)); RED = np.array((.60, .14, .15))
    zz = 4.7 * (1 - (1 - np.linspace(0, 1, 700)) ** 1.5); U, Zg = np.meshgrid(np.linspace(-1, 1, 700), zz)
    h_ = np.clip(Zg / 4.7, 0, 1); w = 2.28 * np.sqrt(np.clip(1 - np.clip((h_ - .32) / .68, 0, 1) ** 2.25, 0, 1)) * (.86 + .14 * ss(h_, 0, .4)) + .01; a = U * np.pi / 2; X = np.sin(a) * w
    Y = -np.cos(a) ** .8 * (.85 * np.sqrt(np.clip(1 - (Zg / 4.75) ** 4, 0, 1)) + .05) - .35 * (Zg / 4.7) ** 2
    col = np.empty(X.shape + (3,)); col[:] = P; t = np.clip(Zg / 4.7, 0, 1)
    Y += .16 * np.exp(-(X / .22) ** 2) * ss(t, .45, .7) * (1 - ss(t, .85, 1))                          # shallow midline groove above the fold
    for sg in (-1, 1):
        vx = sg * (.52 + .16 * np.sin(Zg * 1.5 + sg) * .5 - .10 * t); on = (1 - ss(t, .70, .88)); g = np.exp(-((X - vx) / .075) ** 2) * on
        Y -= .07 * g; col = col * (1 - .8 * g[..., None]) + BLUE * .8 * g[..., None]                      # deep lingual vein
        fx = sg * (1.12 - .62 * t ** 1.5 + .035 * np.sin(Zg * 17 + sg)); g = np.exp(-((X - fx) / .055) ** 2) * ss(t, .12, .3) * (1 - ss(t, .72, .85)); Y -= .09 * g; col = col * (1 - .3 * g[..., None]) + RED * .3 * g[..., None]
    grid(X, Y, Zg - .45 * (1 - h_) ** 3, col, TM, "ventral")
    A_, B_ = np.meshgrid(np.linspace(-1, 1, 300), np.linspace(0, 1, 260)); FX = A_ * 3.3; FY = -3.4 * B_ + .4
    FZ = -.02 + .30 * np.exp(-((FY + .75) / .45) ** 2) - .30 * B_ + .22 * np.exp(-((np.abs(FX) - .45 - .9 * (1 - B_)) / .32) ** 2) * (1 - ss(B_, .55, .8)) + .03 * noise(FX, FY, 5, 3) - .5 * np.abs(A_) ** 4
    for sg in (-1, 1): FZ += .13 * np.exp(-(((FX - sg * .2) / .10) ** 2 + ((FY + 1.75) / .10) ** 2))      # salivary openings
    c2 = np.empty(FX.shape + (3,)); c2[:] = RED; grid(FX, FY, FZ, c2, TM, "floor")
    S1, S2 = np.meshgrid(np.linspace(0, 1, 120), np.linspace(0, 1, 60)); z1 = 2.45 * S1; yb = -.80 - .35 * (z1 / 4.7) ** 2; ye = np.interp(z1, [0, .5, 1.2, 2, 2.45], [-1.62, -1.45, -1.2, -1.0, -.95])
    for sg in (-1, 1): grid(sg * .055 * (1 - S2 ** 3) + 0 * S1, yb * (1 - S2) + ye * S2, z1 - .1, np.broadcast_to(np.array((.72, .30, .28)), S1.shape + (3,)).copy(), TM, "frenulum")
    light((-5, -7, 6), 650, 4); light((6, -5, 3), 260, 3); light((0, 5, 7), 500, 4)
    camera((.9, -12, 2.9), (0, -.6, 1.85), 34)
else:
    PM, FM, DB = mat("fil", (.70, .32, .30)), mat("fung", DPINK), mat("deb", CREAM)
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.active_object.data.materials.append(mat("floor", (.45, .13, .13)))
    def filiform(seed):
        r = np.random.default_rng(seed); bm = bmesh.new(); H = 1
        rings = [(0, .30), (.35, .27), (.62, .22), (.8, .15)]; prev = None
        for z, rad in rings:
            ring = [bm.verts.new((rad * math.cos(t), rad * math.sin(t), z)) for t in np.linspace(0, 6.283, 14, endpoint=False)]
            if prev: [bm.faces.new((prev[i], prev[(i + 1) % 14], ring[(i + 1) % 14], ring[i])) for i in range(14)]
            prev = ring
        bm.faces.new(prev)
        for k in range(7):                                        # the horny tufts at the top
            t = k / 7 * 6.283 + r.uniform(-.2, .2); b = Vector((.09 * math.cos(t), .09 * math.sin(t), .74)); tip = b + Vector((.16 * math.cos(t), .16 * math.sin(t) - .12, r.uniform(.3, .5)))
            rr = [bm.verts.new(b + Vector((.055 * math.cos(g), .055 * math.sin(g), 0))) for g in np.linspace(0, 6.283, 7, endpoint=False)]; e = bm.verts.new(tip)
            for i in range(7): bm.faces.new((rr[i], rr[(i + 1) % 7], e))
        me = bpy.data.meshes.new("fil"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(PM); return me
    F = [filiform(k) for k in range(5)]
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1); dome = bpy.data.meshes.new("dome"); bm.to_mesh(dome); bm.free()
    dome.polygons.foreach_set("use_smooth", np.ones(len(dome.polygons), bool)); dome.materials.append(FM)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for v in bm.verts: v.co *= random.uniform(.8, 1.15)
    crumb = bpy.data.meshes.new("crumb"); bm.to_mesh(crumb); bm.free(); crumb.materials.append(DB); crumb.polygons.foreach_set("use_smooth", np.ones(len(crumb.polygons), bool))
    fung = [(-.75, -.9), (1.15, .9), (-1.7, 2.6), (.4, 4.3), (2.6, 3.6)]
    for x, y in fung:
        o = add("fu", dome, FM, (x, y, .62)); o.scale = (.47, .47, .36); o = add("st", dome, FM, (x, y, .3)); o.scale = (.33, .33, .4)
    step = .47; pts = []
    for iy in range(-8, 34):
        for ix in range(-13, 14):
            x, y = (ix + .5 * (iy % 2)) * step + random.uniform(-.06, .06), iy * step * .87 + random.uniform(-.06, .06)
            if any((x - a) ** 2 + (y - b) ** 2 < .62 ** 2 for a, b in fung): continue
            o = add("fi", random.choice(F), PM, (x, y, 0)); h = random.uniform(.85, 1.15); o.scale = (.72, .72, h); o.rotation_euler = (random.uniform(.02, .16), random.uniform(-.08, .08), random.uniform(0, 6.28)); pts.append((x, y))
    for _ in range(9000):                                          # debris and dead cells packed between the papillae
        x, y = random.uniform(-6, 6), random.uniform(-3.5, 14)
        d = min((x - a) ** 2 + (y - b) ** 2 for a, b in pts + fung) ** .5
        if d < .16: continue
        o = add("d", crumb, DB, (x, y, random.uniform(.2, .98))); r = random.uniform(.035, .10)
        flat = random.random() < .35; o.scale = (r * 1.5, r * 1.3, r * .3) if flat else (r, r, r); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]
    light((-4, -3, 7), 420, 3); light((5, 3, 4), 220, 3); light((0, 12, 5), 500, 4, (0, 4, 0))
    camera((.2, -5.2, 4.6), (0, 1.3, .3), 42)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
