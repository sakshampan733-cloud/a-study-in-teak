# Light and lens: three in the afternoon (owner, 15 Dec). The window looks west and is the only one, so the sun stands high to the left of it and
# only a little gets past the curtain; the rest is sky, glowing in the linen, and the room falls away from it, as in the two window photographs.
# The lamps are on, low: a warm the daylight can be seen against. (light_evening.py keeps the evening.)
def energy(pre, f):
    for o in sc.objects:
        if o.type == "LIGHT" and o.name.startswith(pre): o.data.energy *= f
energy("spot", .0); energy(("cove_", "corl", "dr_", "v_", "bath", "tunnel"), .07); energy("hy_wn", 0); energy("hy_mid", .12); energy("hy_shelf", .30); energy("hy_picture", .2)
for o in sc.objects:
    if o.type == "LIGHT" and "_bulb" in o.name: o.data.energy *= .036
# warm white, not mustard (owner, 15 Dec: "they're not even warm, they're just yellow"). Eyes settle to a 2700 K lamp and call it warm white;
# a camera balanced for the window does not, and turns it yellow. So each lamp is given the colour the eye sees beside daylight. The lamps to
# buy stay 2700 K and the coves and spots 3000 K.
SEEN = {2700: 3950, 2800: 4100, 3000: 4300, 3200: 4500}
for l in D.lights:
    if l.use_nodes and l.node_tree:
        for n in l.node_tree.nodes:
            if n.type == "BLACKBODY": n.inputs[0].default_value = SEEN.get(round(n.inputs[0].default_value), n.inputs[0].default_value)
for n_, c_ in {"bulb": (1, .86, .70), "cove_strip": (1, .86, .70), "frosted": (1, .90, .78), "lamp_shade": (1, .86, .70), "opal_glass": (1, .89, .76), "spot_disc": (1, .88, .74)}.items():
    if mat(n_):
        for n in mat(n_).node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Color"].default_value = (*c_, 1)
# the sky, its own sun cut out, and a sun of the right size put where three o'clock has it
w = sc.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; K = nt.links.new
tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); en = N("ShaderNodeTexEnvironment"); mn = N("ShaderNodeVectorMath"); bg = N("ShaderNodeBackground"); ou = N("ShaderNodeOutputWorld"); en.image = image(R + "tools/walk/tex/ph/sky_day_2k.hdr"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(-169)); mn.operation = "MINIMUM"; mn.inputs[1].default_value = (9, 9, 9); bg.inputs["Strength"].default_value = 100
K(tc.outputs["Generated"], mp.inputs[0]); K(mp.outputs[0], en.inputs[0]); K(en.outputs[0], mn.inputs[0]); K(mn.outputs[0], bg.inputs[0]); K(bg.outputs[0], ou.inputs[0])
az, el = math.radians(45), math.radians(35); d = Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); l = D.lights.new("sun", "SUN"); l.energy = 48; l.angle = math.radians(.6); l.color = (1, .90, .76); o = D.objects.new("sun", l); sc.collection.objects.link(o); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
l = D.lights.new("portal", "AREA"); l.shape = "RECTANGLE"; l.size = 1.22; l.size_y = 1.68; l.cycles.is_portal = True; o = D.objects.new("portal", l); sc.collection.objects.link(o); o.location = (3.94, .16, 1.56); o.rotation_euler = (-math.pi / 2, 0, 0)
# window glass that lets the light through as light, not as a caustic
g = G("hy_pane"); ge = g("NewGeometry"); lp = g("LightPath"); fr = g.math("MULTIPLY", g("Fresnel", {"IOR": 1.5}).outputs[0], g.math("MULTIPLY", g.math("SUBTRACT", 1.0, ge.outputs["Backfacing"]), g.math("SUBTRACT", 1.0, lp.outputs["Is Shadow Ray"]))); g("OutputMaterial", {0: g("MixShader", {0: fr, 1: g("BsdfTransparent", {"Color": (.95, .975, .96, 1)}), 2: g("BsdfGlossy", {"Roughness": .004})})})
for o in sc.objects:
    if o.name.startswith("sw glass"): o.data.materials.clear(); o.data.materials.append(g.m)
