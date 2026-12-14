# The study wall (AST-DR-041/044/052: no arches) as solids, from the drawing's own numbers. EDGE=A|B|C|D picks the moulding
# over the cupboards, FRAME=1|2|3 the long frames, DOOR=1|2|3 the cupboard doors (the owner picked C, 1, 1 on 14 Dec).
EDGE, FRAME, DOOR = ARGS.get("EDGE", "C"), ARGS.get("FRAME", "1"), ARGS.get("DOOR", "1")
WW, HH, TOPC, EH = 4547, 2769, 686, 90                      # wall, ceiling, counter top, the edge's height
BH = TOPC - EH                                              # cupboard carcass height
x1a, x1b = 1489, 1729                                       # left pillar
zone0 = WW - 1289; x2a, x2b = zone0 - 240, zone0; wx0 = zone0 + 70   # right pillar, the window's trim, the window
BAYS = [(0, x1a), (x1b, x2a), (zone0, WW)]; PIL = [(x1a, x1b), (x2a, x2b)]
yEnt = HH - 307; yCap = yEnt - 120; yBand = yEnt - 360; yOpen = yBand - 40; yWin = 2388 - 51
dF = 320; PED, PEDF = 25, 330
doc, des = newdoc()
look(des, "teak", ["Cherry"])
look(des, "brass", ["Brass - Polished"]); look(des, "glass", ["Glass - Window"])
look(des, "plaster", ["Plastic - Matte (White)"]); look(des, "shade", ["Fabric (White)"])
look(des, "gilt", ["Gold - Polished"]); look(des, "canvas", ["Plastic - Matte (Green)"], (110, 120, 92))

# ═════ the mouldings, as true curves: [out, up] or [across, proud] ═════
OG = lambda w, h: [(0, 0), (0, h * .45), ("A", (w * .18 * (1 - math.cos(math.pi / 4)), h * .45 + h * .55 * math.sin(math.pi / 4)), (w * .18, h)),
                   ("S", [(w * .18 + w * .82 * u, h * (1 - .5 * (1 - math.cos(math.pi * u))) * .92 + h * .08 * (1 - u)) for u in (.2, .4, .5, .6, .8, 1)])]
def PANEL(k, sq=1):     # the right wall's layered panel moulding, 72 × 26
    q = lambda a, b: (a * k, b * k); r = math.sqrt(.5)
    return [q(0, 0), q(0, 8), ("S", [q(10 - 10 * math.cos(t), 8 + 18 * math.sin(t)) for t in (math.pi / 6, math.pi / 3, math.pi / 2)]), q(22, 26), q(22, 20),
            ("S", [q(22 + 20 * math.sin(t), 20 - 8 * (1 - math.cos(t))) for t in (math.pi / 6, math.pi / 3, math.pi / 2)]), q(48, 12),
            ("S", [q(54 - 6 * math.cos(t), 12 + 4 * math.sin(t)) for t in (math.pi / 4, math.pi / 2, math.pi * .75, math.pi)]), q(60, 6),
            ("S", [q(60 + 12 * math.sin(t), 6 * math.cos(t)) for t in (math.pi / 6, math.pi / 3, math.pi / 2)])]
def sc(p, q, n=5): return ("S", [(p[0] + (q[0] - p[0]) * (.5 - .5 * math.cos(math.pi * i / n)), p[1] + (q[1] - p[1]) * i / n) for i in range(1, n + 1)])
def ell(cx, cy, rx, ry, a0, a1, n=4): return ("S", [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(1, n + 1)])
def flipA():            # option A: that panel moulding on its side, its heavy roll at the top
    g = lambda a, b: (b * .96, EH - a * 1.25)
    return [g(72, 0), ("S", [g(60 + 12 * math.sin(t), 6 * math.cos(t)) for t in (math.pi / 3, math.pi / 6, 0)]), g(60, 12),
            ("S", [g(54 - 6 * math.cos(t), 12 + 4 * math.sin(t)) for t in (math.pi * .75, math.pi / 2, math.pi / 4, 0)]), g(42, 12),
            ("S", [g(22 + 20 * math.sin(t), 20 - 8 * (1 - math.cos(t))) for t in (math.pi / 3, math.pi / 6, 0)]), g(22, 26), g(10, 26),
            ("S", [g(10 - 10 * math.cos(t), 8 + 18 * math.sin(t)) for t in (math.pi / 3, math.pi / 6, 0)]), g(0, 0)]
