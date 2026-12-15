"""The vanity (AST-DR-021 rev 9) as two pictures, closed and open, for the big-print pages.
   Blender -b --python tools/walk/vanity_picture.py -- <out folder> [samples]
x along the wall from the vanity's left end, d out from the wall, z up, mm. The left end stands against the pier."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, "tex"); MM = 0.001
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; SMP = next((int(a) for a in argv[1:] if a.isdigit()), 300)
L, D, DE, B0, B1, AX = 1524, 628, 610, 457, 1371, 914
CLR, TOP, CTR, MID = 152, 744, 762, 552

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "METAL"
    sc.cycles.device = "GPU"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.35
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.78, 0.66, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.22
    return sc
def add(name, bm, mat, smooth=True, bevel=0.5):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel * MM; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(35); b.use_clamp_overlap = True
    if smooth:
        for p in me.polygons: p.use_smooth = True
        n = o.modifiers.new("n", "WEIGHTED_NORMAL"); n.keep_sharp = True
        me.set_sharp_from_angle(angle=math.radians(28))
    return o
P = lambda x, d, z: Vector((x * MM, -d * MM, z * MM))          # x along the wall, d out from it, z up
def box(name, x0, d0, z0, x1, d1, z1, mat, bevel=0.6):
    bm = bmesh.new(); v = [bm.verts.new(P(x, d, z)) for z in (z0, z1) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    return add(name, bm, mat, bevel=bevel)
def area(loc, at, size, power, col=(1, 0.86, 0.7), sy=None, soft=False):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size = size; l.size_y = sy or size; l.energy = power; l.color = col
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = not soft                                  # a fill that lights but does not shine back off the flat faces
def cam(loc, at, lens, w, h):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; sc.render.resolution_x = w; sc.render.resolution_y = h

def tex_mat(name, fn, scale, rough, val=1.0, sat=1.0, hue=0.5, coat=0.0, rot=(0, 0, 0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); t = nt.nodes.new("ShaderNodeTexImage"); h = nt.nodes.new("ShaderNodeHueSaturation")
    t.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True); t.projection = "BOX"; t.projection_blend = 0.12
    mp.inputs["Scale"].default_value = (1 / scale,) * 3; mp.inputs["Rotation"].default_value = rot
    h.inputs["Hue"].default_value = hue; h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); nt.links.new(t.outputs["Color"], h.inputs["Color"]); nt.links.new(h.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05; return m
def flat(name, col, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; return m
def rod(x0, d0, z0, x1, d1, z1, r, m):
    a, b = P(x0, d0, z0), P(x1, d1, z1); v = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r * MM, depth=v.length, location=(a + b) / 2); o = bpy.context.active_object
    o.rotation_euler = v.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(40)); return o

def build(open_):
    sc = reset(); sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.12
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.95, 0.88, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    MB = tex_mat("marble", "beige_marble.jpg", 1.1, 0.1, 1.06); WL = tex_mat("wallm", "beige_marble.jpg", 1.6, 0.14, 0.8, 0.9, rot=(0.3, 0.2, 0.9))
    BL = tex_mat("burl", "burl_diva.jpg", 0.75, 0.1, 0.24, 1.35, 0.478, 1.0); PLY = flat("ply", (0.5, 0.32, 0.18), 0.5); CH = flat("chrome", (0.8, 0.81, 0.82), 0.08, 1.0); CE = flat("ceramic", (0.9, 0.89, 0.86), 0.08, 0, 0.6); DK = flat("in", (0.23, 0.14, 0.09), 0.6)
    box("wall", -2600, -30, 0, 3200, 0, 2400, WL, 0); box("floor", -2600, -30, -20, 3200, 2900, 0, WL, 0); box("pier", -258, 0, 0, -4, 914, 2400, WL, 1)
    j = 1                                                             # half the hairline joint
    def carcase(x0, x1, front):
        box("cs0", x0, 0, CLR, x0 + 18, front, TOP, DK, .3); box("cs1", x1 - 18, 0, CLR, x1, front, TOP, DK, .3); box("cb", x0, 0, CLR, x1, front, CLR + 18, DK, .3); box("cbk", x0, 0, CLR, x1, 14, TOP, DK, .3)
    # left: one deep drawer, full height (owner, 15 Dec: not a cupboard with a door)
    o = 400 if open_ else 0; c = B0 / 2
    if open_:                                                         # a burl shell, hollow
        box("lside", 0, 0, CLR, 18, DE - 18.6, TOP, BL, .4); box("ltop", 18, 0, TOP - 18, B0 - j, DE - 18.6, TOP, BL, 0); box("lin", B0 - 18, 0, CLR, B0 - j, DE - 20, TOP - 18, PLY, .3); box("lbot", 18, 0, CLR, B0 - 18, DE - 20, CLR + 18, PLY, .3); box("lbk", 18, 0, CLR, B0 - 18, 14, TOP - 18, PLY, .3)
        a0, a1, e0, e1, z0, z1 = 31, B0 - 31, 50 + o, DE - 18 + o, CLR + 30, 610
        box("lb", a0, e0, z0, a1, e1, z0 + 12, PLY, .3)
        for q in ((a0, e0, a0 + 15, e1), (a1 - 15, e0, a1, e1), (a0, e0, a1, e0 + 15), (a0, e1 - 15, a1, e1)): box("ls", q[0], q[1], z0, q[2], q[3], z1, PLY, .6)
    else: box("lend", 0, 0, CLR, B0 - j, DE - 18.6, TOP, BL, .4)
    box("lfront", j, DE - 18 + o, CLR, B0 - j, DE + o, TOP, BL, .8); rod(c - 94, DE + 30 + o, 662, c + 94, DE + 30 + o, 662, 6, CH); [rod(c + q, DE - 2 + o, 662, c + q, DE + 30 + o, 662, 5, CH) for q in (-80, 80)]
    # right: the pull-out
    o = 400 if open_ else 0; c = (B1 + L) / 2
    if open_:                                                         # a burl shell, hollow
        box("rside", L - 18, 0, CLR, L, DE - 18.6, TOP, BL, .4); box("rtop", B1 + j, 0, TOP - 18, L - 18, DE - 18.6, TOP, BL, 0); box("rin", B1 + j, 0, CLR, B1 + 18, DE - 20, TOP - 18, PLY, .3); box("rbot", B1 + 18, 0, CLR, L - 18, DE - 20, CLR + 18, PLY, .3); box("rbk", B1 + 18, 0, CLR, L - 18, 14, TOP - 18, PLY, .3)
    else: box("rend", B1 + j, 0, CLR, L, DE - 18.6, TOP, BL, .4)
    box("rfront", B1 + j, DE - 18 + o, CLR, L - j, DE + o, TOP, BL, .8); rod(c - 62, DE + 30 + o, 662, c + 62, DE + 30 + o, 662, 6, CH); [rod(c + q, DE - 2 + o, 662, c + q, DE + 30 + o, 662, 5, CH) for q in (-48, 48)]
    if open_:
        for z in (182, 420): box("tray", B1 + 24, 60 + o, z, L - 24, DE - 18 + o, z + 14, PLY, .4); box("t1", L - 34, 60 + o, z, L - 24, DE - 18 + o, z + 62, PLY, .4); box("t0", B1 + 24, 60 + o, z, B1 + 34, DE - 18 + o, z + 62, PLY, .4); box("tb", B1 + 24, 60 + o, z, L - 24, 70 + o, z + 62, PLY, .4)
        for k, (z, hh) in enumerate([(197, 190), (197, 165), (197, 180), (435, 150), (435, 120), (435, 165)]): rod(c, 480 + o - 88 * k if k < 3 else 480 + o - 88 * (k - 3), z, c, 480 + o - 88 * (k % 3), z + hh, 27, CE)
        box("rback", B1 + 24, 60 + o, 182, L - 24, 70 + o, 640, PLY, .4)
    # the marble bank: one slab on the top, 18 mm slabs on the fronts: two drawers, the big one
    box("bank", B0 + 2, 0, CLR + 1, B1 - 2, DE - 19, TOP - 1, DK, 0) if not open_ else carcase(B0 + 2, B1 - 2, DE - 19)
    box("slab", B0, 0, TOP, B1, D, CTR, MB, 1.0)
    ot = 230 if open_ else 0
    box("p1", B0, DE - 18, MID + j, AX - j, DE, TOP - 1, PLY, .3); box("p2", AX + j, DE - 18 + ot, MID + j, B1, DE + ot, TOP - 1, PLY, .3); box("p3", B0, DE - 18, CLR, B1, DE, MID - j, PLY, .3)   # the drawers' own fronts
    box("d1", B0, DE, MID + j, AX - j, D, TOP - 1, MB, 1.0); box("d2", AX + j, DE + ot, MID + j, B1, D + ot, TOP - 1, MB, 1.0); box("d3", B0, DE, CLR, B1, D, MID - j, MB, 1.0)
    if open_:
        a0, a1 = AX + 24, B1 - 34
        box("bx", a0, 100 + ot, MID + 20, a1, DE + ot, MID + 32, PLY, .3)
        for q in ((a0, 100, a0 + 12, DE), (a1 - 12, 100, a1, DE), (a0, 100, a1, 112)): box("bx", q[0], q[1] + ot, MID + 20, q[2], q[3] + ot, TOP - 36, PLY, .3)
    # the bowl and the tap
    prof = [(0.0, 4), (0.42, 4), (0.6, 9), (0.76, 20), (0.88, 38), (0.96, 62), (1, 88), (1, 102), (0.955, 102), (0.95, 88), (0.9, 62), (0.8, 40), (0.64, 24), (0.4, 15), (0.0, 13)]
    bm = bmesh.new(); n = 96; rings = [[bm.verts.new(P(AX + 203 * r * math.cos(math.tau * i / n), 254 + 203 * r * math.sin(math.tau * i / n), CTR + z - 3)) for i in range(n)] for r, z in prof[1:-1]]
    for a, b in zip(rings, rings[1:]):
        for i in range(n): k = (i + 1) % n; bm.faces.new((a[i], a[k], b[k], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); add("bowl", bm, CE, bevel=0.8)
    rod(AX, 0, 960, AX, 229, 960, 11, CH); rod(AX, 222, 966, AX, 222, 922, 10, CH); rod(AX, 0, 960, AX, 6, 960, 30, CH); rod(AX, 254, CTR + 12, AX, 254, CTR + 15, 22, CH)
    area((1.6, -2.6, 2.3), (0.8, -0.3, 0.5), 1.1, 70, (1, 0.93, 0.84)); area((-0.1, -2.8, 2.0), (0.6, -0.3, 0.5), 1.2, 40, (1, 0.95, 0.9)); area((0.9, -0.55, 2.35), (0.9, -0.3, 0.8), 0.7, 14, (1, 0.9, 0.78)); area((0.8, -2.2, 0.5), (0.8, 0, 0.1), 1.8, 10, soft=True)
    cam((2.02, -3.25, 1.42), (0.745, -0.36, 0.50), 48, 2000, 1260)

out = os.path.abspath(OUT)
for nm, op in (("vanity_closed", False), ("vanity_open", True)):
    build(op); sc = bpy.context.scene; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
    sc.render.filepath = os.path.join(out, nm + ".jpg"); bpy.ops.render.render(write_still=True); print("DONE", nm, flush=True)
