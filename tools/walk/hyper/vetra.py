# The partition's block: Mano G "Vetra" (Eco Outdoor), from the owner's screenshot of 1 Oct (assets/refs/glassblock-ref-mano-g-owner)
# and the maker's product photos. Amber cast glass, 140 × 140 × 95 mm: a thick square frame with a deep rounded pocket in the face,
# its walls rippled by the mould, and a thin, smooth, pale web at the bottom of it. (Until 15 Dec it was a flat, nearly clear slab.)
import bpy, bmesh, math
from mathutils import Vector, noise

def rsq(half, r, n):
    """a rounded square, counter-clockwise, 4·(n+1) corner points + 4·m along the sides"""
    out = []; m = 8
    for q in range(4):
        a0 = q * math.pi / 2; cx, cy = (half - r) * (1 if q in (0, 3) else -1), (half - r) * (1 if q in (0, 1) else -1)
        for i in range(n + 1): a = a0 + (math.pi / 2) * i / n; out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        # along the straight to the next corner
        a = a0 + math.pi / 2; p = (cx + r * math.cos(a), cy + r * math.sin(a)); q2 = (q + 1) % 4
        cx2, cy2 = (half - r) * (1 if q2 in (0, 3) else -1), (half - r) * (1 if q2 in (0, 1) else -1); p2 = (cx2 + r * math.cos(a), cy2 + r * math.sin(a))
        for i in range(1, m): out.append((p[0] + (p2[0] - p[0]) * i / m, p[1] + (p2[1] - p[1]) * i / m))
    return out