nose = [(18, 65), ell(12.5, 77.5, 12.5, 12.5, -64, 90, 6)]
EDGES = {"A": flipA(),
  "B": [(0, 0), sc((0, 0), (4, 12)), (4, 17), ell(4, 23, 7, 6, -90, 90), (4, 33), (9, 33), (9, 38), ("S", [(18 - 12 * math.sin(t), 38 + 22 * math.cos(t)) for t in (math.pi / 3, math.pi / 6, 0)]), *nose],
  "C": [(0, 0), (3, 0), (3, 8), ell(3, 14, 6.5, 6, -90, 90), (3, 25), (6, 25), (6, 31), sc((6, 31), (21, 76), 7), (25, 76), (25, 88), (23, 90)],
  "D": [(0, 0), ("S", [(7 - 7 * math.sin(t), 11 * math.cos(t)) for t in (math.pi / 3, math.pi / 6, 0)]), (12, 11), (12, 15), (7, 15), (7, 37), (12, 37), (12, 41), ("S", [(18 - 8 * math.sin(t), 41 + 19 * math.cos(t)) for t in (math.pi / 3, math.pi / 6, 0)]), *nose]}
CROWN = [(0, 0), (12, 0), (12, 14), (20, 14), (20, 40), (10, 40), (10, 160), ("B", (22, 164), (18, 179), (30, 185)), (30, 207), (42, 207), ("B", (46, 233), (66, 242), (80, 242)), ("B", (98, 248), (96, 282), (116, 292)), (120, 292), (120, 307)]
q45 = lambda cx, cy, r: ("A", (cx + r * math.sqrt(.5), cy + r * math.sqrt(.5)), (cx, cy + r))
BASE = [(0, 0), (18, 0), (18, 26), q45(14, 26, 4), (12, 30), (12, 44), q45(8, 44, 4), (6, 48), (6, 59), q45(3, 59, 3)]
CAP = [(0, 0), (4, 0), (4, 4), ("A", (9, 9), (4, 14)), (4, 18), (0, 18), (0, 50), ("B", (2, 64), (12, 72), (12, 80)), (16, 80), (16, 94), (22, 94), (22, 120)]
PLINTH = [(0, 0), (12, 0), (12, 70), ("B", (11, 80), (6, 88), (4, 90)), (4, 100)]
PFRAME = [(0, 0), (0, 25), (14, 25), (14, 18), (30, 18), (30, 10), (38, 10), (38, 12), (39.5, 13.5), (41.5, 13.5), (43, 12), (43, 10), (62, 10), (62, 12), (63.5, 13.5), (65.5, 13.5), (67, 12), (67, 10), (70, 10), (70, 0)]
def backed(sh, b): return sh + [(-b, sh[-1][1] if not isinstance(sh[-1][0], str) else (sh[-1][1][-1][1] if sh[-1][0] == "S" else sh[-1][-1][1])), (-b, 0)]   # the same moulding with `b` of timber behind it

def ring(c, name, sh, x0, h0, x1, h1, d, lk="teak"):
    """a moulding mitred round a rectangle on an upright face at depth d; its section is [across, inward; proud]"""
    return run_along(c, name, sh, [(x1, d, h0), (x0, d, h0), (x0, d, h1), (x1, d, h1)], (0, 1, 0), lk, closed=True)
def field(c, name, x0, h0, x1, h1, d, g, lk="teak"):
    """a raised field: its bevel starts g[0] in, ends g[1] in, g[2] proud"""
    a, b, p = g; m = lambda x, h: W(x, d, h)
    return extrude(c, name, [(x0 + a, h0 + a), (x1 - a, h0 + a), (x1 - a, h1 - a), (x0 + a, h1 - a)], m, W(0, d, 0), D(0, 1, 0), p, lk, taper=-math.degrees(math.atan((b - a) / p)))
