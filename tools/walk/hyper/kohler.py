# The owner's own fittings (15 Dec): the basin is Kohler's Sveda Lite, K-30109IN, 663 × 425, rim 105 above the stone (size from the spec sheet of its
# twin K-30686IN); the tap is Kohler's ModernLife Edge wall-mount, K-25759IN-4ND. Both modelled from Kohler's dimension drawings and photographs.
# The basin: a level oval rim; the back stands straight, the front is a lip that slopes back under itself; the floor falls to a long slot near the back.
BASIN = dict(L=663, W=425, H=105, back=58, foot=(645, 318), slot=129, floor=13)
def stadium(L, W, d0, n=40):
    """an oval with straight sides as (x, d, outwards-d): d0 = its back edge; the same number of points on every ring, so rings join"""
    r = W / 2; a = L / 2 - r; c = d0 + r; P = []
    for i in range(n): P.append((-a + 2 * a * i / n, c + r, 1.0))
    for i in range(n): t = math.pi / 2 - math.pi * i / n; P.append((a + r * math.cos(t), c + r * math.sin(t), math.sin(t)))
    for i in range(n): P.append((a - 2 * a * i / n, c - r, -1.0))
    for i in range(n): t = -math.pi / 2 - math.pi * i / n; P.append((-a + r * math.cos(t), c + r * math.sin(t), math.sin(t)))
    return P
