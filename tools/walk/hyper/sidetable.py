# The side tables (owner, 15 Dec: "We already have the photo of the side table. Just make it more true to that photo."). Everything is read off
# assets/refs/side-table-ref-cabriole-owner.jpg: a shaped top with an ear at each corner and a moulding in two steps; burl all round the apron, the
# drawer its whole front, a small dark bead along its foot; at each corner, turned out on the diagonal, a carved scroll that rolls over under the
# top, hollows, and rolls again with a round boss at either end; legs that start from two little curls, flat at the sides and reeded down the front,
# swell at the knee, draw in to the ankle and kick out to a pointed toe on a small foot. Size as AST-DR-049: 16 × 14 in, 24 in high, for the bed.
# The carving is cut as one solid: each shape is a field of distances, melted together, and its skin is taken with OpenVDB.
import openvdb as vdb
ST = dict(W=406., D=356., H=610., top=21., apr=98., ins=31.)
_I = np.interp
def _smooth(t, pts):
    """a smooth line through the measured points (monotone cubic)"""
    x, y = np.array(pts, float).T; h = np.diff(x); d = np.diff(y) / h; m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]
    i = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2); s = (np.clip(t, x[0], x[-1]) - x[i]) / h[i]; return (2 * s ** 3 - 3 * s ** 2 + 1) * y[i] + (s ** 3 - 2 * s ** 2 + s) * h[i] * m[i] + (-2 * s ** 3 + 3 * s ** 2) * y[i + 1] + (s ** 3 - s ** 2) * h[i] * m[i + 1]
