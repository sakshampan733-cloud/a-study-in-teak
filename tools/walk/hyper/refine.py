# The second pass on the approved suite (23 Dec): truer light, nothing approved is moved or recoloured. Run on suite.blend, in front of shot.py or the film.
import bpy, os
sc = bpy.context.scene; c = sc.cycles
def on(k): return k in os.environ.get("REFINE", "light,bounce,detail,clean").split(",")
if on("light"):
    # the 32 mm bulb sat inside its own lamp and hid two thirds of the light: let it through, at a strength that keeps the room's balance
    for o in bpy.data.objects:
        if o.type == "MESH" and any(s.material and s.material.name == "bulb" for s in o.material_slots): o.visible_shadow = False
        if o.type == "LIGHT" and "_bulb" in o.name and o.name != "lamp_bulb": o.data.energy *= float(os.environ.get("BULB", .60))
if on("bounce"):
    # polish, brass and mirrors hand light on to the matt things around them; before, that light was thrown away
    c.caustics_reflective = True; c.blur_glossy = 1.0; c.sample_clamp_indirect = 4
if on("detail"):
    # small true things a lens would find: threads and slubs in the cloth, sheets in a book's edge, nap, pores. Colours stay where they were approved (each change averages to 1)
    class M:
        def __init__(s, n): s.m = bpy.data.materials.get(n); s.nt = s.m.node_tree if s.m else None
        def __bool__(s): return s.nt is not None
        def add(s, t, ins=None, **a):
            n = s.nt.nodes.new("ShaderNode" + t); [setattr(n, k, v) for k, v in a.items()]
            for k, v in (ins or {}).items():
                if hasattr(v, "is_output"): s.nt.links.new(v, n.inputs[k])
                else: n.inputs[k].default_value = v
            return n
        def kind(s, t): return [n for n in s.nt.nodes if n.type == t]
        def noise(s, coord, scale, detail=2):                            # noise stretched differently each way
            mp = s.add("Mapping", {0: coord, "Scale": scale}); return s.add("TexNoise", {"Vector": mp.outputs[0], "Scale": 1, "Detail": detail}).outputs[0]
        def math(s, op, a, b): return s.add("Math", {0: a, 1: b}, operation=op).outputs[0]
        def tone(s, sock, h, lo, hi, a=.3, b=.7):                        # brighten and darken what feeds a colour input
            k = s.add("MapRange", {0: h, 1: a, 2: b, 3: lo, 4: hi}).outputs[0]; v = s.add("VectorMath", {"Scale": k}, operation="SCALE")
            if sock.is_linked: s.nt.links.new(sock.links[0].from_socket, v.inputs[0])
            else: v.inputs[0].default_value = sock.default_value[:3]
            s.nt.links.new(v.outputs[0], sock)
        def relief(s, h, metres, strength=1, only=("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT", "BSDF_DIFFUSE")):
            for n in [n for t in only for n in s.kind(t)]:
                q = n.inputs["Normal"]; b = s.add("Bump", {"Height": h, "Distance": metres, "Strength": strength})
                if q.is_linked: s.nt.links.new(q.links[0].from_socket, b.inputs["Normal"])
                s.nt.links.new(b.outputs[0], q)
    for n in ("hy_cotton_ivory", "hy_cotton_case", "hy_cotton_white"):   # percale: slubs along both threads, and the soft creases of a washed sheet
        m = M(n)
        if not m: continue
        uv = m.add("UVMap").outputs[0]; warp, weft = m.noise(uv, (900, 28, 1)), m.noise(uv, (28, 900, 1)); cloth = m.math("ADD", warp, weft); half = m.math("MULTIPLY", cloth, .5)
        m.relief(half, .00035, .55); m.relief(m.noise(uv, (17, 13, 1), 5), .0045, .5)
        for p in m.kind("BSDF_PRINCIPLED"): m.tone(p.inputs["Base Color"], half, .95, 1.05, .38, .62)
    m = M("lamp_shade")
    if m:                                                                # a linen shade: threads show against the bulb
        o = m.add("TexCoord").outputs["Object"]; sp = m.add("SeparateXYZ", {0: o}); an = m.math("ARCTAN2", sp.outputs[1], sp.outputs[0]); uv = m.add("CombineXYZ", {0: an, 1: sp.outputs[2]}).outputs[0]
        h = m.math("MULTIPLY", m.math("ADD", m.noise(uv, (75, 90, 1)), m.noise(uv, (6, 1500, 1))), .5)
        for n in m.kind("BSDF_TRANSLUCENT"): m.tone(n.inputs["Color"], h, .88, 1.06, .36, .62)
        for n in m.kind("BSDF_PRINCIPLED"): m.tone(n.inputs["Base Color"], h, .90, 1.06, .36, .62)
    m = M("headboard_finish")
    if m: o = m.add("TexCoord").outputs["Object"]; h = m.noise(o, (420, 420, 420), 3); m.relief(h, .0004, .6); m.relief(m.noise(o, (9, 9, 9), 3), .003, .35); [m.tone(p.inputs["Base Color"], m.noise(o, (60, 60, 60), 5), .92, 1.08) for p in m.kind("BSDF_PRINCIPLED")]
    m = M("hy_pages")
    if m:                                                                # gatherings of sheets, some proud of the others
        o = m.add("TexCoord").outputs["Object"]; f, g = m.noise(o, (1500, 6, 6), 3), m.noise(o, (260, 3, 3), 2); [m.tone(p.inputs["Base Color"], f, .72, 1.12, .32, .62) for p in m.kind("BSDF_PRINCIPLED")]; [m.tone(p.inputs["Base Color"], g, .82, 1.08, .32, .62) for p in m.kind("BSDF_PRINCIPLED")]; m.relief(f, .0005, .7)
    m = M("hy_burl_table")
    if m: uv = m.add("UVMap").outputs[0]; [m.tone(p.inputs["Base Color"], m.noise(uv, (40, 420, 1), 4), .84, 1.14) for p in m.kind("BSDF_PRINCIPLED")]