# something out there for the linen to blur: a house across the way, trees, a yard
def flat(n, c, ro=.9): g = G(n); x = g("TexNoise", {"Vector": g("TexCoord").outputs["Object"], "Scale": 1.7, "Detail": 8}).outputs[0]; g("OutputMaterial", {0: g("BsdfPrincipled", {"Base Color": g("VectorMath", {0: c, "Scale": g("MapRange", {0: x, 1: .3, 2: .7, 3: .6, 4: 1.3}).outputs[0]}, operation="SCALE").outputs[0], "Roughness": ro})}); return g.m
wa, lf, gd = flat("out_wall", (.52, .47, .40)), flat("out_leaf", (.055, .095, .03)), flat("out_ground", (.30, .27, .22)); r_ = random.Random(4)
def box(n, a, b, m): bpy.ops.mesh.primitive_cube_add(size=1, location=[(p + q) / 2 for p, q in zip(a, b)]); o = bpy.context.object; o.name = n; o.scale = [q - p for p, q in zip(a, b)]; o.data.materials.append(m)
box("out ground", (-40, 1, -3.4), (50, 60, -3.3), gd); box("out house", (1, 17, -3.3), (9, 25, 2.6), wa); box("out house b", (11, 21, -3.3), (19, 28, 4.4), wa)
for i in range(9):
    x, y, z, s = r_.uniform(-5, 15), r_.uniform(9, 15), r_.uniform(-.6, 1.5), r_.uniform(1.0, 2.0); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=s, location=(x, y, z)); o = bpy.context.object; o.name = "out tree"; o.data.materials.append(lf)
    for v in o.data.vertices: q = v.co / s; v.co *= 1 + .30 * noise.noise(q * 2.1 + Vector((i, 0, 0))) + .22 * noise.noise(q * 7 + Vector((i, 3, 0))) + .12 * noise.noise(q * 19)
v = sc.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = 1.6; v.use_white_balance = True; v.white_balance_temperature = 5300; v.white_balance_tint = 4
c = sc.cycles; c.device = "GPU"; c.max_bounces = 24; c.diffuse_bounces = 10; c.glossy_bounces = 8; c.transmission_bounces = 24; c.transparent_max_bounces = 48; c.sample_clamp_indirect = 20; c.use_adaptive_sampling = True; c.adaptive_threshold = .01
for n in sc.compositing_node_group.nodes:
    if n.bl_idname == "CompositorNodeLensdist": n.inputs["Jitter"].default_value = False; n.inputs["Dispersion"].default_value = 0.0008          # a real lens; .006 was a toy one
    if n.bl_idname == "CompositorNodeGlare": print("GLARE", [(i.name, i.default_value) for i in n.inputs if hasattr(i, "default_value")], flush=True); n.inputs["Strength"].default_value = .28; n.inputs["Threshold"].default_value = .9; n.inputs["Size"].default_value = .9
for o in sc.objects:                                                     # the strips sit behind the cove's lip: you see their glow, never their line in the polish
    if o.type == "LIGHT" and o.name.startswith(("cove_", "dr_cove", "v_", "bath_cove", "hy_shelf", "corl")): o.visible_glossy = False; o.visible_camera = False; o.visible_transmission = o.name.startswith("hy_shelf")
HAZE = float(os.environ.get("HAZE", 0))
for o in sc.objects:                                                     # the bed wall's lamps, seen through the glass blocks, put two white specks in the picture's varnish
    if o.name.startswith(("bw_lamp", "lamp_bulb")): o.visible_glossy = False
if HAZE:                                               # dust in the air: off. It speckled the render and greyed the wood; the lens glow does this job
    g = G("hy_haze"); ou = g("OutputMaterial"); vs = g("VolumeScatter", {"Color": (1, .97, .93, 1), "Density": HAZE, "Anisotropy": .55}); g.nt.links.new(vs.outputs[0], ou.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(2.27, -2.9, 1.38)); o = bpy.context.object; o.name = "haze"; o.scale = (4.5, 5.75, 2.74); o.data.materials.append(g.m); o.visible_shadow = True; sc.cycles.volume_bounces = 1
