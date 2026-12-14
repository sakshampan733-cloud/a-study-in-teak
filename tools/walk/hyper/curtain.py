# Hangs the simulated cloth (curtain_sim.py): red velvet outside, in front of the frame, on the brass rod under the cornice as approved on
# 7 October; a white linen sheer full across the glass, as in the owner's two window photographs. No tie-backs: in those the drapes hang straight.
def velvet():
    g = G("hy_velvet"); uv = g("UVMap"); tc = g("TexCoord"); VP = TX + "../ph4k/velour_velvet/velour_velvet_"; mp = g("Mapping", {0: uv, 3: (1.6, 1.6, 1)}); T_ = lambda f, d: g("TexImage", {0: mp}, image=image(VP + f + "_4k.jpg", d), interpolation="Cubic").outputs[0]
    bw = g("RGBToBW", {0: T_("diff", False)}).outputs[0]; nap = g("TexNoise", {"Vector": g("Mapping", {0: uv, 3: (1, .35, 1)}), "Scale": 7, "Detail": 7, "Roughness": .62, "Distortion": .8}).outputs[0]              # where the pile has been stroked the other way
    k = g.math("MULTIPLY", g("MapRange", {0: bw, 1: .04, 2: .16, 3: .80, 4: 1.20}).outputs[0], g("MapRange", {0: nap, 1: .32, 2: .68, 3: .55, 4: 1.35}).outputs[0])
    col = g("VectorMath", {0: (.118, .0075, .0105), "Scale": k}, operation="SCALE").outputs[0]; ns = g("NormalMap", {"Color": T_("nor_gl", True), "Strength": .9}, uv_map="UVMap")
    fib = g("TexNoise", {"Vector": uv, "Scale": 1500, "Detail": 3}).outputs[0]; nr = g("Bump", {"Strength": .8, "Distance": .0005, "Height": fib, "Normal": ns})
    p = g("BsdfPrincipled", {"Base Color": col, "Roughness": .92, "Specular IOR Level": .18, "Sheen Weight": g("MapRange", {0: nap, 1: .32, 2: .68, 3: .25, 4: 1.0}).outputs[0], "Sheen Roughness": .34, "Sheen Tint": (.95, .26, .24, 1), "Normal": nr})
    tl = g("BsdfTranslucent", {"Color": (.36, .020, .018, 1), "Normal": nr}); g("OutputMaterial", {0: g("MixShader", {0: .07, 1: p, 2: tl})}); return g.m                                       # unlined: a fold with the sky behind it glows
def linen():
    g = G("hy_sheer"); uv = g("UVMap"); L = TX + "../ph/rough_linen_"; mp = g("Mapping", {0: uv, 3: (3.2, 3.2, 1)}); bw = g("RGBToBW", {0: g("TexImage", {0: mp}, image=image(L + "diff_2k.jpg"), interpolation="Cubic")}).outputs[0]
    nm = g("NormalMap", {"Color": g("TexImage", {0: mp}, image=image(L + "nor_gl_2k.jpg", True)).outputs[0], "Strength": .6}, uv_map="UVMap"); sp = g("SeparateXYZ", {0: uv}); slub = g("TexNoise", {"Vector": g("Mapping", {0: uv, 3: (14, 420, 1)}), "Scale": 1, "Detail": 3}).outputs[0]; slub2 = g("TexNoise", {"Vector": g("Mapping", {0: uv, 3: (420, 14, 1)}), "Scale": 1, "Detail": 3}).outputs[0]
    lw = g("LayerWeight", {"Blend": .5}); hole = g("MapRange", {0: g.math("ADD", slub, slub2), 1: .80, 2: 1.2, 3: .40, 4: .14}).outputs[0]; hole = g.math("MULTIPLY", hole, g.math("SUBTRACT", 1.0, g.math("POWER", lw.outputs["Facing"], 1.6)))    # seen edge-on, the threads close up
    # the window is exposed for, as a photographer does it: the lens sees the linen two stops down, the room still gets all of its light
    cam = g.math("SUBTRACT", 1.0, g.math("MULTIPLY", g("LightPath").outputs["Is Camera Ray"], .85)); c = g("VectorMath", {0: (.90, .875, .82), "Scale": cam}, operation="SCALE").outputs[0]; see = g("VectorMath", {0: (1, 1, 1), "Scale": cam}, operation="SCALE").outputs[0]; th = g("MixShader", {0: .62, 1: g("BsdfDiffuse", {"Color": c, "Normal": nm}), 2: g("BsdfTranslucent", {"Color": c, "Normal": nm})}); hem = g("MapRange", {0: sp.outputs[1], 1: .050, 2: .051, 3: .35, 4: 1.0}).outputs[0]                                   # the turned-up hem is three cloths thick
    g("OutputMaterial", {0: g("MixShader", {0: g.math("MULTIPLY", hole, hem), 1: th, 2: g("BsdfTransparent", {"Color": see})})}); return g.m
