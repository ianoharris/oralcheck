"""
Mouth Notes, 3D lane (29 Nov 2026), Mon 15 Feb 2027: "A year of vaping and your mouth: what is known, and what is not."

Run by anim.py with the narration's timing:
    blender -b --factory-startup -P blender/vape.py -- plan.json out_dir/ [preview seconds,comma,separated]

Science:
  - CDC, Health Effects of Vaping (updated Jan 2025): the aerosol can contain nicotine, cancer-causing chemicals,
    heavy metals such as nickel, tin and lead, tiny particles, volatile organic compounds, and flavorings such as
    diacetyl; it generally contains fewer harmful chemicals than cigarette smoke, which does not make it safe;
    scientists are still learning about the long-term effects; nicotine is highly addictive; e-cigarettes should
    not be used by youth or young adults; they may help adults who smoke only as a complete substitute.
  - Yang et al., The oral health impact of electronic cigarette use: a systematic review (2020, PubMed 32043402):
    e-cigarette use was linked to worse gum (periodontal and gingival) health; the evidence is short-term and
    varied. Long-term oral cancer risk is not known.
Picture: a row of teeth in a gum ridge; a stream of aerosol particles drifts across it (teal nicotine, silver
metals, coral chemicals, amber flavorings). For "fewer", a denser grey stream of cigarette smoke runs above it.
For "gums", the gum reddens and swells a little. Ian's vape photo (printed model name removed, so no brand) on a
card in the hook. Stylized; nothing to scale.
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
rnd = random.Random(41)
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "..", "assets", "photos_from_ian", "vape_noname.png")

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


def mat(name, rgb, rough=0.55, sss=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    try:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
    except Exception:
        pass
    return m
def srgb(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))

GUM = mat("gum", srgb("#de8f95"), 0.5, 0.3)
TOOTH = mat("tooth", srgb("#f5efe2"), 0.3, 0.1)
NIC = mat("nic", srgb("#0d7377"), 0.4)
METAL = mat("metal", srgb("#b9bfc2"), 0.25, 0.0, 1.0)
CHEM = mat("chem", srgb("#e8634a"), 0.45)
FLAV = mat("flav", srgb("#f2b24c"), 0.45)
SMOKE = mat("smoke", srgb("#8d9294"), 0.8)
PATCH = mat("patch", srgb("#f7f4ee"), 0.8)

def light(kind, loc, energy, size=5):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = energy
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
light("AREA", (5, -9, 7), 700, 10); light("AREA", (-8, -5, 3), 180, 8); light("AREA", (0, 6, 6), 240, 8)
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 45
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = bpy.data.objects.new("target", None); sc.collection.objects.link(target)
con = cam.constraints.new("TRACK_TO"); con.target = target; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

def key(obj, t, **kw):
    for k, v in kw.items():
        setattr(obj, k, v); obj.keyframe_insert(k, frame=fr(max(0.0, t)))
def ease(x): return 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 4
def span(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
OFF = (0.001,) * 3

# ---- teeth in a gum ridge, seen from the front ---------------------------------------------------
gum_root = bpy.data.objects.new("gum_root", None); sc.collection.objects.link(gum_root)
cu = bpy.data.curves.new("ridge", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.9; cu.bevel_resolution = 6
sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
for i, (x, y) in enumerate(((-6.5, 0.8), (0, -0.4), (6.5, 0.8))):
    bp = sp.bezier_points[i]; bp.co = (x, y, 0); bp.handle_left_type = bp.handle_right_type = "AUTO"
ridge = bpy.data.objects.new("ridge", cu); sc.collection.objects.link(ridge); ridge.data.materials.append(GUM); ridge.parent = gum_root
ridge.scale = (1, 1, 0.75)
bpy.ops.mesh.primitive_cube_add(size=1)
tp = bpy.context.active_object; tb = tp.modifiers.new("b", "BEVEL"); tb.width = 0.32; tb.segments = 6
bpy.ops.object.shade_smooth(); tp.data.materials.append(TOOTH); tp.hide_render = tp.hide_viewport = True
teeth = []
for i, x in enumerate((-4.4, -2.6, -0.9, 0.9, 2.6, 4.4)):
    y = -0.4 + 1.2 * (x / 6.5) ** 2
    o = tp.copy(); o.data = tp.data; o.hide_render = o.hide_viewport = False; sc.collection.objects.link(o)
    w = 1.55 if abs(x) < 1.5 else 1.35
    o.location = (x, y - 0.1, 1.6); o.scale = (w, 1.1, 2.4); o.rotation_euler = (0, 0, -0.12 * x / 4)
    teeth.append(o)

# ---- the aerosol stream: particles of four kinds drift across in front of the teeth --------------------
KINDS = [(NIC, 0.16, 0.30), (METAL, 0.10, 0.20), (CHEM, 0.12, 0.25), (FLAV, 0.13, 0.25)]   # material, radius, share
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
pp = bpy.context.active_object; bpy.ops.object.shade_smooth(); pp.hide_render = pp.hide_viewport = True
prefs = bpy.context.preferences.edit; prefs.keyframe_new_interpolation_type = "LINEAR"
def stream(n, kinds, y0, z0, zspread, speed, t_on, t_off, seed):
    g = random.Random(seed); out = []
    for i in range(n):
        m, r, _ = g.choices(kinds, weights=[k[2] for k in kinds])[0]
        o = pp.copy(); o.data = pp.data.copy(); o.data.materials.append(m); o.hide_render = o.hide_viewport = False
        sc.collection.objects.link(o)
        s = r * g.uniform(0.75, 1.25)
        y, z = y0 + g.uniform(-1.2, 0.6), z0 + g.uniform(-zspread, zspread)
        span_x = 16.0; period = span_x / speed
        phase = g.uniform(0, period)
        # one pass every period, wrapping; keyed only at the wrap points
        t = -phase
        while t < TOTAL + period:
            ta, tb = t, t + period
            for (tt, xx) in ((ta, -8.0), (tb, 8.0)):
                if -period < tt < TOTAL + period:
                    o.location = (xx, y, z + 0.25 * math.sin(xx * 0.7 + i)); o.keyframe_insert("location", frame=int(round(tt * FPS)) + 1)
            t = tb + 1.0 / FPS        # the wrap jumps one frame, so the two keys never share a frame
        key(o, 0, scale=OFF if t_on > 0 else (s, s, s))
        if t_on > 0:
            key(o, t_on + g.uniform(0, 1.0), scale=OFF); key(o, t_on + 1.2 + g.uniform(0, 1.0), scale=(s, s, s))
        if t_off < TOTAL:
            key(o, t_off - 0.2, scale=(s, s, s)); key(o, t_off + 0.6, scale=OFF)
        out.append(o)
    return out
vape = stream(170, KINDS, -2.6, 1.9, 1.3, 2.2, 0, TOTAL + 1, 1)
smoke_on, smoke_off = T["fewer"] + 0.3, T["fewer"] + L["fewer"]
smoke = stream(420, [(SMOKE, 0.14, 1.0)], -2.4, 5.3, 1.0, 2.2, smoke_on, smoke_off, 2)
prefs.keyframe_new_interpolation_type = "BEZIER"

# nicotine particles swell in "nicotine"
for o in vape:
    if o.data.materials[0] == NIC:
        s = o.scale.x if o.scale.x > 0.01 else 0.16
        tn = T["nicotine"]
        key(o, tn + 0.3, scale=(s, s, s)); key(o, tn + 0.9, scale=(s * 1.7,) * 3)
        key(o, tn + L["nicotine"] - 0.2, scale=(s * 1.7,) * 3); key(o, tn + L["nicotine"] + 0.4, scale=(s, s, s))

# the gums: redden and swell a little in "gums", stay a little red after
gn = GUM.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def gumc(t, h):
    gn.default_value = (*srgb(h), 1); gn.keyframe_insert("default_value", frame=fr(t))
gumc(0, "#de8f95"); gumc(T["gums"] + 0.4, "#de8f95"); gumc(T["gums"] + 1.8, "#c9424f")
gumc(T["gums"] + L["gums"], "#c9424f"); gumc(T["gums"] + L["gums"] + 1.2, "#d77079")
key(ridge, 0, scale=(1, 1, 0.75)); key(ridge, T["gums"] + 0.4, scale=(1, 1, 0.75)); key(ridge, T["gums"] + 1.8, scale=(1, 1.08, 0.86))
key(ridge, T["gums"] + L["gums"], scale=(1, 1.08, 0.86)); key(ridge, T["gums"] + L["gums"] + 1.2, scale=(1, 1.03, 0.79))

# a white patch on the gum for "check"
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(1.75, -1.12, 0.05))
patch = bpy.context.active_object; patch.data.materials.append(PATCH); bpy.ops.object.shade_smooth()
for v in patch.data.vertices:
    a = math.atan2(v.co.z, v.co.x); v.co.x *= 1 + 0.15 * math.sin(3 * a)
PS = (0.6, 0.14, 0.32)
key(patch, 0, scale=OFF); key(patch, T["check"] + 0.3, scale=OFF); key(patch, T["check"] + 0.9, scale=PS)

# the photo card (the device, no brand) in the hook
if os.path.exists(PHOTO):
    img = bpy.data.images.load(PHOTO); w, h = img.size
    bpy.ops.mesh.primitive_plane_add(size=1)
    card = bpy.context.active_object
    pm = bpy.data.materials.new("photo"); pm.use_nodes = True
    n = pm.node_tree; n.nodes.remove(n.nodes["Principled BSDF"])
    ti = n.nodes.new("ShaderNodeTexImage"); ti.image = img
    em = n.nodes.new("ShaderNodeEmission"); n.links.new(ti.outputs["Color"], em.inputs["Color"])
    n.links.new(em.outputs[0], n.nodes["Material Output"].inputs["Surface"])
    card.data.materials.append(pm); card.parent = cam
    CH = 0.62; S = (CH * w / h, CH, 1)
    card.location = (0.27, 0.02, -1.0); card.rotation_euler = (0, 0, -0.3)
    key(card, 0, scale=S); key(card, T["contents"] - 0.4, scale=S); key(card, T["contents"] + 0.1, scale=OFF)
else:
    print("NOTE: photo not found:", PHOTO)

SHOTS = [
    ("hook",     0.0, (8, 16.0, (0.0, 0, 2.2))),
    ("contents", 0.2, (6, 12.5, (-1.0, 0, 2.0))),
    ("fewer",    0.2, (8, 17.0, (0.0, 0, 3.4))),
    ("gums",     0.0, (16, 10.0, (0.0, 0, 0.8))),
    ("unknown",  0.0, (10, 20.0, (0.0, 0, 2.0))),
    ("nicotine", 0.0, (6, 12.0, (1.0, 0, 2.0))),
    ("advice",   0.0, (8, 16.0, (0.0, 0, 1.8))),
    ("check",    0.0, (14, 9.0, (1.4, 0, 0.6))),
    ("cta",      0.0, (8, 16.0, (0.0, 0, 1.8))),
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
    yaw = 0.18 * math.sin(t * 0.1)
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
