# The bathroom vanity, scheme C rev 7 (AST-DR-021), as solids: every number is the drawing's. Left end = cupboard, right end =
# pull-out, marble bank between them standing 1 in proud and 1½ in taller. Fronts are full size, 2 mm apart, no borders.
L, DD, DE, CL, TOP, CT = 1524, 635, 610, 152, 724, 762          # length, depth at the marble, at the burl ends, floor gap, box top, marble top
B0, B1, AX, MID, SL, SUB, FR, J = 457, 1371, 914, 546, 18, 20, 25, 1     # the bank, the tap, where the two drawer rows meet, marble, ply under it, front, half a joint
PLY, BC = 18, 254
doc, des = newdoc()
look(des, "burl", ["Walnut - Semigloss", "Cherry - Semigloss", "Mahogany", "Walnut"], (112, 34, 18))
look(des, "marble", ["Marble - Crema Marfil", "Marble", "Marble - White"])
look(des, "ply", ["Birch", "Pine", "Maple"])
look(des, "steel", ["Stainless Steel - Brushed Linear Short", "Stainless Steel - Satin", "Stainless Steel"])
look(des, "ceramic", ["Porcelain - Glossy", "Porcelain", "Ceramic", "Paint - Enamel Glossy (White)"])

# ── left: the cupboard, 1 ft 6 wide. The door covers the whole front; hinges on the left, the handle by the marble ──
c = comp(des, "Left cupboard")
box(c, "side, outer", 0, 0, CL, PLY, DE - PLY, TOP - PLY, "burl"); box(c, "side, by the marble", B0 - PLY - 2, 0, CL, B0 - 2, DE - PLY, TOP - PLY, "ply")
box(c, "top", 0, 0, TOP - PLY, B0 - 2, DE - PLY, TOP, "burl"); box(c, "bottom", PLY, 0, CL, B0 - PLY - 2, DE - PLY, CL + PLY, "ply")
box(c, "back", PLY, 0, CL + PLY, B0 - PLY - 2, 12, TOP - PLY, "ply"); box(c, "shelf", PLY, 12, 430, B0 - PLY - 2, DE - PLY - 20, 448, "ply")
box(c, "DOOR", J, DE - PLY, CL, B0 - 1 - J, DE, TOP, "burl")
def handle(c, name, x, h, l, up):
    ends = [(x, h - l / 2), (x, h + l / 2)] if up else [(x - l / 2, h), (x + l / 2, h)]; e = 14
    far = [(x, h - l / 2 - e), (x, h + l / 2 + e)] if up else [(x - l / 2 - e, h), (x + l / 2 + e, h)]
    b = tcyl((far[0][0], DE + 30, far[0][1]), (far[1][0], DE + 30, far[1][1]), 6)
    union(b, *[tcyl((a, DE, q), (a, DE + 30, q), 5) for a, q in ends]); put(c, name, b, "steel")
handle(c, "door handle", 412, 560, 160, True)

# ── right: the pull-out, 6 in wide: the front is fixed to its own tall narrow box ──
c = comp(des, "Right pull-out"); x0, x1 = B1 + 2, L
box(c, "side, by the marble", x0, 0, CL, x0 + PLY, DE - PLY, TOP - PLY, "ply"); box(c, "side, outer", x1 - PLY, 0, CL, x1, DE - PLY, TOP - PLY, "burl")
box(c, "top", x0, 0, TOP - PLY, x1, DE - PLY, TOP, "burl"); box(c, "bottom", x0 + PLY, 0, CL, x1 - PLY, DE - PLY, CL + PLY, "ply"); box(c, "back", x0 + PLY, 0, CL + PLY, x1 - PLY, 12, TOP - PLY, "ply")
c = comp(des, "Right pull-out, the moving part"); a0, a1, e0, e1 = x0 + PLY + 13, x1 - PLY - 13, 40, DE - PLY
box(c, "PULL-OUT FRONT", x0 + J - 1, DE - PLY, CL, x1 - J, DE, TOP, "burl")
for n, h in (("lower tray", CL + 30), ("upper tray", 440)):
    t = tbox(a0, e0, h, a1, e1, h + 90); put(c, n, cut(t, tbox(a0 + 10, e0 + 10, h + 10, a1 - 10, e1 - 10, h + 200)), "ply")