def curtains():
    drop("curtain"); C_ = D.collections.new("curtains"); sc.collection.children.link(C_); MV, ML = velvet(), linen(); br = mat("brass"); hooks = []
    for n in ("velvet_l", "velvet_r", "sheer_l", "sheer_r"):
        z = np.load(TX + f"cloth_{n}.npz"); P = z["P"].copy(); uv = z["uv"]; nv, nu = P.shape[:2]; top = P[:6].copy()
        for _ in range(5 if n[0] == "v" else 3): P[1:-1] += .5 * (.5 * (P[:-2] + P[2:]) - P[1:-1]); P[:, 1:-1] += .25 * (.5 * (P[:, :-2] + P[:, 2:]) - P[:, 1:-1])                      # the solver's contact ripples go, the folds stay
        P[:5] = top[:5]; me = D.meshes.new("curtain " + n); me.from_pydata(P.reshape(-1, 3).tolist(), [], [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)])
        l = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); l.data.foreach_set("uv", uv.reshape(-1, 2)[li].ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(MV if n[0] == "v" else ML)
        o = D.objects.new(me.name, me); C_.objects.link(o)
        if n[0] == "v":
            vg = o.vertex_groups.new(name="thick"); a = np.full((nv, nu), .42); a[uv[..., 1] < .075] = 1.0; a[:, :4] = a[:, -4:] = .8
            for v in (.42, .8, 1.0): vg.add(np.flatnonzero(a.ravel() == v).tolist(), v, "REPLACE")
            s = o.modifiers.new("thick", "SOLIDIFY"); s.thickness = .0052; s.offset = 0; s.vertex_group = "thick"; x = P[2, :, 0]; y = P[2, :, 1]; hooks += [(float(x[i]), float(y[i])) for i in range(2, nu - 2) if y[i] < y[i - 1] and y[i] <= y[i + 1]]
        m = o.modifiers.new("s", "SUBSURF"); m.levels = 1; m.render_levels = 2
    def tube(n, a, b, r): a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat("Z", "Y").to_euler()); o = bpy.context.object; o.name = n; o.data.materials.append(br); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in o.data.polygons]; return o
    RY, RZ = -.418, 2.428; tube("curtain rod", (3.290, RY, RZ), (4.548, RY, RZ), .0125); tube("curtain rod cap", (3.284, RY, RZ), (3.296, RY, RZ), .019)
    for x in (3.306, 4.530): tube("curtain bracket", (x, -.27, RZ), (x, RY, RZ), .006); tube("curtain bracket cup", (x - .007, RY, RZ), (x + .007, RY, RZ), .0165)
    for x, y in hooks: bpy.ops.mesh.primitive_torus_add(major_radius=.0205, minor_radius=.0022, major_segments=40, minor_segments=10, location=(x, RY, RZ - .0075), rotation=(0, math.pi / 2 + rnd.uniform(-.12, .12), rnd.uniform(-.12, .12))); o = bpy.context.object; o.name = "curtain ring"; o.data.materials.append(br); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    print("curtain rings", len(hooks), flush=True)
curtains()
