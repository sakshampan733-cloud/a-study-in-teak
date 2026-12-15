# The dressing mirror (owner, 15 Dec, with a photograph): one standing mirror in three leaves. The middle has a curved head that runs parallel to
# the vault above it and wears a carved crown; the wings are tallest at their outer edge and fall in a curve to the hinge. "Black thin frames":
# the moulding is 18 mm across (it was a plain slab of glass), ebonised, satin. It stands where the old one stood and is the same width.
MR = dict(a=.3375, w=.274, foot=.022, top=2.620, r=.220, vault=1.162, fold=45., back=8.515, cy=-4.3565, face=.018, deep=.026)
def arch_at(l, d=0.):
    """a point on the middle's head, l metres along the curve from the crown, d above it, and the way the curve runs there"""
    a, r, Rv = MR["a"], MR["r"], MR["vault"]; h0 = math.sqrt((Rv - r) ** 2 - (a - r) ** 2); k = math.asin((a - r) / (Rv - r)); sg = 1 if l >= 0 else -1; l = abs(l); top = MR["top"]
    if l <= Rv * k: t = l / Rv; p = (Rv * math.sin(t), top - Rv + Rv * math.cos(t))
    else: t = k + (l - Rv * k) / r; p = (a - r + r * math.sin(t), top - Rv + h0 + r * math.cos(t))
    return Vector((sg * (p[0] + d * math.sin(t)), p[1] + d * math.cos(t))), sg * t
def black_satin():
    g = G("hy_ebony"); oc = g("TexCoord").outputs["Object"]; n1 = g("TexNoise", {"Vector": g("Mapping", {0: oc, 3: (90, 90, 9)}), "Scale": 6, "Detail": 4}).outputs[0]; n2 = g("TexNoise", {"Vector": oc, "Scale": 11, "Detail": 2}).outputs[0]      # ebonised wood: the grain only just there, under a hand-rubbed satin polish
    b = g("Bump", {"Strength": .35, "Distance": .0002, "Height": n1, "Normal": g("Bevel", {"Radius": .0006}, samples=4).outputs[0]}); ro = g("MapRange", {0: n2, 1: .3, 2: .7, 3: .27, 4: .36}).outputs[0]
    p = g("BsdfPrincipled", {"Base Color": (.0085, .0075, .0072, 1), "Roughness": ro, "IOR": 1.5, "Normal": b, "Coat Weight": .25, "Coat Roughness": .22}); g("OutputMaterial", {0: p}); return g.m
def silvered():
    g = G("hy_silvered"); p = g("BsdfPrincipled", {"Base Color": (.905, .925, .915, 1), "Metallic": 1.0, "Roughness": .004}); g("OutputMaterial", {0: p}); return g.m
def mesh_of(nm, bm, m, smooth=38):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new(nm, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth)); return o
def ccw(P): return P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]
def inset(P, d):
    """the outline moved in by d, corners mitred"""
    out = []; n = len(P)
    for i in range(n):
        p, q, r = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); e, f = (q - p).normalized(), (r - q).normalized(); m, k = Vector((-e.y, e.x)), Vector((-f.y, f.x)); b = (m + k).normalized(); out.append(tuple(q + b * d / max(.3, b.dot(k))))
    return out
