# The bed wall (owner, 15 Dec, four photographs of one bedroom): the pale niche behind the bed stands taller, in the photographs' proportion: four
# rows of nearly square parchment panels from the skirting up, and a plain band of wood above. Its face is the new veneer, OCBE-790 (wood_bed.py),
# in the room's own red and satin. Everything is measured as in bedwall.py: u along the wall from the dressing corner, v out from it, in mm.
NICHE_H = float(os.environ.get("NICHE", 2286))                                        # 7 ft 6 in; it was 6 ft 6 in
def bed_wall(NH=NICHE_H, rows=4):
    xR, LB, W, TOP = 4547., 5766., 4724., 2768.; EDGE, DEEP, U0, U1, CA, CF, SK, PL = 51., 381., 787., 3632., 152., 25., 102., 20.; CW = CA + CF
    plaster, veined, dark = (D.objects[n].data.materials[0] for n in ("bw_niche_returns", "bw_panel00", "bw_panel_bed")); C_ = D.objects["bw_face"].users_collection[0]; drop("bw_face", "bw_niche_returns", "bw_panel")
    P = lambda u, v, z: ((xR - u) / 1000, -(LB - v) / 1000, z / 1000)
    def prof(d): q = (CW - d) / CA; return DEEP if d <= CF else EDGE if d >= CW else DEEP - (DEEP - EDGE) * math.sqrt(max(0., 1 - q * q))
    side = lambda u: U0 - u if u < U0 else u - U1 if u > U1 else 0.; over = lambda z: max(0., z - NH); steps = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
    cove = lambda e, s: [e, e + s * CF] + [e + s * (CF + CA * (1 - math.cos(math.pi / 2 * i / 28))) for i in range(1, 29)]
    ds = np.linspace(0, CW, 900); pv = np.array([prof(d) for d in ds]); al = np.r_[0, np.cumsum(np.hypot(np.diff(ds), np.diff(pv)))]; arc = lambda d: float(al[-1] - np.interp(d, ds, al)) if d < CW else 0.      # how far the sheet has run round the cove
    us = sorted(set(steps(0, U0 - CW, 8) + cove(U0, -1) + steps(U0, U1, 24) + cove(U1, 1) + steps(U1 + CW, W, 8))); zs = sorted(set(steps(0, NH, 20) + cove(NH, 1) + steps(NH + CW, TOP, 4)))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); g = [[bm.verts.new(P(u, prof(max(side(u), over(z))), z)) for u in us] for z in zs]
    for j in range(len(zs) - 1):
        for i in range(len(us) - 1):
            uc, zc = (us[i] + us[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if U0 < uc < U1 and zc < NH: continue
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])); a, b = side(uc), over(zc); d = max(a, b); f.smooth = d < CW; mid = (U0 + U1) / 2
            for lp, (u, z) in zip(f.loops, ((us[i], zs[j]), (us[i + 1], zs[j]), (us[i + 1], zs[j + 1]), (us[i], zs[j + 1]))):      # flat face as it lies; each cove is its own sheet, mitred at the corners
                U, V_ = mid - u, z
                if d < CW and a >= b: e = min(CW, side(u) if a > 0 else 0); U = (mid - (U0 - CW) - arc(e)) if u < mid else (mid - (U1 + CW) + arc(e))
                elif d < CW: V_ = NH + CW - arc(min(CW, over(z)))
                lp[uvl].uv = (U / 1000, V_ / 1000)
    bm.normal_update(); me = D.meshes.new("bw_face"); bm.to_mesh(me); bm.free(); o = D.objects.new("bw_face", me); C_.objects.link(o); me.materials.append(diva("hy_bedveneer", .37, 1.0, "bedv", (1.696, 3.084), .80))
    n = np.array([p.normal.y for p in me.polygons]); assert n.mean() > 0, "the wall faces the bed"
    bm = bmesh.new()
    def quad(pts, want):
        f = bm.faces.new([bm.verts.new(P(*p)) for p in pts]); f.normal_update()
        if f.normal.dot(Vector(want)) < 0: f.normal_flip()
    quad(((U0, 0, 0), (U0, DEEP, 0), (U0, DEEP, NH), (U0, 0, NH)), (-1, 0, 0)); quad(((U1, 0, 0), (U1, DEEP, 0), (U1, DEEP, NH), (U1, 0, NH)), (1, 0, 0)); quad(((U0, 0, NH), (U1, 0, NH), (U1, DEEP, NH), (U0, DEEP, NH)), (0, 0, -1))
    me = D.meshes.new("bw_niche_returns"); bm.to_mesh(me); bm.free(); me.materials.append(plaster); C_.objects.link(D.objects.new("bw_niche_returns", me))
    pw, ph, G_ = (U1 - U0) / 5, (NH - SK) / rows, 3.
    def slab(nm, a, b, m, bev=0):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); p, q = P(*a), P(*b)
        for v in bm.verts: v.co = [(p[k] + q[k]) / 2 + v.co[k] * abs(q[k] - p[k]) for k in range(3)]
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect="EDGES")
        me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m); C_.objects.link(D.objects.new(nm, me))
    for i in range(5):
        for j in range(rows): slab(f"bw_panel{i}{j}", (U0 + i * pw + G_ / 2, 1, SK + j * ph + G_ / 2), (U0 + (i + 1) * pw - G_ / 2, PL, SK + (j + 1) * ph - G_ / 2), veined, .0015)
    slab("bw_panel_bed", (U0, 0, SK), (U1, 1, NH), dark); print("niche", NH, "mm high,", rows, "rows of", round(pw), "x", round(ph), flush=True)

