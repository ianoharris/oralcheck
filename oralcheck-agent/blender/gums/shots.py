"""Moving Blender shots for the gum germ reel. EEVEE, one process at a time.
    blender -b --factory-startup -P blender/gums/shots.py -- <shot> <outdir> [scale% | f1,f2,...]      shots: brain trayad trayno scale drop
brain is a still blueprint for the image model. trayad has exactly 54 slides and lights 49; trayno has 50 and lights 26 (Dominy 2019, the Kgp enzyme).
Brain, jaw and teeth: Z-Anatomy, CC BY-SA 4.0 (anatomy3d/ATTRIBUTION.md). The helpers come from blender/radium/shots.py.
"""
import os
_h = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); exec(open(f"{_h}/radium/shots.py").read().split('if SHOT == "hook":')[0].replace("__file__", repr(f"{_h}/radium/shots.py")))
import re
def box(name, sx, sy, z0, z1, m, bev=1.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new(name)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, z0 + (v.co.z + .5) * (z1 - z0)))
    bm.to_mesh(me); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    for p in me.polygons: p.use_smooth = True
    return o
def floor(col=(.010, .011, .012), rough=.42): return box("floor", 9000, 9000, -20, 0, mat("floor", col, rough), .1)

if SHOT == "brain":                                                # a clear glass brain, front to the left
    KEEP = re.compile(r"gyrus|gyri|lobule|cuneus|insula|pole|cerebellum|vermis|pons|medulla obl|midbrain|declive|culmen|orbital sulci|white matter of tel|olive|flocculus", re.I); DROP = re.compile(r"arter|vein|tract|branch|nerve|muscle|bone|sinus|fascia|peduncle|falx|tentor|aqueduct|gland|bulb|orbicularis|lingula", re.I); bpy.ops.import_scene.gltf(filepath=f"{R}/anatomy3d/head.glb")
    keep = [o for o in sc.objects if o.type == "MESH" and KEEP.search(o.name) and not DROP.search(o.name)]; print("parts", len(keep), sorted(o.name for o in keep))
    for o in keep: m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world.identity()
    for o in list(sc.objects):
        if o not in keep: bpy.data.objects.remove(o)
    A = [v.co for o in keep for v in o.data.vertices]; mid = Vector([(min(v[i] for v in A) + max(v[i] for v in A)) / 2 for i in range(3)]); print("size", [(max(v[i] for v in A) - min(v[i] for v in A)) * 1000 for i in range(3)])
    m = mat("clay", (.62, .66, .68), .35)
    for o in keep:
        for v in o.data.vertices: v.co = (v.co - mid) * 1000
        o.data.materials.clear(); o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    world((.01, .01, .012)); area((-220, -160, 260), 1.6e6, 90, (1, .95, .88)); area((240, 60, 140), 1.4e6, 90, (.4, .9, .95)); area((0, 260, 200), 1e6, 160); c = camera(62); aim(c, (-560, -300, 120), (0, 0, 22)); shoot(1, lambda t: None)

def tray(n, cols, lit_n, seed, t0, t1, frames, drift):
    world((.006, .008, .009)); floor(); rows = n // cols; assert n == cols * rows; random.seed(seed); fr = mat("frame", (.055, .065, .068), .45, .3); gl = mat("glass", (.62, .72, .74), .08); g = gl.node_tree.nodes["Principled BSDF"]; g.inputs["Alpha"].default_value = .30; gl.surface_render_method = "BLENDED"; lab = mat("label", (.80, .79, .75), .7)
    DX, DY = 34, 92 if rows <= 6 else 62; SX, SY = 27, DY - 12; box("tray", cols * DX + 14, rows * DY + 14, 0, 5, fr, 3); idx = list(range(n)); random.shuffle(idx); lit = idx[:lit_n]; when = {i: t0 + (t1 - t0) * (k / (lit_n - 1)) ** .8 for k, i in enumerate(lit)}; T = []
    for i in range(n):
        x, y = (i % cols - (cols - 1) / 2) * DX, ((rows - 1) / 2 - i // cols) * DY; s = box("s", SX, SY, 7, 8.4, gl, .4); s.location = (x, y, 0); l = box("l", SX - 1, SY * .20, 8.5, 8.8, lab, .2); l.location = (x, y + SY * .38, 0)
        tm = mat(f"t{i}", (.36, .26, .27), .55); b = tm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.92, .11, .035, 1); r = [9.2 * (1 + .22 * noise.noise((math.cos(a * .3927) * 1.3, math.sin(a * .3927) * 1.3, i * 3.7))) for a in range(16)]; bm = bmesh.new(); bmesh.ops.triangulate(bm, faces=[bm.faces.new([bm.verts.new((r[a] * math.cos(a * .3927), r[a] * math.sin(a * .3927) * min(SY / 62, 1.35), 8.7)) for a in range(16)])]); me = bpy.data.meshes.new("t"); bm.to_mesh(me); me.materials.append(tm); o = link(bpy.data.objects.new("t", me)); o.location = (x, y - SY * .10, 0); T.append((i, o, b))
    assert len(T) == n and len(when) == lit_n; area((-300, -200, 420), 2.6e6, 200, (1, .94, .86)); area((340, 120, 240), 1.6e6, 200, (.45, .92, .95)); c = camera(52); H = rows * DY
    def pose(t):
        for i, o, b in T:
            k = max(t - when[i], 0) if i in when else 0; f = ez(k / .16); b.inputs["Emission Strength"].default_value = f * (3.2 + 5 * math.exp(-7 * k)); b.inputs["Base Color"].default_value = (.36 + .44 * f, .26 - .16 * f, .27 - .21 * f, 1); o.scale = [1 + .22 * f * math.exp(-8 * k)] * 3
        u = t * 30 / frames; an = math.radians(drift * (.5 - u)); d = 1120 - 90 * u; aim(c, (d * .52 * math.sin(an), -d * .52 * math.cos(an), d * .86), (0, 8, 74))
    shoot(frames, pose, "JPG")
