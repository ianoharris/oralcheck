"""Clay blueprint for the photoreal teeth: three lower molars in gum. blender -b --factory-startup -P blender/molar/clay.py -- out.png"""
import bpy, os, sys
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, "cache/meshes.blend")); sc = bpy.context.scene
if not list(sc.objects):
    for m in bpy.data.meshes: sc.collection.objects.link(bpy.data.objects.new(m.name, m))
for o in list(sc.objects):
    if o.name.split(".")[0] not in ("enamel", "gum"): bpy.data.objects.remove(o)
def mat(n, c, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
M = {"enamel": mat("e", (.85, .82, .74), .25), "gum": mat("g", (.62, .22, .2), .4)}
for o in list(sc.objects):
    k = o.name.split(".")[0]; o.data.materials.clear(); o.data.materials.append(M[k]); o.hide_render = False
    print("OBJ", k, tuple(round(v, 1) for v in o.dimensions), [tuple(round(c, 1) for c in o.bound_box[i]) for i in (0, 6)])
    for dx, s in ((-11.2, .97), (11.2, .95)):
        q = o.copy(); q.location.x += dx; sc.collection.objects.link(q)
        if k == "enamel": q.scale = (s, s, s); q.rotation_euler.z = dx * .012
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); sc.world = w
for loc, e, s in (((-18, -26, 26), 9000, 10), ((24, -6, 22), 5000, 7), ((0, 24, 16), 3500, 9)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; o = bpy.data.objects.new("a", l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
c = bpy.data.cameras.new("c"); c.lens = 50; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (7, -46, 24)
cam.rotation_euler = (Vector((0, 0, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