def strip(nm, rings, m, smooth=40, cap0=True, cap1=True):
    bm = bmesh.new(); R_ = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R_[0])
    for a, b in zip(R_, R_[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap0: bm.faces.new(R_[0])
    if cap1: bm.faces.new(R_[-1])
    return mesh_of(nm, bm, m, smooth)
def sveda(AX, top, china, chrome, dark):
    B = BASIN; L, W, H, b = B["L"], B["W"], B["H"], B["back"]; fl, fw = B["foot"]; mix = lambda p, q, t: p + (q - p) * t; rings = []
    ring = lambda l, w, d0, h: rings.append([vw(AX + x, d, top + (h(o) if callable(h) else h)) for x, d, o in stadium(l, w, d0)])
    ring(fl - 12, fw - 12, b + 14, 0); ring(fl - 5, fw - 5, b + 10, 1.2); ring(fl, fw, b + 7, 5)                                            # the foot, eased onto the stone
    for t in [i / 14 for i in range(1, 15)]: ring(mix(fl, L, t), mix(fw, W, t ** .86), mix(b + 7, b, t), mix(5, H - 5, t))                   # the outside: back upright, front leaning out to the lip
    for t in np.linspace(0, math.pi, 12)[1:]: e = 4 - 4 * math.cos(t); ring(L - 2 * e, W - 2 * e, b + e, H - 5 + 5 * math.sin(t))          # a lip 8 mm thick, rounded over
    l0, w0, d0, h0 = L - 16, W - 16, b + 8, H - 5; l1, w1 = 334, 25; d1 = b + B["slot"] - w1 / 2
    for t in [i / 46 for i in range(1, 47)]:
        def h(o, t=t):
            back = 1 - (1 - t) ** 3.4; front = t * 1.02 - .02 * t * t if t < .9 else t; front = 3 * t ** 1.15 - 3.1 * t ** 2 + 1.1 * t ** 3; front = min(1, max(front, t * .9)); k = (1 + o) / 2; k = k * k * (3 - 2 * k); return h0 + (B["floor"] - h0) * (back * (1 - k) + front * k)
        s_ = t ** .94; ring(mix(l0, l1, s_), mix(w0, w1, s_), mix(d0, d1, s_), h)
    f = B["floor"]; ring(l1 - 3, w1 - 3, d1 + 1.5, f - 1.2); ring(l1 - 4, w1 - 4, d1 + 2, f - 5)
    strip("van_bowl", rings, china, 60, cap1=False); q = [vw(AX + x, d, top + f - 4.5) for x, d, o in stadium(l1 - 3, w1 - 3, d1 + 1.5)]; strip("van_slot", [q, [p - Vector((0, 0, .001)) for p in q]], dark)
    c = [[vw(AX + x, d, top + f + z) for x, d, o in stadium(322 - i, 14 - i, b + B["slot"] - 7 + i / 2)] for z, i in ((-4, 0), (.2, 0), (1.0, .5), (1.3, 1.6))]; strip("van_waste", c, chrome, 30)
def modernlife(AX, top, chrome, dark):
    """the plate 169 × 70 is one piece with the spout; the spout's line is the tap line, the lever stands 104 to its right; top = the spout's top edge"""
    x0, x1, hb, T = AX - 27.5, AX - 27.5 + 169, top - 70, 10; r = 9                                                                          # the plate: square above, its lower corners rounded
    P = [(x0, top), (x1, top)] + [(x1 - r + r * math.cos(t), hb + r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 10)] + [(x0 + r - r * math.sin(t), hb + r - r * math.cos(t)) for t in np.linspace(0, math.pi / 2, 10)]
    cx, cz = (x0 + x1) / 2, (top + hb) / 2; sh = lambda e: [(x + (e if x < cx else -e), z + (e if z < cz else -e)) for x, z in P]
    strip("van_tap_plate", [[vw(x, 10, z) for x, z in P], [vw(x, 10 + T - .8, z) for x, z in P], [vw(x, 10 + T, z) for x, z in sh(.8)]], chrome, 30)
    S = [(19.5, 57, 55, 52), (24, 49, 55, 51), (31, 43, 55, 50), (42, 37, 55, 49), (58, 31, 55, 47), (78, 25, 55, 45), (100, 19.5, 55, 42), (122, 15.5, 55, 39), (145, 14, 55, 36), (165, 14.5, 55, 34), (178, 17, 55, 31), (186, 18, 55, 29), (202, 18, 54.4, 28), (212, 11, 53.6, 35), (222, 3.2, 52.6, 47), (223.5, 1.6, 52, 49)]      # the spout, cut across at each depth: (out from the wall, thickness, width on top, width under)
    strip("van_spout", [[vw(AX - a / 2 + .6, d, top), vw(AX + a / 2 - .6, d, top), vw(AX + a / 2, d, top - .6), vw(AX + b / 2, d, top - h), vw(AX - b / 2, d, top - h), vw(AX - a / 2, d, top - .6)] for d, h, a, b in S], chrome, 26)
    turned("van_spout_nose", [(0, 0), (11, 0), (11, 3.4), (10, 4), (8.6, 4), (8.4, 2.6), (0, 2.6)], vw(AX, 191, top - 18) - Vector((0, 0, .004)), chrome, 64)
    hx, hz = AX + 104, top - 32; at = vw(hx, 20, hz)
    turned("van_lever", [(0, 0), (27, 0), (27, 8), (26.4, 8.6), (26.4, 9.4), (27, 10), (27, 27.2), (26.2, 28), (20, 28), (19.4, 27.4), (19.4, 25), (18.8, 25), (18.8, 34), (17.8, 35), (0, 35)], at, chrome, 96, "Y")
    # the lever: a flat blade hung from the hub, its foot kicked out towards you
    A, Z, w = (49, 15), (78, -85), 10.5; n_ = Vector((Z[0] - A[0], Z[1] - A[1])).normalized(); pr = [(A[0], A[1]), (A[0] + 4, A[1] + 2), (A[0] + 9.5, A[1] - 2), (Z[0] - .8, Z[1] + 9), (Z[0], Z[1]), (Z[0] - 4.2, Z[1] - .2), (A[0] + 3.4, -14), (A[0] - 1, -12)]
    strip("van_lever_arm", [[vw(hx + s, 10 + d, hz + z) for d, z in pr] for s in (-w, w)], chrome, 24)
def fittings(AX, TOP, dark):
    g = G("hy_china_white"); p = g("BsdfPrincipled", {"Base Color": (.83, .825, .805, 1), "Roughness": .25, "IOR": 1.52, "Subsurface Weight": .25, "Subsurface Radius": (.004, .0035, .003), "Subsurface Scale": 1.0, "Coat Weight": 1.0, "Coat Roughness": .03, "Coat IOR": 1.52}); g("OutputMaterial", {0: p}); china = g.m      # "0 White", glazed
    g = G("hy_chrome"); p = g("BsdfPrincipled", {"Base Color": (.80, .805, .81, 1), "Metallic": 1.0, "Roughness": .045, "Normal": g("Bevel", {"Radius": .0007}, samples=4).outputs[0]}); g("OutputMaterial", {0: p}); chrome = g.m
    sveda(AX, TOP, china, chrome, dark); modernlife(AX, 1012, chrome, dark); print("hy fittings: Sveda Lite rim", TOP + BASIN["H"], "tap outlet", 1012 - 22, "lever foot", 1012 - 32 - 85, flush=True)

# ═════ the vanity runs end to end ═════
def door_over(shift=.229):
    """owner, 15 Dec: a 5 ft vanity fills its wall, about an inch from the door. Bathroom 12 ft 3 in, pier and tub bay as measured: the spare 9 in is
    on the corner side of the door (their own sketch gives the door a 3 ft zone there). So the door moves 9 in along; the wardrobes behind it start later."""
    mv = [o for o in sc.objects if o.name in ("door_d3", "lin_d3a", "lin_d3b", "lin_d3h", "dr_cove_door", "dr_cove_door_strip")]
    for o in mv: o.location.x += shift
    me = D.objects["walls"].data; hit = 0
    for v in me.vertices:
        if abs(v.co.x - 5.539) < .002 and (abs(v.co.y + 2.947) < .002 or abs(v.co.y + 2.718) < .002) and v.co.z < 2.4: v.co.x += shift; hit += 1
    for nm in ("bath_wall_s", "bath_wall_s_head"):
        o = D.objects[nm]; inv = o.matrix_world.inverted()
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            if abs(w.x - 5.539) < .002: w.x += shift; v.co = inv @ w
    def slab(nm, lo, hi, m):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector([lo[i] if v.co[i] < 0 else hi[i] for i in range(3)])
        me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new(nm, me); sc.collection.objects.link(o)
    slab("d3_return", (4.777, -2.947, 0), (4.777 + shift, -2.718, 2.362), D.objects["walls"].data.materials[0]); slab("bath_wall_s_ret", (4.777, -2.718, 0), (4.777 + shift, -2.708, 2.362), mat("beige_marble"))
    k = (8.536 - 5.539 - shift) / (8.536 - 5.539)
    for o in [o for o in sc.objects if o.name.startswith(("wdN0_", "wdN1_", "wdN2_"))]:
        bb = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]; m = (min(bb) + max(bb)) / 2; new = 8.536 - (8.536 - m) * k
        if "_h" in o.name: o.matrix_world = Matrix.Translation((new - m, 0, 0)) @ o.matrix_world                                           # the handles keep their size
        else: o.matrix_world = Matrix.Translation((8.536, 0, 0)) @ Matrix.Diagonal((k, 1, 1, 1)) @ Matrix.Translation((-8.536, 0, 0)) @ o.matrix_world
    bpy.context.view_layer.update(); print("hy door: moved", shift, "wall corners", hit, "left wardrobes now", round(999 * k), "each", flush=True)

# ═════ the mirror over the vanity: four to choose from ═════
VMIR = "C"                                                                # the one the film shows until the owner picks; shot.py takes "vanm@A" and so on
def vmirrors():
    for o in list(sc.objects):
        if o.name.startswith("van_mirror"): D.objects.remove(o, do_unlink=True)
    wood, glass = black_satin(), silvered(); cx = 7.317 - VA["AX"] / 1000; wall = -2.704; T = MR["deep"]
    flat = lambda s, z, d: (cx - s, wall + d, z)
    arch = lambda a, z0, top: [(-a, z0), (a, z0)] + [(a * math.cos(t), top - a + a * math.sin(t)) for t in np.linspace(0, math.pi, 200)]
    # A: the dressing mirror's little brother — round arch in the middle, two lower curved wings folded forward
    a, w, z0, top, wt, fall, f = .25, .235, 1.115, 2.06, 1.94, .19, math.radians(32); leaf_frame("vA_mid", arch(a, z0, top), flat, wood, glass); sp = wt - fall
    wing = [(0, z0), (w, z0), (w, wt)] + [(w - w * math.sin(t), sp + fall * math.cos(t)) for t in np.linspace(0, math.pi / 2, 80)[1:]]
    for g in (1, -1):
        def PW(s, z, d, g=g): o = a + .0015 + s * math.cos(f) + (T - d) * math.sin(f); t = T + s * math.sin(f) - (T - d) * math.cos(f); return (cx - g * o, wall + t, z)
        leaf_frame("vA_wing" + "LR"[g > 0], wing, PW, wood, glass)
    # B: one wide glass from the pier to the door, as long as the vanity itself
    leaf_frame("vB", [(-.900, 1.115), (.606, 1.115), (.606, 2.06), (-.900, 2.06)], flat, wood, glass)
    # C: a single round arch, as wide as the middle of the dressing mirror (2 ft 2½ in)
    leaf_frame("vC", arch(MR["a"], 1.115, 2.16), flat, wood, glass)
    # D: an upright oval, the basin's own outline stood on end, in the tap's chrome
    r, z1, z2 = .30, 1.125, 2.135; leaf_frame("vD", [(r * math.cos(t), z2 - r + r * math.sin(t)) for t in np.linspace(0, math.pi, 120)] + [(r * math.cos(t), z1 + r + r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 120)], flat, mat("hy_chrome"), glass)
    for o in sc.objects:
        if o.name.startswith("mirror_v"): o.hide_render = o.hide_viewport = o.name[8] != VMIR