def beads(c, name, pts, r, lk="teak"):
    one = None; t0 = tsph((0, 0, 0), r)
    for p in pts:
        b = tmove(t0, *p); one = b if one is None else union(one, b)
    return put(c, name, one, lk)
def round_rect(x0, h0, x1, h1, at, pitch, corner):
    a0, a1, b0, b1 = x0 + at, x1 - at, h0 + at, h1 - at; out = []
    for p, q in (((a0, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0))):
        LL = math.dist(p, q); n = max(1, round((LL - 2 * corner) / pitch)); u = ((q[0] - p[0]) / LL, (q[1] - p[1]) / LL)
        out += [(p[0] + u[0] * (corner + (LL - 2 * corner) * (i + .5) / n), p[1] + u[1] * (corner + (LL - 2 * corner) * (i + .5) / n), u[0] != 0) for i in range(n)]
    return out, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
def framed(c, name, kind, where, x0, h0, x1, h1, d):
    """frame option 1–3 on a long panel ("band") or a cupboard door ("door"), outer edge at the rectangle"""
    if kind == "1":
        w, p, g = (32, 14, (37, 45, 6)) if where == "band" else (24, 14, (33, 57, 9))
        ring(c, name + " moulding", OG(w, p), x0, h0, x1, h1, d); field(c, name + " raised middle", x0, h0, x1, h1, d, g); return
    ring(c, name + " moulding", PANEL(.8 if kind == "2" else .72), x0, h0, x1, h1, d)
    if kind == "3":
        a, b = round_rect(x0, h0, x1, h1, 62, 9, 4.5); beads(c, name + " pearls", [(x, d + 1, h) for x, h, _ in a] + [(x, d + 1, h) for x, h in b], 3.6)

# ═════ cupboards ═════
for n, (a, b) in zip(("bookcase", "painting", "window"), BAYS):
    c = comp(des, f"Cupboards under the {n}"); i = n != "bookcase"; j = n != "window"
    a2, b2 = a + (PED if i else 0) + 20, b - (PED if j else 0) - 20; mid = (a2 + b2) / 2; h0, h1 = 120, BH - 20
    box(c, "bottom", a, 0, 100, b, 233, 118, "teak"); box(c, "back", a, 0, 118, b, 9, BH, "teak"); box(c, "shelf", a2, 18, 360, b2, 227, 378, "teak")
    for m_, (p, q) in (("left", (a, a2)), ("right", (b2, b))): box(c, f"side, {m_}", p, 9, 118, q, 233, BH, "teak")
    fr = cut(tbox(a, 233, 100, b, 255, BH), tbox(a2 - 2, 200, h0 - 2, b2 + 2, 300, h1 + 2)); put(c, "face frame", fr, "teak")
    box(c, "plinth, set back", a, 18, 0, b, 225, 100, "teak")
    for m_, (p, q, hx) in (("left", (a2, mid - 4, -19)), ("right", (mid + 4, b2, 19))):
        box(c, f"DOOR, {m_}", p, 233, h0, q, 255, h1, "teak"); framed(c, f"door {m_}", DOOR, "door", p + 38, h0 + 38, q - 38, h1 - 38, 255)
        x = q + hx if hx < 0 else p + hx; h = h1 - 130
        k = tcyl((x, 255, h), (x, 258, h), 7); union(k, tcyl((x, 258, h), (x, 264, h), 2.5), tsph((x, 264, h), 4)); put(c, f"handle, {m_}", union(k, tcyl((x - 8, 262, h - 4), (x - 5, 262, h - 18), 1.3), tcyl((x + 8, 262, h - 4), (x + 5, 262, h - 18), 1.3), tcyl((x - 5, 262, h - 18), (x + 5, 262, h - 18), 1.6), tcyl((x - 8, 262, h - 4), (x + 8, 262, h - 4), 1.3)), "brass")

