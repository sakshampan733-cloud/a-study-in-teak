# The suite for the new film (owner, 15 Dec: "hyper-realistic… go all out", no AI video). Starts from the finished November scene
# and replaces what gave it away. Run:  Blender -b build/master/stills/real.blend --python tools/walk/hyper/suite.py -- <out.blend>
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector, Matrix, noise
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"; HY = R + "tools/walk/hyper/"; TX = R + "tools/walk/tex/hyper/"
sc = bpy.context.scene; D = bpy.data; rnd = random.Random(15)
def use(f): exec(compile(open(HY + f).read(), f, "exec"), globals())
def mat(n): return D.materials.get(n)
def image(p, data=False):
    i = D.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = "Non-Color"
    return i
class G:
    """a small helper for shader graphs: g(type, {input: value or socket}, props) → node"""
    def __init__(s, name): s.m = D.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.nt.nodes.clear()
    def __call__(s, t, ins=None, **props):
        n = s.nt.nodes.new("ShaderNode" + t)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items():
            q = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, q)
            elif isinstance(v, bpy.types.Node): s.nt.links.new(v.outputs[0], q)
            else: q.default_value = v
        return n
    def math(s, op, a, b=0.0, clamp=False): return s("Math", {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]
def drop(*pre, keep=()):
    for o in list(sc.objects):
        if o.name.startswith(pre) and not o.name.startswith(tuple(keep) or ("\0",)): D.objects.remove(o, do_unlink=True)

# ═════ the veneer ═════
def diva(name, coat=0.85, gloss=0.11, val=1.0):
    g = G(name); uv = g("UVMap"); sz = g("Mapping", {0: uv, 3: (1 / .60, 1 / 2.40, 1)})
    tex = lambda f, data=False: g("TexImage", {0: sz}, image=image(TX + f, data), extension="MIRROR", interpolation="Cubic")
    c = tex("diva_col.jpg"); h = tex("diva_h.jpg", True); rb = tex("diva_rib.jpg", True)
    # ribbon: a stripe is light from one side and dark from the other, as cut mahogany is
    tg = g("Tangent", direction_type="UV_MAP"); ge = g("NewGeometry"); dt = g("VectorMath", {0: tg, 1: ge.outputs["Incoming"]}, operation="DOT_PRODUCT").outputs["Value"]
    k = g.math("ADD", 1.0, g.math("MULTIPLY", g.math("MULTIPLY", g.math("SUBTRACT", rb.outputs[0], .5), dt), 1.1))
    oi = g("ObjectInfo"); tint = g.math("ADD", .90 * val, g.math("MULTIPLY", oi.outputs["Random"], .20 * val))
    col = g("VectorMath", {0: c.outputs[0], "Scale": g.math("MULTIPLY", k, tint)}, operation="SCALE").outputs[0]
    tc = g("TexCoord"); sm = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 5.5, "Detail": 9, "Roughness": .62}).outputs[0]; sm2 = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 47, "Detail": 3}).outputs[0]
    ro = g("MapRange", {0: g.math("MULTIPLY", sm, sm2), 1: .16, 2: .40, 3: gloss * .72, 4: gloss * 1.55}).outputs[0]                # polish is never even: hands, cloths, dust
    b1 = g("Bump", {"Strength": .22, "Distance": .00035, "Height": h.outputs[0]})
    peel = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 210, "Detail": 1}).outputs[0]; b2 = g("Bump", {"Strength": .045, "Distance": .0006, "Height": peel}); b3 = g("Bump", {"Strength": .05, "Distance": .0003, "Height": h.outputs[0], "Normal": b2.outputs[0]})
    p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .42, "IOR": 1.5, "Normal": b1, "Coat Weight": coat, "Coat Roughness": ro, "Coat IOR": 1.52, "Coat Normal": b3, "Coat Tint": (1, .96, .9, 1)})
    g("OutputMaterial", {0: p}); return g.m
DIVA = diva("hy_diva"); DIVA_DESK = diva("hy_diva_polish", 1.0, .055, 1.02)

