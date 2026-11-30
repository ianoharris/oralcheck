"""
Mouth Notes, 3D lane (29 Nov 2026), Thu 11 Feb 2027: "A white blood cell vs HPV: how HPV hides."
(Re-angled 29 Nov: the 14 Dec episode already covers "most infections clear"; this one is about why it takes so long.)

Run by anim.py with the narration's timing:
    blender -b --factory-startup -P blender/hpvclear.py -- plan.json out_dir/ [preview seconds,comma,separated]

Science (Stanley M, Epithelial cell responses to infection with human papillomavirus, Clin Microbiol Rev 2012,
PMC3346303: the infectious cycle is exclusively intraepithelial, with no viremia and no virus-induced cell death,
so there is little inflammation to alert the immune system; HPV evades recognition for many months; clearance is
by cell-mediated immunity. CDC, About HPV, and Cancers Caused by HPV; NCI, HPV vaccines):
  - Nearly everyone will get HPV at some point in their lives.
  - Most HPV infections (9 out of 10) go away by themselves within 2 years. People with weakened immune
    systems may be less able to fight off (clear) HPV infections.
  - Sometimes infections last longer and can cause some cancers, including the back of the throat (base of
    the tongue and tonsils); cancer usually takes years, even decades, to develop.
  - The vaccine leads the body to make antibodies that stop the virus infecting cells.
Picture: ten lining cells in a row. Virus particles (small teal shells, as in the vaccine episode) land and
the cells they enter turn coral; white blood cells (ivory, bumpy) roll along and nine cells clear; one stays
infected and, much later, a small coral cluster grows from it. Then the vaccine version: Y-shaped antibodies
catch the particles before they reach the cells. Stylized; nothing to scale.
"""
import bpy, json, math, sys, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
plan = json.load(open(argv[0])); OUT = argv[1].rstrip("/") + "/"
FPS = 30
T = {s["key"]: s["t0"] for s in plan["shots"]}
L = {s["key"]: s["len"] for s in plan["shots"]}
TOTAL = plan["total"]
N_FRAMES = int(round(TOTAL * FPS))
fr = lambda t: 1 + int(round(t * FPS))
rnd = random.Random(31)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1000
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N_FRAMES
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "f"
sc.view_settings.view_transform = "Standard"
try:
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_shadows = True
except Exception:
    pass
BG = (0.913, 0.896, 0.871)
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*BG, 1); bg.inputs[1].default_value = 1.0


def mat(name, rgb, rough=0.55, sss=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    try:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
    except Exception:
        pass
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1); p.inputs["Emission Strength"].default_value = emit
    return m
def srgb(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))

FLOOR = mat("floor", tuple(c * 0.86 for c in BG), 0.9)
# the floor fades into the background with distance from the row, so there is no horizon band
_n = FLOOR.node_tree; _p = _n.nodes["Principled BSDF"]; _o = _n.nodes["Material Output"]
_g = _n.nodes.new("ShaderNodeNewGeometry"); _l = _n.nodes.new("ShaderNodeVectorMath"); _l.operation = "LENGTH"
_r = _n.nodes.new("ShaderNodeMapRange"); _r.inputs[1].default_value = 9; _r.inputs[2].default_value = 22
_m = _n.nodes.new("ShaderNodeMixShader"); _e = _n.nodes.new("ShaderNodeEmission"); _e.inputs[0].default_value = (*BG, 1)
_n.links.new(_g.outputs["Position"], _l.inputs[0]); _n.links.new(_l.outputs["Value"], _r.inputs[0])
_n.links.new(_r.outputs[0], _m.inputs[0]); _n.links.new(_p.outputs[0], _m.inputs[1]); _n.links.new(_e.outputs[0], _m.inputs[2])
_n.links.new(_m.outputs[0], _o.inputs["Surface"])
CELL = mat("cell", srgb("#e7a3a8"), 0.5, 0.25)
INF = mat("inf", srgb("#e8634a"), 0.45, 0.15)
NUC = mat("nuc", srgb("#b0606e"), 0.5)
VIR = mat("vir", srgb("#0d7377"), 0.45)
WBC = mat("wbc", srgb("#f4efe6"), 0.6, 0.3)
AB = mat("ab", srgb("#f1ece2"), 0.5)

def light(kind, loc, energy, size=5):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = energy
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
light("AREA", (6, -9, 9), 600, 10); light("AREA", (-9, -4, 4), 160, 8); light("AREA", (0, 8, 6), 220, 8)
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 38
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = bpy.data.objects.new("target", None); sc.collection.objects.link(target)
con = cam.constraints.new("TRACK_TO"); con.target = target; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(FLOOR)

def key(obj, t, **kw):
    for k, v in kw.items():
        setattr(obj, k, v); obj.keyframe_insert(k, frame=fr(max(0.0, t)))
