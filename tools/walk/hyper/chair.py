# The desk chair's back, upholstered: one hide from under the cushion, up the buttoned inside, over the roll in pleats and down
# the outside, as in the owner's two stills (assets/refs/chair-ref-*-tommy-owner). Same plan, heights and place as before.
def leather(name="hy_green_leather"):
    g = G(name); tc = g("TexCoord"); O = tc.outputs["Object"]; cr = g("Attribute", attribute_name="crease").outputs["Fac"]
    blot = g("TexNoise", {"Vector": O, "Scale": 7, "Detail": 7, "Roughness": .6}).outputs[0]; wear = g("TexNoise", {"Vector": O, "Scale": 26, "Detail": 8, "Roughness": .7}).outputs[0]
    rub = g.math("MULTIPLY", g("MapRange", {0: cr, 1: .62, 2: 1.0}).outputs[0], g("MapRange", {0: wear, 1: .42, 2: .68}).outputs[0])
    mix = lambda f, a, b: [o for o in g("Mix", {"Factor": f, "A": a, "B": b}, data_type="RGBA").outputs if o.type == "RGBA"][0]
    col = mix(blot, (.0075, .026, .017, 1), (.014, .043, .029, 1)); col = mix(g.math("MULTIPLY", rub, .55), col, (.042, .080, .055, 1)); col = mix(g("MapRange", {0: cr, 1: 0, 2: .32, 3: .85, 4: 0}).outputs[0], col, (.0018, .0055, .0038, 1))
    v1 = g("TexVoronoi", {"Vector": O, "Scale": 820, "Randomness": 1.0}, feature="DISTANCE_TO_EDGE").outputs[0]; peb = g("MapRange", {0: v1, 1: 0, 2: .16}).outputs[0]
    ln = g("TexNoise", {"Vector": O, "Scale": 60, "Detail": 10, "Roughness": .68, "Distortion": 1.4}).outputs[0]; cracks = g("MapRange", {0: g.math("ABSOLUTE", g.math("SUBTRACT", ln, .5)), 1: 0, 2: .022}).outputs[0]
    b1 = g("Bump", {"Strength": .30, "Distance": .00022, "Height": peb}); b2 = g("Bump", {"Strength": .22, "Distance": .0005, "Height": cracks, "Normal": b1}); b3 = g("Bump", {"Strength": .20, "Distance": .004, "Height": blot, "Normal": b2})
    ro = g.math("ADD", g("MapRange", {0: wear, 1: .3, 2: .7, 3: .30, 4: .46}).outputs[0], g.math("MULTIPLY", rub, -.08))
    g("OutputMaterial", {0: g("BsdfPrincipled", {"Base Color": col, "Roughness": ro, "IOR": 1.5, "Normal": b3, "Coat Weight": .25, "Coat Roughness": .22, "Coat Normal": b3})}); return g.m