# ═════ the bedding: cloth settled on this bed by bed_sim.py, given its thickness, its seams and a real weave ═════
def cotton(name, colour, soft=.22, hem=None, crisp=1.8):
    """percale, from the scan of a real poplin: dull, a little fuzz at the edges, and some light coming through"""
    g = G(name); uv = g("UVMap"); PP = TX + "../ph4k/stretch_poplin/stretch_poplin_"; mp = g("Mapping", {0: uv, 3: (3.2, 3.2, 1)}); T_ = lambda f, d=True: g("TexImage", {0: mp}, image=image(PP + f + "_4k.jpg", d), interpolation="Cubic").outputs[0]
    weave = g("RGBToBW", {0: T_("diff", False)}); v = g("MapRange", {0: weave, 1: .25, 2: .75, 3: .93, 4: 1.05}).outputs[0]; blot = g("TexNoise", {"Vector": uv, "Scale": 3.5, "Detail": 3}).outputs[0]; v = g.math("MULTIPLY", v, g("MapRange", {0: blot, 1: .3, 2: .7, 3: .975, 4: 1.015}).outputs[0]); col = g("VectorMath", {0: colour, "Scale": v}, operation="SCALE").outputs[0]
    n = g("NormalMap", {"Strength": .55, "Color": T_("nor_gl")}); q = g("Mapping", {0: uv, 2: (0, 0, .35), 3: (1.02, 1.02, 1)}); crush = g("TexImage", {0: q}, image=image(TX + "cotton_crumple.png", True), extension="MIRROR", interpolation="Cubic").outputs[0]; h = g.math("MULTIPLY", crush, .006 * crisp)      # the fine crumple of cotton that has been handled, in its real height (bed_sim.py crumple)
    if hem:                                                                      # a turned hem: double thickness, and the row of stitches that holds it
        y = g("SeparateXYZ", {0: uv}).outputs[1]; x = g("SeparateXYZ", {0: uv}).outputs[0]; d = g.math("ABSOLUTE", g.math("SUBTRACT", y, hem)); dip = g("MapRange", {0: d, 1: 0, 2: .0022, 3: -.0011, 4: 0}, interpolation_type="SMOOTHSTEP").outputs[0]; st = g.math("ADD", .65, g.math("MULTIPLY", .35, g.math("SINE", g.math("MULTIPLY", x, 2 * math.pi / .0032)))); h = g.math("ADD", h, g.math("ADD", g.math("MULTIPLY", dip, st), g("MapRange", {0: y, 1: hem - .0008, 2: hem + .0008, 3: 0, 4: .0007}).outputs[0]))
    nn = g("Bump", {"Strength": 1.0, "Distance": 1.0, "Height": h, "Normal": n}); p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .86, "Diffuse Roughness": .55, "Specular IOR Level": .28, "Sheen Weight": soft, "Sheen Roughness": .45, "Sheen Tint": (1, .98, .95, 1), "Normal": nn}); t = g("BsdfTranslucent", {"Color": col, "Normal": nn}); g("OutputMaterial", {0: g("MixShader", {0: .05, 1: p, 2: t})}); return g.m
def suede(name="hy_suede"):
    """taupe suede, the same colour: the nap lies this way and that where a hand has passed, and the edge of every fold goes pale"""
    g = G(name); uv = g("UVMap"); PP = TX + "../ph/scuba_suede_"; mp = g("Mapping", {0: uv, 3: (2.6, 2.6, 1)}); T_ = lambda f, d=True: g("TexImage", {0: mp}, image=image(PP + f + "_2k.jpg", d), interpolation="Cubic").outputs[0]
    hand = g("TexNoise", {"Vector": g("Mapping", {0: uv, 3: (1, 1.8, 1)}), "Scale": 7, "Detail": 4, "Roughness": .55, "Distortion": .6}).outputs[0]; nap = g("MapRange", {0: hand, 1: .30, 2: .70, 3: .965, 4: 1.03}, interpolation_type="SMOOTHERSTEP").outputs[0]; w = g("RGBToBW", {0: T_("diff", False)}); fib = g("TexNoise", {"Vector": uv, "Scale": 900, "Detail": 3}).outputs[0]
    v = g.math("MULTIPLY", nap, g.math("MULTIPLY", g("MapRange", {0: w, 1: .1, 2: .7, 3: .90, 4: 1.08}).outputs[0], g("MapRange", {0: fib, 1: .3, 2: .7, 3: .90, 4: 1.08}).outputs[0])); col = g("VectorMath", {0: (.360, .282, .220), "Scale": v}, operation="SCALE").outputs[0]
    n = g("NormalMap", {"Strength": .5, "Color": T_("nor_gl")}); nn = g("Bump", {"Strength": .35, "Distance": .0006, "Height": fib, "Normal": n}); p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .95, "Diffuse Roughness": .8, "Specular IOR Level": .12, "Sheen Weight": .55, "Sheen Roughness": .38, "Sheen Tint": (.86, .74, .62, 1), "Normal": nn}); g("OutputMaterial", {0: p}); return g.m