def leaf_frame(nm, P, place, wood, glass):
    """one leaf: the thin moulding round the outline, and bevelled glass inside it. place(s, z, depth) → world; depth 0 = back, + = towards you"""
    P = ccw(P); F, T = MR["face"], MR["deep"]
    prof = [(F, .004), (0, .0), (0, T - .0065)] + [(.0052 - .0052 * math.cos(math.pi * i / 10), T - .0065 + .0065 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(.0104, T - .0068), (.0112, T - .0078), (.0122, T - .0074), (.0150, T - .0090), (.0168, T - .0104), (F, T - .0120)]      # a bead on the outer edge, a quirk, and a soft slope to the glass
    bm = bmesh.new(); rings = [[bm.verts.new(place(s, z, d)) for s, z in inset(P, i)] for i, d in prof]; n = len(P)
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    mesh_of("mirror_" + nm + "_frame", bm, wood)
    bm = bmesh.new(); e, g_ = inset(P, F - .003), inset(P, F + .0145); A = [bm.verts.new(place(s, z, T - .0150)) for s, z in e]; B = [bm.verts.new(place(s, z, T - .0132)) for s, z in g_]      # the bevel: 16 mm wide, ground back 1.8 mm
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(B); o = mesh_of("mirror_" + nm + "_glass", bm, glass, 1)
    for p in o.data.polygons: p.use_smooth = False
def spline(P, n):
    """a smooth line through the points (centripetal), n samples evenly along it"""
    P = [Vector(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; t0 = 0; t1 = t0 + max(1e-6, (b - a).length) ** .5; t2 = t1 + max(1e-6, (c - b).length) ** .5; t3 = t2 + max(1e-6, (d - c).length) ** .5
        for k in range(24):
            t = t1 + (t2 - t1) * k / 24; A1 = a * ((t1 - t) / (t1 - t0)) + b * ((t - t0) / (t1 - t0)); A2 = b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1)); A3 = c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2)); B1 = A1 * ((t2 - t) / (t2 - t0)) + A2 * ((t - t0) / (t2 - t0)); B2 = A2 * ((t3 - t) / (t3 - t1)) + A3 * ((t - t1) / (t3 - t1)); out.append(B1 * ((t2 - t) / (t2 - t1)) + B2 * ((t - t1) / (t2 - t1)))
    out.append(P[-2]); X = np.array([tuple(p) for p in out]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; q = np.linspace(0, L[-1], n); return np.stack([np.interp(q, L, X[:, i]) for i in range(X.shape[1])], 1), L[-1]
def crown(bm, place):
    """the carving over the middle leaf: a palmette between two pairs of scrolls that ride the curve, and a leaf running out along each shoulder.
    Drawn in millimetres along the curve and above it, so it bends with the head; every stroke is a carved stem or leaf with its own section."""
    mm = .001
    def stroke(pts, wid, hgt, lift, leaf, flip, n=44, curl=0., lobes=0):
        X, L = spline(pts, n); t = np.linspace(0, 1, n); W = np.interp(t, *zip(*wid)); H = np.interp(t, *zip(*hgt)); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); K = 13; vs = np.linspace(-1, 1, K); rows = []
        W = W * (1.42 if leaf else 1.30)
        if lobes: W = W * (.74 + .34 * np.abs(np.sin(np.pi * (lobes * t + .18))) ** .6)
        for i in range(n):
            row = []
            for side in (1, -1):
                for v in (vs if side == 1 else vs[::-1][1:-1]):
                    x, y = X[i] + N[i] * v * W[i]; e = math.sqrt(max(0, 1 - v * v))
                    if side == 1: z = H[i] * ((.35 + .65 * (1 - abs(v) ** 2.4) - .52 * math.exp(-(v / .20) ** 2) + .10 * abs(v)) if leaf else (e ** .7 - .42 * math.exp(-(v / .42) ** 2) * e)) + curl * t[i] ** 3
                    else: z = -2.5 * e + curl * t[i] ** 3
                    p, _ = arch_at((-x if flip else x) * mm, y * mm); row.append(bm.verts.new(place(p.x, p.y, (lift + z) * mm)))
            rows.append(row)
        m = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for j in range(m): bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
        for r in (rows[0], rows[-1]): bm.faces.new(r)
    def ball(x, y, r, lift, flip, sy=1.):
        p, _ = arch_at((-x if flip else x) * mm, y * mm); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r * mm, matrix=Matrix.Translation(place(p.x, p.y, lift * mm)) @ Matrix.Diagonal((.75, 1, sy, 1)))
    for f in (False, True):
        # the first scroll, rising from the middle and turning over
        stroke([(9, 6), (20, 34), (43, 60), (73, 67), (98, 53), (103, 31), (89, 16), (71, 19), (65, 35), (75, 45), (84, 39)], [(0, 3), (.25, 6.4), (.5, 6.2), (.8, 4.2), (1, 3.2)], [(0, 6), (.3, 10), (1, 8)], 9, False, f, 110); ball(83, 37, 7.2, 17, f)
        # the second, the other way up, lying along the curve
        stroke([(88, 8), (112, 15), (140, 33), (172, 41), (199, 31), (206, 14), (194, 3), (178, 6), (174, 18), (183, 25), (190, 20)], [(0, 2.5), (.25, 5.8), (.5, 5.6), (.8, 3.8), (1, 3)], [(0, 5), (.3, 9), (1, 7)], 8, False, f, 100); ball(189, 18.5, 6.4, 15, f)
        # leaves thrown off the backs of the scrolls
        stroke([(34, 52), (50, 74), (72, 88), (92, 86)], [(0, 3), (.45, 8.5), (.8, 5.5), (1, .6)], [(0, 6), (.5, 7), (1, 3)], 8, True, f, 40, 7, 3); stroke([(70, 66), (90, 74), (110, 70), (122, 56)], [(0, 3), (.45, 7), (.8, 4.4), (1, .6)], [(0, 6), (.5, 6), (1, 3)], 7, True, f, 36, 6, 3)
        stroke([(104, 30), (116, 44), (134, 54), (152, 52)], [(0, 2.5), (.45, 6.6), (.8, 4.2), (1, .6)], [(0, 5), (.5, 6), (1, 3)], 7, True, f, 34, 6, 3); stroke([(158, 40), (176, 54), (198, 56), (214, 46)], [(0, 2.5), (.45, 6.8), (.8, 4.2), (1, .6)], [(0, 5), (.5, 6), (1, 3)], 7, True, f, 34, 6, 3)
        stroke([(98, 14), (112, 7), (130, 3), (148, 5), (166, 1)], [(0, 2), (.4, 5.6), (1, .8)], [(0, 4), (.5, 5), (1, 2)], 7, True, f, 34, 2, 3); stroke([(10, 10), (26, 18), (46, 17), (66, 1)], [(0, 3), (.4, 6.5), (1, 1)], [(0, 5), (.5, 6), (1, 2)], 7, True, f, 30, 2, 2)
        # the long leaf down the shoulder
        stroke([(196, 5), (222, 17), (252, 19), (284, 11), (318, 1)], [(0, 3), (.3, 8.5), (.65, 6), (1, .5)], [(0, 6), (.4, 7), (1, 2)], 7, True, f, 60, 1, 5); stroke([(212, 20), (228, 33), (246, 35), (262, 28)], [(0, 2), (.45, 5), (1, .5)], [(0, 4), (.5, 5), (1, 2)], 7, True, f, 30, 5, 2); stroke([(250, 20), (266, 28), (283, 26), (296, 18)], [(0, 2), (.45, 4.2), (1, .5)], [(0, 4), (.5, 4), (1, 2)], 7, True, f, 28, 4, 2)
        # the palmette's outer leaves
        stroke([(4, 34), (17, 74), (33, 104), (54, 117), (68, 108)], [(0, 4), (.45, 9.5), (.8, 6.5), (1, 1)], [(0, 8), (.5, 9), (1, 4)], 10, True, f, 50, 9, 3); stroke([(4, 30), (22, 58), (40, 76), (58, 80)], [(0, 4), (.5, 7.5), (1, 1)], [(0, 8), (.5, 8), (1, 4)], 12, True, f, 40, 6, 2)
        stroke([(3, 42), (9, 88), (18, 124), (33, 143), (45, 137)], [(0, 4), (.5, 8.8), (.8, 6), (1, 1)], [(0, 8), (.5, 9), (1, 4)], 11, True, f, 50, 10, 3)
    stroke([(0, 30), (0, 80), (0, 125), (0, 168)], [(0, 5), (.5, 11.5), (.78, 9), (1, .8)], [(0, 8), (.5, 11), (1, 4)], 13, True, False, 60, 8, 3)
    stroke([(0, 22), (0, 4), (0, -14), (0, -33)], [(0, 5), (.35, 9.5), (.7, 6.5), (1, .6)], [(0, 6), (.5, 6), (1, 2.5)], 24, True, False, 40, -1, 2)      # the small leaf that laps over the frame
    ball(0, 27, 12, 23, False, 1.3)
    for k in range(12): q = math.tau * k / 12; ball(15.6 * math.cos(q), 27 + 19 * math.sin(q), 2.9, 23, False)