def block_mesh(name, seed, B=139.6, D=95.0, OPEN=111.0, WEB=91.0, RO=20.0, RW=15.0, DEEP=(40.0, 40.0), ripple=1.0):
    """DEEP = pocket depth from the desk side and from the bed side (mm); 0 leaves that face flat. x across, y deep, z up, metres."""
    bm = bmesh.new(); n = 8; off = Vector((seed * 13.7, seed * 5.1, seed * 9.3))
    def ring(half, r, y, amp=0.0):
        vs = []
        for x, z in rsq(half, r, n):
            v = Vector((x, y, z))
            if amp: v += Vector((x, 0, z)).normalized() * amp * ripple * noise.fractal(Vector((x, y * 2.2, z)) * 0.075 + off, 0.9, 2.1, 3)
            vs.append(bm.verts.new(v))
        return vs
    def bridge(a, b):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    def cap(outer, half, r, y, sag):
        """the web: rings closing to the middle, with a slow swell in it (it isn't float glass)"""
        prev = outer; K = 9
        for k in range(1, K):
            s = 1 - k / K; vs = []
            for x, z in rsq(half * s, r * s, n):
                e = 1 - (s ** 2); w = noise.noise(Vector((x, z, y)) * 0.018 + off) * 0.45 + noise.noise(Vector((x, z, y)) * 0.05 + off) * 0.10
                vs.append(bm.verts.new((x, y + (sag + w * ripple) * min(1, e * 2.2), z)))
            bridge(prev, vs); prev = vs
        bm.faces.new(prev)
    H = B / 2; rows = []
    for side, deep in ((-1, DEEP[0]), (1, DEEP[1])):
        Y = side * D / 2; face = ring(H - 2.6, 3.2, Y, 0.10)
        if side < 0: first = face
        else: last = face
        if deep <= 0: cap(face, H - 2.6, 3.2, Y, 0); continue
        # the face, the lip rolling in, the pocket's wall with its draft, the fillet at the bottom, the web
        o = OPEN / 2; w = WEB / 2; prof = [(o + 3.4, 0.0), (o + 1.4, 0.5), (o, 2.2)]
        for i in range(1, 9): u = i / 8; prof.append((o + (w + 4 - o) * u, 2.2 + (deep - 7.5) * u))
        prof += [(w + 2.6, deep - 2.6), (w + 0.6, deep - 0.7), (w - 2.0, deep)]
        prev = face
        for i, (h, d) in enumerate(prof):
            rr = RO + (RW - RO) * min(1, d / deep); amp = 0.0 if i == 0 else (0.35 if i < 3 else 1.15 if i < len(prof) - 2 else 0.3)
            cur = ring(h, rr, Y - side * d, amp); bridge(prev, cur); prev = cur
        cap(prev, prof[-1][0], RW - 1, Y - side * deep, -side * 0.6)
    # the outside, between the two faces, its long edges softened
    prev = first
    for h, r, y in [(H - 0.8, 4.2, -D / 2 + 0.8), (H, 5, -D / 2 + 2.6)] + [(H, 5, -D / 2 + 2.6 + (D - 5.2) * i / 6) for i in range(1, 7)] + [(H - 0.8, 4.2, D / 2 - 0.8)]:
        cur = ring(h, r, y, 0.12); bridge(prev, cur); prev = cur
    bridge(prev, last)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.scale(bm, vec=(.001, .001, .001), verts=bm.verts[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

def vetra_glass(name="vetra_amber"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); g = N("ShaderNodeBsdfPrincipled")
    g.inputs["Base Color"].default_value = (1, 1, 1, 1); g.inputs["Transmission Weight"].default_value = 1.0; g.inputs["IOR"].default_value = 1.52; g.inputs["Roughness"].default_value = 0.012
    # the mould's skin: fine, and stronger on the pocket's walls (their normals point sideways) than on the web
    tc = N("ShaderNodeTexCoord"); oi = N("ShaderNodeObjectInfo"); ad = N("ShaderNodeVectorMath"); ad.operation = "ADD"; sc_ = N("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 3.0
    cb = N("ShaderNodeCombineXYZ"); [L(oi.outputs["Random"], cb.inputs[k]) for k in ("X", "Y", "Z")]; L(cb.outputs[0], sc_.inputs[0]); L(tc.outputs["Object"], ad.inputs[0]); L(sc_.outputs[0], ad.inputs[1])
    nf = N("ShaderNodeTexNoise"); nf.inputs["Scale"].default_value = 130; nf.inputs["Detail"].default_value = 3; nf.inputs["Distortion"].default_value = 0.5; L(ad.outputs[0], nf.inputs["Vector"])
    sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Normal"], sp.inputs[0]); ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(sp.outputs["Y"], ab.inputs[0])
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 0.97; mr.inputs["To Min"].default_value = 0.5; mr.inputs["To Max"].default_value = 0.010; L(ab.outputs[0], mr.inputs["Value"])
    bp = N("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.0012; L(mr.outputs[0], bp.inputs["Strength"]); L(nf.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], g.inputs["Normal"])
    # lamps shine through it, tinted (no caustics needed): for shadow rays it is clear amber
    lp = N("ShaderNodeLightPath"); tr = N("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.74, 0.64, 0.38, 1); mx = N("ShaderNodeMixShader")
    L(lp.outputs["Is Shadow Ray"], mx.inputs["Fac"]); L(g.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    va = N("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.72, 0.61, 0.05, 1); va.inputs["Density"].default_value = 40.0; L(va.outputs[0], out.inputs["Volume"])
    return m

def replace_partition(sc):
    """Every block of the partition as its own piece, set square on the curve (a cast block doesn't bend), 10 mm joints."""
    MOD, DEP, COLS, ROWS, Z0, PX, PS, RAD = 150.0, 95.0, 18, 18, 10.0, 2337.0, 2413.0, 660.0; ST = 4 * MOD; LN_ = COLS * MOD
    def at(u):
        if abs(u) <= ST: return PX + u, PS, 0.0
        sg = 1 if u > 0 else -1; th = (abs(u) - ST) / RAD
        return PX + sg * (ST + RAD * math.sin(th)), PS + RAD * (1 - math.cos(th)), sg * th
    old = sc.objects.get("gb_blocks"); col = old.users_collection[0]; bpy.data.objects.remove(old, do_unlink=True)
    g = vetra_glass(); ms = [block_mesh(f"vetra{i}", i + 1) for i in range(9)]; [m.materials.append(g) for m in ms]; n = 0
    for c in range(COLS):
        for r in range(ROWS):
            if c in (8, 9) or (6 <= c < 12 and 5 <= r < 9): continue
            x, s, th = at(-LN_ / 2 + c * MOD + MOD / 2); o = bpy.data.objects.new(f"vetra_{c}_{r}", ms[(c * 5 + r * 7 + c * r) % 9]); col.objects.link(o)
            j = ((c * 73856093 ^ r * 19349663) % 1000) / 1000 - .5                                    # laid by hand: a hair out, each one
            o.location = (x / 1000, -s / 1000 + j * .0006, (Z0 + r * MOD + 70) / 1000); o.rotation_euler = (j * .004, math.pi * ((c + r) % 2) * 1.0 + (math.pi / 2 if (c * 3 + r) % 4 == 1 else 0), 0)
            o.rotation_mode = "XYZ"; o.rotation_euler.z = -th + j * .003; n += 1
    mm = sc.objects["gb_mortar"].data.materials[0]; nt = mm.node_tree; b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")     # the sample's joints: a warm brown-grey, not black
    for l in list(b.inputs["Base Color"].links): nt.links.remove(l)
    b.inputs["Base Color"].default_value = (0.20, 0.155, 0.12, 1); b.inputs["Roughness"].default_value = 0.8
    return n
