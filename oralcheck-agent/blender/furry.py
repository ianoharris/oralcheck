"""
Mouth Notes, 3D lane (29 Nov 2026), Mon 1 Feb 2027: "Why does your tongue look furry?"

Run by anim.py with the narration's timing:
    blender -b --factory-startup -P blender/furry.py -- plan.json out_dir/ [preview seconds,comma,separated]

Science:
  - The top of the tongue is covered in filiform papillae, the most numerous papillae: slim cones that
    give the tongue its rough texture and carry no taste buds (StatPearls, Anatomy, Head and Neck, Tongue;
    StatPearls, Glossitis). The redder, mushroom-shaped fungiform papillae scattered among them carry taste
    buds; they are drawn here for accuracy, not named.
  - Normal filiform papillae are about 1 mm long (Medscape, Hairy Tongue). Their surface cells normally
    shed and are cleared by tongue movement and saliva.
  - Coated tongue: a layer of shed cells, food debris and bacteria held among the papillae (Danser et al.,
    Tongue coating and tongue brushing, 2003; Brigham and Women's, Coated and hairy tongue). Benign.
  - Hairy tongue: shedding fails and the papillae keep growing, up to 18 mm (DermNet, Hairy tongue);
    colour usually brown or black, also yellow or green. Harmless; gentle tongue debridement with a scraper
    or soft brush. Triggers: smoking, coloured drinks such as coffee, some antibiotics, dry mouth, poor
    oral hygiene (DermNet).
  - The exception: a white patch that will not scrape off, or lasts two weeks, gets checked (OralCheck's
    two-week rule, topics.py).
Stylized: cones are evenly spread; the growth is shown about three and a half times, not eighteen; nothing to scale.
The real photo (Ian's, 22 Nov 2026, assets/photos_from_ian/tongue_coated_white.webp) is shown on a card
during "real". It is local only (the repo is public), so the build needs it on disk.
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
rnd = random.Random(11)
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "..", "assets", "photos_from_ian", "tongue_coated_white_crop.png")   # cropped to the tongue: no lips, teeth or face

# ---- scene, render settings ---------------------------------------------------------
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
try:   # the far surface fades into the paper background instead of ending in a horizon
    sc.eevee.use_volumetric_lights = False
except Exception:
    pass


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
FLAKE = mat("flake", srgb("#f6f1ea"), 0.7)
COAT = mat("coat", srgb("#f3efe6"), 0.75)
PATCH = mat("patch", srgb("#f7f4ee"), 0.8)
TOOL = mat("tool", srgb("#0d7377"), 0.4)

# the surface fades to the background colour with distance, so there is no horizon line
nt = SURF.node_tree; p = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
geo = nt.nodes.new("ShaderNodeNewGeometry"); vlen = nt.nodes.new("ShaderNodeVectorMath"); vlen.operation = "LENGTH"
ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs[1].default_value = 14; ramp.inputs[2].default_value = 26
mix = nt.nodes.new("ShaderNodeMixShader"); bgsh = nt.nodes.new("ShaderNodeEmission")
bgsh.inputs[0].default_value = (*BG, 1); bgsh.inputs[1].default_value = 1.0
nt.links.new(geo.outputs["Position"], vlen.inputs[0]); nt.links.new(vlen.outputs["Value"], ramp.inputs[0])
nt.links.new(ramp.outputs[0], mix.inputs[0]); nt.links.new(p.outputs[0], mix.inputs[1]); nt.links.new(bgsh.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])

# ---- lights and camera ---------------------------------------------------------------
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

# ---- the tongue's surface ---------------------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=60)
surf = bpy.context.active_object; surf.name = "surface"
sub = surf.modifiers.new("s", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 6
tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 1.6
disp = surf.modifiers.new("d", "DISPLACE"); disp.texture = tex; disp.strength = 0.18; disp.mid_level = 0.5
bpy.ops.object.shade_smooth(); surf.data.materials.append(SURF)

# ---- papillae ------------------------------------------------------------------------------
# a cone 1 unit tall with its origin at the base, so scaling z grows it from the surface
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
        h = rnd.uniform(0.8, 1.15)
        cones.append({"o": o, "x": px, "y": py, "h": h, "g": rnd.uniform(3.2, 4.0)})
        y += STEP
    x += STEP

# fungiform papillae: a few redder mushroom bumps among the cones (these carry taste buds)
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.32)
fung_proto = bpy.context.active_object; fung_proto.scale = (1, 1, 0.75); bpy.ops.object.shade_smooth()
fung_proto.data.materials.append(FUNG); fung_proto.hide_render = fung_proto.hide_viewport = True
for i in range(46):
    o = fung_proto.copy(); o.data = fung_proto.data; o.hide_render = o.hide_viewport = False
    sc.collection.objects.link(o); o.location = (rnd.uniform(-HALF, HALF), rnd.uniform(-HALF, HALF), 0.22)

# flakes shed from the tips during "shed"
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=0.015)
flake_proto = bpy.context.active_object; flake_proto.data.materials.append(FLAKE)
flake_proto.hide_render = flake_proto.hide_viewport = True
near = [c for c in cones if abs(c["x"]) < 4.5 and -4 < c["y"] < 3]
flakes = []
for c in rnd.sample(near, 90):
    o = flake_proto.copy(); o.data = flake_proto.data; o.hide_render = o.hide_viewport = False
    sc.collection.objects.link(o); flakes.append((o, c, rnd.uniform(0, 2.2), Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0))))

# the coat: shed cells, food and bacteria held among the cones
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.1)
bit_proto = bpy.context.active_object; bpy.ops.object.shade_smooth(); bit_proto.data.materials.append(COAT)
bit_proto.hide_render = bit_proto.hide_viewport = True
bits = []
for i in range(1500):
    o = bit_proto.copy(); o.data = bit_proto.data; o.hide_render = o.hide_viewport = False
    sc.collection.objects.link(o)
    bx, by = rnd.uniform(-HALF, HALF), rnd.uniform(-HALF, HALF)
    o.location = (bx, by, rnd.uniform(0.08, 0.75))
    bits.append({"o": o, "x": bx, "s": rnd.uniform(0.7, 1.6), "d": rnd.uniform(0, 1)})

# the white patch that does not scrape off (the "check" shot): a flat, irregular plaque
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.5, depth=0.5, location=(0.6, -0.4, 0.2))
patch = bpy.context.active_object; patch.name = "patch"
for v in patch.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.18 * math.sin(3 * a) + 0.1 * math.sin(7 * a + 1)
    v.co.x *= k; v.co.y *= k * 0.8
pb = patch.modifiers.new("b", "BEVEL"); pb.width = 0.05; pb.segments = 3
bpy.ops.object.shade_smooth(); patch.data.materials.append(PATCH)

# the scraper: a plain rounded teal bar (no hands)
bpy.ops.mesh.primitive_cube_add(size=1)
tool = bpy.context.active_object; tool.name = "scraper"; tool.scale = (0.35, 9.0, 0.35)
tb = tool.modifiers.new("b", "BEVEL"); tb.width = 0.15; tb.segments = 4
bpy.ops.object.shade_smooth(); tool.data.materials.append(TOOL)

# the real photo, on a card that faces the camera during "real"
card = None
if os.path.exists(PHOTO):
    img = bpy.data.images.load(PHOTO)
    w, h = img.size
    bpy.ops.mesh.primitive_plane_add(size=1)
    card = bpy.context.active_object; card.name = "photo"
    pm = bpy.data.materials.new("photo"); pm.use_nodes = True
    n = pm.node_tree; n.nodes.remove(n.nodes["Principled BSDF"])
    ti = n.nodes.new("ShaderNodeTexImage"); ti.image = img
    em = n.nodes.new("ShaderNodeEmission"); n.links.new(ti.outputs["Color"], em.inputs["Color"])
    n.links.new(em.outputs[0], n.nodes["Material Output"].inputs["Surface"])
    card.data.materials.append(pm)
    aspect = w / h
    card.parent = cam
    card.location = (0, 0, -1.0)            # just in front of the camera, nearer than any cone
    card.scale = (0.001,) * 3
    CARD_H = 0.6                             # fills most of the stage band at that distance
    CARD_S = (CARD_H * aspect, CARD_H, 1)
else:
    print("NOTE: photo not found, the 'real' shot shows the 3D coat only:", PHOTO)

# ---- animation (sparse keys: Blender interpolates) --------------------------------------------
def ease(x): return 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 4
def span(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def key(obj, t, **kw):
    for k, v in kw.items():
        setattr(obj, k, v); obj.keyframe_insert(k, frame=fr(max(0.0, t)))

tEnd = TOTAL
g0, g1 = T["grow"] + 0.3, T["grow"] + 2.6                     # the cones keep growing
f0, f1 = T["fix"] + 0.4, T["fix"] + min(L["fix"] - 0.3, 3.4)  # the scraper's sweep, x from -10 to +10
c0, c1 = T["check"] + 0.8, T["check"] + min(L["check"] - 0.2, 3.6)   # a second sweep over the patch
def sweep_t(x, a, b): return a + (b - a) * (x + 10) / 20

for c in cones:
    o, hgt = c["o"], c["h"]
    key(o, 0, scale=(1, 1, hgt))
    key(o, g0 + rnd.uniform(0, 0.4), scale=(1, 1, hgt))
    key(o, g1 + rnd.uniform(0, 0.4), scale=(1.15, 1.15, hgt * c["g"]))
    ts = sweep_t(c["x"], f0, f1)
    key(o, ts - 0.05, scale=(1.15, 1.15, hgt * c["g"]))
    key(o, ts + 0.35, scale=(1, 1, hgt))

for o, c, dt, drift in flakes:
    tip = Vector((c["x"], c["y"], c["h"]))
    t0 = T["shed"] + 0.5 + dt
    key(o, 0, location=tip, scale=(0.001,) * 3)
    key(o, t0 - 0.1, location=tip, scale=(0.001,) * 3)
    key(o, t0, location=tip, scale=(1, 1, 1))
    key(o, t0 + 1.4, location=tip + drift * 0.6 + Vector((0, 0, 0.5)), scale=(1, 1, 1))
    key(o, t0 + 1.9, location=tip + drift * 0.8 + Vector((0, 0, 0.6)), scale=(0.001,) * 3)

for b in bits:
    o = b["o"]; ta = T["trap"] + 0.4 + b["d"] * 2.4
    key(o, 0, scale=(0.001,) * 3)
    key(o, ta, scale=(0.001,) * 3)
    key(o, ta + 0.5, scale=(b["s"],) * 3)
    ts = sweep_t(b["x"], f0, f1)
    key(o, ts - 0.05, scale=(b["s"],) * 3)
    key(o, ts + 0.15, scale=(0.001,) * 3)

# the coat's colour: white while coated; during "grow" it darkens through yellow and brown towards black
cn = COAT.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def coat(t, hexc):
    cn.default_value = (*srgb(hexc), 1); cn.keyframe_insert("default_value", frame=fr(t))
coat(0, "#f3efe6"); coat(T["grow"] + 2.6, "#f3efe6"); coat(T["grow"] + 3.4, "#e2c66a")
coat(T["grow"] + 4.2, "#8a5a32"); coat(T["grow"] + 5.0, "#3b2b22")
kn = CONE.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def conec(t, hexc):
    kn.default_value = (*srgb(hexc), 1); kn.keyframe_insert("default_value", frame=fr(t))
conec(0, "#e39a9c"); conec(T["grow"] + 2.6, "#e39a9c"); conec(T["grow"] + 3.4, "#d9b77a")
conec(T["grow"] + 4.2, "#9a6a45"); conec(T["grow"] + 5.0, "#5a4033"); conec(f0, "#5a4033"); conec(f1, "#e39a9c")

# the patch: only in "check"; it stays when the scraper passes over it
key(patch, 0, scale=(0.001,) * 3); key(patch, T["check"] - 0.05, scale=(0.001,) * 3); key(patch, T["check"] + 0.5, scale=(1, 1, 1))

# the scraper: hidden; sweeps across in "fix"; sweeps back over the patch in "check"
Z_T = 1.35
prefs = bpy.context.preferences.edit; prefs.keyframe_new_interpolation_type = "LINEAR"   # a steady sweep
def tool_at(t, x, vis):
    key(tool, t, location=(x, -0.5, Z_T), scale=(0.55, 9.0, 0.55) if vis else (0.001,) * 3)
tool_at(0, -10.5, False); tool_at(f0 - 0.25, -10.5, False); tool_at(f0, -10, True); tool_at(f1, 10, True)
tool_at(f1 + 0.3, 10.5, False); tool_at(c0 - 0.3, -6.5, False); tool_at(c0, -6, True); tool_at(c1, 6, True)
tool_at(c1 + 0.3, 6.5, False)
prefs.keyframe_new_interpolation_type = "BEZIER"

if card is not None:
    r0, r1 = T["real"], T["real"] + L["real"]
    key(card, 0, scale=(0.001,) * 3); key(card, r0 - 0.05, scale=(0.001,) * 3)
    key(card, r0 + 0.45, scale=CARD_S); key(card, r1 - 0.4, scale=CARD_S); key(card, r1, scale=(0.001,) * 3)

# camera: (elevation in degrees, distance, target) per moment, eased between
SHOTS = [
    ("hook",   0.0, (22, 5.0, (0.0, 0.0, 0.6))),
    ("cones",  0.4, (26, 4.2, (0.4, 0.0, 0.5))),
    ("shed",   0.2, (18, 3.4, (0.0, 0.0, 0.9))),
    ("trap",   0.2, (34, 6.0, (0.0, 0.0, 0.3))),
    ("real",   0.0, (34, 6.0, (0.0, 0.0, 0.3))),
    ("grow",   0.2, (30, 12.0, (0.0, 0.0, 1.4))),
    ("causes", 0.2, (40, 14.0, (0.0, 0.0, 1.2))),
    ("fix",    0.0, (62, 14.0, (0.0, 0.0, 0.5))),
    ("check",  0.0, (46, 9.0, (0.6, -0.4, 0.2))),
    ("cta",    0.0, (40, 13.0, (0.0, 0.0, 0.4))),
]
moments = [(T[k] + dt, v) for k, dt, v in SHOTS if k in T]
def cam_at(t):
    prev = moments[0][1]
    for i, (tk, v) in enumerate(moments):
        if t < tk:
            k = ease(span(t, tk - 1.4, tk))
            return [prev[j] if j < 2 else prev[2] for j in range(3)], v, k
        prev = v
    return prev, prev, 1.0
for f in range(1, N_FRAMES + 1, 3):
    t = (f - 1) / FPS
    a, b, k = cam_at(t)
    el = math.radians(a[0] + (b[0] - a[0]) * k); dist = a[1] + (b[1] - a[1]) * k
    tg = Vector(a[2]).lerp(Vector(b[2]), k)
    yaw = 0.35 * math.sin(t * 0.09) - 0.25
    pos = tg + Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el))) * dist
    cam.location = pos; cam.keyframe_insert("location", frame=f)
    target.location = tg; target.keyframe_insert("location", frame=f)

if len(argv) > 2:   # preview: only these seconds, as stills
    for sec in argv[2].split(","):
        sc.frame_set(fr(float(sec))); sc.render.filepath = OUT + f"p_{float(sec):05.1f}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("RENDERED", N_FRAMES)