# ═════ the counter: one slab, its edge running wall to wall and round both pedestals ═════
c = comp(des, "Counter"); p = [(0, 255)]
for a, b in PIL: p += [(a - PED, 255), (a - PED, PEDF), (b + PED, PEDF), (b + PED, 255)]
p += [(WW, 255)]
s = extrude(c, "counter slab", [(0, 0)] + p + [(WW, 0)], lambda x, d: W(x, d, BH), W(0, 0, BH), D(0, 0, 1), EH, "teak")
e = run_along(c, "EDGE MOULDING " + EDGE, backed(EDGES[EDGE], 20), [(x, d, BH) for x, d in p], (0, 0, 1), "teak"); join(c, "counter with edge " + EDGE, s, e)
if EDGE == "D":
    pts = []
    for (xa, da), (xb, db) in zip(p, p[1:]):
        ux, ud = (xb > xa) - (xb < xa), (db > da) - (db < da); ox, od = -ud, ux          # out is to the right, walking left to right with the room ahead
        LL = math.dist((xa, da), (xb, db)); n = max(1, round(LL / 15)); pts += [(xa + ux * LL * (k + .5) / n + ox * 9.5, da + ud * LL * (k + .5) / n + od * 9.5, BH + 26) for k in range(n)]
    beads(c, "edge pearls", pts, 6)

# ═════ pillars ═════
for n, (a, b) in zip(("left", "right"), PIL):
    c = comp(des, f"Pillar, {n}"); p0, p1 = a - PED, b + PED
    box(c, "pedestal", p0, 0, 0, p1, PEDF, BH, "teak"); run_along(c, "pedestal plinth", backed(PLINTH, 10), [(p0, 225, 0), (p0, PEDF, 0), (p1, PEDF, 0), (p1, 225, 0)], (0, 0, 1), "teak")
    ring(c, "pedestal panel moulding", OG(24, 12), p0 + 30, 140, p1 - 30, BH - 40, PEDF)
    sh = tbox(a, 0, TOPC, b, dF, yEnt); pit = 210 / 9; f0, f1 = TOPC + 105, yCap - 40; r = 16.33 / 2
    for k in range(9):
        x = a + 15 + pit * (k + .5); cut(sh, union(tcyl((x, dF, f0 + r), (x, dF, f1 - r), r), tsph((x, dF, f0 + r), r), tsph((x, dF, f1 - r), r)))
    put(c, "fluted shaft", sh, "teak")
    run_along(c, "foot", backed(BASE, 10), [(a, 60, TOPC), (a, dF, TOPC), (b, dF, TOPC), (b, 60, TOPC)], (0, 0, 1), "teak")
    run_along(c, "head", backed(CAP, 10), [(a, 60, yCap), (a, dF, yCap), (b, dF, yCap), (b, 60, yCap)], (0, 0, 1), "teak")

# ═════ bookcase ═════
def niches(a, b): w = (b - a - 4 * 57) / 3; return [(a + 57 + i * (w + 57), a + 57 + i * (w + 57) + w) for i in range(3)]
def soffit(c, a, b, d0, d1, h0, h1, na, nb, yc, lights):
    t = tbox(a, d0, h0, b, d1, h1); [cut(t, tbox(u, yc - 90, h0 - 5, v, yc + 90, h0 + 90)) for u, v in niches(na, nb)]; put(c, "flat underside, three niches", t, "teak")
    for u, v in niches(na, nb): put(c, "niche light", tcyl(((u + v) / 2, yc, h0 + 87), ((u + v) / 2, yc, h0 + 90), 26), "brass")
c = comp(des, "Bookcase"); a, b = BAYS[0]
box(c, "back", 60, 0, TOPC, b - 60, 18, yOpen, "teak"); box(c, "side, left", 0, 0, TOPC, 60, 280, yOpen, "teak"); box(c, "side, right", b - 60, 0, TOPC, b, 280, yOpen, "teak")
for k, y in enumerate((966, 1246, 1526, 1806)):          # even: five spaces of 256 between boards of 24 (two 12 mm plies)
    box(c, f"shelf {k + 1}", 60, 18, y - 24, b - 60, 278, y, "teak"); t = c.bRepBodies.itemByName(f"shelf {k + 1}")
    q = tb.copy(t); cut(q, tbox(80, 226, y - 30, b - 80, 242, y - 18)); t.deleteMe(); put(c, f"shelf {k + 1}, light groove under", q, "teak")
