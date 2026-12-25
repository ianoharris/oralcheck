"""Moving Blender shots for the radioactive water reel. EEVEE, one process at a time.
    blender -b --factory-startup -P blender/radium/shots.py -- <shot> <outdir> [scale% | f1,f2,...]      shots: hook jaw rows coffin loose
rows is exactly 1,400 copies of the bottle photograph (out/radium_sprite.png), standing in 28 columns of 50.
hook is a still blueprint for the image model. Jaw and teeth: Z-Anatomy, CC BY-SA 4.0 (anatomy3d/ATTRIBUTION.md).
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, noise
a = sys.argv[sys.argv.index("--") + 1:]; SHOT, OUT = a[0], a[1]; os.makedirs(OUT, exist_ok=True); PC, ONLY = 100, None
for q in a[2:]:
    if q.startswith("f"): ONLY = [int(v) for v in q[1:].split(",")]
    else: PC = int(q)
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TEAL = (.0040, .1714, .1845)      # 0d7377, linear
def ez(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def link(o): sc.collection.objects.link(o); return o
def mat(n, col, rough, met=0, bump=None, ao=None, sss=0, coat=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = met; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (2.2, 1.2, .7); b.inputs["Subsurface Scale"].default_value = 1
    N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord")
    if bump:                                                       # (scale, strength, second colour, colour noise scale)
        n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = bump[0]; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = .62; L.new(tc.outputs["Object"], n1.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = .4; L.new(n1.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bump[3]; n2.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], n2.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .66
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*bump[2], 1), (*col, 1); L.new(n2.outputs["Fac"], r.inputs["Fac"]); src = r.outputs["Color"]
        if ao:                                                     # dirt in the hollows
            q = N.new("ShaderNodeAmbientOcclusion"); q.inputs["Distance"].default_value = ao; x = N.new("ShaderNodeMixRGB"); x.blend_type = "MULTIPLY"; x.inputs["Fac"].default_value = .8; L.new(src, x.inputs[1]); g = N.new("ShaderNodeValToRGB"); g.color_ramp.elements[0].color = (.20, .11, .05, 1); g.color_ramp.elements[0].position, g.color_ramp.elements[1].position = .15, .85
            L.new(q.outputs["AO"], g.inputs["Fac"]); L.new(g.outputs["Color"], x.inputs[2]); src = x.outputs["Color"]
        L.new(src, b.inputs["Base Color"])
    return m
def area(loc, e, size, col=(1, 1, 1), tgt=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = e, size, col; o = link(bpy.data.objects.new("a", l)); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def camera(lens=70):
    d = bpy.data.cameras.new("c"); d.lens = lens; d.clip_end = 6000; d.sensor_fit = "VERTICAL"; o = link(bpy.data.objects.new("c", d)); sc.camera = o; return o
def aim(c, loc, tgt): c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def world(v):
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*v, 1); sc.world = w
def jaw():
    """The jawbone and its own teeth, in millimetres, chin toward -Y, centred. Returns bone, [teeth], in order from the front."""
    bpy.ops.import_scene.gltf(filepath=f"{R}/anatomy3d/head.glb"); keep = []
    for o in list(sc.objects):
        if o.type == "MESH" and (o.name.startswith("Mandible.") or (o.name.startswith("Lower ") and any(w in o.name for w in ("canine", "molar", "incisor")))): keep.append(o)
    for o in keep: m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world.identity()
    for o in list(sc.objects):
        if o not in keep: bpy.data.objects.remove(o)
    bone = next(o for o in keep if o.name.startswith("Mand")); vs = [v.co for v in bone.data.vertices]; mid = Vector([(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3)])
    for o in keep:
        for v in o.data.vertices: v.co = (v.co - mid) * 1000
        o.data.materials.clear(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01); bm.to_mesh(o.data); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1 if SHOT == "jaw" else 2
        for p in o.data.polygons: p.use_smooth = True
    T = [o for o in keep if o is not bone]; bpy.ops.outliner.orphans_purge(do_recursive=True)      # let go of the rest of the head
    for o in T:                                                    # origin at the tooth's own middle, so it can tumble
        c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        for v in o.data.vertices: v.co -= c
        o.location = c
    bone.data.materials.append(mat("bone", (.52, .37, .21), .60, bump=(.42, .95, (.24, .145, .07), .085), ao=9, sss=.06)); tm = mat("tooth", (.70, .57, .36), .26, bump=(.5, .14, (.46, .31, .14), .16), ao=3, sss=.18, coat=.3)
    for o in T: o.data.materials.append(tm)
    return bone, sorted(T, key=lambda o: o.location.y)
def lathe(prof, m, name, n=96):
    bm = bmesh.new(); rows = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me))
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PC; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.eevee.use_raytracing = True
def shoot(frames, pose, ext="PNG", step=1):
    sc.render.image_settings.file_format = "JPEG" if ext == "JPG" else ext; sc.render.image_settings.quality = 96
    for f in ONLY or range(0, frames, step):
        sc.render.filepath = f"{OUT}/{f:04d}." + ext.lower()
        if not ONLY and os.path.exists(sc.render.filepath): continue               # resume where it stopped
        pose(f / 30); bpy.ops.render.render(write_still=True)

if SHOT == "hook":
    bone, T = jaw(); world((.01, .01, .012)); grp = bpy.data.objects.new("g", None); link(grp)
    for o in [bone] + T: o.parent = grp
    grp.location = (0, 66, 44); grp.rotation_euler = (math.radians(8), 0, math.radians(24)); g = mat("glass", (.55, .62, .60), .08); gl = g.node_tree.nodes["Principled BSDF"]; gl.inputs["Alpha"].default_value = .45; g.surface_render_method = "BLENDED"
    lathe([(17, 0), (19, 1), (19.5, 4), (19.5, 46), (18, 52), (12, 58), (8, 61), (7.6, 72), (9.6, 73), (9.6, 77), (7, 77.5)], g, "bottle"); lathe([(6, 70), (6.6, 84), (6.3, 85)], mat("cork", (.40, .24, .11), .8), "cork"); lathe([(19.8, 12), (19.8, 38)], mat("paper", (.75, .66, .47), .8), "label")
    lathe([(300, -1), (300, 0)], mat("table", (.012, .012, .014), .18), "table"); area((-120, -90, 170), 9e5, 90); area((150, 40, 120), 6e5, 70); area((0, 190, 130), 5e5, 120, (.35, .9, .92)); c = camera(70); aim(c, (0, -560, 105), (0, 0, 78)); shoot(1, lambda t: None)

if SHOT == "jaw":                                                  # "His teeth fell out. Then most of his jaw was removed."
    bone, T = jaw(); sc.eevee.taa_render_samples = 16; sc.eevee.use_raytracing = False; world((.004, .005, .006)); area((-170, -120, 150), 9.5e5, 60, (1, .93, .84)); area((180, 60, 60), 8e5, 60, (.20, .85, .90)); area((0, 190, 130), 4e5, 100); area((20, -160, -90), 3e4, 90); c = camera(60)
    # frames where each tooth lets go: the line starts at 0.12 s, "teeth" about 0.4, "Then" about 2.2
    random.seed(4); order = T[:]; random.shuffle(order); G = {o: (o.location.copy(), .28 + i * .11, Vector((random.uniform(-9, 9), random.uniform(-26, -10), 0)), Vector([random.uniform(-7, 7) for _ in range(3)])) for i, o in enumerate(order)}
    # the bone goes from the front back, leaving the two hinge ends: a noisy edge, not a clean cut
    m = bone.data.materials[0]; nt = m.node_tree; N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .16; no.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], no.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 26; L.new(no.outputs["Fac"], ad.inputs[0]); L.new(sp.outputs["Y"], ad.inputs[2]); cut = N.new("ShaderNodeValue"); d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L.new(ad.outputs[0], d.inputs[0]); L.new(cut.outputs[0], d.inputs[1])
    al = N.new("ShaderNodeMath"); al.operation = "GREATER_THAN"; al.inputs[1].default_value = 0; L.new(d.outputs[0], al.inputs[0]); L.new(al.outputs[0], N["Principled BSDF"].inputs["Alpha"])
    gw = N.new("ShaderNodeMapRange"); gw.inputs["From Min"].default_value, gw.inputs["From Max"].default_value, gw.inputs["To Min"].default_value, gw.inputs["To Max"].default_value = 0, 1.6, 3.2, 0; L.new(d.outputs[0], gw.inputs[0]); N["Principled BSDF"].inputs["Emission Color"].default_value = (.90, .10, .035, 1); L.new(gw.outputs[0], N["Principled BSDF"].inputs["Emission Strength"])
    m.surface_render_method = "DITHERED"
    def pose(t):
        for o, (p, t0, v, w) in G.items():
            k = max(t - t0, 0); wob = max(0, min((t - t0 + .3) / .3, 1)) if k == 0 else 0
            o.location = p + Vector((v.x * k, v.y * k, 26 * k - 330 * k * k)); o.rotation_euler = (w * k) if k else Vector((.10 * wob * math.sin(t * 60), .08 * wob * math.sin(t * 47), 0))
        cut.outputs[0].default_value = -60 + 88 * ez((t - 2.1) / 1.7); an = math.radians(-34 + 17 * t); r = 560 - 24 * t; aim(c, (r * math.sin(an), -r * math.cos(an), 250 - 22 * t), (0, 0, 26))
    shoot(128, pose, "JPG")

if SHOT == "coffin":                                               # "He was buried in a coffin lined with lead."
    world((.004, .005, .006)); lead = mat("lead", (.20, .215, .225), .50, .85, bump=(.05, .45, (.12, .13, .14), .03)); wood = mat("wood", (.07, .032, .015), .36, bump=(.03, .2, (.03, .013, .006), .02), coat=.5)
    P = lambda s, e=0: [(x * s + math.copysign(e, x), y * s + math.copysign(e, y)) for x, y in ((-150, 520), (150, 520), (235, 210), (120, -620), (-120, -620), (-235, 210))]
    def ring(name, out, inn, z0, z1, m):
        bm = bmesh.new(); V = [[bm.verts.new((x, y, z)) for x, y in p] for p, z in ((out, z0), (out, z1), (inn, z1), (inn, z0))]
        for A, B in zip(V, V[1:] + V[:1]):
            for i in range(6): bm.faces.new((A[i], A[(i + 1) % 6], B[(i + 1) % 6], B[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); b = o.modifiers.new("b", "BEVEL"); b.width = 5; b.segments = 4; return o
    def slab(name, p, z0, z1, m):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in p]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); b = o.modifiers.new("b", "BEVEL"); b.width = 5; b.segments = 4; return o
    ring("wood", P(1, 26), P(1), 0, 330, wood); ring("lead", P(1), P(.93), 4, 336, lead); slab("floor", P(.96), 0, 14, lead); lid = slab("lid", P(1, 6), 338, 372, lead)
    slab("ground", [(-4000, 4000), (4000, 4000), (4000, -4000), (-4000, -4000)], -20, 0, mat("ground", (.010, .010, .011), .35))
    glow = area((0, 60, 40), 1.2e7, 260, (.10, .85, .90), (0, 60, 400)); area((-900, -500, 1300), 4.5e7, 500, (1, .93, .85)); area((900, 700, 900), 3e7, 500, (.7, .9, 1)); c = camera(52)
    def pose(t):
        k = ez((t - .15) / 2.5); lid.location = (0, -1010 * (1 - k), 0); u = min(t / 3.2, 1); glow.data.energy = 1.2e7 * (1 + .15 * math.sin(t * 13)); aim(c, (620 - 380 * u, -2500 + 300 * u, 1950 + 200 * u), (0, -40, 420 - 40 * u))
    shoot(80, pose, "JPG")

if SHOT == "rows":                                                 # "In 1927 ... He drank about 1,400 bottles." The count is real: 1,400 objects
    world((0, 0, 0)); sc.eevee.use_raytracing = False; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.eevee.taa_render_samples = 12
    img = bpy.data.images.load(f"{R}/photoreal/out/radium_sprite.png"); HB = 86; WB = HB * img.size[0] / img.size[1]
    def card(name, z0, z1, gain):
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); t = N.new("ShaderNodeTexImage"); t.image = img; e = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputMaterial")
        cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 300, 4600, gain, gain * .10
        L.new(cd.outputs["View Distance"], mr.inputs[0]); L.new(t.outputs["Color"], e.inputs["Color"]); L.new(mr.outputs[0], e.inputs["Strength"]); L.new(t.outputs["Alpha"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); m.surface_render_method = "DITHERED" if gain == 1 else "BLENDED"
        me = bpy.data.meshes.new(name); me.from_pydata([(-WB / 2, 0, z0), (WB / 2, 0, z0), (WB / 2, 0, z1), (-WB / 2, 0, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new().data
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[i].uv = q
        me.materials.append(m); return me
    A, B = card("b", 0, HB, 1), card("r", 0, -HB, .13); random.seed(2); spots = sorted(((c - 13.5) * 56 + (0 if c != 14 else 0), r * 74) for c in range(28) for r in range(50)); x0 = .5 * 56; spots.sort(key=lambda p: math.hypot((p[0] - x0) * 1.0, p[1] * .8)); objs = []
    for x, y in spots:
        j = (random.uniform(-3, 3), random.uniform(-4, 4)) if (x, y) != spots[0] else (0, 0); o, q = link(bpy.data.objects.new("b", A)), link(bpy.data.objects.new("r", B)); o.location = q.location = (x - x0 + j[0], y + j[1], 0); objs.append((o, q))
    assert len(objs) == 1400
    def when(i): return 0 if i == 0 else .5 + 5.4 * (i / 9) ** .8 if i < 10 else 5.95 + 1.75 * (math.log(i / 9) / math.log(1399 / 9)) ** 1.15      # one at a time, then a flood on "1,400"
    W_ = [when(i) for i in range(1400)]; c = camera(50)
    def pose(t):
        for (o, q), s in zip(objs, W_): k = min(max((t - s) / .16, 0), 1); o.hide_render = q.hide_render = t < s; o.location.z = 46 * (1 - k) ** 2; q.location.z = -o.location.z
        u, v = ez(t / 6), ez((t - 5.7) / 2.5); drift = 10 * math.sin(t * .5)
        aim(c, (-70 + 70 * u + drift, -330 - 130 * u - 620 * v, 95 + 60 * u + 780 * v), (18 * u * (1 - v), 0 + 60 * u + 420 * v, 90 - 2 * u + 330 * v))
    shoot(270, pose, "JPG")

if SHOT == "loose":                                                # "And if a tooth ever loosens for no clear reason": one tooth rocks in its socket, close up
    bone, T = jaw(); sc.eevee.taa_render_samples = 16; sc.eevee.use_raytracing = False; world((.004, .005, .006)); hero = next(o for o in T if "first premolar.r" in o.name); p = hero.location.copy()
    area((-170, -120, 150), 9.5e5, 60, (1, .93, .84)); area((160, -40, 60), 5e5, 60, (.20, .85, .90)); area((0, 190, 130), 4e5, 100); c = camera(70); from mathutils import Matrix
    near = lambda n: next(o for o in T if n in o.name).location; run = (near("second premolar.r") - near("canine.r")).normalized(); out = run.cross(Vector((0, 0, 1))).normalized(); out = out if out.dot(Vector((p.x, p.y + 20, 0))) > 0 else -out
    LEAN = 1 if (Matrix.Rotation(.1, 3, run) @ Vector((0, 0, 1))).dot(out) < 0 else -1; tip = min((v.co for v in hero.data.vertices), key=lambda q: q.z).copy()      # it rocks along the arch on its root tip and leans only inward: the root lies just under the outer bone
    def pose(t):
        w = ez((t - .5) / .4) * (1 - ez((t - 2.7) / .5)); m = Matrix.Rotation(math.radians(5.5) * math.sin(t * 8) * w, 3, out) @ Matrix.Rotation(math.radians(3) * (1 + math.sin(t * 6)) * .5 * w * LEAN, 3, run); hero.rotation_euler = m.to_euler(); hero.location = p + tip - m @ tip - out * .5 * w
        an = math.radians(-52 + 9 * t); d = 210 - 16 * t; aim(c, (p.x + d * math.sin(an), p.y - d * math.cos(an), p.z + 92 - 6 * t), (p.x, p.y, p.z + 16))
    shoot(130, pose, "JPG", 2)      # every other frame: the edit blends them