def uv_grain(me, way, seed):
    """lay the veneer on: u across the grain, v along it, in metres. way = x | z | y, or 'ring' (a mitred frame) or 'auto' by the box"""
    n = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    li = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", li); npo = len(me.polygons); st = np.empty(npo, np.int32); ct = np.empty(npo, np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", ct)
    nr = np.empty(npo * 3, np.float32); me.polygons.foreach_get("normal", nr); nr = np.abs(nr.reshape(-1, 3)); cen = np.empty(npo * 3, np.float32); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0)
    if way == "auto": way = "xyz"[int(np.argmax(hi - lo))]
    if way == "ring": dx = np.minimum(cen[:, 0] - lo[0], hi[0] - cen[:, 0]); dz = np.minimum(cen[:, 2] - lo[2], hi[2] - cen[:, 2]); ax = np.where(dz < dx, 0, 2)
    else: ax = np.full(npo, "xyz".index(way))
    m = nr.copy(); m[np.arange(npo), ax] = -1; dom = np.argmax(m, 1); ac = 3 - ax - dom                               # the face's own axis, and the one across the grain
    pl = np.repeat(np.arange(npo), ct); P = co[li]; u = P[np.arange(n), ac[pl]] + .37 * P[np.arange(n), dom[pl]]; v = P[np.arange(n), ax[pl]]
    r_ = random.Random(seed); ou, ov = r_.uniform(0, 9), r_.uniform(0, 9); uv = np.empty((n, 2), np.float32); uv[:, 0] = u + ou; uv[:, 1] = v + ov
    lay = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", uv.ravel())

