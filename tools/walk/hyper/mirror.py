# The dressing mirror (owner, 15 Dec): one standing mirror in three leaves. The middle is a true round arch, as curved as the wings, and stands
# clearly taller than they do; the wings are tallest at their outer edge and fall in a curve to the hinge. No carving, no crown ("get rid of that
# weird moulding design"). "Black thin frames": the moulding is 18 mm across, ebonised, satin. It stands where the old one stood, the same width.
MR = dict(a=.3375, w=.274, foot=.022, top=2.800, wing=2.620, fall=.227, fold=45., back=8.515, cy=-4.3565, face=.018, deep=.026)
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
def mirror():
    drop("mirror_"); a, w, z0, top, wt = MR["a"], MR["w"], MR["foot"], MR["top"], MR["wing"]; wood, glass = black_satin(), silvered(); sp = wt - MR["fall"]
    mid = [(-a, z0), (a, z0)] + [(a * math.cos(t), top - a + a * math.sin(t)) for t in np.linspace(0, math.pi, 260)]
    P0 = lambda s, z, d: (MR["back"] - d, MR["cy"] - s, z); leaf_frame("mid", mid, P0, wood, glass)
    f = math.radians(MR["fold"]); wing = [(0, z0), (w, z0), (w, wt)] + [(w - w * math.sin(t), sp + (wt - sp) * math.cos(t)) for t in np.linspace(0, math.pi / 2, 90)[1:]]
    feet = []; hinge = bmesh.new()
    for g in (1, -1):
        def PW(s, z, d, g=g): o = a + .0015 + s * math.cos(f) + (MR["deep"] - d) * math.sin(f); t = MR["deep"] + s * math.sin(f) - (MR["deep"] - d) * math.cos(f); return (MR["back"] - t, MR["cy"] - g * o, z)      # the wing turns on the front edge of the middle's frame
        leaf_frame("wing" + "LR"[g > 0], wing, PW, wood, glass); feet += [P0(g * (a - .02), 0, .013), PW(.02, 0, .013), PW(w - .016, 0, .013)]
        for z in (.36, 1.24, 2.12): bmesh.ops.create_cone(hinge, cap_ends=True, segments=20, radius1=.0038, radius2=.0038, depth=.062, matrix=Matrix.Translation((MR["back"] - MR["deep"] - .0016, MR["cy"] - g * (a + .0008), z))); [bmesh.ops.create_uvsphere(hinge, u_segments=14, v_segments=8, radius=.0046, matrix=Matrix.Translation((MR["back"] - MR["deep"] - .0016, MR["cy"] - g * (a + .0008), z + q))) for q in (-.033, .033)]
    mesh_of("mirror_hinges", hinge, wood); bm = bmesh.new()
    for p in feet:
        for rr, z1, z2 in ((.0085, .0, .004), (.0115, .004, .013), (.0080, .013, z0 + .002)): bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=rr, radius2=rr * 1.06, depth=z2 - z1, matrix=Matrix.Translation((p[0], p[1], (z1 + z2) / 2)))
    mesh_of("mirror_feet", bm, wood); print("mirror: middle", top, "wings", wt, flush=True)