def mirror():
    drop("mirror_"); a, w, z0, top, r = MR["a"], MR["w"], MR["foot"], MR["top"], MR["r"]; wood, glass = black_satin(), silvered(); half = [arch_at(.0025 * i)[0] for i in range(400) if arch_at(.0025 * i)[1] < math.pi / 2]; zs = half[-1].y - (a - half[-1].x) ** .5 * 0
    sp = top - MR["vault"] + math.sqrt((MR["vault"] - r) ** 2 - (a - r) ** 2); mid = [(-a, z0), (a, z0), (a, sp)] + [(p.x, p.y) for p in half[::-1]] + [(-p.x, p.y) for p in half[1:]] + [(-a, sp)]
    P0 = lambda s, z, d: (MR["back"] - d, MR["cy"] - s, z); leaf_frame("mid", mid, P0, wood, glass)
    f = math.radians(MR["fold"]); wing = [(0, z0), (w, z0), (w, top)] + [(w - w * math.sin(t), sp + (top - sp) * math.cos(t)) for t in np.linspace(0, math.pi / 2, 90)[1:]]
    feet = []; hinge = bmesh.new()
    for g in (1, -1):
        def PW(s, z, d, g=g): o = a + .0015 + s * math.cos(f) + (MR["deep"] - d) * math.sin(f); t = MR["deep"] + s * math.sin(f) - (MR["deep"] - d) * math.cos(f); return (MR["back"] - t, MR["cy"] - g * o, z)      # the wing turns on the front edge of the middle's frame
        leaf_frame("wing" + "LR"[g > 0], wing, PW, wood, glass); feet += [P0(g * (a - .02), 0, .013), PW(.02, 0, .013), PW(w - .016, 0, .013)]
        for z in (.36, 1.24, 2.12): bmesh.ops.create_cone(hinge, cap_ends=True, segments=20, radius1=.0038, radius2=.0038, depth=.062, matrix=Matrix.Translation((MR["back"] - MR["deep"] - .0016, MR["cy"] - g * (a + .0008), z))); [bmesh.ops.create_uvsphere(hinge, u_segments=14, v_segments=8, radius=.0046, matrix=Matrix.Translation((MR["back"] - MR["deep"] - .0016, MR["cy"] - g * (a + .0008), z + q))) for q in (-.033, .033)]
    mesh_of("mirror_hinges", hinge, wood); bm = bmesh.new()
    for p in feet:
        for rr, z1, z2 in ((.0085, .0, .004), (.0115, .004, .013), (.0080, .013, z0 + .002)): bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=rr, radius2=rr * 1.06, depth=z2 - z1, matrix=Matrix.Translation((p[0], p[1], (z1 + z2) / 2)))
    mesh_of("mirror_feet", bm, wood); bm = bmesh.new(); crown(bm, P0); o = mesh_of("mirror_crown", bm, wood, 50); z = [v.co.z for v in o.data.vertices]; print("mirror: middle", round(top, 3), "wings", round(top, 3), "crown to", round(max(z), 3), "faces", len(o.data.polygons), flush=True)