def sewn(name, P, UV, F_, m, thick=0., sub=1):
    """points, their place on the flat cloth, and faces → a smooth piece of bedding"""
    me = D.meshes.new(name); me.from_pydata(P.tolist(), [], F_.tolist()); lay = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); lay.data.foreach_set("uv", UV[li].astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(m); me.update(); o = D.objects.new(name, me); sc.collection.objects.link(o)
    if thick: q = o.modifiers.new("thick", "SOLIDIFY"); q.thickness = thick; q.offset = 1
    if sub: q = o.modifiers.new("sub", "SUBSURF"); q.levels = q.render_levels = sub
    return o
def quads(I): return np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
def rim(I): return np.concatenate([I[0, :], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]])
def made_pillow(name, f, m):
    d = np.load(TX + f"bed_{f}.npz"); A, B, fl = d["A"], d["B"], int(d["fl"]); nv, nu = A.shape[:2]; bv, bu = B.shape[:2]; IA = np.arange(nv * nu).reshape(nv, nu); P = [A.reshape(-1, 3)]; UV = [d["uvA"].reshape(-1, 2)]; n = nv * nu; IB = np.empty((bv, bu), int); IB[:] = IA[fl:fl + bv, fl:fl + bu]; k = (bv - 2) * (bu - 2); IB[1:-1, 1:-1] = np.arange(n, n + k).reshape(bv - 2, bu - 2); n += k; P.append(B[1:-1, 1:-1].reshape(-1, 3)); UV.append(d["uvB"][1:-1, 1:-1].reshape(-1, 2) + .37); F_ = [quads(IA), quads(IB)[:, ::-1]]
    if fl:                                                                       # the flange is two layers sewn at the rim: give it its back
        du = np.gradient(A, axis=1); dv = np.gradient(A, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True); m_ = np.ones((nv, nu), bool); m_[fl:fl + bv, fl:fl + bu] = False; IC = IA.copy(); IC[m_] = np.arange(n, n + m_.sum()); P.append((A - N * .0026)[m_]); UV.append(d["uvA"][m_] + .71); q = quads(IC); keep = np.ones((nv - 1, nu - 1), bool); keep[fl:fl + bv - 1, fl:fl + bu - 1] = False; F_.append(q[keep.ravel()][:, ::-1]); a, c = rim(IA), rim(IC); F_.append(np.stack([a, c, np.roll(c, -1), np.roll(a, -1)], -1))
    P = np.concatenate(P); F_ = np.concatenate(F_); t = P[F_[0]]; nrm = np.cross(t[1] - t[0], t[2] - t[1])
    if nrm[1] < 0: F_ = F_[:, ::-1]
    return sewn(name, P, np.concatenate(UV), F_, m)
def bedding():
    drop("duvet", "sheet_fold", "throw", "pillow_euro", "pillow_std", "cushion_lumbar"); ivory, white, taupe = cotton("hy_cotton_ivory", (.83, .785, .700)), cotton("hy_cotton_white", (.885, .875, .850), hem=.405), suede()
    for n, f, m in (("pillow_euro0", "euro0", ivory), ("pillow_euro1", "euro1", ivory), ("pillow_std0", "std0", white), ("pillow_std1", "std1", white), ("cushion_lumbar", "lumbar", taupe)):
        if os.path.exists(TX + f"bed_{f}.npz"): made_pillow(n, f, cotton("hy_cotton_case", (.885, .875, .850)) if f == "std0" else D.materials["hy_cotton_case"] if f == "std1" else m)
    d = np.load(TX + "bed_duvet.npz"); P, U = d["P"], d["under"]; nv, nu = P.shape[:2]; I = np.arange(nv * nu).reshape(nv, nu); J = I + nv * nu; a, c = rim(I), rim(J); sewn("duvet", np.concatenate([P.reshape(-1, 3), U.reshape(-1, 3)]), np.concatenate([d["uv"].reshape(-1, 2)] * 2), np.concatenate([quads(I), quads(J)[:, ::-1], np.stack([a, c, np.roll(c, -1), np.roll(a, -1)], -1)]), ivory)
    for n, f, m, t in (("sheet_fold", "sheet", white, .0009), ("throw", "throw", taupe, .0026)):
        if os.path.exists(TX + f"bed_{f}.npz"): d = np.load(TX + f"bed_{f}.npz"); nv, nu = d["P"].shape[:2]; sewn(n, d["P"].reshape(-1, 3), d["uv"].reshape(-1, 2), quads(np.arange(nv * nu).reshape(nv, nu)), m, t)
    print("bedding", sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name.startswith(("duvet", "sheet_fold", "throw", "pillow_", "cushion_l"))), "faces", flush=True)