# ═════ the study wall, from Fusion (tools/fusion/studywall_mesh.py) ═════
def study_wall():
    old_p = D.objects["study_painting_canvas"].data.materials[0]
    drop("st2_", "st_", "study_pa", "study_pi", "bk", "vase", "book_strip", "glass_win", "wf", keep=("st_sconce",))
    drop(*[f"Cylinder.{i:03d}" for i in (41, 42, 43, 44, 45, 46, 47, 48, 187, 188, 189, 190, 191, 192)], *[f"Torus.{i:03d}" for i in range(20, 26)], "Cone")
    M = R + "build/fusion/mesh/"; J = json.load(open(M + "index.json")); C_ = D.collections.new("studywall"); sc.collection.children.link(C_)
    horiz = ("counter", "shelf", "plinth", "skirting", "rail", "CORNICE", "little", "sill", "under", "flat under", "head lining", "bottom", "pedestal plinth", "foot", "head"); ring = ("CARVED", "LONG FRAME mould", "door left mould", "door right mould", "pedestal panel", "painting's frame", "casement", "WINDOW TRIM", "face frame")
    look = {"brass": mat("brass"), "gilt": mat("antique_gilt"), "glass": mat("glass"), "canvas": old_p}
    for b in J["bodies"]:
        nv, nt = b["v"], b["t"]
        with open(f"{M}{b['n']}.bin", "rb") as f: co = np.fromfile(f, np.float32, nv * 3).reshape(-1, 3); no = np.fromfile(f, np.float32, nv * 3).reshape(-1, 3); tr = np.fromfile(f, np.int32, nt * 3).reshape(-1, 3)
        co = co * .01                                                                         # cm; Fusion's depth already runs the way this room's does
        me = D.meshes.new("sw " + b["name"]); me.from_pydata(co.tolist(), [], tr.tolist()); me.polygons.foreach_set("use_smooth", np.ones(nt, bool)); me.update(); me.normals_split_custom_set_from_vertices(no.tolist())
        o = D.objects.new("sw " + b["name"], me); C_.objects.link(o)
        if b["look"] == "teak":
            nm = b["name"]; way = "ring" if nm.startswith(ring) else "x" if nm.startswith(horiz) else "z"; uv_grain(me, way, b["n"]); me.materials.append(DIVA)
        else: me.materials.append(look[b["look"]])
    # the eggs and pearls, one shared bead each
    def turned(name, pts, seg=20):
        bm = bmesh.new(); rows = [[bm.verts.new((x * math.cos(a), x * math.sin(a), y)) for a in (2 * math.pi * i / seg for i in range(seg))] if x > 1e-6 else [bm.verts.new((0, 0, y))] for x, y in pts]
        for a, b in zip(rows, rows[1:]):
            for i in range(seg):
                j = (i + 1) % seg; q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; q = [v for k, v in enumerate(q) if v not in q[:k]]
                if len(q) > 2: bm.faces.new(q)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]; uv_grain(me, "z", 3); me.materials.append(DIVA); return me
    pearl = turned("pearl", [(.004 * math.sin(math.pi * i / 12), -.004 * math.cos(math.pi * i / 12)) for i in range(13)]); egg = turned("egg", [(.006 * math.sin(math.pi * i / 12), -.0075 * math.cos(math.pi * i / 12)) for i in range(13)]); big = turned("eggc", [(.0085 * math.sin(math.pi * i / 12), -.0085 * math.cos(math.pi * i / 12)) for i in range(13)])
    def set_(me, x, d, h, ry=0): o = D.objects.new(me.name, me); C_.objects.link(o); o.location = (x / 1000, -d / 1000, h / 1000); o.rotation_euler.y = ry
    for x, h in J["pearls"]: set_(pearl, x, 28, h)
    for x, h, flat in J["eggs"]: set_(egg, x, 35, h, 0 if flat else math.pi / 2)
    for x, h in J["egg_corners"]: set_(big, x, 33, h)
    # a thin shadow line of wall paint behind; light: grooves under the shelves, niches, the picture light
    def area(n, loc, sx, sy, w, rot=(0, 0, 0), spread=150): l = D.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y, l.energy, l.spread = sx, sy, w, math.radians(spread); o = D.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; kelvin(l, 3000); return o
    for k, y in enumerate((966, 1246, 1526, 1806)): area(f"hy_shelf{k}", (.7445, -.234, (y - 19) / 1000), 1.32, .012, 5.5, (math.radians(18), 0, 0))
    area("hy_shelf4", (.7445, -.234, 2.055), 1.32, .012, 5.5, (math.radians(18), 0, 0))
    def nich(a, b): w = (b - a - 4 * 57) / 3; return [a + 57 + i * (w + 57) + w / 2 for i in range(3)]
    def spot(n, loc, w, deg=44): l = D.lights.new(n, "SPOT"); l.energy = w; l.spot_size = math.radians(deg); l.spot_blend = .85; l.shadow_soft_size = .018; o = D.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; kelvin(l, 3000)
    for i, x in enumerate(nich(3328, 4547)): spot(f"hy_wn{i}", (x / 1000, -.14, 2.415), 60)
    for i, s_ in enumerate((-300, 300)): spot(f"hy_mid{i}", (2.3735 + s_ / 1000, -.15, 2.055), 45, 50)
    area("hy_picture", (2.3735, -.185, 1.835 + .0), .42, .02, 5, (math.radians(38), 0, 0), 130)

def kelvin(l, K):
    l.use_nodes = True; nt = l.node_tree; em = nt.nodes.get("Emission") or nt.nodes.new("ShaderNodeEmission"); bb = nt.nodes.new("ShaderNodeBlackbody"); bb.inputs[0].default_value = K; nt.links.new(bb.outputs[0], em.inputs[0])