def ease(x): return 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 4
def span(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
OFF = (0.001,) * 3

# ---- ten lining cells: each a rounded block with a nucleus; an infected overlay swaps in ------------
N = 10; GAP = 1.5; X0 = -(N - 1) * GAP / 2
PERSIST = 6                                   # the one that does not clear
bpy.ops.mesh.primitive_cube_add(size=1)
cp = bpy.context.active_object; bv = cp.modifiers.new("b", "BEVEL"); bv.width = 0.25; bv.segments = 5
bpy.ops.object.shade_smooth(); cp.hide_render = cp.hide_viewport = True
cells = []
for i in range(N):
    x = X0 + i * GAP
    def block(m, s=1.0):
        o = cp.copy(); o.data = cp.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
        o.hide_render = o.hide_viewport = False; sc.collection.objects.link(o)
        o.location = (x, 0, 0.7); o.scale = (1.35 * s, 1.35 * s, 1.4 * s); return o
    normal = block(CELL); inf = block(INF, 1.005); inf.scale = OFF
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(x, -0.62, 0.8)); nu = bpy.context.active_object
    nu.data.materials.append(NUC); bpy.ops.object.shade_smooth()
    cells.append({"x": x, "n": normal, "i": inf})

# ---- virus particles: small faceted shells ------------------------------------------------------------
def virus():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22)
    o = bpy.context.active_object; o.data.materials.append(VIR)
    b = o.modifiers.new("b", "BEVEL"); b.width = 0.03; b.segments = 2
    return o

# ---- white blood cells: bumpy ivory blobs ------------------------------------------------------------
def wbc():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.85)
    o = bpy.context.active_object; o.data.materials.append(WBC); bpy.ops.object.shade_smooth()
    tx = bpy.data.textures.new("w", "VORONOI"); tx.noise_scale = 0.35
    d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 0.18
    return o

# ---- antibodies: Y shapes -----------------------------------------------------------------------------
def antibody():
    parts = []
    for (loc, rot, Lh) in [((0, 0, 0), (0, 0, 0), 0.34), ((0.1, 0, 0.26), (0, 0.6, 0), 0.26), ((-0.1, 0, 0.26), (0, -0.6, 0), 0.26)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.045, depth=Lh, location=loc, rotation=rot)
        parts.append(bpy.context.active_object)
    for c in parts: c.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.data.materials.append(AB); bpy.ops.object.shade_smooth()
    return o

tL, tQ, tC, tP, tV = T["land"], T["quiet"], T["clear"], T["persist"], T["vaccine"]
# round one: particles fall onto every cell during "land" (and are already falling on frame 0, for the hook)
for i, c in enumerate(cells):
    v = virus()
    top = Vector((c["x"] + rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1.45)); sky = top + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0), 7))
    t_hit = tL + 0.3 + i * 0.22
    key(v, 0, location=sky.lerp(top, 0.35)); key(v, t_hit, location=top)
    key(v, 0, rotation_euler=(0, 0, 0)); key(v, t_hit, rotation_euler=(2, 1, 3))
    key(v, 0, scale=(1, 1, 1)); key(v, t_hit + 0.15, scale=(1, 1, 1)); key(v, t_hit + 0.5, scale=OFF)   # it goes in
    c["hit"] = t_hit
    key(c["i"], 0, scale=OFF); key(c["i"], t_hit + 0.2, scale=OFF); key(c["i"], t_hit + 0.7, scale=(1.36, 1.36, 1.41))
# "quiet": one white blood cell rolls past the infected row and does not react (nothing raises the alarm).
# "clear": two roll back along it, and each cell they pass clears, except one
xa, xb = X0 - 3, X0 + (N - 1) * GAP + 3
w0 = wbc()
key(w0, 0, location=(xb, -1.6, 0.85), scale=OFF); key(w0, tQ + 0.2, location=(xb, -1.6, 0.85), scale=OFF)
key(w0, tQ + 0.6, location=(xb - 0.6, -1.6, 0.85), scale=(1, 1, 1))
key(w0, tQ + L["quiet"] - 0.3, location=(xa, -1.6, 0.85), scale=(1, 1, 1)); key(w0, tQ + L["quiet"], location=(xa, -1.6, 0.85), scale=OFF)
key(w0, 0, rotation_euler=(0, 0, 0)); key(w0, tQ + L["quiet"], rotation_euler=(0, -6.0, 0))
w1, w2 = wbc(), wbc()
for w, y, d0 in ((w1, -1.6, 0.0), (w2, 1.5, 0.6)):
    key(w, 0, location=(xa, y, 0.85), scale=OFF); key(w, tC - 0.1, location=(xa, y, 0.85), scale=OFF)
    key(w, tC + 0.3, location=(xa + 0.6, y, 0.85), scale=(1, 1, 1))
    key(w, tC + L["clear"] - 0.2, location=(xb, y, 0.85), scale=(1, 1, 1))
    key(w, tC + L["clear"] + 0.3, location=(xb, y, 0.85), scale=OFF)
    key(w, 0, rotation_euler=(0, 0, 0)); key(w, tC + L["clear"], rotation_euler=(0, 6.0, 0))