soffit(c, 0, b, 0, 280, yOpen, yOpen + 160, 60, b - 60, 149, True); box(c, "panel over it", 0, 258, yOpen + 160, b, 280, yEnt, "teak"); box(c, "back, above", 0, 0, yOpen + 160, b, 18, yEnt, "teak")
box(c, "rail", 0, 280, yOpen, b, 284, yBand, "teak"); framed(c, "LONG FRAME", FRAME, "band", a + 60, yBand + 45, b - 60, yEnt - 45, 280)

# ═════ the middle: panel, skirting, the carved frame with its eggs and pearls, the painting ═════
c = comp(des, "Middle"); a, b = BAYS[1]; pcx = (a + b) / 2
box(c, "panel", a, 7, TOPC, b, 25, yEnt, "teak")
extrude(c, "skirting", [(25, 0), (45, 0), (45, 112), (37, 120), (25, 120)], lambda d, h: W(a, d, TOPC + h), W(a, 0, 0), D(1, 0, 0), b - a, "teak")
fa0, fa1, fb0, fb1 = a + 80, b - 80, TOPC + 180, yOpen - 60; pcy = (fb0 + fb1) / 2
ring(c, "CARVED FRAME", PFRAME, fa0, fb0, fa1, fb1, 25)
eg, co = round_rect(fa0, fb0, fa1, fb1, 52.5, 25, 14)
eh = revolve(c, "egg", [(0, -7.5), ("S", [(6 * math.cos(math.radians(t)), 7.5 * math.sin(math.radians(t))) for t in (-60, -30, 0, 30, 60, 90)])], 0, 0); t0 = tb.copy(eh); eh.deleteMe()
t1 = tb.copy(t0); m_ = ac.Matrix3D.create(); m_.setToRotation(math.pi / 2, D(0, 1, 0), W(0, 0, 0)); tb.transform(t1, m_)
one = None
for x, h, flat in eg:
    q = tmove(t0 if flat else t1, x, 35, h); one = q if one is None else union(one, q)
for k in range(len(eg) - 1):          # the darts, between the eggs
    (x, h, f_), (x_, h_, g_) = eg[k], eg[k + 1]
    if f_ == g_ and math.dist((x, h), (x_, h_)) < 40: mx, mh = (x + x_) / 2, (h + h_) / 2; w, v = (1.4, 8) if f_ else (8, 1.4); union(one, tbox(mx - w, 34, mh - v, mx + w, 39, mh + v))
for x, h in co: union(one, tsph((x, 33, h), 8.5))
put(c, "egg and dart", one, "teak")
pe, co = round_rect(fa0, fb0, fa1, fb1, 80, 12, 6); beads(c, "string of pearls", [(x, 28, h) for x, h, _ in pe] + [(x, 28, h) for x, h in co], 4)
x0, x1, h0, h1 = pcx - 430, pcx + 430, pcy - 320, pcy + 320
g = cut(tbox(x0, 25, h0, x1, 80, h1), tbox(x0 + 50, 40, h0 + 50, x1 - 50, 100, h1 - 50)); cut(g, tbox(x0 + 14, 68, h0 + 14, x1 - 14, 100, h1 - 14)); put(c, "painting's frame", g, "gilt"); box(c, "painting", x0 + 50, 40, h0 + 50, x1 - 50, 60, h1 - 50, "canvas")
put(c, "picture light", union(tbox(pcx - 20, 25, h1 + 60, pcx + 20, 37, h1 + 100), tcyl((pcx, 37, h1 + 80), (pcx, 130, h1 + 80), 5), tbox(pcx - 230, 125, h1 + 70, pcx + 230, 205, h1 + 92)), "brass")
box(c, "underside", a, 25, yOpen, b, 280, yOpen + 18, "teak"); box(c, "panel over it", a, 258, yOpen + 18, b, 280, yEnt, "teak"); box(c, "rail", a, 280, yOpen, b, 284, yBand, "teak")
for s_ in (-300, 300): put(c, "spot", tcyl((pcx + s_, 150, yOpen - 3), (pcx + s_, 150, yOpen), 26), "brass")
framed(c, "LONG FRAME", FRAME, "band", a + 60, yBand + 45, b - 60, yEnt - 45, 280)

