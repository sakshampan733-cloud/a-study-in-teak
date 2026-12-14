# Light and lens. Evening: lamps at 2700 K, coves and spots at 3000 K as the lighting plan has them, and a blue dusk at the window
# so the eye has a true white to judge the warm by. Nothing here changes a finish.
def energy(pre, f):
    for o in sc.objects:
        if o.type == "LIGHT" and o.name.startswith(pre): o.data.energy *= f
energy("spot", .36); energy("cove_", .55)
l = D.lights.new("dusk", "AREA"); l.shape = "RECTANGLE"; l.size = 1.4; l.size_y = 1.9; l.energy = 150; l.color = (.40, .60, 1.0); o = D.objects.new("dusk", l); sc.collection.objects.link(o); o.location = (3.94, .75, 1.6); o.rotation_euler = (-math.pi / 2, 0, 0)
v = sc.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = -0.70; v.use_white_balance = True; v.white_balance_temperature = 3500; v.white_balance_tint = 0
c = sc.cycles; c.device = "GPU"; c.max_bounces = 24; c.diffuse_bounces = 8; c.glossy_bounces = 8; c.transmission_bounces = 24; c.transparent_max_bounces = 32; c.sample_clamp_indirect = 20; c.use_adaptive_sampling = True; c.adaptive_threshold = .01
for n in sc.compositing_node_group.nodes:
    if n.bl_idname == "CompositorNodeLensdist": n.inputs["Jitter"].default_value = False; n.inputs["Dispersion"].default_value = 0.0008          # a real lens; .006 was a toy one
    if n.bl_idname == "CompositorNodeGlare": n.inputs["Strength"].default_value = .10; n.inputs["Threshold"].default_value = 1.4
for o in sc.objects:                                                     # the strips sit behind the cove's lip: you see their glow, never their line in the lacquer
    if o.type == "LIGHT" and o.name.startswith(("cove_", "dr_cove", "v_", "bath_cove", "dusk", "hy_shelf", "corl")): o.visible_glossy = False; o.visible_camera = False; o.visible_transmission = o.name.startswith("hy_shelf")