# ═════ books ═════
def books():
    S = json.load(open(TX + "books.json")); C_ = D.collections.new("books"); sc.collection.children.link(C_)
    g = G("hy_spine"); uv = g("UVMap"); c = g("TexImage", {0: uv}, image=image(TX + "books_col.jpg"), interpolation="Cubic"); au = g("TexImage", {0: uv}, image=image(TX + "books_gold.jpg", True)); h = g("TexImage", {0: uv}, image=image(TX + "books_h.jpg", True))
    b = g("Bump", {"Strength": .55, "Distance": .0005, "Height": h.outputs[0]}); me_ = g("MapRange", {0: au.outputs[0], 1: .35, 2: .75}).outputs[0]
    p = g("BsdfPrincipled", {"Base Color": c.outputs[0], "Metallic": me_, "Roughness": g("MapRange", {0: me_, 3: .52, 4: .24}).outputs[0], "Normal": b, "Sheen Weight": .12}); g("OutputMaterial", {0: p}); SP = g.m
    g = G("hy_board"); oc = g("ObjectInfo"); tc = g("TexCoord"); n = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 60, "Detail": 8}).outputs[0]; wv = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 1400, "Detail": 1}).outputs[0]
    col = g("HueSaturation", {"Color": oc.outputs["Color"], "Value": g("MapRange", {0: n, 1: .3, 2: .7, 3: .75, 4: 1.15}).outputs[0]}); p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .6, "Normal": g("Bump", {"Strength": .25, "Distance": .0003, "Height": wv})}); g("OutputMaterial", {0: p}); BO = g.m
    g = G("hy_pages"); tc = g("TexCoord"); oi = g("ObjectInfo"); sp = g("SeparateXYZ", {0: tc.outputs["Object"]}); w = g("TexNoise", {"W": g.math("MULTIPLY", sp.outputs[0], 2600), "Detail": 3}, noise_dimensions="1D").outputs[0]; st = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 22, "Detail": 6}).outputs[0]
    col = g("Mix", {"Factor": g.math("MULTIPLY", st, oi.outputs["Random"]), "A": (.60, .50, .34, 1), "B": (.36, .25, .13, 1)}, data_type="RGBA"); col = [o for o in col.outputs if o.type == "RGBA"][0]; col = g("HueSaturation", {"Color": col, "Value": g("MapRange", {0: w, 1: .3, 2: .7, 3: .62, 4: 1.05}).outputs[0]})
    p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .85, "Normal": g("Bump", {"Strength": .5, "Distance": .0004, "Height": w})}); g("OutputMaterial", {0: p}); PG = g.m
    def lin(c): c = c / 255; return c / 12.92 if c < .04 else ((c + .055) / 1.055) ** 2.4
    def book(s):
        w, h, d = s["w"] / 1000, s["h"] / 1000, s["d"] / 1000; bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); bul = min(.007, w * .16); NX, NZ = 14, 76; u0, v0, u1, v1 = s["uv"]
        def box(x0, x1, y0, y1, z0, z1, mi):
            v = [bm.verts.new(q) for q in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): q = bm.faces.new([v[i] for i in f]); q.material_index = mi
        t = .0026; rows = []
        for j in range(NZ + 1):
            fz = j / NZ; r_ = []
            bump_ = sum(math.exp(-((fz - b) * h / .0021) ** 2) for b in s["bands"]) * .0017; cap = -.0012 * math.exp(-min(fz, 1 - fz) * h / .0025)
            for i in range(NX + 1):
                a = (i / NX - .5) * 2; x = a * (w / 2); y = -bul * (1 - a * a) - bump_ * (1 - a ** 4) - cap; y += .0016 * math.exp(-((abs(a) - .93) / .05) ** 2)      # the groove where the board hinges
                r_.append(bm.verts.new((x, y, fz * h)))
            rows.append(r_)
        for j in range(NZ):
            for i in range(NX):
                f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])); f.smooth = True; f.material_index = 0
                for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (u0 + (u1 - u0) * a / NX, v0 + (v1 - v0) * b / NZ)
        box(-w / 2, -w / 2 + t, 0, d, 0, h, 1); box(w / 2 - t, w / 2, 0, d, 0, h, 1); box(-w / 2 + t, w / 2 - t, .001, d - .004, .003, h - .0035, 2)
        me = D.meshes.new(s["t"]); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in (SP, BO, PG)]; o = D.objects.new("book " + s["t"], me); C_.objects.link(o); o.color = (*[lin(c) * .9 for c in s["col"]], 1); o["w"] = w; o["h"] = h; o["d"] = d; return o
    sets = {}; ones = []
    for s in S: (sets.setdefault(s["set"], []) if s["set"] else ones).append(s)
    sets = [[book(s) for s in v] for v in sets.values()]; ones = [book(s) for s in ones]; rnd.shuffle(ones); rnd.shuffle(sets)
    floors = [.686, .966, 1.246, 1.526, 1.806]; x0, x1 = .063, 1.426; plan = [(0, .20), (1, .62), (0, .0), (1, .30), (0, .72)]      # where each shelf breathes: share of its length
    for k, z in enumerate(floors):
        gap = [.27, .29, .0, .30, .28][k]; ga = x0 + (x1 - x0 - gap) * [.62, .30, 1, .70, .12][k]; x = x0; my = sets[k:k + 1] + (sets[5:6] if k == 0 else sets[6:7] if k == 3 else []); opened = gap == 0
        def stand(o, x, lean=0):
            fr = -.018 - rnd.uniform(0, .012); o.location = (x + o["w"] / 2, -.018 - min(o["d"], .235) + fr - .004 if o["d"] < .2 else -.262, z + .0002); o.location.y = max(-.268, -.022 - o["d"] - rnd.uniform(.004, .028)); o.rotation_euler.z = rnd.uniform(-.012, .012); return x + o["w"] + rnd.uniform(.0002, .0011)
        while True:
            if my and (x > x0 + .12 or rnd.random() < .5): grp = my.pop(0)
            elif ones: grp = [ones.pop()]
            else: break
            W_ = sum(o["w"] + .0012 for o in grp)
            if not opened and x + W_ > ga:
                if len(grp) == 1 and grp[0]["h"] < .215:                                      # the last one leans into the gap
                    o = grp[0]; th = rnd.uniform(.13, .20); x = stand(o, x); o.rotation_euler = (0, -th, 0); o.location.x = x - o["w"] / 2 + o["h"] * math.sin(th) * .5 + .010; o.location.z = z + o["w"] / 2 * math.sin(th) + .0004; o.location.x = (x - o["w"]) + (o["h"] * math.sin(th)) + o["w"] / 2 * math.cos(th)
                    grp = []
                x = ga + gap; opened = True
                # a short pile lying in the gap's far end
                zz = z
                for q in range([2, 3, 0, 3, 2][k]):
                    fit = [o for o in ones if o["h"] < gap - .075]
                    if not fit: break
                    o = fit[0]; ones.remove(o); o.rotation_euler = (0, math.pi / 2, rnd.uniform(-.07, .07)); o.location = (ga + gap - o["h"] - .012, -.030 - o["d"], zz + o["w"] / 2 + .0003); zz += o["w"] + .0006
                if not grp: continue
            if x + W_ > x1:
                ones[:0] = grp if len(grp) == 1 else []
                if len(grp) > 1: [D.objects.remove(o) for o in grp]
                if len(grp) == 1 and x1 - x > .03 and ones and any(o["w"] < x1 - x for o in ones): o = next(o for o in ones if o["w"] < x1 - x); ones.remove(o); x = stand(o, x); continue
                break
            for o in grp: x = stand(o, x)
    for o in ones: D.objects.remove(o)
    for v in sets:
        for o in v:
            try:
                if o.location.length < .01: D.objects.remove(o)
            except ReferenceError: pass
    print("books", len(C_.objects), flush=True)

def rewood():
    """every other piece in the same veneer: desk, doors, wardrobes, partition column"""
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("sw "): continue
        for i, sl in enumerate(o.material_slots):
            if sl.material and sl.material.name in ("dark_diva_crown", "teak_desk"):
                if not o.data.uv_layers.get("UVMap") or not o.get("hy"):
                    if o.data.users > 1: o.data = o.data.copy()
                    M_ = o.matrix_world.to_3x3(); uv_grain(o.data, "auto", hash(o.name) % 9973); o["hy"] = 1
                sl.material = DIVA if sl.material.name == "dark_diva_crown" else DIVA_DESK
use("vetra.py"); print("blocks", replace_partition(sc), flush=True); study_wall(); books(); rewood(); use("chair.py"); chair()
if os.path.exists(HY + "light.py"): use("light.py")
out = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=False); print("SAVED", out, len(sc.objects))