if SHOT == "trayad": tray(54, 9, 49, 5, .95, 2.95, 136, 26)         # "nine in ten" is said 2.2 to 3.2 s in
if SHOT == "trayno": tray(50, 10, 26, 9, 1.9, 3.1, 128, -26)        # "about half" at 2.4 s

if SHOT == "scale":                                                # drug against placebo: the pans swing, then settle level at "no better"
    world((.006, .008, .009)); floor(); brass = mat("brass", (.52, .36, .15), .26, .95); dark = mat("dark", (.05, .06, .062), .4, .5); co, wh = mat("co", (.80, .13, .07), .3, coat=.5), mat("wh", (.84, .83, .80), .35, coat=.4); TILT = lambda t: 13 * math.exp(-.62 * max(t - 1.0, 0)) * math.sin(2.35 * max(t - .5, 0)) * (1 - ez((t - 5.3) / 1.1)) * ez((t - .5) / .5)
    lathe([(62, 0), (62, 6), (54, 12), (12, 16), (7, 26), (6, 236), (9, 240), (9, 250), (3, 256)], brass, "post"); beam = box("beam", 300, 8, -4, 5, brass, 2); beam.location = (0, 0, 244); hub = lathe([(11, -7), (11, 7)], brass, "hub"); hub.rotation_euler = (math.pi / 2, 0, 0); hub.location = (0, 0, 244); P = []
    def caps(m1, x, z, seed): r = 6.2; o = lathe([(r * .35, -14.6), (r * .75, -13), (r, -10), (r, 10), (r * .75, 13), (r * .35, 14.6)], m1, "cap", 28); return o
    for side, m1 in ((-1, co), (1, wh)):
        e = bpy.data.objects.new("pan", None); link(e); pan = lathe([(20, -6), (44, -3), (56, 6), (58, 9), (55, 8), (43, 0), (20, -2)], brass, "dish"); pan.parent = e; ch = []
        for a in (90, 210, 330): w = lathe([(.9, 0), (.9, 1)], brass, "wire", 8); w.parent = e; p0 = Vector((55 * math.cos(math.radians(a)), 55 * math.sin(math.radians(a)), 7)); p1 = Vector((0, 0, 142)); w.location = p0; w.scale.z = (p1 - p0).length; w.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        random.seed(3); C = []
        for i in range(16):                                         # the same sixteen places on both sides, so the loads match
            q = caps(m1, 0, 0, i); q.parent = e; ring, layer = (i % 8), i // 8; rr = 27 if layer == 0 else 15; an = ring * .785 + layer * .4 + random.uniform(-.15, .15); home = Vector((rr * math.cos(an), rr * math.sin(an), 7 + 12 * layer)); q.rotation_euler = (math.pi / 2 + random.uniform(-.12, .12), random.uniform(-.1, .1), an + random.uniform(-.5, .5) + 1.57); C.append((q, home, .15 + i * .085 + (0 if side < 0 else .22), q.rotation_euler.copy()))
        P.append((side, e, C))
    area((-260, -240, 380), 2.6e6, 150, (1, .94, .86)); area((300, 60, 240), 1.8e6, 150, (.45, .92, .95)); area((0, 360, 260), 1.4e6, 200); c = camera(50)
    def pose(t):
        a = math.radians(TILT(t)); beam.rotation_euler = (0, a, 0)
        for side, e, C in P:
            e.location = (side * 142 * math.cos(a), 0, 244 - side * 142 * math.sin(a) - 142); e.rotation_euler = (0, math.radians(1.6) * math.sin(t * 3.1 + side) * math.exp(-.35 * t), 0)
            for q, h, s, r0 in C: k = min(max((t - s) / .42, 0), 1); q.hide_render = t < s; q.location = h + Vector((0, 0, 230 * (1 - k * k))); q.rotation_euler = (r0.x + 5 * (1 - k), r0.y + 3 * (1 - k), r0.z)
        u = t / 8.3; an = math.radians(-22 + 40 * u); d = 900 - 90 * ez(u); aim(c, (d * math.sin(an), -d * math.cos(an), 300 - 60 * u), (0, 0, 182))
    shoot(248, pose, "JPG")

if SHOT == "drop":                                                 # "What gum disease will certainly take is teeth": one molar rocks, lifts out and falls
    bone, T = jaw(); sc.eevee.taa_render_samples = 16; sc.eevee.use_raytracing = False; world((.004, .005, .006)); hero = next(o for o in T if "first molar.l" in o.name); p = hero.location.copy()
    area((170, -120, 150), 9.5e5, 60, (1, .93, .84)); area((-160, -40, 60), 5e5, 60, (.20, .85, .90)); area((0, 190, 130), 4e5, 100); c = camera(66); side = 1 if p.x > 0 else -1
    def pose(t):
        w = ez((t - .3) / .5) * (t < 1.95); k = max(t - 1.95, 0); up = 15 * ez((t - 1.2) / .75); hero.rotation_euler = (math.radians(6) * math.sin(t * 11) * w + 3.2 * k, math.radians(5) * math.sin(t * 8) * w - 2.4 * k * side, 1.2 * k); hero.location = p + Vector((side * 46 * k, -14 * k, up + 70 * k - 360 * k * k))
        an = math.radians(side * (58 - 8 * t)); d = 250 - 12 * t; aim(c, (p.x + d * math.sin(an), p.y - d * math.cos(an), p.z + 105 - 6 * t), (p.x, p.y, p.z + 14))
    shoot(100, pose, "JPG")
