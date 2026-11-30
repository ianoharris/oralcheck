"""
Mouth Notes, 3D lane (29 Nov 2026), Thu 4 Feb 2027: "Why your tongue has a map."

Run by anim.py with the narration's timing:
    blender -b --factory-startup -P blender/geo.py -- plan.json out_dir/ [preview seconds,comma,separated]

Same tongue surface as blender/furry.py (filiform cones, a few fungiform bumps).
Science:
  - Geographic tongue (benign migratory glossitis): patches lose their filiform papillae, leaving smooth
    red areas with pale, slightly raised borders; the patches heal in one place and appear in another, so
    the "map" moves over days to weeks (topics.py; review literature summarised in Cleveland Clinic J Med,
    Benign migratory glossitis, 2025). Entirely benign, not cancer.
  - About 3% of adults (worldwide meta-analysis, PubMed 36208129).
  - Fissured tongue: grooves across the top; benign, not a sign of disease including cancer (Cleveland
    Clinic, Fissured tongue; DermNet). Ian's photo, cropped to the tongue, on a card during "cousin".
  - The contrast: a red or white patch that stays in one place for two weeks gets checked (two-week rule).
Stylized: patch sizes and speeds are illustrative; nothing to scale.
"""
import bpy, json, math, os, sys, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
plan = json.load(open(argv[0])); OUT = argv[1].rstrip("/") + "/"
FPS = 30
T = {s["key"]: s["t0"] for s in plan["shots"]}
L = {s["key"]: s["len"] for s in plan["shots"]}
TOTAL = plan["total"]
N_FRAMES = int(round(TOTAL * FPS))
fr = lambda t: 1 + int(round(t * FPS))
rnd = random.Random(23)
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "..", "assets", "photos_from_ian", "tongue_fissured_crop.png")   # tongue only: no lips or teeth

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


def mat(name, rgb, rough=0.55, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    try:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
    except Exception:
        pass
    return m
def srgb(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))

SURF = mat("surface", srgb("#c4646c"), 0.6, 0.3)
CONE = mat("cone", srgb("#e39a9c"), 0.5, 0.2)
FUNG = mat("fung", srgb("#b8323f"), 0.45, 0.3)
BARE = mat("bare", srgb("#c8323e"), 0.25, 0.3)    # the smooth, glossier red of a patch
RIM = mat("rim", srgb("#f4eee6"), 0.6, 0.1)       # the pale border
STAY = mat("stay", srgb("#f7f4ee"), 0.8)          # the patch that stays put

nt = SURF.node_tree; p = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
geo = nt.nodes.new("ShaderNodeNewGeometry"); vlen = nt.nodes.new("ShaderNodeVectorMath"); vlen.operation = "LENGTH"
ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs[1].default_value = 14; ramp.inputs[2].default_value = 26
mix = nt.nodes.new("ShaderNodeMixShader"); bgsh = nt.nodes.new("ShaderNodeEmission")
bgsh.inputs[0].default_value = (*BG, 1); bgsh.inputs[1].default_value = 1.0
nt.links.new(geo.outputs["Position"], vlen.inputs[0]); nt.links.new(vlen.outputs["Value"], ramp.inputs[0])
nt.links.new(ramp.outputs[0], mix.inputs[0]); nt.links.new(p.outputs[0], mix.inputs[1]); nt.links.new(bgsh.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])

def light(kind, loc, energy, size=5):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = energy
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
light("AREA", (6, -8, 9), 650, 10); light("AREA", (-8, -4, 4), 140, 8); light("AREA", (0, 8, 6), 200, 8)
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50; cam_d.clip_start = 0.05
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = bpy.data.objects.new("target", None); sc.collection.objects.link(target)
con = cam.constraints.new("TRACK_TO"); con.target = target; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

bpy.ops.mesh.primitive_plane_add(size=60)
surf = bpy.context.active_object; surf.name = "surface"
sub = surf.modifiers.new("s", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 6
tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 1.6
disp = surf.modifiers.new("d", "DISPLACE"); disp.texture = tex; disp.strength = 0.18; disp.mid_level = 0.5
bpy.ops.object.shade_smooth(); surf.data.materials.append(SURF)

bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17, radius2=0.025, depth=1.0, location=(0, 0, 0.5))
cone_proto = bpy.context.active_object
bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.ops.object.shade_smooth()
cone_proto.data.materials.append(CONE); cone_proto.hide_render = cone_proto.hide_viewport = True
HALF, STEP = 11.0, 0.66
cones = []
x = -HALF
while x <= HALF:
    y = -HALF
    while y <= HALF:
        px, py = x + rnd.uniform(-0.17, 0.17), y + rnd.uniform(-0.17, 0.17)
        o = cone_proto.copy(); o.data = cone_proto.data; o.hide_render = o.hide_viewport = False
        sc.collection.objects.link(o)
        o.location = (px, py, 0.0)
        o.rotation_euler = (rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18), rnd.uniform(0, 6.28))
        cones.append({"o": o, "x": px, "y": py, "h": rnd.uniform(0.8, 1.15)})
        y += STEP
    x += STEP

bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.32)
fung_proto = bpy.context.active_object; fung_proto.scale = (1, 1, 0.75); bpy.ops.object.shade_smooth()
fung_proto.data.materials.append(FUNG); fung_proto.hide_render = fung_proto.hide_viewport = True
for i in range(46):
    o = fung_proto.copy(); o.data = fung_proto.data; o.hide_render = o.hide_viewport = False
    sc.collection.objects.link(o); o.location = (rnd.uniform(-HALF, HALF), rnd.uniform(-HALF, HALF), 0.22)

# ---- the map: irregular patches, each a red floor with a pale rim, that appear, grow, fade -----------
def blob(r, seed):
    g = random.Random(seed); a1, a2, p1, p2 = g.uniform(0.1, 0.2), g.uniform(0.05, 0.12), g.uniform(0, 6), g.uniform(0, 6)
    return lambda a: r * (1 + a1 * math.sin(3 * a + p1) + a2 * math.sin(5 * a + p2))
def patch_objs(cx, cy, r, seed):
    f = blob(r, seed); n = 64
    # the red floor: a flat disc following the outline
    verts = [(0, 0, 0)] + [(f(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n), f(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    me = bpy.data.meshes.new("floor"); me.from_pydata(verts, [], faces)
    fl = bpy.data.objects.new("floor", me); sc.collection.objects.link(fl); fl.data.materials.append(BARE)
    fl.location = (cx, cy, 0.2)
    # the rim: a tube along the outline
    cu = bpy.data.curves.new("rim", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.11; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(n); sp.use_cyclic_u = True
    for i in range(n + 1):
        a = 2 * math.pi * i / n; rr = f(a) * 1.04
        sp.points[i].co = (rr * math.cos(a), rr * math.sin(a), 0.04 * math.sin(7 * a), 1)
    rim = bpy.data.objects.new("rim", cu); sc.collection.objects.link(rim); rim.data.materials.append(RIM)
    rim.location = (cx, cy, 0.28)
    return fl, rim, f

GROW = 1.2   # seconds for a patch to open or close
# patches: (centre x, y, radius, appear time, gone time). "patches" shows the first; "move" heals some and opens others
tP, tM = T["patches"], T["move"]
END = TOTAL + 5
PATCHES = [
    (0.6, 0.2, 2.0, tP + 0.6, tM + 1.6),
    (-3.2, 2.4, 1.3, tP + 2.2, tM + 2.6),
    (3.6, -2.6, 1.5, tM + 0.8, T["check"] - 0.6),
    (-1.8, -3.0, 1.7, tM + 1.6, T["check"] - 0.6),
    (2.4, 3.6, 1.2, tM + 2.6, T["check"] - 0.6),
]
# the hook shows a map on frame 0 (patches 0, 2 and 3), which heals for "cones" so the normal surface reads
HOOK_ON = {0, 2, 3}
patches = []
for i, (cx, cy, r, ta, tg) in enumerate(PATCHES):
    fl, rim, f = patch_objs(cx, cy, r, 100 + i)
    iv = ([(-GROW, T["cones"] + 0.2)] if i in HOOK_ON else []) + [(ta, tg)]
    patches.append((fl, rim, f, cx, cy, iv))

# ---- the patch that stays (the "check" shot) -------------------------------------------------------
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.6, depth=0.5, location=(-0.4, 0.6, 0.2))
stay = bpy.context.active_object; stay.name = "stay"
for v in stay.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.18 * math.sin(3 * a) + 0.1 * math.sin(7 * a + 1)
    v.co.x *= k; v.co.y *= k * 0.8
sb = stay.modifiers.new("b", "BEVEL"); sb.width = 0.05; sb.segments = 3
bpy.ops.object.shade_smooth(); stay.data.materials.append(STAY)

card = None
if os.path.exists(PHOTO):
    img = bpy.data.images.load(PHOTO); w, h = img.size
    bpy.ops.mesh.primitive_plane_add(size=1)
    card = bpy.context.active_object; card.name = "photo"
    pm = bpy.data.materials.new("photo"); pm.use_nodes = True
    n = pm.node_tree; n.nodes.remove(n.nodes["Principled BSDF"])
    ti = n.nodes.new("ShaderNodeTexImage"); ti.image = img
    em = n.nodes.new("ShaderNodeEmission"); n.links.new(ti.outputs["Color"], em.inputs["Color"])
    n.links.new(em.outputs[0], n.nodes["Material Output"].inputs["Surface"])
    card.data.materials.append(pm)
    card.parent = cam; card.location = (0, 0, -1.0); card.scale = (0.001,) * 3
    CARD_W = 0.66                                # wider than tall: fit the width
    CARD_S = (CARD_W, CARD_W * h / w, 1)
else:
    print("NOTE: photo not found, the 'cousin' shot has no photo:", PHOTO)

# ---- animation ----------------------------------------------------------------------------------
def ease(x): return 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 4
def span(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def key(obj, t, **kw):
    for k, v in kw.items():
        setattr(obj, k, v); obj.keyframe_insert(k, frame=fr(max(0.0, t)))

def open_close(o, iv, on, off):
    """Key o through open/close intervals; on/off are the open and closed scales."""
    first = True
    for ta, tg in iv:
        if ta <= 0:
            key(o, 0, scale=on)
        else:
            if first: key(o, 0, scale=off)
            key(o, ta, scale=off); key(o, ta + GROW, scale=on)
        first = False
        if tg < TOTAL:
            key(o, tg, scale=on); key(o, tg + GROW, scale=off)
for fl, rim, f, cx, cy, iv in patches:
    for o in (fl, rim):
        open_close(o, iv, (1, 1, 1), (0.001,) * 3)

def inside(c, cx, cy, f, pad=0.15):
    dx, dy = c["x"] - cx, c["y"] - cy
    return math.hypot(dx, dy) < f(math.atan2(dy, dx)) + pad
for c in cones:
    o = c["o"]; h = c["h"]
    iv = sorted(x for fl, rim, f, cx, cy, ivs in patches if inside(c, cx, cy, f) for x in ivs)
    if not iv:
        continue
    open_close(o, iv, (0.001,) * 3, (1, 1, h))   # a cone is down while its patch is open

# the patch that stays: only in "check"; the moving patches keep moving around it
key(stay, 0, scale=(0.001,) * 3); key(stay, T["check"] - 0.05, scale=(0.001,) * 3); key(stay, T["check"] + 0.5, scale=(1, 1, 1))
# in "check" two more patches open and close nearby, so the one that stays reads as the odd one out
for i, (cx, cy, r, d0) in enumerate([(4.2, 1.8, 1.1, 0.4), (-4.4, -1.6, 1.0, 1.4)]):
    fl, rim, f = patch_objs(cx, cy, r, 300 + i)
    for o in (fl, rim):
        key(o, 0, scale=(0.001,) * 3); key(o, T["check"] + d0, scale=(0.001,) * 3); key(o, T["check"] + d0 + GROW, scale=(1, 1, 1))
        key(o, T["check"] + d0 + 2.4, scale=(1, 1, 1)); key(o, T["check"] + d0 + 2.4 + GROW, scale=(0.001,) * 3)
    for c in cones:
        if inside(c, cx, cy, f):
            o, h = c["o"], c["h"]
            key(o, T["check"] + d0, scale=(1, 1, h)); key(o, T["check"] + d0 + GROW * 0.8, scale=(0.001,) * 3)
            key(o, T["check"] + d0 + 2.6, scale=(0.001,) * 3); key(o, T["check"] + d0 + 2.6 + GROW, scale=(1, 1, h))

if card is not None:
    r0, r1 = T["cousin"], T["cousin"] + L["cousin"]
    key(card, 0, scale=(0.001,) * 3); key(card, r0 - 0.05, scale=(0.001,) * 3)
    key(card, r0 + 0.45, scale=CARD_S); key(card, r1 - 0.4, scale=CARD_S); key(card, r1, scale=(0.001,) * 3)

SHOTS = [
    ("hook",     0.0, (58, 15.0, (0.2, 0.2, 0.3))),
    ("cones",    0.3, (24, 4.6, (0.6, 0.2, 0.5))),
    ("patches",  0.4, (44, 8.0, (0.4, 0.4, 0.3))),
    ("move",     0.2, (64, 15.0, (0.2, 0.2, 0.2))),
    ("common",   0.2, (60, 16.0, (0.0, 0.0, 0.2))),
    ("harmless", 0.2, (50, 12.0, (0.6, 0.0, 0.2))),
    ("cousin",   0.0, (50, 12.0, (0.6, 0.0, 0.2))),
    ("check",    0.0, (52, 11.0, (-0.2, 0.4, 0.2))),
    ("cta",      0.0, (56, 14.0, (0.0, 0.0, 0.3))),
]
moments = [(T[k] + dt, v) for k, dt, v in SHOTS if k in T]
def cam_at(t):
    prev = moments[0][1]
    for tk, v in moments:
        if t < tk:
            return prev, v, ease(span(t, tk - 1.4, tk))
        prev = v
    return prev, prev, 1.0
for f in range(1, N_FRAMES + 1, 3):
    t = (f - 1) / FPS
    a, b, k = cam_at(t)
    el = math.radians(a[0] + (b[0] - a[0]) * k); dist = a[1] + (b[1] - a[1]) * k
    tg = Vector(a[2]).lerp(Vector(b[2]), k)
    yaw = 0.35 * math.sin(t * 0.09) - 0.25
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