def when(m, ray, socket_from, shader):                                   # that ray sees another shader in place of the one feeding the output
    nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]; lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs[ray], mx.inputs[0]); nt.links.new(out.inputs[0].links[0].from_socket, mx.inputs[1]); nt.links.new(shader.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return mx
def black(m): d = m.node_tree.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (0, 0, 0, 1); return d
if on("clean"):
    # The room is lit by what glows: the net curtain and the shades. Finding them by chance speckled every picture, and cleaning the speckle smeared the grain
    # away. Each is now a lamp the renderer aims at, set to the light it was measured to give (within 4% in the study and the bedroom).
    import math as ma
    l = bpy.data.lights.new("hy_sheerlight", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = 1.199, 1.592; l.energy = 39; l.color = (.833, .872, 1)
    q = bpy.data.objects.new("hy_sheerlight", l); sc.collection.objects.link(q); q.location = (3.9315, -.006, 1.538); q.rotation_euler = (-ma.pi / 2, 0, 0); q.visible_camera = q.visible_glossy = q.visible_transmission = False
    m = bpy.data.materials["hy_sheer"]; mx = when(m, "Is Diffuse Ray", None, black(m)); nt = m.node_tree; N = nt.nodes.new; K = nt.links.new      # only for the room at large: the reveal and the frame behind it still see the cloth itself
    lp = N("ShaderNodeLightPath"); ge = N("ShaderNodeNewGeometry"); sx = N("ShaderNodeSeparateXYZ"); K(ge.outputs["Incoming"], sx.inputs[0]); lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0; K(sx.outputs[1], lt.inputs[0])
    a_ = N("ShaderNodeMath"); a_.operation = "MULTIPLY"; K(lp.outputs["Is Diffuse Ray"], a_.inputs[0]); K(lt.outputs[0], a_.inputs[1]); fa = N("ShaderNodeMath"); fa.operation = "GREATER_THAN"; fa.inputs[1].default_value = .15; K(lp.outputs["Ray Length"], fa.inputs[0]); b_ = N("ShaderNodeMath"); b_.operation = "MULTIPLY"; K(a_.outputs[0], b_.inputs[0]); K(fa.outputs[0], b_.inputs[1]); K(b_.outputs[0], mx.inputs[0])      # and its folds see each other
