"""
Mouth Notes, 3D lane (29 Nov 2026), Mon 8 Feb 2027: "How a biopsy works: it looks at layers."

Run by anim.py with the narration's timing:
    blender -b --factory-startup -P blender/biopsy.py -- plan.json out_dir/ [preview seconds,comma,separated]

Science:
  - American Cancer Society, Tests for oral cavity and oropharyngeal cancers: incisional biopsy is the most
    common type for changes in the mouth; in the office the area is numbed; "a biopsy is the only way to know
    for sure" that cancer is present.
  - National Cancer Institute, Pathology Reports fact sheet: the sample is fixed, embedded in a paraffin wax
    block, sliced into very thin sections placed on slides, stained with dyes, and examined under a microscope
    by a pathologist; the report typically reaches the doctor within 10 days.
  - Oral epithelial dysplasia: abnormal cells confined to the lining (epithelium), above the basement
    membrane; invasive carcinoma: cells that have crossed it into the connective tissue beneath. Dysplasia is
    not cancer but can become cancer.
Three stages, side by side, with the camera travelling between them: A the patch and the small piece taken
(x = 0), B the wax block and its slices (x = 40), C the stained section seen as layers (x = 80).
Stylized, no tools and no hands; nothing to scale.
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
rnd = random.Random(5)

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

MUCOSA = mat("mucosa", srgb("#d7868a"), 0.55, 0.3)
PATCHM = mat("patch", srgb("#f5f0e8"), 0.8)
WAX = mat("wax", srgb("#e8d39a"), 0.35, 0.2)
SLICE = mat("slice", srgb("#efe7dc"), 0.4)
CELL = mat("cell", srgb("#d28ab0"), 0.5, 0.15)      # stained epithelium (pink-purple, like an H&E slide)
BASAL = mat("basal", srgb("#8c4f97"), 0.5, 0.15)    # the darker basal row
CT = mat("ct", srgb("#f1cbd3"), 0.6, 0.2)           # connective tissue beneath
FIBER = mat("fiber", srgb("#e5a7b6"), 0.6)
VESSEL = mat("vessel", srgb("#c9475a"), 0.4)
MEMB = mat("memb", srgb("#0d7377"), 0.4)            # the basement membrane, drawn in house teal
BAD = mat("bad", srgb("#e8634a"), 0.45, 0.1)        # abnormal cells, house coral
GLASS = mat("glass", srgb("#f6f8f8"), 0.1)

def light(kind, loc, energy, size=5):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = energy
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((loc[0], 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
for X in (0, 40, 80):   # each stage lit the same way
    light("AREA", (X + 6, -8, 9), 650, 10); light("AREA", (X - 8, -4, 4), 150, 8); light("AREA", (X, 8, 6), 200, 8)
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50; cam_d.clip_start = 0.05
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = bpy.data.objects.new("target", None); sc.collection.objects.link(target)
con = cam.constraints.new("TRACK_TO"); con.target = target; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

def key(obj, t, **kw):
    for k, v in kw.items():
        setattr(obj, k, v); obj.keyframe_insert(k, frame=fr(max(0.0, t)))
def ease(x): return 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 4
def span(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
OFF = (0.001,) * 3

# ======== stage C (x = 80): the section as layers. Built first: the hook opens on it ========
CX = 80
def mem_z(x): return 0.28 * math.sin(x * 0.85) - 0.1            # the boundary undulates (rete ridges)
section = bpy.data.objects.new("section", None); sc.collection.objects.link(section); section.location = (CX, 0, 0)
# connective tissue: a block beneath the boundary, its top following it
verts, faces = [], []
NX = 60
for i in range(NX + 1):
    x = -6.5 + 13 * i / NX
    for (y, z) in ((-1.6, -3.2), (-1.6, None), (1.6, None), (1.6, -3.2)):
        verts.append((x, y, mem_z(x) - 0.02 if z is None else z))
for i in range(NX):
    a, b = 4 * i, 4 * (i + 1)
    for k in range(4):
        faces.append((a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k))
faces.append((0, 1, 2, 3)); faces.append((4 * NX + 3, 4 * NX + 2, 4 * NX + 1, 4 * NX))
me = bpy.data.meshes.new("ct"); me.from_pydata(verts, [], faces); me.update()
ctb = bpy.data.objects.new("ct", me); sc.collection.objects.link(ctb); ctb.data.materials.append(CT); ctb.parent = section
for f in ctb.data.polygons: f.use_smooth = False
# fibres and two small vessels in the connective tissue, on the front face
for i in range(16):
    cu = bpy.data.curves.new("fib", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.025
    sp = cu.splines.new("POLY"); sp.points.add(6)
    x0, z0 = rnd.uniform(-6, 5), rnd.uniform(-3.0, -0.9)
    for j in range(7):
        sp.points[j].co = (x0 + j * 0.25, -1.62, z0 + 0.15 * math.sin(j * 1.3 + i), 1)
    o = bpy.data.objects.new("fib", cu); sc.collection.objects.link(o); o.data.materials.append(FIBER); o.parent = section
for (vx, vz) in ((-3.5, -2.0), (2.8, -2.4)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.09, location=(vx, -1.6, vz), rotation=(math.pi / 2, 0, 0))
    v = bpy.context.active_object; v.data.materials.append(VESSEL); v.parent = section; v.location = (vx, -1.6, vz)
# the basement membrane: a thin teal sheet along the boundary
verts, faces = [], []
for i in range(NX + 1):
    x = -6.5 + 13 * i / NX
    verts += [(x, -1.62, mem_z(x)), (x, 1.62, mem_z(x))]
for i in range(NX):
    faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
me = bpy.data.meshes.new("memb"); me.from_pydata(verts, [], faces)
memb = bpy.data.objects.new("memb", me); sc.collection.objects.link(memb); memb.data.materials.append(MEMB); memb.parent = section
sol = memb.modifiers.new("t", "SOLIDIFY"); sol.thickness = 0.07
# the epithelium: rows of cells above the boundary, cuboidal at the base and flatter towards the surface
bpy.ops.mesh.primitive_cube_add(size=1)
cell_proto = bpy.context.active_object; cb = cell_proto.modifiers.new("b", "BEVEL"); cb.width = 0.12; cb.segments = 3
bpy.ops.object.shade_smooth(); cell_proto.hide_render = cell_proto.hide_viewport = True
ROWS = [(0.42, BASAL), (0.40, CELL), (0.36, CELL), (0.30, CELL), (0.22, CELL), (0.15, CELL)]
cells = []
xs = [-6.3 + 0.45 * i for i in range(29)]
for x in xs:
    for yy in (-1.25, -0.45, 0.35, 1.15):
        z = mem_z(x) + 0.04
        for r, (hgt, m) in enumerate(ROWS):
            o = cell_proto.copy(); o.data = cell_proto.data.copy(); o.hide_render = o.hide_viewport = False
            o.data.materials.clear(); o.data.materials.append(m)
            sc.collection.objects.link(o); o.parent = section
            w = 0.42 + 0.05 * r
            o.location = (x + rnd.uniform(-0.03, 0.03), yy, z + hgt / 2)
            o.scale = (w * 0.98, 0.78, hgt * 0.92)
            cells.append({"o": o, "x": x, "y": yy, "r": r, "z": z + hgt / 2, "s": tuple(o.scale)})
            z += hgt
# abnormal cells (coral): one overlay per chosen cell; dysplasia keeps them above the line, invasion carries
# a tongue of them down through it
bad_cells = []
for c in cells:
    if -1.8 < c["x"] < 1.6 and c["r"] <= 3 and c["y"] < 0:
        o = cell_proto.copy(); o.data = cell_proto.data.copy(); o.hide_render = o.hide_viewport = False
        o.data.materials.clear(); o.data.materials.append(BAD)
        sc.collection.objects.link(o); o.parent = section
        o.location = c["o"].location.copy(); o.scale = OFF
        bad_cells.append((o, c))
invaders = []
for i in range(26):
    o = cell_proto.copy(); o.data = cell_proto.data.copy(); o.hide_render = o.hide_viewport = False
    o.data.materials.clear(); o.data.materials.append(BAD)
    sc.collection.objects.link(o); o.parent = section
    x = rnd.uniform(-1.4, 1.2); y = -1.66            # on the front face, so the cut section shows them
    depth = rnd.uniform(0.3, 2.3)
    start = Vector((x, y, mem_z(x) + 0.25)); end = Vector((x + rnd.uniform(-0.5, 0.5) * depth * 0.4, y, mem_z(x) - depth))
    o.location = start; o.scale = OFF
    invaders.append((o, start, end, depth))

# ======== stage A (x = 0): the patch, and the small piece taken ========
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
mucosa = bpy.context.active_object; ms = mucosa.modifiers.new("s", "SUBSURF"); ms.subdivision_type = "SIMPLE"; ms.levels = ms.render_levels = 5
tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 1.4
dm = mucosa.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = 0.12
bpy.ops.object.shade_smooth(); mucosa.data.materials.append(MUCOSA)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2, depth=0.12, location=(0, 0, 0.08))
patch = bpy.context.active_object
for v in patch.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.15 * math.sin(3 * a) + 0.08 * math.sin(7 * a)
    v.co.x *= k; v.co.y *= k * 0.75
pbv = patch.modifiers.new("b", "BEVEL"); pbv.width = 0.04; pbv.segments = 2
bpy.ops.object.shade_smooth(); patch.data.materials.append(PATCHM)
# the piece: a small core with mucosa sides and a white top, lifted out; a dark hole is left behind
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.55, depth=0.9, location=(0.4, 0.1, -0.33))
core = bpy.context.active_object; core.data.materials.append(MUCOSA); core.data.materials.append(PATCHM)
for f in core.data.polygons:
    if f.normal.z > 0.9: f.material_index = 1
cbv = core.modifiers.new("b", "BEVEL"); cbv.width = 0.05; cbv.segments = 2
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.52, depth=0.02, location=(0.4, 0.1, 0.15))
hole = bpy.context.active_object; hole.data.materials.append(mat("hole", srgb("#7a2f3a"), 0.6))

# ======== stage B (x = 40): the wax block, the slices, a slide ========
BX = 40
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, 0, 1.0))
block = bpy.context.active_object; block.scale = (2.4, 2.4, 2.0); block.data.materials.append(WAX)
bb = block.modifiers.new("b", "BEVEL"); bb.width = 0.06; bb.segments = 2
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.55, depth=0.1, location=(BX + 1.19, 0, 1.0), rotation=(0, math.pi / 2, 0))
inner = bpy.context.active_object; inner.data.materials.append(MUCOSA)   # the piece, showing on the cut face
slices = []
for i in range(7):
    bpy.ops.mesh.primitive_cube_add(size=1)
    s = bpy.context.active_object; s.scale = (0.06, 2.3, 1.9); s.data.materials.append(SLICE)
    slices.append(s)
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX + 5.0, 0, 0.05))
slide = bpy.context.active_object; slide.scale = (6.0, 3.0, 0.08); slide.data.materials.append(GLASS)

# ======== animation ========
tN, tLab, tScope = T["numb"], T["lab"], T["scope"]
# A: the patch is there; the piece lifts out during "numb"
key(core, 0, location=(0.4, 0.1, -0.33)); key(core, tN + 1.4, location=(0.4, 0.1, -0.33))
key(core, tN + 2.6, location=(0.4, 0.1, 1.4))
key(core, 0, rotation_euler=(0, 0, 0)); key(core, tN + 2.6, rotation_euler=(0, 0, 0)); key(core, tN + 4.0, rotation_euler=(0.5, 0.2, 0.8))
key(hole, 0, scale=OFF); key(hole, tN + 1.5, scale=OFF); key(hole, tN + 1.9, scale=(1, 1, 1))
# B: the block, then slices peel off it one after another and settle on the slide; the last one takes the stain
SL0 = tLab + 1.0
for i, s in enumerate(slices):
    t0 = SL0 + i * 0.35
    on_block = Vector((BX + 1.25, 0, 1.0)); off = Vector((BX + 5.0 + (i - 3) * 0.5, 0.0, 0.2 + i * 0.07))
    key(s, 0, location=on_block, rotation_euler=(0, 0, 0), scale=OFF)
    key(s, t0 - 0.05, location=on_block, rotation_euler=(0, 0, 0), scale=OFF)
    key(s, t0, location=on_block, rotation_euler=(0, 0, 0), scale=(0.06, 2.3, 1.9))
    key(s, t0 + 0.9, location=off, rotation_euler=(0, math.pi / 2, 0), scale=(0.06, 2.3, 1.9))
sn = SLICE.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def stain(t, hexc):
    sn.default_value = (*srgb(hexc), 1); sn.keyframe_insert("default_value", frame=fr(t))
stain(0, "#efe7dc"); stain(SL0 + 3.0, "#efe7dc"); stain(SL0 + 4.0, "#b0619f")
# C: abnormal cells appear in "dysplasia", above the line; in "invasive" a tongue of them pushes through
tD, tI = T["dysplasia"], T["invasive"]
for o, c in bad_cells:
    d = rnd.uniform(0, 1.6)
    key(o, 0, scale=OFF); key(o, tD + 0.3 + d, scale=OFF); key(o, tD + 0.7 + d, scale=c["s"])
for o, start, end, depth in invaders:
    d = depth * 0.5
    key(o, 0, location=start, scale=OFF); key(o, tI + 0.4 + d * 0.3, location=start, scale=OFF)
    key(o, tI + 0.6 + d * 0.3, location=start, scale=(0.4, 0.14, 0.36))
    key(o, tI + 1.8 + d, location=end, scale=(0.4, 0.14, 0.36))
# the boundary glows a little brighter when it is named
mn = MEMB.node_tree.nodes["Principled BSDF"]
try:
    mn.inputs["Emission Color"].default_value = (*srgb("#14a8ae"), 1)
    es = mn.inputs["Emission Strength"]
    for t, v in ((0, 0.0), (T["layers"] + 1.2, 0.0), (T["layers"] + 1.8, 1.4), (T["layers"] + L["layers"], 1.4), (tD + 0.6, 0.3)):
        es.default_value = v; es.keyframe_insert("default_value", frame=fr(t))
except Exception:
    pass

# camera moments: (elevation degrees, distance, target, yaw offset)
SHOTS = [
    ("hook",      0.0, (22, 13.0, (CX, 0, -0.4), 0.0)),
    ("numb",      0.0, (42, 9.0, (0.3, 0.1, 0.2), 0.0)),
    ("lab",       0.2, (34, 10.5, (BX + 2.6, 0, 0.7), 0.0)),
    ("scope",     0.0, (12, 9.5, (CX, 0, -0.4), 0.0)),
    ("layers",    0.0, (8, 7.0, (CX + 0.4, 0, 0.6), 0.0)),
    ("dysplasia", 0.0, (8, 6.0, (CX - 0.2, 0, 0.5), 0.0)),
    ("invasive",  0.0, (6, 6.8, (CX - 0.2, 0, -0.6), 0.0)),
    ("report",    0.2, (20, 12.0, (CX, 0, -0.4), 0.0)),
    ("close",     0.0, (16, 11.0, (CX, 0, -0.3), 0.0)),
    ("cta",       0.0, (20, 13.0, (CX, 0, -0.4), 0.0)),
]
moments = [(T[k] + dt, v) for k, dt, v in SHOTS if k in T]
def cam_at(t):
    prev = moments[0][1]
    for tk, v in moments:
        if t < tk:
            # between stages it is a cut, on the line's first word; within a stage the camera glides
            dur = 0.05 if abs(Vector(v[2]).x - Vector(prev[2]).x) > 10 else 1.3
            return prev, v, ease(span(t, tk - dur, tk))
        prev = v
    return prev, prev, 1.0
for f in range(1, N_FRAMES + 1):
    t = (f - 1) / FPS
    a, b, k = cam_at(t)
    el = math.radians(a[0] + (b[0] - a[0]) * k); dist = a[1] + (b[1] - a[1]) * k
    tg = Vector(a[2]).lerp(Vector(b[2]), k)
    yaw = 0.28 * math.sin(t * 0.11) - 0.32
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
