# The vanity (owner, 15 Dec): "You've made a box and you just put a marble slab on the front of the box, on the top of the box. So the height
# difference is just the thickness of the marble. That's it." One box in burl, 5 ft × 2 ft, hung 6 in off the floor; an ordinary 18 mm slab lies on
# its top and others hang on its front as the drawer fronts, 3 ft wide, over the tap. So the marble stands 18 mm above the burl and 18 mm in
# front of it, nowhere more. Otherwise AST-DR-021 rev 8: full-size fronts 2 mm apart, no borders; the left end one deep drawer (handle across),
# the right end a pull-out; marble drawers push to open; body 2 ft tall, the bowl 4 in. The mirror over it is not touched.
# x from the vanity's left end, d out from the wall, h up from the floor, mm.
VA = dict(L=1524, D=610, CL=152, TOP=762, SL=18, B0=457, B1=1371, AX=914, MID=552, J=2.0, BC=254, R=203, H=102, tap=944)
def vw(x, d, h): return Vector((7.317 - x / 1000, -2.718 + d / 1000, h / 1000))
def photo_mat(nm, tex, size, mirror=True, **k):
    """a polished sheet: the photograph's colour, laid in metres, under a film; k: rough, coat, crough, val, wave"""
    g = G(nm); uv = g("Mapping", {0: g("UVMap"), 3: (1 / size[0], 1 / size[1], 1)}); ob = g("TexCoord").outputs["Object"]; T = lambda f, d: g("TexImage", {0: uv}, image=image(TX + f, d), extension="MIRROR" if mirror else "REPEAT", interpolation="Cubic").outputs[0]
    c = g("VectorMath", {0: T(tex + "_col.jpg", False), "Scale": k.get("val", 1.0)}, operation="SCALE").outputs[0]; r = T(tex + "_rel.jpg", True); ease = g("Bevel", {"Radius": k.get("ease", .0009)}, samples=4).outputs[0]
    n1, n2 = g("TexNoise", {"Vector": ob, "Scale": 9, "Detail": 3}).outputs[0], g("TexNoise", {"Vector": ob, "Scale": 5.5, "Detail": 9, "Roughness": .66, "Distortion": .4}).outputs[0]
    h = g.math("ADD", g.math("MULTIPLY", n1, k.get("wave", .00012)), g.math("MULTIPLY", r, .000012)); film = g("Bump", {"Strength": 1.0, "Distance": 1.0, "Height": h, "Normal": ease})
    cr = g.math("ADD", g("MapRange", {0: n2, 1: .34, 2: .70, 3: k["crough"] * .75, 4: k["crough"] * 1.7}).outputs[0], g("MapRange", {0: r, 1: .3, 2: .8, 3: .012, 4: -.008}).outputs[0])
    p = g("BsdfPrincipled", {"Base Color": c, "Roughness": k["rough"], "IOR": k.get("ior", 1.48), "Normal": film, "Coat Weight": k.get("coat", 1.0), "Coat Roughness": cr, "Coat IOR": 1.5, "Coat Normal": film, "Subsurface Weight": k.get("sss", 0.0), "Subsurface Radius": (.006, .0045, .003), "Subsurface Scale": 1.0}); g("OutputMaterial", {0: p}); return g.m
def stone_everywhere():
    """the owner's slab, from its own photograph, on every piece of marble in the bathroom; laid by the metre, the veins running on from the top over the front"""
    m = photo_mat("hy_beige", "beige", (2.30, 1.50), rough=.32, crough=.055, coat=.85, sss=.12, wave=.00006, ease=.0007)
    for o in sc.objects:
        if o.type != "MESH": continue
        for sl in o.material_slots:
            if sl.material and sl.material.name == "beige_marble":
                if o.data.users > 1: o.data = o.data.copy()
                box_uv(o); sl.material = m
    return m
def box_uv(o, off=(0, 0), fold=None):
    """lay the sheet on in metres by the way each face looks; fold = (d, h): the top's sheet carries on down the front"""
    me = o.data; M = o.matrix_world; R3 = M.to_3x3(); l = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); me.uv_layers.active = l
    for p in me.polygons:
        n = (R3 @ p.normal); a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            q = M @ me.vertices[me.loops[li].vertex_index].co
            u, v = ((q.y, q.z), (q.x, q.z), (q.x, q.y))[a]
            if fold is not None and a == 2: v = fold[1] + (fold[0] - q.y)
            l.data[li].uv = (u + off[0], v + off[1])