# the leg's two edges seen from the side, and half its width seen from the front; 0 = under the apron, 1 = the floor; mm out from the apron's corner
OUT = [(0, 15), (.05, 20.5), (.11, 23.6), (.175, 24), (.296, 18.8), (.416, 9.4), (.536, -2.6), (.656, -10.6), (.776, -13.8), (.846, -12.4), (.888, -5.2), (.914, .6), (.928, .0), (.955, -6.2), (.975, -9.6), (1, -11.2)]
INN = [(0, -35), (.035, -26.5), (.075, -18.5), (.136, -12.8), (.2, -10.0), (.296, -13.0), (.416, -20.8), (.536, -28.4), (.656, -31.8), (.776, -31.2), (.856, -29.4), (.93, -26), (1, -24.4)]
WID = [(0, 20), (.03, 20), (.06, 18.6), (.10, 17.2), (.16, 16.6), (.3, 15.6), (.42, 14), (.55, 12.5), (.7, 11), (.82, 10.3), (.88, 11.6), (.914, 13.2), (.935, 12.4), (.96, 9), (1, 7.2)]
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def carved(vox=.62):
    """one leg with its scroll, upright; x = out on the diagonal (r), y = across (s), z up, mm; r = 0 is the apron's corner"""
    zA, zB = ST["H"] - ST["top"], ST["H"] - ST["top"] - ST["apr"]; lo = np.array([-40., -35., -2.]); n = np.ceil((np.array([34., 35., zA + 2]) - lo) / vox).astype(int)
    r, s = (lo[i] + vox * np.arange(n[i], dtype=np.float32) for i in (0, 1)); R_, S_ = np.meshgrid(r, s, indexing="ij"); F = np.full(n, 3., np.float32); A = np.abs(S_)
    cyl = lambda a, b, ra: np.hypot(a, b) - ra
    for k in range(n[2]):
        z = lo[2] + vox * k; f = np.full(R_.shape, 9., np.float32)
        if z <= zB + 3:                                                    # ── the leg
            t = (zB - z) / zB; o, i_, w = (float(_smooth(t, q)) for q in (OUT, INN, WID)); dp = max(o - i_, 1); u = A / w
            reed = np.where(u < .27, -1.0 * (u / .27) ** 2, np.where(u < .60, -1.0 - 2.7 * np.sin(np.pi * (u - .27) / .33), -1.0 + 1.0 * np.sin(np.pi * np.clip((u - .60) / .40, 0, 1)) - 1.8 * np.clip((u - .84) / .16, 0, 1) ** 2))      # a reed, a hollow either side, a bead at each edge
            fade = float(_I(t, [.0, .05, .10, .30, .70, .86, .90], [0, .25, 1.0, 1.0, .72, .5, .0])); slope = float(_smooth(t + .004, OUT) - _smooth(t - .004, OUT)) / (.008 * zB); g_ = 1 / math.hypot(1, slope)
            front = (R_ - (o + reed * fade - (1 - fade) * 1.4 * u ** 2)) * g_; back = (i_ + 1.8 * np.clip(u, 0, 1.3) ** 2 - R_) * g_; taper = w * (1 - .20 * np.clip((o - R_) / dp, 0, 1)); side = A - taper
            f = smax(smax(front, side, 2.2), back, 4.0); f = np.maximum(f, -z) if z < 3 else f; f = smax(f, z - zB - .5 + .30 * np.maximum(R_ + 2, 0), 4.0) if z > zB - 24 else f
            if t < .16:                                                    # the curls it starts from: the bead at each edge of the leg runs up, out and over on itself, under the apron
                cz, cs = zB - 10.2, 23.0; q = np.hypot(A - cs, z - cz); rc = o - 8.0; d1, d2 = np.maximum(q - 5.0, 0), np.maximum(np.abs(R_ - rc) - 4.0, 0); curl = np.hypot(d1, d2) - 2.9 + 1.0 * np.exp(-((q - 4.9) / .8) ** 2) * (R_ > rc); f = smin(f, np.maximum(curl, z - zB + .6), 2.2)
                eye = np.sqrt((q / 3.5) ** 2 + ((R_ - rc - 6.2) / 2.4) ** 2); f = smin(f, (eye - 1) * 2.4, .6)
        if z >= zB - 18:                                                   # ── the scroll on the corner
            zl, zu = zB + 9.0, zA - 12.5; rl, ru = 9.5, 8.4
            hol = float(_I(z, [zB - 6, zB + 8, zB + 22, zB + 46, zB + 68, zA - 14, zA], [4, 9.0, 4.6, 1.0, 2.2, 9, 12])); ws = float(_I(z, [zB, zB + 18, zB + 44, zB + 66, zA - 18, zA], [14.5, 12.6, 11.0, 11.6, 13.4, 14.0]))
            m = _I(z, [zB + 15, zB + 28, zB + 62, zB + 76], [0, 1, 1, 0]); shaft = smax(smax(R_ - (hol - 3.0 * m * np.exp(-(S_ / 4.8) ** 2) + .8 * m * np.clip((A / ws - .55) / .45, 0, 1)), A - ws, 2.0), -14 - R_, 2); shaft = np.maximum(shaft, np.maximum(zB - 2 - z, z - zA))
            roll = lambda rc, zc, ra, hl: smax(np.hypot(R_ - rc, z - zc) - ra + .9 * np.exp(-((A - hl * .52) / 1.2) ** 2), A - hl, 3.4)                                       # a roll lying across the corner, a groove turned in near each end
            boss = lambda rc, zc, hl: np.maximum(np.hypot(R_ - rc, z - zc) - 5.8 + .55 * np.cos(1.9 * np.hypot(R_ - rc, z - zc)), A - hl - .9 * np.sqrt(np.clip(1 - (np.hypot(R_ - rc, z - zc) / 5.8) ** 2, 0, 1)))
            sc_ = smin(smin(shaft, roll(rl, zl, 9.8, 16.6), 2.6), roll(ru, zu, 11.0, 15.0), 3.4); sc_ = smin(smin(sc_, boss(rl, zl, 17.3), .7), boss(ru, zu, 15.4), .7)
            e_ = np.sqrt(((R_ - 15.0) / 5.4) ** 2 + (S_ / 5.2) ** 2 + ((z - (zB - 3.5)) / 11.5) ** 2); leaf = (e_ - 1) * 5.0                                                # a soft drop lapped over the roll where it meets the leg
            f = smin(f, smin(sc_, leaf, 1.8), 2.4); f = np.maximum(f, z - zA)
        F[:, :, k] = np.clip(f, -3, 3)
    g = vdb.FloatGrid(3.); g.copyFromArray(F); g.transform = vdb.createLinearTransform(voxelSize=vox); P, T_, Q = g.convertToPolygons(isovalue=0.0, adaptivity=.02); return (np.asarray(P) + lo).astype(np.float32), np.asarray(T_), np.asarray(Q)