# ═════ the window ═════
c = comp(des, "Window"); a, b = BAYS[2]
box(c, "side by the pillar", a, 0, TOPC, wx0, 280, yWin, "teak"); box(c, "lining, right", WW - 12, -80, TOPC, WW, 280, yWin, "teak"); box(c, "sill", wx0, -80, 721, WW, 0, 737, "teak"); box(c, "under the sill", wx0, 0, TOPC, WW - 12, 12, 737, "teak")
soffit(c, a, WW, 0, 280, yWin, yEnt, wx0, WW, 140, True); box(c, "head lining", wx0, -80, yWin, WW, 0, yWin + 18, "teak")
for t in ("flat underside, three niches",): q = c.bRepBodies.itemByName(t); k = tb.copy(q); cut(k, tbox(wx0, 12, yWin - 5, WW - 12, 32, yWin + 20)); q.deleteMe(); put(c, "flat underside, niches and curtain track", k, "teak")
TR = [(0, 0), (0, 15), ("A", (3 - 3 * math.sqrt(.5), 15 + 3 * math.sqrt(.5)), (3, 18)), (20, 18), (20, 12), (40, 12), (40, 6), (70, 6), (70, 0)]
run_along(c, "WINDOW TRIM", TR, [(a, 280, TOPC), (a, 280, yWin + 70), (WW, 280, yWin + 70)], (0, 1, 0), "teak")
fi, fo, r = -80, -150, 51; mid = (wx0 + WW) / 2; hg = 2388 - 737 - 102
for n, (p, q) in (("left", (wx0, mid)), ("right", (mid, WW))):
    f_ = cut(tbox(p, fo, 737, q, fi, 2388), tbox(p + r if n == "left" else p + 5, fo - 5, 737 + r, q - 5 if n == "left" else q - r, fi + 5, 2388 - r))
    g0, g1 = (p + r, q - 5) if n == "left" else (p + 5, q - r); m = (g0 + g1) / 2
    union(f_, tbox(m - 9, fo + 10, 737 + r, m + 9, fi - 10, 2388 - r), *[tbox(g0, fo + 10, 737 + r + hg * k / 3 - 9, g1, fi - 10, 737 + r + hg * k / 3 + 9) for k in (1, 2)])
    put(c, f"casement, {n}", f_, "teak"); box(c, f"glass, {n}", g0, -118, 737 + r, g1, -112, 2388 - r, "glass")

# ═════ the cornice: wall to wall, stepping out over each pillar ═════
c = comp(des, "Cornice"); p = [(0, 280)]
for a, b in PIL: p += [(a - 22, 280), (a - 22, dF), (b + 22, dF), (b + 22, 280)]
p += [(WW, 280)]
s = extrude(c, "timber behind", [(0, 0)] + p + [(WW, 0)], lambda x, d: W(x, d, yEnt), W(0, 0, yEnt), D(0, 0, 1), 307, "teak")
e = run_along(c, "cornice moulding", backed(CROWN, 20), [(x, d, yEnt) for x, d in p], (0, 0, 1), "teak"); join(c, "CORNICE", s, e)
def run(a, b): n = max(2, round((b - a - 12) / 20) + 1); return [a + i * (b - a - 12) / (n - 1) for i in range(n)]
t0 = tbox(0, 29, 188, 12, 42, 204); one = None; bk = [(a - 22, b + 22) for a, b in PIL]
for lo, hi, d in [(8, bk[0][0] - 50, 280), (bk[0][1] + 50, bk[1][0] - 50, 280), (bk[1][1] + 50, WW - 8, 280)] + [(a - 42, b + 42, dF) for a, b in bk]:
    for x in run(lo, hi): q = tmove(t0, x, d, yEnt); one = q if one is None else union(one, q)