for i, c in enumerate(cells):
    if i == PERSIST:
        continue
    frac = (c["x"] - xa) / (xb - xa)
    t_clear = tC + 0.3 + frac * (L["clear"] - 0.5)
    key(c["i"], t_clear, scale=(1.36, 1.36, 1.41)); key(c["i"], t_clear + 0.5, scale=OFF)
# the one that lasts: later a small cluster grows from it ("persist", "throat")
pc = cells[PERSIST]
cluster = []
for k in range(7):
    o = cp.copy(); o.data = cp.data.copy(); o.data.materials.clear(); o.data.materials.append(INF)
    o.hide_render = o.hide_viewport = False; sc.collection.objects.link(o)
    a = k * 2 * math.pi / 7
    loc = Vector((pc["x"] + 0.75 * math.cos(a), 0.75 * math.sin(a), 1.75 + 0.25 * (k % 2)))
    o.location = loc; s = 0.62
    t0 = tP + 1.5 + k * 0.35
    key(o, 0, scale=OFF); key(o, t0, scale=OFF); key(o, t0 + 0.6, scale=(s, s, s))
    key(o, tV - 0.4, scale=(s, s, s)); key(o, tV + 0.2, scale=OFF)
    cluster.append(o)
# the vaccine version: everything resets; antibodies wait above the row and catch round two in mid-air
key(pc["i"], tV - 0.4, scale=(1.36, 1.36, 1.41)); key(pc["i"], tV + 0.2, scale=OFF)
for i, c in enumerate(cells):
    for k in range(2):
        v = virus(); ab = antibody()
        sky = Vector((c["x"] + rnd.uniform(-0.6, 0.6), rnd.uniform(-0.5, 0.3), 8.5)); catch = Vector((sky.x * 0.98, sky.y, 3.2 + rnd.uniform(-0.3, 0.6)))
        t_c = tV + 1.2 + i * 0.12 + k * 0.5
        key(v, 0, location=sky, scale=OFF); key(v, tV + 0.3, location=sky, scale=OFF)
        key(v, tV + 0.5, location=sky, scale=(1, 1, 1)); key(v, t_c, location=catch, scale=(1, 1, 1))
        key(v, t_c + 2.2, location=catch + Vector((0, 0, 0.3)), scale=(1, 1, 1))
        abp = catch + Vector((rnd.uniform(-0.35, 0.35), -0.35, -0.3))
        key(ab, 0, location=abp - Vector((0, 0, 1.4)), scale=OFF); key(ab, tV + 0.5, location=abp - Vector((0, 0, 1.4)), scale=OFF)
        key(ab, tV + 1.0, location=abp - Vector((0, 0, 1.4)), scale=(1.4, 1.4, 1.4)); key(ab, t_c, location=abp, scale=(1.4, 1.4, 1.4))
        key(ab, t_c + 2.2, location=abp + Vector((0, 0, 0.3)), scale=(1.4, 1.4, 1.4))
        ab.rotation_euler = (0.2, 0, rnd.uniform(-0.4, 0.4))

SHOTS = [
    ("hook",    0.0, (24, 15.5, (0, 0, 2.0))),
    ("land",    0.3, (26, 14.5, (0, 0, 1.2))),
    ("clear",   0.0, (28, 14.5, (0, 0, 0.9))),
    ("quiet",   0.0, (14, 12.0, (2.0, 0, 1.0))),
    ("persist", 0.4, (22, 7.0, (cells[PERSIST]["x"], 0, 1.3))),
    ("vaccine", 0.0, (20, 15.0, (0, 0, 2.4))),
    ("close",   0.0, (22, 15.0, (0, 0, 2.0))),
    ("cta",     0.0, (24, 16.0, (0, 0, 1.8))),
]
moments = [(T[k] + dt, v) for k, dt, v in SHOTS if k in T]
def cam_at(t):
    prev = moments[0][1]
    for tk, v in moments:
        if t < tk:
            return prev, v, ease(span(t, tk - 1.3, tk))
        prev = v
    return prev, prev, 1.0
for f in range(1, N_FRAMES + 1, 3):
    t = (f - 1) / FPS
    a, b, k = cam_at(t)
    el = math.radians(a[0] + (b[0] - a[0]) * k); dist = a[1] + (b[1] - a[1]) * k
    tg = Vector(a[2]).lerp(Vector(b[2]), k)
    yaw = 0.2 * math.sin(t * 0.1) - 0.12
    cam.location = tg + Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el))) * dist
    cam.keyframe_insert("location", frame=f)
    target.location = tg; target.keyframe_insert("location", frame=f)

if len(argv) > 2:
    for sec in argv[2].split(","):
        sc.frame_set(fr(float(sec))); sc.render.filepath = OUT + f"p_{float(sec):05.1f}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("RENDERED", N_FRAMES)