def outline():
    """the top's edge, seen from above: straight at the wall, and along the other three sides an ear at each corner, a quick S, then a long easy bow"""
    W, Dp = ST["W"], ST["D"]
    def side(L, n=150):
        d = np.r_[np.linspace(0, 60, 70), np.linspace(60, L - 60, n)[1:-1], np.linspace(L - 60, L, 70)]; e = np.minimum(d, L - d); a = np.clip((e - 19) / 27, 0, 1); cut = 14.5 * a * a * (3 - 2 * a); cut += 2.4 * np.exp(-((e - 10) / 7.0) ** 2) * 0 - 8.0 * np.clip((e - 46) / (L / 2 - 46), 0, 1) ** 1.35 * (1 if L > 380 else .7); return d, cut
    d, c = side(W); F = [(x, Dp - k) for x, k in zip(d, c)]; d, c = side(Dp); Rr = [(W - k, Dp - x) for x, k in zip(d, c)]; Lf = [(k, x) for x, k in zip(d, c)]; P = F + Rr[1:] + [(W * t, 0) for t in np.linspace(1, 0, 60)[1:-1]] + Lf[:-1]
    # the ears' points rounded off
    Q = np.array(P); out = []; C = np.array([(0, 0), (W, 0), (W, Dp), (0, Dp)], float); rr = 9.5
    for q in Q:
        for c_ in C:
            i = c_ + rr * np.sign(np.array([W / 2, Dp / 2]) - c_); v = q - i; sg = np.sign(c_ - i)
            if (v * sg > 0).all(): q = i + v / np.linalg.norm(v) * rr; break
        out.append(tuple(q))
    res = [out[0]]
    for q in out[1:]:
        if math.dist(q, res[-1]) > .12: res.append(q)
    # evenly spaced, so the moulding runs true round the ears
    r_ = np.array(res + [res[0]]); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(r_, axis=0).T))]; t = np.linspace(0, L_[-1], int(L_[-1] / .9) + 1)[:-1]; q = np.stack([np.interp(t, L_, r_[:, i]) for i in (0, 1)], 1)
    for _ in range(6): q = .5 * q + .25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
    return [tuple(v) for v in q]
def dark_wood():
    """mahogany, polished almost black, the red still in it where the light catches"""
    g = G("hy_mahogany"); ob = g("TexCoord").outputs["Object"]; gr = g("TexNoise", {"Vector": g("Mapping", {0: ob, 3: (130, 130, 7)}), "Scale": 1, "Detail": 7, "Roughness": .62}).outputs[0]; big = g("TexNoise", {"Vector": g("Mapping", {0: ob, 3: (9, 9, 3)}), "Scale": 1, "Detail": 3}).outputs[0]
    t = g.math("ADD", g.math("MULTIPLY", gr, .6), g.math("MULTIPLY", big, .4)); ra = g("ValToRGB", {0: t}); e = ra.color_ramp.elements; e[0].position = .36; e[0].color = (.0075, .0032, .0026, 1); e[1].position = .68; e[1].color = (.047, .0125, .0078, 1)
    ao = g("AmbientOcclusion", {"Distance": .006}, samples=8); worn = g("VectorMath", {0: ra.outputs[0], "Scale": g("MapRange", {0: ao.outputs["AO"], 1: .35, 2: .95, 3: .45, 4: 1.08}).outputs[0]}, operation="SCALE").outputs[0]                                                    # old polish lies thick and dark in the hollows
    n2 = g("TexNoise", {"Vector": ob, "Scale": 22, "Detail": 6}).outputs[0]; film = g("Bump", {"Strength": 1, "Distance": 1, "Height": g.math("ADD", g.math("MULTIPLY", n2, .00010), g.math("MULTIPLY", gr, .00004))})
    p = g("BsdfPrincipled", {"Base Color": worn, "Roughness": .45, "IOR": 1.45, "Normal": film, "Coat Weight": .9, "Coat Roughness": g("MapRange", {0: n2, 1: .3, 2: .7, 3: .14, 4: .25}).outputs[0], "Coat IOR": 1.48, "Coat Normal": film}); g("OutputMaterial", {0: p}); return g.m
def old_brass():
    g = G("hy_oldbrass"); ob = g("TexCoord").outputs["Object"]; ao = g("AmbientOcclusion", {"Distance": .0022}, samples=8).outputs["AO"]; n = g("TexNoise", {"Vector": ob, "Scale": 240, "Detail": 4}).outputs[0]; k = g.math("MULTIPLY", g("MapRange", {0: ao, 1: .45, 2: .95, 3: 0, 4: 1}).outputs[0], g("MapRange", {0: n, 1: .25, 2: .6, 3: .7, 4: 1}).outputs[0])
    c = g("ValToRGB", {0: k}); e = c.color_ramp.elements; e[0].color = (.055, .036, .018, 1); e[1].color = (.60, .44, .23, 1); p = g("BsdfPrincipled", {"Base Color": c.outputs[0], "Metallic": 1.0, "Roughness": g("MapRange", {0: k, 1: 0, 2: 1, 3: .55, 4: .24}).outputs[0]}); g("OutputMaterial", {0: p}); return g.m
