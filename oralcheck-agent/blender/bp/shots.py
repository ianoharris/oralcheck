"""Moving Blender shots for the blood pressure reel. EEVEE, one process at a time.
    blender -b --factory-startup -P blender/bp/shots.py -- <shot> <outdir> [scale% | f1,f2,...]      shots: hook box papers glass
hook is a still blueprint for the image model. box has 28 lids and opens exactly 7, one in four. papers has exactly 13 sheets.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, noise
a = sys.argv[sys.argv.index("--") + 1:]; SHOT, OUT = a[0], a[1]; os.makedirs(OUT, exist_ok=True); PC, ONLY = 100, None
for q in a[2:]:
    if q.startswith("f"): ONLY = [int(v) for v in q[1:].split(",")]
    else: PC = int(q)
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TEAL = (.0040, .1714, .1845)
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
def lathe(prof, m, name, n=96):
    bm = bmesh.new(); rows = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me))
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PC; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.eevee.use_raytracing = True
if os.environ.get("FAST"): sc.eevee.use_raytracing = False; sc.eevee.taa_render_samples = 16
def shoot(frames, pose, ext="PNG", step=1):
    sc.render.image_settings.file_format = "JPEG" if ext == "JPG" else ext; sc.render.image_settings.quality = 96
    for f in ONLY or range(0, frames, step):
        sc.render.filepath = f"{OUT}/{f:04d}." + ext.lower()
        if not ONLY and os.path.exists(sc.render.filepath): continue               # resume where it stopped
        pose(f / 30); bpy.ops.render.render(write_still=True)


def box(name, sx, sy, z0, z1, m, bev=1.5):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new(name)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, z0 + (v.co.z + .5) * (z1 - z0)))
    bm.to_mesh(me); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4
    for p in me.polygons: p.use_smooth = True
    return o
def pill(m, r=5.5, h=3.6, name="pill"):                               # a plain round tablet with a score line left off: no brand, no marking
    return lathe([(r * .55, -h / 2 - .5), (r * .85, -h / 2 - .2), (r, -h / 2 + .5), (r, h / 2 - .5), (r * .85, h / 2 + .2), (r * .55, h / 2 + .5)], m, name)
def floor(col=(.010, .011, .012), rough=.30): return box("floor", 9000, 9000, -20, 0, mat("floor", col, rough), .1)

if SHOT == "hook":                                                 # a tablet on a cracked dry lake bed
    world((.01, .01, .012)); random.seed(7); m = mat("mud", (.42, .30, .20), .85, bump=(.5, .4, (.30, .20, .13), .1)); from mathutils import kdtree
    P = [(random.uniform(-150, 150), random.uniform(-90, 330)) for _ in range(190)]
    for _ in range(12):                                            # even the cells out
        S = [[0, 0, 0] for _ in P]; kd = kdtree.KDTree(len(P)); [kd.insert((*p, 0), i) for i, p in enumerate(P)]; kd.balance()
        for _ in range(6000): x, y = random.uniform(-150, 150), random.uniform(-90, 330); i = kd.find((x, y, 0))[1]; S[i][0] += x; S[i][1] += y; S[i][2] += 1
        P = [(s[0] / s[2], s[1] / s[2]) if s[2] else p for s, p in zip(S, P)]
    kd = kdtree.KDTree(len(P)); [kd.insert((*p, 0), i) for i, p in enumerate(P)]; kd.balance(); n = 420; bm = bmesh.new(); V = []
    for j in range(n):
        row = []
        for i in range(n):
            x, y = -150 + 300 * i / (n - 1), -90 + 420 * j / (n - 1); wx, wy = x + 5 * noise.noise((x * .05, y * .05, 1)), y + 5 * noise.noise((x * .05, y * .05, 7)); f = kd.find_n((wx, wy, 0), 2); e = f[1][2] - f[0][2]
            row.append(bm.verts.new((x, y, (-11 if e < 1.6 else -11 + 11 * min((e - 1.6) / 1.8, 1)) + 1.6 * min(max(0, (9 - e) / 9), 1) + .5 * noise.noise((x * .2, y * .2, 3)))))
        V.append(row)
    for j in range(n - 1):
        for i in range(n - 1): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    me = bpy.data.meshes.new("mud"); bm.to_mesh(me); me.materials.append(m); o = link(bpy.data.objects.new("mud", me)); [setattr(p, "use_smooth", True) for p in me.polygons]
    q = pill(mat("tab", (.85, .84, .82), .45), 25, 13); q.location = (4, 6, 15); q.rotation_euler = (math.radians(26), math.radians(-9), 0)
    area((-150, -120, 190), 7e5, 70, (1, .95, .88), (0, 20, 0)); area((150, 170, 120), 5e5, 80, (.5, .9, .95), (0, 20, 0)); c = camera(50); aim(c, (0, -230, 150), (0, 34, 34)); shoot(1, lambda t: None)

if SHOT == "box":                                                  # "About one in four American adults takes one." 28 lids, 7 open
    world((.006, .008, .009)); body = mat("body", (.80, .82, .82), .35, sss=.1); lidm = mat("lid", TEAL, .16, coat=.6); lb = lidm.node_tree.nodes["Principled BSDF"]; lb.inputs["Alpha"].default_value = .82; lidm.surface_render_method = "DITHERED"; floor()
    white, coral = mat("w", (.86, .85, .82), .40, coat=.3), mat("co", (.80, .13, .07), .35, coat=.4); box("base", 252, 150, 0, 6, body, 3); random.seed(3); L_ = []
    for x in [-126 + 36 * i for i in range(8)]: box("wx", 3, 150, 4, 24, body, .8).location.x = x
    for y in [-75 + 37.5 * i for i in range(5)]: box("wy", 255, 3, 4, 24, body, .8).location.y = y
    order = [(3, r) for r in ()] + [(c, 1) for c in (3, 2, 4, 1, 5, 0, 6)]       # one whole row out of four
    for r in range(4):
        for cc in range(7):
            x, y = -108 + 36 * cc, -56.25 + 37.5 * r; me = box("lid", 33, 34.5, 0, 2.4, lidm, 1.1); [setattr(v, "co", v.co + Vector((0, -17.25, 0))) for v in me.data.vertices]; me.location = (x, y + 17.25, 24.5); L_.append(((cc, r), me))
            p = pill(coral if r == 1 else white); p.location = (x + random.uniform(-4, 4), y + random.uniform(-4, 4), 9.5); p.rotation_euler = (random.uniform(-.2, .2), random.uniform(-.2, .2), 0)
            if r == 1: L_[-1] = ((cc, r), me, p)
    assert len(L_) == 28 and len(order) == 7
    when = {k: .30 + .11 * i for i, k in enumerate(order)}; area((-320, 160, 330), 2.4e6, 130, (1, .94, .86)); area((160, -300, 200), 1.2e6, 130, (.45, .92, .95)); area((380, 60, 300), 9e5, 200); c = camera(52)
    def pose(t):
        for q in L_:
            s = when.get(q[0])
            if s is None: continue
            k = max(t - s, 0); an = 112 * (1 - math.exp(-9 * k) * math.cos(17 * k)) if k else 0; q[1].rotation_euler = (math.radians(-an), 0, 0)
            h = max(0, min((k - .05) / .75, 1)); q[2].location.z = 9.5 + 26 * math.sin(math.pi * h) + (0 if h < 1 else 0); q[2].rotation_euler.x = 6.283 * ez(h)
        u = t / 3.4; an = math.radians(-66 + 16 * u); d = 560 - 60 * u; aim(c, (d * math.sin(an), -d * math.cos(an), 500 - 30 * u), (0, 0, 58))
    shoot(88, pose, "JPG")

if SHOT == "papers":                                               # thirteen studies land in a stack, then will not hold: the stack slides apart
    world((.006, .008, .009)); floor(rough=.42); img = bpy.data.images.load(f"{R}/photoreal/out/bp_page.png"); pm = mat("page", (1, 1, 1), .7); N, L = pm.node_tree.nodes, pm.node_tree.links; tx = N.new("ShaderNodeTexImage"); tx.image = img; L.new(tx.outputs["Color"], N["Principled BSDF"].inputs["Base Color"])
    random.seed(11); S = []; nx, ny = 14, 20
    for i in range(13):
        me = bpy.data.meshes.new("p"); vs = [(-105 + 210 * x / nx, -148 + 296 * y / ny, 0) for y in range(ny + 1) for x in range(nx + 1)]; fs = [(y * (nx + 1) + x, y * (nx + 1) + x + 1, (y + 1) * (nx + 1) + x + 1, (y + 1) * (nx + 1) + x) for y in range(ny) for x in range(nx)]
        me.from_pydata(vs, [], fs); uv = me.uv_layers.new().data
        for l in me.loops: v = me.vertices[l.vertex_index].co; uv[l.index].uv = ((v.x + 105) / 210, (v.y + 148) / 296)
        me.materials.append(pm); [setattr(p, "use_smooth", True) for p in me.polygons]; o = link(bpy.data.objects.new("p", me)); w = o.modifiers.new("s", "SOLIDIFY"); w.thickness = .8
        S.append((o, [v.co.copy() for v in me.vertices], random.uniform(-10, 10), random.uniform(-8, 8), random.uniform(-.10, .10), random.uniform(0, 6.28), .55 + i * .16, random.uniform(-.9, .9)))
    BREAK = 3.55; area((-300, -260, 520), 5.5e6, 200, (1, .94, .86)); area((380, 160, 260), 2.6e6, 200, (.45, .92, .95)); area((0, 500, 380), 2.6e6, 260); c = camera(50)
    def pose(t):
        for i, (o, v0, dx, dy, rz, ph, s, sp) in enumerate(S):
            k = min(max((t - s) / .55, 0), 1); o.hide_render = t < s; e = 1 - (1 - k) ** 2.4; f = (1 - e); b = max(t - BREAK - (12 - i) * .045, 0); q = 1 - math.exp(-1.5 * b); ang = ph + i * 2.4; far = 130 + 22 * i
            o.location = (dx + 190 * f * math.sin(ph) + far * q * math.cos(ang), dy + 120 * f + far * 1.05 * q * math.sin(ang), 1.2 + i * 1.5 + 330 * f + (34 * math.sin(min(b * 1.9, 3.14)) if b else 0)); o.rotation_euler = (.5 * f * math.sin(ph + t * 5), .4 * f * math.cos(ph + t * 4), rz + .9 * f + sp * q)
            cur = 9 * f + (13 * math.sin(min(b * 1.9, 3.14)) if b else 0)
            for v, p in zip(o.data.vertices, v0): v.co.z = p.z + cur * math.sin(p.x * .022 + ph + t * 6) + cur * .6 * math.sin(p.y * .018 - ph - t * 5)
        u = t / 7; an = math.radians(16 - 30 * u); d = 1130 + 150 * ez((t - BREAK) / 1.5); aim(c, (d * .62 * math.sin(an), -d * .62 * math.cos(an), d * .80), (0, 10, 130))
    shoot(190, pose, "JPG")

if SHOT == "glass":                                                # "Sip water, chew sugar-free gum": a glass fills, a stick of gum lands beside it
    world((.006, .008, .009)); floor(rough=.34); g = mat("glass", (.75, .92, .94), .04); N, L = g.node_tree.nodes, g.node_tree.links; fr_ = N.new("ShaderNodeLayerWeight"); fr_.inputs["Blend"].default_value = .32; mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .05, .75; L.new(fr_.outputs["Facing"], mr.inputs[0]); L.new(mr.outputs[0], N["Principled BSDF"].inputs["Alpha"]); g.surface_render_method = "BLENDED"      # clear in the middle, bright at the rim, so the water shows
    lathe([(29, 0), (31, 1.5), (36, 105), (34.6, 105), (30, 7), (27, 6)], g, "glass"); wm = mat("water", (.62, .93, .95), .02); wb = wm.node_tree.nodes["Principled BSDF"]; wb.inputs["Base Color"].default_value = (.55, .80, .84, 1); wb.inputs["Alpha"].default_value = .24; wb.inputs["Emission Color"].default_value = (.45, .85, .92, 1); wb.inputs["Emission Strength"].default_value = .10; wm.surface_render_method = "BLENDED"
    n = 96; H = 10; bm = bmesh.new(); me = bpy.data.meshes.new("w"); rows = [[bm.verts.new((math.cos(6.2832 * i / n), math.sin(6.2832 * i / n), z / H)) for i in range(n)] for z in range(H + 1)]
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for i in range(n)]
    top = bm.verts.new((0, 0, 1)); [bm.faces.new((rows[-1][i], rows[-1][(i + 1) % n], top)) for i in range(n)]; bm.faces.new(rows[0][::-1]); bm.to_mesh(me); me.materials.append(wm); w = link(bpy.data.objects.new("w", me)); base = [v.co.copy() for v in me.vertices]; [setattr(p, "use_smooth", True) for p in me.polygons]
    st = lathe([(3.4, 0), (3.0, 60), (2.4, 200), (2.4, 260)], wm, "stream", 24); foil = mat("foil", (.72, .74, .75), .38, .45, bump=(.6, .25, (.5, .52, .53), .2)); wrap = mat("wrap", TEAL, .45); gum = mat("gum", (.78, .84, .80), .75)
    G = bpy.data.objects.new("G", None); link(G); parts = [box("foil", 19, 74, 0, 2.6, foil, .8), box("wrap", 19.8, 44, -.3, 3.0, wrap, .8), box("gum", 16.5, 20, .4, 2.2, gum, .6)]; parts[1].location.y = -14; parts[2].location.y = 44
    for p in parts: p.parent = G
    area((-190, -170, 260), 6e5, 90, (1, .94, .86)); area((210, 60, 160), 5e5, 90, (.45, .92, .95)); area((-120, 240, 60), 4e5, 120, (.6, .95, 1), (0, 0, 40)).data.specular_factor = 0; c = camera(50)
    def pose(t):
        k = ez(t / 1.35); h = 4 + 78 * k; slosh = 1.6 * math.exp(-1.6 * max(t - 1.3, 0)) * (k > .02)
        for v, p in zip(me.vertices, base):
            z = 6.4 + h * p.z; r = 29.7 + 4.6 * (z / 105); v.co = Vector((p.x * r, p.y * r, z + p.z * slosh * (math.sin(p.x * 3 + t * 15) + .6 * math.cos(p.y * 4 - t * 12))))
        st.hide_render = t > 1.25; st.location = (6, 4, h); st.scale.x = st.scale.y = 1 + .06 * math.sin(t * 40)
        q = max(t - 1.55, 0); z = max(0, 210 - 900 * q * q) if q < .483 else 14 * abs(math.sin((q - .483) * 11)) * math.exp(-5 * (q - .483)); s_ = min(q / .483, 1); G.location = (52, -46, .5 + z); G.rotation_euler = (1.5 * (1 - s_), .8 * (1 - s_), math.radians(-28 - 60 * (1 - s_))); [setattr(p, "hide_render", t < 1.55) for p in parts]
        u = t / 4.4; an = math.radians(-14 + 26 * u); d = 520 - 50 * u; aim(c, (d * math.sin(an) + 14, -d * math.cos(an), 230 - 30 * u), (22, 0, 78))
    shoot(124, pose, "JPG")