put(c, "little blocks", one, "teak")

# ═════ the lamps: a brass plate, two arms, ivory collars, small shades ═════
for n, (a, b) in zip(("left", "right"), PIL):
    c = comp(des, f"Lamp, {n}"); cx, y = (a + b) / 2, 1290; m = lambda x, h: W(x, dF, h)
    extrude(c, "plate", [(cx - 22, y + 70), (cx + 22, y + 70), (cx + 34, y + 50), (cx + 34, y - 50), (cx + 22, y - 70), (cx - 22, y - 70), (cx - 34, y - 50), (cx - 34, y + 50)], m, W(0, dF, 0), D(0, 1, 0), 10, "brass")
    put(c, "boss", union(tcyl((cx, dF + 10, y), (cx, dF + 70, y), 8), tsph((cx, dF + 70, y), 12)), "brass")
    for s_ in (-1, 1):
        ax = cx + s_ * 160; pts = [(cx + s_ * u, y + v) for u, v in ((0, 0), (30, -6), (62, -42), (92, -76), (118, -78), (142, -56), (156, -14), (160, 44))]
        arm = None
        for (u, v), (u2, v2) in zip(pts, pts[1:]): q = union(tcyl((u, dF + 70, v), (u2, dF + 70, v2), 5), tsph((u2, dF + 70, v2), 5)); arm = q if arm is None else union(arm, q)
        put(c, "arm", arm, "brass"); revolve(c, "collar", [(0, y + 42), ("S", [(30 * math.cos(math.radians(t)), y + 62 + 20 * math.sin(math.radians(t))) for t in (-60, -30, 0, 30, 60, 90)])], ax, dF + 70, "plaster")
        put(c, "socket", tcyl((ax, dF + 70, y + 80), (ax, dF + 70, y + 98), 22), "brass")
        put(c, "shade", cut(tcyl((ax, dF + 70, y + 96), (ax, dF + 70, y + 206), 70, 50), tcyl((ax, dF + 70, y + 90), (ax, dF + 70, y + 212), 66, 46)), "shade")

# the room's own wall, behind it all
c = comp(des, "Room wall"); w_ = cut(tbox(0, -230, 0, WW, 0, HH), tbox(wx0, -300, 737, WW + 10, 50, 2388)); put(c, "brick wall", w_, "plaster")

o = ROOT + "/build/fusion/"; tag = f"studywall-{EDGE}{FRAME}{DOOR}"
shot(o + tag + "-front.png", (WW / 2, 9000, 1380), (WW / 2, 0, 1380), 2400, 1500, persp=False, ext=4700)
shot(o + tag + "-3d.png", (6200, 5600, 2300), (2300, 100, 1330), 2400, 1500, ext=5200)
shot(o + tag + "-edge.png", (1150, 1250, 1050), (1500, 300, 640), 1800, 1200, ext=520)
shot(o + tag + "-cornice.png", (900, 1400, 1900), (1500, 330, 2560), 1800, 1200, ext=760)
bodies = [(cc.name, b.name, b.isSolid) for cc in des.allComponents for b in cc.bRepBodies]; bb = des.rootComponent.boundingBox
out_ = [(cc.name, b.name, round(b.boundingBox.minPoint.x * 10, 1), round(b.boundingBox.maxPoint.x * 10, 1)) for cc in des.allComponents for b in cc.bRepBodies if b.boundingBox.minPoint.x < -0.01 or b.boundingBox.maxPoint.x > WW / 10 + 0.01]
result = {"past the ends": out_, "bodies": len(bodies), "not solid": [b for b in bodies if not b[2]], "looks": {k: v.name for k, v in LOOK.items()}, "size mm": [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1), round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], "secs": round(time.time() - T0, 1)}
opt = des.exportManager.createFusionArchiveExportOptions(o + tag + ".f3d"); des.exportManager.execute(opt)
