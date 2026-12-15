# The suite for the new film (owner, 15 Dec: "hyper-realistic… go all out", no AI video). Starts from the finished November scene
# and replaces what gave it away. Run:  Blender -b build/master/stills/real.blend --python tools/walk/hyper/suite.py -- <out.blend>
import bpy, bmesh, math, os, sys, json, random, zlib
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
def diva(name, sheen=.37, val=1.0, tex="diva", size=(1.32, 2.64), pores=.34):
    """stained veneer under an open-pore SATIN polish (owner, 15 Dec: "satin, to be exact… it looks like glass"). The film is thin and
    follows the wood, so light lands as a broad soft glow that the grain breaks up; nothing is ever mirrored in it."""
    g = G(name); uv = g("UVMap"); sz = g("Mapping", {0: uv, 3: (1 / size[0], 1 / size[1], 1)}); tc = g("TexCoord"); ob = tc.outputs["Object"]; T_ = lambda f, data, v=sz: g("TexImage", {0: v}, image=image(TX + f, data), extension="REPEAT", interpolation="Cubic").outputs[0]
    c = T_(tex + "_col.jpg", False); rb = T_(tex + "_band.jpg", True); rel = T_(tex + "_rel.jpg", True); mi = T_("diva_micro.jpg", True, g("Mapping", {0: uv, 3: (4, 4, 1)}))
    oi = g("ObjectInfo"); tint = g.math("ADD", .95 * val, g.math("MULTIPLY", oi.outputs["Random"], .16 * val)); pore = g("MapRange", {0: mi, 1: .15, 2: .72, 3: pores, 4: 1.0}).outputs[0]
    col = g("VectorMath", {0: c, "Scale": g.math("MULTIPLY", pore, tint)}, operation="SCALE").outputs[0]
    V = lambda op, a, b=None, **k: g("VectorMath", {0: a, **({1: b} if b is not None else {}), **k}, operation=op).outputs[0]
    # the fibres lean out of the sheet, one way in one band and the other way in the next: light and dark change places as you walk
    ge = g("NewGeometry"); N = ge.outputs["Normal"]; U = g("Tangent", direction_type="UV_MAP").outputs[0]; T = V("NORMALIZE", V("CROSS_PRODUCT", N, U))
    lean = g.math("MULTIPLY", g.math("SUBTRACT", rb, .5), .20); NF = V("NORMALIZE", V("ADD", N, V("SCALE", T, Scale=lean)))
    grain = g("Bump", {"Strength": .55, "Distance": .00016, "Height": mi, "Normal": NF})
    # the surface under your palm: open pores, raised grain, and the slight unevenness of something sanded and polished by hand; edges eased
    ease = g("Bevel", {"Radius": .0011}, samples=4); w1 = g("TexNoise", {"Vector": ob, "Scale": 14, "Detail": 3}).outputs[0]
    h = g.math("ADD", g.math("MULTIPLY", w1, .00022), g.math("ADD", g.math("MULTIPLY", rel, .00030), g.math("MULTIPLY", mi, .00017))); film = g("Bump", {"Strength": 1.0, "Distance": 1.0, "Height": h, "Normal": ease.outputs[0]})
    sm = g("TexNoise", {"Vector": ob, "Scale": 4.5, "Detail": 10, "Roughness": .68, "Distortion": .5}).outputs[0]; ro = g.math("ADD", g("MapRange", {0: rel, 1: .25, 2: .80, 3: sheen + .08, 4: sheen - .07}).outputs[0], g("MapRange", {0: sm, 1: .35, 2: .68, 3: -.035, 4: .055}).outputs[0])
    wood = g("BsdfPrincipled", {"Base Color": col, "Roughness": .58, "IOR": 1.38, "Specular Tint": (1, .62, .56, 1), "Anisotropic": .35, "Tangent": T, "Normal": grain, "Coat Weight": .62, "Coat Roughness": ro, "Coat IOR": 1.46, "Coat Normal": film, "Coat Tint": (1, .965, .95, 1)})
    g("OutputMaterial", {0: wood}); return g.m
DIVA = diva("hy_diva"); DIVA_DESK = diva("hy_diva_desk", .34, 1.02)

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
    for k, y in enumerate((966, 1246, 1526, 1806)): area(f"hy_shelf{k}", (.7445, -.234, (y - 19) / 1000), 1.32, .012, 3.4, (math.radians(18), 0, 0))
    area("hy_shelf4", (.7445, -.234, 2.055), 1.32, .012, 3.4, (math.radians(18), 0, 0))
    def nich(a, b): w = (b - a - 4 * 57) / 3; return [a + 57 + i * (w + 57) + w / 2 for i in range(3)]
    def spot(n, loc, w, deg=44): l = D.lights.new(n, "SPOT"); l.energy = w; l.spot_size = math.radians(deg); l.spot_blend = .85; l.shadow_soft_size = .018; o = D.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; kelvin(l, 3000)
    for i, x in enumerate(nich(3328, 4547)): spot(f"hy_wn{i}", (x / 1000, -.14, 2.415), 60)
    for i, s_ in enumerate((-300, 300)): spot(f"hy_mid{i}", (2.3735 + s_ / 1000, -.15, 2.055), 45, 50)
    area("hy_picture", (2.3735, -.185, 1.835 + .0), .42, .02, 5, (math.radians(38), 0, 0), 130)