def chair():
    piv = D.objects["deskchair"]; drop("deskchair_btn", "deskchair_nail", "deskchair_back"); C_ = piv.users_collection[0]; LE = leather()
    for n in ("deskchair_cushion", "deskchair_seatbase", "deskchair_pipe_top", "deskchair_pipe_bot"): D.objects[n].data.materials.clear(); D.objects[n].data.materials.append(LE)
    PH0 = math.radians(114); SEAT = 470.0; RI = 285.0; NU, NV = 1150, 440; COLS = 11; ROW = 84.0
    top = lambda p: 706 + 340 * (1 - np.minimum(1, np.abs(p) / PH0) ** 2.3); ri = lambda p: RI + 22 * (np.abs(p) / PH0) ** 2
    ph = np.linspace(-PH0, PH0, NU + 1); X_ = (ph / PH0 + 1) / 2 * COLS                                  # x in button columns
    P3 = np.zeros((NU + 1, NV + 1, 3)); HT = np.zeros((NU + 1, NV + 1), np.float32); but = []
    ng = random.Random(8); jig = [[(ng.uniform(-.05, .05), ng.uniform(-3, 3)) for _ in range(COLS + 2)] for _ in range(9)]
    for i in range(NU + 1):
        p = ph[i]; T = top(p); ar = abs(p) / PH0; RR = 74 - 10 * ar; TH = 118.0; zc = T - RR; dc = 52.0 + 4 * ar; z0 = SEAT - 60
        a0, a1 = math.radians(196), math.radians(-62); sx = dc + RR * math.cos(a0); sz = zc + RR * math.sin(a0)                             # where the straight back meets the roll
        pts = [(sx - 10 + 10 * 1.0, z0)]; n1 = 150
        A = np.array([(sx * (k / n1) ** 1.5 + 4 * math.sin(math.pi * k / n1), z0 + (sz - z0) * k / n1) for k in range(n1 + 1)]); a = np.linspace(a0, a1, 190)[1:]; B_ = np.stack([dc + RR * np.cos(a), zc + RR * np.sin(a)], 1)
        ex, ez = B_[-1]; zb = SEAT - 175; n3 = 110; t = np.linspace(0, 1, n3 + 1)[1:]; C3 = np.stack([ex + (TH - ex) * np.minimum(1, t * 5) ** .5 + 8 * np.sin(np.pi * t), ez + (zb - ez) * t], 1)
        S_ = np.concatenate([A, B_, C3]); L_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S_, axis=0).T))]); roll0, roll1 = L_[n1] + 8, L_[n1 + len(B_)]
        v = np.concatenate([np.linspace(0, roll1, 330, endpoint=False), np.linspace(roll1, L_[-1], NV + 1 - 330)]); q = np.stack([np.interp(v, L_, S_[:, 0]), np.interp(v, L_, S_[:, 1])], 1)
        tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; nm = np.stack([-tn[:, 1], tn[:, 0]], 1)                       # out of the hide
        s = roll0 - v; x = X_[i]                                                                              # how far below the roll, and across
        fa, fb = x / 1.0 + s / (2 * ROW), x / 1.0 - s / (2 * ROW); sa, sb = np.abs(np.sin(np.pi * fa)), np.abs(np.sin(np.pi * fb)); dia = np.sqrt(sa * sb)
        ple = abs(math.sin(math.pi * x)); over = np.clip((v - roll0) / max(1, roll1 - roll0), 0, 1)
        h_in = 30 * (.80 * dia ** .62 + .20 * dia); dp = min(x % 1, 1 - x % 1) * 1273 / COLS; pl_ = 1 - (.62 - .34 * over) * math.exp(-(dp / 6.5) ** 1.15) - .10 * math.exp(-(dp / 24) ** 2)      # a smooth fat roll; each pleat only a fine fold in it
        h_ro = (25 - 9 * over) * pl_ * np.clip((1.02 - over) * 7, 0, 1) ** .5
        w = np.clip((v - roll0 + 2) / 58, 0, 1); w = w * w * (3 - 2 * w); hgt = h_in * (1 - w) + h_ro * w; hgt *= np.clip((v - 10) / 40, 0, 1); hgt[v > roll1] = 0
        P3[i, :, 0], P3[i, :, 1], P3[i, :, 2] = q[:, 0], hgt, q[:, 1]; HT[i] = np.where(v > roll1, .8, hgt / 30)
        # the hide's own small wrinkles, gathered where the creases pull on it
        pull = np.clip(1 - hgt / 24, 0, 1) * (v < roll1) * (v > 30); fine = np.array([noise.noise(Vector((x * 4.2 + 3, vv * .036, 1.7))) + .45 * noise.noise(Vector((x * 11, vv * .10, 4.1))) for vv in v]); swell = np.array([noise.noise(Vector((x * .9, vv * .009, 9.2))) for vv in v])
        dd = hgt + fine * (.32 + 1.5 * pull) * (v < roll1) + swell * 4.0 * (v < roll1) + .5 * fine * (v >= roll1); d_ = q[:, 0] + nm[:, 0] * dd; z_ = q[:, 1] + nm[:, 1] * dd; r = ri(p) + d_
        P3[i] = np.stack([r * math.sin(p), r * math.cos(p), z_], 1) / 1000
    nu, nv = NU + 1, NV + 1; idx = np.arange(nu * nv).reshape(nu, nv); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); V = P3.reshape(-1, 3).tolist(); Fl = F.tolist()
    me = D.meshes.new("chair hide"); me.from_pydata(V, [], Fl); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); at = me.attributes.new("crease", "FLOAT", "POINT"); at.data.foreach_set("value", HT.reshape(-1)); me.update(); me.materials.append(LE)
    o = D.objects.new("deskchair_hide", me); C_.objects.link(o); o.parent = piv
    def put(ob): C_.objects.link(ob); ob.parent = piv
    # the two arm fronts: a facing, a welt round it, nails inside the welt
    cen = lambda i: P3[i].mean(0)
    for i, sg in ((0, -1), (NU, 1)):
        ring = P3[i, 12:]; c = ring.mean(0); out_ = np.array((math.cos(ph[i]) * sg, -math.sin(ph[i]) * sg, 0)); bm = bmesh.new(); prev = None; n = len(ring)
        for f, b in ((1, 0), (.99, .004), (.95, .009), (.80, .012), (.5, .013), (.2, .0125)):
            row = [bm.verts.new(c + (p_ - c) * f + out_ * b) for p_ in ring]
            if prev: [bm.faces.new((prev[k], prev[(k + 1) % n], row[(k + 1) % n], row[k])) for k in range(n)]
            prev = row
        bm.faces.new(prev); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m2 = D.meshes.new("arm front"); bm.to_mesh(m2); bm.free(); [setattr(p_, "use_smooth", True) for p_ in m2.polygons]; m2.materials.append(LE); put(D.objects.new(f"deskchair_front{i}", m2))
        cv = D.curves.new("welt", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = .0042; cv.bevel_resolution = 4; sp = cv.splines.new("NURBS"); sel = ring[::6]; sp.points.add(len(sel) - 1)
        for k, p_ in enumerate(sel): sp.points[k].co = (*(p_ + out_ * .002), 1)
        cv.materials.append(LE); put(D.objects.new(f"deskchair_welt{i}", cv))
    # buttons, sunk in their dimples; nails at the foot of the back
    def ball(nm_, r, sq, m_): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r); bmesh.ops.scale(bm, vec=(1, sq, 1), verts=bm.verts); q = D.meshes.new(nm_); bm.to_mesh(q); bm.free(); [setattr(p_, "use_smooth", True) for p_ in q.polygons]; q.materials.append(m_); return q
    btn = ball("button", .0105, .55, LE); nail = ball("nail", .0055, .6, mat("brass")); HI = HT / HT.max(); n = 0
    for r_ in range(0, 7):
        for c_ in range(COLS + 1):
            x = c_ + (.5 if r_ % 2 else 0)
            if not .3 < x < COLS - .3: continue
            i = int(round(x / COLS * NU)); p = ph[i]; T = top(p); ar = abs(p) / PH0; RR = 74 - 10 * ar; zc = T - RR; sz = zc + RR * math.sin(math.radians(196)); j0 = int(np.argmin(np.where(np.arange(nv) < 330, np.abs((P3[i, :, 2] * 1000) - (sz + 6 - r_ * ROW)), 9e9)))
            if sz - r_ * ROW < SEAT + 40: continue
            j = j0 - 6 + int(np.argmin(HT[i, max(0, j0 - 6):j0 + 7])); ob = D.objects.new("deskchair_btn", btn); put(ob); inward = np.array((-math.sin(p), -math.cos(p), 0)); ob.location = P3[i, j] + inward * .0035; ob.rotation_euler.z = -p; n += 1
    for k in range(104): p = -PH0 + .04 + (2 * PH0 - .08) * k / 103; r = (ri(p) + 119.5) / 1000; ob = D.objects.new("deskchair_nail", nail); put(ob); ob.location = (r * math.sin(p), r * math.cos(p), .318); ob.rotation_euler.z = -p
    print("chair buttons", n, flush=True)
