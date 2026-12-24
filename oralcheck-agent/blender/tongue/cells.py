"""Clay blueprints at cell scale for photoreal reels.
    blender -b --factory-startup -P blender/tongue/cells.py -- <lining|dna> out.png
lining: a cutaway block of the mouth's lining (stratified squamous epithelium): one row of small tall basal cells on a
wavy basement membrane, larger rounded cells above, flattening toward the surface; every nucleus inside its cell.
dna: B-form DNA, right-handed, 10.5 base pairs a turn, a wide and a narrow groove, with acetaldehyde molecules (coral)
stuck to bases in three places: it damages DNA mainly by binding to it.
"""
import bpy, math, random, sys
import numpy as np
from mathutils import Vector
view, out = sys.argv[sys.argv.index("--") + 1:][:2]; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "Standard"; sc.eevee.taa_render_samples = 48; sc.eevee.use_raytracing = True
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
def mat(n, c, a=1.0, rough=.45):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = rough
    if a < 1: p.inputs["Alpha"].default_value = a; m.surface_render_method = "BLENDED"
    return m
def light(loc, e, size, at=(0, 0, 0)):
    d = bpy.data.lights.new("a", "AREA"); d.energy = e; d.size = size; o = bpy.data.objects.new("a", d); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
def camera(loc, at, lens):
    d = bpy.data.cameras.new("c"); d.lens = lens; d.sensor_fit = "VERTICAL"; o = bpy.data.objects.new("c", d); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1); B = bpy.context.active_object.data; bpy.data.objects.remove(bpy.context.active_object)
B.polygons.foreach_set("use_smooth", np.ones(len(B.polygons), bool))
def ball(m, loc, sc_, rot=(0, 0, 0)):
    me = B.copy() if False else B; o = bpy.data.objects.new("b", me); sc.collection.objects.link(o); o.location = loc; o.scale = sc_; o.rotation_euler = rot
    if not o.material_slots: B.materials.append(m)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; return o
def tube(P, r, m):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; s = c.splines.new("POLY"); s.points.add(len(P) - 1)
    for i, p in enumerate(P): s.points[i].co = (*p, 1)
    o = bpy.data.objects.new("t", c); c.materials.append(m); sc.collection.objects.link(o); return o
if view == "lining":
    CELL, NUC, MEM, UNDER = mat("cell", (.80, .42, .40), .42), mat("nuc", (.34, .16, .42)), mat("mem", (.75, .55, .35)), mat("under", (.45, .10, .11))
    base = lambda x: .30 * math.sin(x * 1.25) - 3.2
    rows = [(.30, .52, .50, .0), (.44, .46, .85, .0), (.52, .46, 1.0, .0), (.56, .42, 1.0, .0), (.62, .34, .9, .0), (.72, .24, .8, .0), (.85, .14, .6, 0), (.95, .09, .5, 0), (1.0, .06, .4, 0)]
    for dy in range(3):
        z = 0.0
        for k, (rx, rz, nk, _) in enumerate(rows):
            z += rz * (1.0 if k == 0 else .95); follow = max(0, 1 - k / 7)
            for i in range(int(8.4 / (rx * 1.92)) + 1):
                x = -4.2 + i * rx * 1.92 + (k % 2) * rx * .95 + (dy % 2) * rx * .5 + random.uniform(-.04, .04); zz = base(x) * follow + (-3.2) * (1 - follow) + z + random.uniform(-.03, .03); y = dy * .95 + random.uniform(-.05, .05)
                ball(CELL, (x, y, zz), (rx, rx * .95, rz), (0, random.uniform(-.06, .06), 0)); r = min(.17, rz * .62); ball(NUC, (x, y - rx * .25, zz), (r * (1.0 if k < 5 else 1.7), r, r if k < 5 else rz * .5))
            z += rz * .9
    tube([(x, -.45, base(x) - .10) for x in np.linspace(-4.6, 4.6, 120)], .06, MEM)
    for dy in range(6):
        for i in range(24): x = -4.8 + i * .42; ball(UNDER, (x, dy * .5 - .3, base(x) - .62 - random.uniform(0, .1)), (.34, .4, .42))
    light((-5, -8, 6), 700, 4); light((5, -4, -1), 260, 3); light((0, 5, 6), 600, 5); camera((1.2, -13, 1.2), (0, 0, -1.35), 36)
else:
    S1, S2, BP, RED = mat("s1", (.05, .36, .38)), mat("s2", (.10, .45, .47)), mat("bp", (.80, .74, .62)), mat("brk", (.85, .22, .12))
    n = 36; R = 1.0; rise = .34 * 1.0; tw = 2 * math.pi / 10.5; off = math.radians(140)          # 140 degrees between strands gives the wide and narrow grooves
    f = lambda i, o=0: Vector((R * math.cos(i * tw + o), R * math.sin(i * tw + o), (i - n / 2) * rise))       # counter-clockwise going up: right-handed
    a = [f(i) for i in np.linspace(0, n, 500)]; b = [f(i, off) for i in np.linspace(0, n, 500)]; h = 250
    tube(a, .13, S1); tube(b, .13, S2)
    for i in range(n + 1):
        p, q = f(i), f(i, off); broken = i in (14, 18, 21); mid = (p + q) / 2
        for u, v in ((p, p.lerp(q, .46)), (q, q.lerp(p, .46))): tube([u, v], .075, BP)
        if broken:
            c = p.lerp(q, .32) + Vector((0, -.16, .10)); c2 = c + Vector((.24, -.14, .12))
            for w, r in ((c, .19), (c2, .19), (c2 + Vector((.20, -.02, .16)), .16)): ball(RED, w, (r, r, r))
    for o in list(sc.collection.objects): o.rotation_mode = "XYZ"
    piv = bpy.data.objects.new("piv", None); sc.collection.objects.link(piv)
    for o in list(sc.collection.objects):
        if o is not piv: o.parent = piv
    piv.rotation_euler = (0, math.radians(24), 0); light((-5, -7, 5), 650, 4); light((6, -3, 0), 320, 3); light((0, 6, 4), 600, 4); camera((0, -12, 0), (0, 0, 0), 40)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