def kelvin(l, K):
    l.use_nodes = True; nt = l.node_tree; em = nt.nodes.get("Emission") or nt.nodes.new("ShaderNodeEmission"); bb = nt.nodes.new("ShaderNodeBlackbody"); bb.inputs[0].default_value = K; nt.links.new(bb.outputs[0], em.inputs[0])

# ═════ books: real bindings, cut from photographs of library shelves (book_photo.py) ═════
def books():
    S = json.load(open(TX + "shelf.json")); C_ = D.collections.new("books"); sc.collection.children.link(C_); runs = {}
    for s in S: runs.setdefault(s["run"], []).append(s)
    def spine(n, dye=None):
        g = G(n); uv = g("UVMap"); tc = g("TexCoord"); oi = g("ObjectInfo"); ob = g("VectorMath", {0: tc.outputs["Object"], 1: g("VectorMath", {0: oi.outputs["Location"], 1: (7.3, 3.1, 1.7)}, operation="MULTIPLY")}, operation="ADD").outputs[0]
        c = g("TexImage", {0: uv}, image=image(TX + "shelf_col.jpg"), interpolation="Cubic").outputs[0]; au = g("TexImage", {0: uv}, image=image(TX + "shelf_gold.jpg", True), interpolation="Cubic").outputs[0]; rl = g("TexImage", {0: uv}, image=image(TX + "shelf_rel.jpg", True), interpolation="Cubic").outputs[0]
        mix = lambda f, a, b, bl="MIX": [o for o in g("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=bl).outputs if o.type == "RGBA"][0]
        if dye: bw = g("RGBToBW", {0: c}).outputs[0]; c = mix(g.math("MULTIPLY", g.math("SUBTRACT", 1.0, au), .88), c, g("VectorMath", {0: (*dye,), "Scale": bw}, operation="SCALE").outputs[0])
        hand = g("TexNoise", {"Vector": ob, "Scale": 26, "Detail": 6, "Roughness": .6}).outputs[0]; c = mix(1.0, c, g("MapRange", {0: hand, 1: .3, 2: .7, 3: .84, 4: 1.12}).outputs[0], "MULTIPLY")
        gl = mix(.12, (1.0, .76, .30, 1), c); base = mix(au, c, gl)
        vor = g("TexVoronoi", {"Vector": ob, "Scale": 950}, feature="F1").outputs[0]; b0 = g("Bump", {"Strength": .22, "Distance": .00022, "Height": vor}); b1 = g("Bump", {"Strength": .45, "Distance": .00045, "Height": rl, "Normal": b0.outputs[0]})
        ro = g("MapRange", {0: hand, 1: .3, 2: .7, 3: .34, 4: .56}).outputs[0]; ro = g.math("SUBTRACT", ro, g.math("MULTIPLY", au, .20))
        g("OutputMaterial", {0: g("BsdfPrincipled", {"Base Color": base, "Metallic": g.math("MULTIPLY", au, .62), "Roughness": ro, "Specular IOR Level": .42, "Normal": b1})}); return g.m
    SPN = {None: spine("hy_spine"), "oxblood": spine("hy_spine_ox", (1.40, .46, .34)), "bottle": spine("hy_spine_gr", (.62, 1.06, .66)), "tobacco": spine("hy_spine_to", (1.55, .92, .52))}
    g = G("hy_board"); oc = g("ObjectInfo"); tc = g("TexCoord"); n = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 60, "Detail": 8}).outputs[0]; wv = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 1400, "Detail": 1}).outputs[0]
    col = g("HueSaturation", {"Color": oc.outputs["Color"], "Value": g("MapRange", {0: n, 1: .3, 2: .7, 3: .75, 4: 1.15}).outputs[0]}); p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .5, "Normal": g("Bump", {"Strength": .25, "Distance": .0003, "Height": wv})}); g("OutputMaterial", {0: p}); BO = g.m
    g = G("hy_pages"); tc = g("TexCoord"); oi = g("ObjectInfo"); sp = g("SeparateXYZ", {0: tc.outputs["Object"]}); w = g("TexNoise", {"W": g.math("MULTIPLY", sp.outputs[0], 2600), "Detail": 3}, noise_dimensions="1D").outputs[0]; st = g("TexNoise", {"Vector": tc.outputs["Object"], "Scale": 22, "Detail": 6}).outputs[0]
    col = g("Mix", {"Factor": g.math("MULTIPLY", st, oi.outputs["Random"]), "A": (.42, .33, .20, 1), "B": (.24, .16, .08, 1)}, data_type="RGBA"); col = [o for o in col.outputs if o.type == "RGBA"][0]; col = g("HueSaturation", {"Color": col, "Value": g("MapRange", {0: w, 1: .3, 2: .7, 3: .62, 4: 1.05}).outputs[0]})
    p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .85, "Normal": g("Bump", {"Strength": .5, "Distance": .0004, "Height": w})}); g("OutputMaterial", {0: p}); PG = g.m
    def book(s, dye):
        w, h = s["w"] / 1000, s["h"] / 1000; d = min(.172, h * .70); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); bul = min(.0105, w * .23); NX, NZ = 18, 120; u0, v0, u1, v1 = s["uv"]; rel = s["rows"]
        def box(x0, x1, y0, y1, z0, z1, mi):
            v = [bm.verts.new(q) for q in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): q = bm.faces.new([v[i] for i in f]); q.material_index = mi
        t = .0024; rows = []; hb = .0022                                                # the leather turns in over the head and the foot
        for j in range(-1, NZ + 2):
            fz = min(1, max(0, j / NZ)); r_ = []; q = fz * (len(rel) - 1); k = min(int(q), len(rel) - 2); band = (rel[k] * (1 - q + k) + rel[k + 1] * (q - k)) * .00085; end = min(fz, 1 - fz) * h; cap = -.0016 * math.exp(-(end / .0022) ** 2) * (1 if 0 <= j <= NZ else 0)
            for i in range(NX + 1):
                a = (i / NX - .5) * 2; th = a * 1.18; x = math.sin(th) / math.sin(1.18) * (w / 2) * .985; y = -bul * (math.cos(th) - math.cos(1.18)) / (1 - math.cos(1.18)) - band * (1 - a ** 6) - cap; y += .0013 * math.exp(-((abs(a) - .95) / .05) ** 2)
                z = fz * h
                if j in (-1, NZ + 1): y += .0035; z = .0012 if j < 0 else h - .0012
                r_.append(bm.verts.new((x, y, z)))
            rows.append(r_)
        for j in range(len(rows) - 1):
            for i in range(NX):
                f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])); f.smooth = True; f.material_index = 0; ja, jb = [min(NZ, max(0, q - 1)) for q in (j, j + 1)]
                for lp, (a, b) in zip(f.loops, ((i, ja), (i + 1, ja), (i + 1, jb), (i, jb))): lp[uvl].uv = (u0 + (u1 - u0) * a / NX, v0 + (v1 - v0) * b / NZ)
        box(-w / 2, -w / 2 + t, .0006, d, 0, h, 1); box(w / 2 - t, w / 2, .0006, d, 0, h, 1); box(-w / 2 + t, w / 2 - t, .0008, d - .004, .0032, h - .0038, 2)
        me = D.meshes.new(f"book {s['run']} {s['i']}"); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in (SPN[dye], BO, PG)]; o = D.objects.new(me.name, me); C_.objects.link(o); e = s["edge"]; e = e if not dye else [max(e) * q for q in {"oxblood": (.9, .25, .18), "bottle": (.30, .60, .34), "tobacco": (.9, .5, .26)}[dye]]; o.color = (*[c * .8 for c in e], 1); return o, w, h
    # half empty and lived with (owner, 15 Dec: "take some books out… a bit messy… I don't study that much"): short runs, a few leaning, a few lying down
    st, le, fl = "stand", "lean", "flat"; GAP = "gap"
    plan = [[(st, "r4 left", 6), (st, "r4 tall", 1), (le, "r4 wine", 1, 9), (GAP, .13), (fl, "year round", 3), (GAP, .17), (st, "lever", 2), (st, "temple", 2), (st, "r4 gilt", 1), (le, "r2 oval", 1, 14)],
            [(GAP, .02), (st, "thackeray green", 7), (le, "stars", 2, 11), (GAP, .24), (st, "alison gold", 9), (le, "alison gold", 1, 7), (GAP, .05), (fl, "r3 gilt", 2)],
            [(GAP, .10), (st, "calf", 10), (le, "calf", 2, 8), (GAP, .12), (fl, "works", 2, "r3 rust", 1), (GAP, .11), (st, "lytton", 3), (st, "lytton b", 2), (le, "lytton b", 1, 12)],
            [(st, "fielding", 8), (le, "fielding", 1, 10), (GAP, .30), (st, "waverley", 2), (st, "hood", 2), (st, "waverley b", 1), (le, "lever b", 2, 8)],
            [(GAP, .03), (st, "alison red", 7), (le, "r1 red", 1, 13), (GAP, .12), (fl, "r3 brown", 3), (GAP, .13), (st, "r2 wine", 1), (st, "r1 fr", 1), (st, "r2 tan", 1), (st, "r1 c", 1), (st, "r2 dark", 3), (le, "r1 gilt", 2, 10)]]
    x0, x1 = .0635, 1.4255; n = 0; used = {}
    def take(nm, k): a = used.get(nm, 0); used[nm] = a + k; return [runs[nm][q % len(runs[nm])] for q in range(a, a + k)]
    for z, row in zip((.686, .966, 1.246, 1.526, 1.806), plan):
        x = x0 + .001; line = -.196
        for it in row:
            if it[0] == GAP: x += it[1] * rnd.uniform(.9, 1.1); continue
            if it[0] == st:
                line = -.196 + rnd.uniform(-.012, .006)
                for s in take(it[1], it[2]):
                    o, w, h = book(s, None); ph = math.radians(rnd.gauss(0, .22)); pulled = -rnd.uniform(.010, .026) if rnd.random() < .10 else 0; o.location = (x + w / 2, line + rnd.gauss(0, .0034) + pulled, z + .0002 + w / 2 * abs(math.sin(ph))); o.rotation_euler = (0, ph, rnd.gauss(0, .013)); x += w + abs(rnd.gauss(0, .0009)) + .0002 + h * abs(math.sin(ph)) * .5; n += 1
            elif it[0] == le:
                a = math.radians(it[3] * rnd.uniform(.9, 1.1)); first = True
                for s in take(it[1], it[2]):
                    o, w, h = book(s, None); a2 = a * rnd.uniform(1.0, 1.06) if not first else a; px = x + h * math.sin(a) if first else px + pw / math.cos(a) + .001 + h * (math.sin(a2) - math.sin(a)); o.location = (px + w / 2 * math.cos(a2), line + rnd.gauss(0, .006), z + .0003 + w / 2 * math.sin(a2)); o.rotation_euler = (0, -a2, rnd.gauss(0, .02)); pw = w; first = False; x_end = px + w * math.cos(a2); n += 1
                x = x_end + .003
            else:
                up = z + .0003; wide = 0; pile = [s for q in range(1, len(it), 2) for s in take(it[q], it[q + 1])]; pile.sort(key=lambda s: -s["h"])
                for s in pile: o, w, h = book(s, None); o.location = (x + rnd.uniform(0, .012), line + rnd.uniform(-.012, .008), up + w / 2); o.rotation_euler = (0, math.pi / 2, rnd.gauss(0, .035)); up += w + .0006; wide = max(wide, h); n += 1
                x += wide + .012
        print("shelf", z, "left over", round((x1 - x) * 1000), "mm", flush=True)
    drop("book0_", "book1_", "book2_"); up = .7502                              # the three on the desk were plain blocks: real ones, spines to the chair
    for s, yaw, dx in zip(take("r2 big", 1) + take("r4 gilt", 1) + take("r3 fine", 1), (-84, -97, -89), (0, .008, .016)): o, w, h = book(s, None); o.location = (3.085 + dx, -1.86, up + w / 2); o.rotation_euler = (0, math.pi / 2, math.radians(yaw)); up += w + .0008; n += 1
    print("books", n, flush=True)

def rewood():
    """every other piece in the same veneer: desk, doors, wardrobes, partition column"""
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("sw "): continue
        for i, sl in enumerate(o.material_slots):
            if sl.material and sl.material.name in ("dark_diva_crown", "teak_desk"):
                if not o.data.uv_layers.get("UVMap") or not o.get("hy"):
                    if o.data.users > 1: o.data = o.data.copy()
                    M_ = o.matrix_world.to_3x3(); uv_grain(o.data, "auto", zlib.crc32(o.name.encode()) % 9973); o["hy"] = 1
                sl.material = DIVA if sl.material.name == "dark_diva_crown" else DIVA_DESK
use("vetra.py"); print("blocks", replace_partition(sc), flush=True); study_wall(); books(); rewood(); use("chair.py"); chair(); use("curtain.py"); use("bedroom.py"); bed_wall(); bedding(); use("mirror.py"); mirror(); use("kohler.py"); door_over(); use("vanity.py"); vanity(); vmirrors(); use("sidetable.py"); side_tables()
if os.path.exists(HY + "light.py"): use("light.py")
bath_light()
out = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=False); print("SAVED", out, len(sc.objects))