put(c, "pull-out frame", union(tbox(a0, e0, CL + 24, a0 + 10, e0 + 40, TOP - 60), tbox(a0, e1 - 40, CL + 24, a0 + 10, e1, TOP - 60)), "ply")
handle(c, "pull-out handle", (x0 + x1) / 2, 650, 96, False)

# ── the marble bank: the box, hung on a cleat; three drawers push to open ──
c = comp(des, "Marble bank, box")
for n, a in (("side, left", B0), ("side, right", B1 - PLY)): box(c, n, a, 0, CL, a + PLY, DD - FR - 2, TOP, "ply")
box(c, "bottom", B0 + PLY, 0, CL, B1 - PLY, DD - FR - 2, CL + PLY, "ply"); box(c, "top", B0 + PLY, 18, TOP - PLY, B1 - PLY, DD - FR - 2, TOP, "ply")
box(c, "back", B0 + PLY, 18, CL + PLY, B1 - PLY, 30, TOP - PLY, "ply"); box(c, "wall cleat", B0 + PLY, 0, TOP - 100, B1 - PLY, 18, TOP - 40, "ply")
c = comp(des, "Marble top")
m = lambda d, h: W(B0, d, h)
extrude(c, "marble slab, mitred", [(0, CT), (DD, CT), (DD - SL, CT - SL), (0, CT - SL)], m, W(B0, 0, 0), D(1, 0, 0), B1 - B0, "marble")
extrude(c, "front strip, mitred", [(DD, CT), (DD, TOP + 0.5), (DD - SL, TOP + 0.5), (DD - SL, CT - SL)], m, W(B0, 0, 0), D(1, 0, 0), B1 - B0, "marble")
box(c, "ply under the slab", B0, 0, TOP, B1, DD - SL, CT - SL, "ply")
def marble_front(c, name, x0, x1, h0, h1):
    """a full-size front: 18 marble on 7 ply, its four edges turned back 1 in and mitred, so it reads as solid stone"""
    x0, x1, h0, h1 = x0 + J, x1 - J, h0 + J, h1 - J
    s = tbox(x0, DD - FR, h0, x1, DD, h1); put(c, name, cut(s, tbox(x0 + SL, DD - FR - 1, h0 + SL, x1 - SL, DD - SL, h1 - SL)), "marble")
    box(c, name + ", ply backing", x0 + SL, DD - FR, h0 + SL, x1 - SL, DD - SL, h1 - SL, "ply")
def drawer(c, name, x0, x1, d0, d1, h0, h1, t, pipe=None):
    """a drawer box; `pipe` = (x0, x1, depth): notched round the waste pipe"""
    b = cut(tbox(x0, d0, h0, x1, d1, h1), tbox(x0 + t, d0 + t, h0 + 12, x1 - t, d1 - t, h1 + 50))
    if pipe:
        n0, n1, nd = pipe; inx0, inx1 = max(x0, n0), min(x1, n1)
        union(b, tbox(inx0 - (t if n0 > x0 else 0), d0, h0, inx1 + (t if n1 < x1 else 0), nd + t, h1)); cut(b, tbox(inx0, d0 - 5, h0 - 5, inx1, nd, h1 + 50))
    put(c, name, b, "ply")
i0, i1 = B0 + PLY + 13, B1 - PLY - 13
for n, a, b, q in (("left", B0, AX, (AX - 100, AX + 100, 330)), ("right", AX, B1, (AX - 100, AX + 100, 330))):
    c = comp(des, f"Top drawer, {n}"); marble_front(c, f"TOP DRAWER FRONT, {n}", a, b, MID, TOP)
    drawer(c, "box", i0 if n == "left" else AX + 5, AX - 5 if n == "left" else i1, 92, DD - FR, MID + 30, TOP - 30, 15, q)