def side_tables():
    cs = []
    for k in (0, 1):
        q = [o for o in sc.objects if o.name == f"st{k}_top"][0]; P = [q.matrix_world @ Vector(c) for c in q.bound_box]; cs.append(((min(p.x for p in P) + max(p.x for p in P)) / 2, min(p.y for p in P)))
    for o in list(sc.objects):
        if o.name.startswith(("st0_", "st1_")): D.objects.remove(o, do_unlink=True)
    W, Dp, H, TT, AP, IN = (ST[k] for k in ("W", "D", "H", "top", "apr", "ins")); zA, zB = H - TT, H - TT - AP; wood, brass = dark_wood(), old_brass()
    burl = photo_mat("hy_burl_table", "burlt", (.62, .71), rough=.45, crough=.15, coat=.85, wave=.00010, val=.72, ior=1.45)      # a small-figured leaf, as such a small drawer is given
    # the carved corner, once; the other three are its turnings
    P, T_, Q = carved(); fc = [tuple(int(v) for v in q) for q in Q] + [tuple(int(v) for v in t) for t in T_]; print("hy side table: carving", len(P), "points", flush=True); P = P / 1000
    def corner(nm, sx, sy):
        # r runs out along (sx, sy)/√2; s across it
        c = np.array([IN if sx < 0 else W - IN, IN if sy < 0 else Dp - IN]) / 1000; e = np.array([sx, sy]) / math.sqrt(2); a = np.array([-e[1], e[0]]); X = c[0] + P[:, 0] * e[0] + P[:, 1] * a[0]; Y = c[1] + P[:, 0] * e[1] + P[:, 1] * a[1]
        me = D.meshes.new(nm); me.from_pydata(np.stack([X, Y, P[:, 2]], 1).tolist(), [], fc); me.materials.append(wood); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); return me
    parts = [(f"leg{i}", corner(f"st_leg{i}", sx, sy)) for i, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1)))]
    bm = bmesh.new(); bm.from_mesh(parts[0][1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); flip = bm.calc_volume(signed=True) < 0; bm.free()
    def own(nm, bm, m, sm=40, uv=None):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m)
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(sm)); l = me.uv_layers.new(name="UVMap")
        if uv:
            for p in me.polygons:
                a = max(range(3), key=lambda i: abs(p.normal[i]))
                for li in p.loop_indices: q = me.vertices[me.loops[li].vertex_index].co; l.data[li].uv = [((q.y, q.z), (q.x, q.z), (q.x, q.y))[a][i] + uv[a][i] for i in (0, 1)]
        return me
    def board(nm, a, b, m, r=.8, uv=None):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector([(a[i] if v.co[i] < 0 else b[i]) / 1000 for i in range(3)])
        if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r / 1000, segments=3, profile=.5, affect="EDGES")
        return own(nm, bm, m, 50, uv)
    # the top: the outline, and the two-step moulding run round it
    ol = ccw(outline()); prof = [(6.5, 0), (4.6, 0), (3.2, .25), (1.9, 1.0), (.9, 2.2), (.2, 3.8), (0, 5.4), (.2, 7.0), (.9, 8.5), (2.0, 9.6), (3.4, 10.2), (4.3, 10.5), (4.3, 11.9), (3.5, 12.2), (2.7, 13.0), (2.4, 14.2), (2.7, 15.4), (3.6, 16.4), (5.0, 17.0), (6.6, 17.6), (8.4, 18.8), (9.4, 20.2), (10, TT), (16, TT)]
    bm = bmesh.new(); N = len(ol); nor = []
    for i in range(N): a, b = np.array(ol[i - 2]), np.array(ol[(i + 2) % N]); t = (b - a) / np.linalg.norm(b - a); nor.append((-t[1], t[0]))      # inward
    rings = [[bm.verts.new(((x + nx * d) / 1000, (y + ny * d) / 1000, (H - z) / 1000)) for (x, y), (nx, ny) in zip(ol, nor)] for d, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    up_, dn_ = bm.verts.new((W / 2000, Dp / 2000, H / 1000)), bm.verts.new((W / 2000, Dp / 2000, (H - TT) / 1000)); [(bm.faces.new((rings[0][i], rings[0][(i + 1) % N], up_)), bm.faces.new((rings[-1][(i + 1) % N], rings[-1][i], dn_))) for i in range(N)]; board_ = photo_mat("hy_mahogany_top", "diva", (1.32, 2.64), rough=.40, crough=.045, coat=1.0, wave=.00007, val=.50, ior=1.46); me = own("st_top", bm, board_, 48); parts.append(("top", me))      # one board, its grain running across
    for p in me.polygons:
        for li in p.loop_indices: q = me.vertices[me.loops[li].vertex_index].co; me.uv_layers[0].data[li].uv = (q.y + .31, q.x + .74 + .6 * q.z)
    for p in me.polygons:
        if abs(p.normal.z) > .9999: p.use_smooth = False
    # the apron: burl on three sides, the drawer its whole front; a dark strip beside each scroll, a dark bead along the foot
    a0, a1, b0, b1 = IN, W - IN, IN, Dp - IN; uvf = (( .05, -.06), (.047, -.115), (0, 0))
    parts.append(("drawer", board("st_drawer", (a0 + 17, b1 - 16, zB + 7.2), (a1 - 17, b1 - .6, zA - 1.4), burl, .7, uvf))); parts.append(("sideL", board("st_sideL", (a0 + .4, b0 + 12, zB + 5), (a0 + 14, b1 - 12, zA), burl, .5, uvf))); parts.append(("sideR", board("st_sideR", (a1 - 14, b0 + 12, zB + 5), (a1 - .4, b1 - 12, zA), burl, .5, uvf)))
    parts.append(("back", board("st_back", (a0 + 12, b0 + .4, zB + 2), (a1 - 12, b0 + 12, zA), wood, .5))); parts.append(("floor", board("st_floor", (a0 + 10, b0 + 10, zB + 9), (a1 - 10, b1 - 17, zB + 14), wood, 0)))
    for i, (x, y) in enumerate(((a0, b1), (a1, b1), (a0, b0), (a1, b0))): sx, sy = (1 if x == a0 else -1), (1 if y == b0 else -1); xs, ys = sorted((x, x + sx * 16.4)), sorted((y, y + sy * 16.4)); parts.append((f"post{i}", board(f"st_post{i}", (xs[0], ys[0], zB + .5), (xs[1], ys[1], zA), wood, .7)))
    def bead(nm, p, q, r=2.9):
        bm = bmesh.new(); A_, B_ = Vector(p) / 1000, Vector(q) / 1000; d = (B_ - A_); m_ = Matrix.Translation((A_ + B_) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r / 1000, radius2=r / 1000, depth=d.length, matrix=m_); return own(nm, bm, wood)
    parts += [("bead_f", bead("st_bead_f", (a0 + 8, b1 - 1.2, zB + 3.6), (a1 - 8, b1 - 1.2, zB + 3.6))), ("bead_l", bead("st_bead_l", (a0 + 1.2, b0 + 8, zB + 3.6), (a0 + 1.2, b1 - 8, zB + 3.6))), ("bead_r", bead("st_bead_r", (a1 - 1.2, b0 + 8, zB + 3.6), (a1 - 1.2, b1 - 8, zB + 3.6)))]
    parts.append(("rail", board("st_rail", (a0 + 14, b1 - 15, zB + .8), (a1 - 14, b1 - 2.0, zB + 6.4), wood, .3)))
    # the knob: a cast rosette, a ring of pearls round a dished plate, a ringed button in the middle, gone dark in the hollows
    kz, n = (zB + 7.2 + zA - 1.4) / 2, 120; bm = bmesh.new(); kp = [(15.4, 0), (15.4, 1.6), (14.8, 2.6), (12.4, 2.8), (11.6, 1.9), (10.2, 1.5), (9.4, 2.6), (8.6, 3.3), (7.8, 2.8), (7.0, 2.0), (6.2, 2.0), (5.7, 3.4), (5.2, 5.2), (4.2, 6.6), (2.6, 7.5), (1.2, 7.8), (0, 7.9)]
    rings = [[bm.verts.new(((W / 2 + r * math.cos(2 * math.pi * i / n)) / 1000, (b1 - .6 + h) / 1000, (kz + r * math.sin(2 * math.pi * i / n)) / 1000)) for i in range(n if r else 1)] for r, h in kp]
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[0]) if len(b) == 1 else (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for i in range(26): t = 2 * math.pi * i / 26; bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.00155, matrix=Matrix.Translation(((W / 2 + 13.7 * math.cos(t)) / 1000, (b1 + 1.9) / 1000, (kz + 13.7 * math.sin(t)) / 1000)))
    parts.append(("knob", own("st_knob", bm, brass, 60)))
    for k, (cx, y0) in enumerate(cs):
        for nm, me in parts:
            o = D.objects.new(f"st{k}_{nm}", me); sc.collection.objects.link(o); o.location = (cx - W / 2000, y0, 0)
    if flip:
        for nm, me in parts:
            if nm.startswith("leg"): me.flip_normals()
    print("hy side tables at", [(round(a, 3), round(b, 3)) for a, b in cs], flush=True)
