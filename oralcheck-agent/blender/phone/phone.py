"""A modern phone at real iPhone 17 Pro size (150.0 x 71.9 x 8.75 mm, 6.3 inch screen), our own model, no logo.
Every frame of the swing up (0 to 36), then every 3rd of the slow turn; kit.py bends those to fit the frames between.
25 Dec 2026 (Ian: more movement): it keeps turning from one side to the other and comes closer, instead of settling.
Renders the body with a black glass screen, frame by frame, plus where the four screen corners land, so any screen recording can be laid in.
    blender -b --factory-startup -P blender/phone/phone.py -- <outdir> [first last [scale%]]
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; os.makedirs(OUT, exist_ok=True); F0, F1 = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 216); PC = int(a[3]) if len(a) > 3 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
WW, HH, DD = 71.9, 150.0, 8.75; SW, SH, SR = 66.6, 144.8, 10.6
def rr(w, h, r, n=24, p=2.35):                                    # rounded rectangle with slightly squared, continuous corners
    out = []
    for cx, cy, q in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        for i in range(n + 1):
            t = math.pi / 2 * (i / n); c, s = math.cos(t) ** (2 / p), math.sin(t) ** (2 / p); x, y = ((c, s), (-s, c), (-c, -s), (s, -c))[q]; out.append((cx + r * x, cy + r * y))
    return out
def mat(n, col, met, rough, coat=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; return m
METAL, GLASS, DARK = mat("metal", (.62, .60, .57), 1, .30), mat("glass", (.002, .002, .003), 0, .06), mat("dark", (.01, .01, .011), 0, .4)
GLASS.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .05
root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
def solid(name, pts, z0, z1, bev, m, seg=6):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in pts]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = root; me.materials.append(m)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)
    for p in me.polygons: p.use_smooth = True
    o.modifiers.new("n", "WEIGHTED_NORMAL"); return o
solid("frame", rr(WW, HH, 13.4), -DD / 2, DD / 2 - .12, 1.5, METAL)
solid("lip", rr(WW - 2.1, HH - 2.1, 12.5), DD / 2 - .6, DD / 2 - .02, .12, DARK, 2)
solid("front", rr(WW - 2.5, HH - 2.5, 12.3), DD / 2 - .6, DD / 2 + .06, .16, GLASS, 3)
for x, y, h in ((WW / 2, 21, 18.5), (WW / 2, -25, 20), (-WW / 2, 42, 7.5), (-WW / 2, 27.5, 11), (-WW / 2, 13, 11)):      # side buttons
    o = solid("btn", [(q[0], q[1]) for q in rr(3.0, h, 1.45, 8, 2)], -.35, .35, .15, METAL, 2); o.rotation_euler = (0, math.radians(90), 0); o.location = (x + math.copysign(.12, x), y, 0)
for x in (-1, 1):                                                 # antenna lines
    for y in (60, -60): o = solid("ant", [(-.45, -DD / 2 + .9), (.45, -DD / 2 + .9), (.45, DD / 2 - .9), (-.45, DD / 2 - .9)], -.02, .02, 0, DARK); o.rotation_euler = (math.radians(90), 0, math.radians(90)); o.location = (x * (WW / 2 + .005), y, 0)
# light: big soft boxes, so the metal edge has long clean highlights
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .105, .115, 1); sc.world = w
def area(loc, e, sx, sy, tgt=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.energy = e; l.size, l.size_y = sx, sy; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((-190, 60, 70), 9e5, 60, 320); area((200, 20, 60), 7e5, 40, 320); area((0, 260, 90), 6e5, 220, 60); area((-260, -60, 10), 5e5, 120, 260); area((260, -90, 0), 5e5, 120, 260)
cam = bpy.data.cameras.new("c"); cam.lens = 60; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.clip_end = 5000; c = bpy.data.objects.new("c", cam); sc.collection.objects.link(c); sc.camera = c; c.location = (0, 0, 372)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PC
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.view_settings.view_transform = "Standard"
from bpy_extras.object_utils import world_to_camera_view as wv
def ez(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
for f in range(F0, F1 + 1):
    t = f / 30; k = ez(t / 1.15); d = min(t / 7.2, 1); e = d * d * (3 - 2 * d)
    root.location = (0, -23 - 215 * (1 - k), 0 + 52 * d); root.rotation_euler = (math.radians(-26 * (1 - k) - 5 + 9 * e), math.radians(-46 * (1 - k) - 19 + 37 * e), math.radians(7 * (1 - k) + 2.5 * math.sin(d * 5)))
    bpy.context.view_layer.update(); q = [wv(sc, c, root.matrix_world @ Vector((x * SW / 2, y * SH / 2, DD / 2 + .06))) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    json.dump([[p.x * 1080, (1 - p.y) * 1920] for p in q], open(f"{OUT}/{f:04d}.json", "w"))
    if (f <= 36 or f % 3 == 0) and not os.path.exists(f"{OUT}/{f:04d}.png"): sc.render.filepath = f"{OUT}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