c = comp(des, "Big drawer"); marble_front(c, "BIG DRAWER FRONT", B0, B1, CL, MID)
drawer(c, "box", i0, i1, 92, DD - FR, CL + 30, 330, 15, (AX - 100, AX + 100, 330))
c = comp(des, "Drawer inside the big drawer")
box(c, "its front", i0 + 18, DD - 58, 393, i1 - 18, DD - 40, 520, "ply"); drawer(c, "box", i0 + 28, i1 - 28, 115, DD - 58, 356, 516, 12, (AX - 125, AX + 125, 355))

# ── the sink (a turned bowl, 16 in across, 4 in high), its waste, the wall tap ──
c = comp(des, "Sink"); R, H = 203, 102
revolve(c, "SINK BOWL", [(0, CT), (61, CT), ("B", (112, CT), (R, CT + 36), (R, CT + H)), ("A", (R - 6, CT + H + 4), (R - 12, CT + H)), ("B", (R - 12, CT + 46), (105, CT + 14), (58, CT + 14)), (0, CT + 14)], AX, BC, "ceramic")
put(c, "waste", tcyl((AX, BC, CT + 14), (AX, BC, CT + 18), 22), "steel")
c = comp(des, "Wall tap"); h = 944
put(c, "spout", union(tbox(AX - 11, 0, h + 8, AX + 11, 229, h + 30), tbox(AX - 11, 207, h - 25, AX + 11, 229, h + 8)), "steel"); put(c, "plate", tbox(AX - 30, 0, h - 15, AX + 30, 8, h + 45), "steel")

o = ROOT + "/build/fusion/"
shot(o + "vanity-1.png", (2350, 2600, 1500), (800, 300, 480), fit=False, ext=1900)
shot(o + "vanity-front.png", (L / 2, 4000, 560), (L / 2, 0, 560), persp=False, ext=1500)
shot(o + "vanity-top.png", (L / 2, 320, 4000), (L / 2, 320, 0), up=(0, -1, 0), persp=False, ext=1300)
# out it comes: the door open, the pull-out and two drawers pulled, for one picture; then all shut again
def occ(n): return next(x for x in des.rootComponent.allOccurrences if x.component.name.startswith(n))
moved = []
def shift(o_, d):
    t = ac.Matrix3D.create(); q = D(0, d, 0); q.scaleBy(0.1); t.translation = q; o_.transform2 = t; moved.append(o_)
try:
    shift(occ("Right pull-out, the"), 330); shift(occ("Top drawer, right"), 220); shift(occ("Big drawer"), 330); shift(occ("Drawer inside"), 260)
    b = [x for x in occ("Left cupboard").component.bRepBodies if x.name in ("DOOR", "door handle")]
    oc = ac.ObjectCollection.create(); [oc.add(x) for x in b]
    def turn(a):
        m_ = ac.Matrix3D.create(); m_.setToRotation(math.radians(a), D(0, 0, 1), W(0, DE, 0)); k = occ("Left cupboard").component.features.moveFeatures
        i = k.createInput2(oc); i.defineAsFreeMove(m_); k.add(i)
    turn(-80); shot(o + "vanity-open.png", (2350, 2600, 1500), (800, 400, 480), ext=2100); turn(80)
except Exception as e: print("open picture:", e)
for q in moved: q.transform2 = ac.Matrix3D.create()
shot(o + "vanity-1.png", (2350, 2600, 1500), (800, 300, 480), ext=1900)
bodies = [(cc.name, b.name, round(b.volume, 1), b.isSolid) for cc in des.allComponents for b in cc.bRepBodies]
bb = des.rootComponent.boundingBox
result = {"bodies": len(bodies), "not solid": [b for b in bodies if not b[3]], "looks": {k: v.name for k, v in LOOK.items()}, "size mm": [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1), round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], "zup": ZUP, "secs": round(time.time() - T0, 1)}
opt = des.exportManager.createFusionArchiveExportOptions(o + "vanity.f3d"); des.exportManager.execute(opt)