def vbox(nm, a, b, m, r=.0012, seg=3, hole=None):
    """a board from corner to corner, its edges eased by hand"""
    P, Q = vw(*a), vw(*b); lo, hi = [min(p, q) for p, q in zip(P, Q)], [max(p, q) for p, q in zip(P, Q)]; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector([lo[i] if v.co[i] < 0 else hi[i] for i in range(3)])
    if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect="EDGES")
    me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new(nm, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50)); return o
def turned(nm, prof, at, m, n=160, axis="Z"):
    """a lathe: prof = [(radius, along)] in mm round the axis"""
    bm = bmesh.new(); E = {"Z": lambda r, a, h: (r * math.cos(a), r * math.sin(a), h), "Y": lambda r, a, h: (r * math.cos(a), h, r * math.sin(a))}[axis]
    rings = [[bm.verts.new(Vector(at) + Vector(E(r, 2 * math.pi * i / n, h)) / 1000) for i in range(n)] if r > 1e-6 else [bm.verts.new(Vector(at) + Vector(E(0, 0, h)) / 1000)] for r, h in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1: continue
            bm.faces.new((a[0], b[i], b[j]) if len(a) == 1 else (a[i], a[j], b[0]) if len(b) == 1 else (a[i], a[j], b[j], b[i]))
    return mesh_of(nm, bm, m, 32)
def bez(p0, p1, p2, p3, n=14): return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i / n for i in range(1, n + 1)]]
def rod(nm, pts, r, m, caps=True):
    c = D.curves.new(nm, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 10; c.use_fill_caps = caps; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    o = D.objects.new(nm, c); sc.collection.objects.link(o); c.materials.append(m); return o
def vanity():
    for o in list(sc.objects):                                             # the old one: everything but its mirror, and the loose pulls, tap plate and lever
        if o.name.startswith("van_") and not o.name.startswith("van_mirror"): D.objects.remove(o, do_unlink=True)
        elif o.name.startswith("Cylinder") and o.type == "MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == "chrome":
            c = o.matrix_world @ (sum((Vector(q) for q in o.bound_box), Vector()) / 8)
            if 5.7 < c.x < 7.35 and -2.75 < c.y < -2.0 and c.z < 1.3: D.objects.remove(o, do_unlink=True)
    stone = stone_everywhere(); red = photo_mat("hy_burl_red", "burlr", (1.10, 1.26), rough=.42, crough=.06, coat=1.0, wave=.00016, val=1.15)      # the ends are the one wood the owner wants glossy
    g = G("hy_steel"); ob = g("TexCoord").outputs["Object"]; n = g("TexNoise", {"Vector": ob, "Scale": 60, "Detail": 4}).outputs[0]; p = g("BsdfPrincipled", {"Base Color": (.71, .69, .665, 1), "Metallic": 1.0, "Roughness": g("MapRange", {0: n, 1: .3, 2: .7, 3: .13, 4: .21}).outputs[0], "Normal": g("Bevel", {"Radius": .0008}, samples=4).outputs[0]}); g("OutputMaterial", {0: p}); steel = g.m
    g = G("hy_china"); p = g("BsdfPrincipled", {"Base Color": (.80, .785, .75, 1), "Roughness": .25, "IOR": 1.52, "Subsurface Weight": .25, "Subsurface Radius": (.004, .0035, .003), "Subsurface Scale": 1.0, "Coat Weight": 1.0, "Coat Roughness": .03, "Coat IOR": 1.52}); g("OutputMaterial", {0: p}); china = g.m
    K = VA; L, DE, CL, SL, B0, B1, AX, MID, J = (K[k] for k in ("L", "D", "CL", "SL", "B0", "B1", "AX", "MID", "J")); BT = K["TOP"] - SL; j = J / 2; dark = mat("plinth_dark")
    o = vbox("van_core", (3, 0, CL + 4), (L - 3, DE - 21, BT - 4), dark, 0)                # what shows in the joints: shadow
    # the box: burl, one top level from end to end; the marble only lies on it
    def wood(nm, a, b, off): o = vbox(nm, a, b, red, .0011); box_uv(o, off); return o                  # off: the heart of the sheet's mirrored figure falls on the middle of the left drawer
    wood("van_top_l", (0, 0, BT - 18), (B0 - .5, DE - 19, BT), (.31, .12)); wood("van_side_l", (0, 0, CL), (18, DE - 19, BT - 18.6), (.1, .3)); wood("van_door", (.5, DE - 18, CL), (B0 - j, DE, BT), (-6.649, .10))
    wood("van_top_r", (B1 + .5, 0, BT - 18), (L, DE - 19, BT), (.62, .4)); wood("van_side_r", (L - 18, 0, CL), (L, DE - 19, BT - 18.6), (.22, .15)); wood("van_pull", (B1 + j, DE - 18, CL), (L - .5, DE, BT), (-5.43, .46))
    wood("van_under", (18, 0, CL), (L - 18, DE - 19, CL + 18), (0, 0))
    # the marble: one slab on the top, three on the front, all 18 mm; the vein runs over the edge and down
    fold = (vw(0, DE + SL, 0).y, K["TOP"] / 1000)
    def slab(nm, a, b): o = vbox(nm, a, b, stone, .0010, 3); box_uv(o, (-5.35, .22), fold); return o
    slab("van_slab_top", (B0, 0, BT), (B1, DE + SL, K["TOP"])); slab("van_front_tl", (B0, DE, MID + j), (AX - j, DE + SL, BT - j)); slab("van_front_tr", (AX + j, DE, MID + j), (B1, DE + SL, BT - j)); slab("van_front_big", (B0, DE, CL), (B1, DE + SL, MID - j))
    # handles on the two ends only
    def handle(nm, x, h, l, upright):
        e = 14; y = DE + 30; A, B = ((x, y, h - l / 2 - e), (x, y, h + l / 2 + e)) if upright else ((x - l / 2 - e, y, h), (x + l / 2 + e, y, h)); rod(nm, [vw(*A), vw(*B)], .006, steel)
        for s_ in (-1, 1): q = (x, h + s_ * l / 2) if upright else (x + s_ * l / 2, h); rod(nm + "_post", [vw(q[0], DE - 1, q[1]), vw(q[0], y, q[1])], .0045, steel)
    handle("van_handle_left", B0 / 2, 662, 160, False); handle("van_handle_pull", (B1 + L) / 2, 662, 96, False)
    # the bowl, turned to the drawing's line: 16 in across, 4 in high
    R, H, z = K["R"], K["H"], K["TOP"]; pr = [(0, 1.2), (58, 1.2), (61, 0)] + bez((61, 0), (112, 0), (R, 36), (R, H), 40) + [(R - 6 + 6 * math.cos(t), H + 4 * math.sin(t)) for t in np.linspace(0, math.pi, 12)[1:]] + bez((R - 12, H), (R - 12, 46), (105, 14), (58, 14), 40) + [(24, 13.2)]
    turned("van_bowl", [(r, z + h) for r, h in pr] + [(22.5, z + 12)], vw(AX, K["BC"], 0), china, 220)
    turned("van_waste", [(23, z + 11), (23.2, z + 14.2), (21, z + 15.4), (17, z + 15.2), (16.6, z + 13.8), (16, z + 13.8), (15.6, z + 16.4), (12, z + 18.0), (0, z + 18.6)], vw(AX, K["BC"], 0), steel, 96)
    # the tap out of the wall, dead over the bowl: a square spout, its plate, its lever
    t = K["tap"]; vbox("van_spout", (AX - 11, 4, t + 8), (AX + 11, 229, t + 30), steel, .0018, 4); vbox("van_spout_drop", (AX - 10.9, 207.1, t - 12), (AX + 10.9, 228.9, t + 10), steel, .0018, 4); vbox("van_tap_plate", (AX - 30, 8, t - 11), (AX + 30, 17, t + 49), steel, .0016, 3)
    vbox("van_lever_plate", (AX - 160, 8, t - 11), (AX - 100, 17, t + 49), steel, .0016, 3); turned("van_lever", [(0, 0), (17, 0), (17, 22), (16, 24), (0, 24)], vw(AX - 130, 16, t + 19), steel, 64, "Y"); vbox("van_lever_arm", (AX - 134.5, 30, t + 19), (AX - 125.5, 38, t + 78), steel, .0015, 3)
    turned("van_drain", [(60, 0), (60, 3.2), (57, 4), (0, 4)], vw(AX, 310, 0), steel, 96)
    print("hy vanity: marble top", K["TOP"], "burl top", BT, "step", K["TOP"] - BT, "front step", SL, flush=True)
def bath_light():
    """the downlights at their real size (a 3 in lens, not a point), so shadows have a soft edge; and a white card low by the shower glass, as a film crew
    would stand one, so the gap under the vanity reads as a shadow and not as a block"""
    for o in sc.objects:
        if o.type == "LIGHT" and o.name.startswith("bath_spot"): o.data.shadow_soft_size = .038
    l = D.lights.new("bath_card", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y, l.energy, l.color = 1.9, .34, .42, (1, .83, .66); o = D.objects.new("bath_card", l); sc.collection.objects.link(o); o.location = (6.5, -1.14, .20); o.rotation_euler = (math.pi / 2, 0, math.pi); o.visible_glossy = False; o.visible_camera = False
