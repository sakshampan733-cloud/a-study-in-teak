# The study wall as ONE solid to print standing up, as it stands in the room (owner, 14 Dec: Bambu, 0.2 nozzle, lightning
# infill). Runs after studywall.py in the same design. Real size here; tools/fusion/stl_finish.py scales and checks it.
#   python3 tools/fusion/run.py tools/fusion/studywall.py tools/fusion/studywall_print.py
# Not printed: the lamps, the picture light, the spots and niche lights, the glass (the window is open). Helped a little so
# a 0.2 mm nozzle can draw them: the joints round the doors (6 mm wide real), the darts, the window's bars.
t1 = time.time()
SK = {"glass", "brass", "shade", "plaster"}; SKIP = ("shelf", "string of pearls")
def take(cn): return [b for cc in des.allComponents if cc.name.startswith(cn) for b in cc.bRepBodies if b.appearance.name not in SK and not b.name.startswith(SKIP)]
wall = cut(tbox(0, -160, 0, WW, 1, HH), tbox(wx0, -300, 737, WW + 10, 50, 2388))
S = wall; done = []; bad = []
def add(t, n):
    global S
    try:
        if not tb.booleanOperation(S, t, U): bad.append(n)
    except Exception as e: bad.append((n, str(e)[:60]))
# the insides, filled: cupboards, the space over the bookcase and the middle, behind the cornice
for a, b in BAYS: add(tbox(a, 0, 0, b, 225, BH), "toe space fill"); add(tbox(a, 0, 100, b, 246, BH), "cupboard fill")
add(tbox(0, 0, yOpen + 90, BAYS[0][1], 270, yEnt), "over the bookcase"); add(tbox(BAYS[1][0], 0, yOpen + 5, BAYS[1][1], 270, yEnt), "over the middle"); add(tbox(BAYS[1][0], 0, TOPC - 5, BAYS[1][1], 20, yOpen + 10), "behind the panel")
for cn in ("Cupboards", "Counter", "Pillar", "Bookcase", "Middle", "Window", "Cornice"):
    for b in take(cn):
        add(tb.copy(b), cn + ": " + b.name)
for y in (966, 1246, 1526, 1806): add(tbox(55, 10, y - 24, BAYS[0][1] - 55, 278, y), "shelf")
add(tbox(mid - 10, -145, 760, mid + 10, -85, 2360), "window's middle post"); add(tbox(WW - 20, -150, TOPC, WW, 280, yWin + 5), "right lining"); add(tbox(wx0 - 5, -150, yWin, WW, 5, 2395), "over the window, behind its lining"); add(tbox(wx0 - 5, -150, 700, WW, 5, 737), "under the sill")
# the pearls: a touch fuller, so each one prints as a bead
pe, co = round_rect(fa0, fb0, fa1, fb1, 80, 14, 7)
q = None
for x, h in [(x, h) for x, h, _ in pe] + co: b = tsph((x, 27, h), 5.2); q = b if q is None else union(q, b)
add(q, "pearls")
# the joints: a groove round every door, 6 wide, 10 deep
for n, (a, b) in zip(("bookcase", "painting", "window"), BAYS):
    i = n != "bookcase"; j = n != "window"; a2, b2 = a + (PED if i else 0) + 20, b - (PED if j else 0) - 20; m = (a2 + b2) / 2; h0, h1 = 120, BH - 20
    for p0, p1 in ((a2, m - 4), (m + 4, b2)):
        g = cut(tbox(p0 - 5, 245, h0 - 5, p1 + 5, 262, h1 + 5), tbox(p0 + 1, 240, h0 + 1, p1 - 1, 300, h1 - 1)); cut(S, g)
        hx = p1 - 19 if p0 == a2 else p0 + 19; add(union(tcyl((hx, 250, h1 - 130), (hx, 266, h1 - 130), 8), tcyl((hx, 250, h1 - 146), (hx, 261, h1 - 146), 6)), "handle")
add(tbox(0, 0, 0, WW, 100, 5), "floor line")
for cc in des.allComponents:
    for b in cc.bRepBodies: b.isLightBulbOn = False
c = comp(des, "PRINT"); P = put(c, "STUDY WALL, one solid", S, "plaster")
o = ROOT + "/build/fusion/"; em = des.exportManager; x = em.createSTLExportOptions(P, o + "print-real.stl")
x.meshRefinement = af.MeshRefinementSettings.MeshRefinementCustom; x.surfaceDeviation = 0.12; x.normalDeviation = 10; x.maximumEdgeLength = 5000; x.aspectRatio = 100; x.isBinaryFormat = True; x.sendToPrintUtility = False
em.execute(x)
shot(o + "print-3d.png", (6200, 5200, 2500), (2300, 100, 1330), 2400, 1500, ext=4300)
shot(o + "print-mid.png", (2100, 2600, 1700), (2150, 100, 1500), 2000, 1400, ext=1700)
shot(o + "print-corner.png", (fa0 + 120, 700, fb1 + 60), (fa0 + 70, 25, fb1 - 55), 1800, 1200, ext=230)
shot(o + "print-back.png", (-1500, -5200, 2500), (2300, 0, 1330), 2000, 1300, ext=4600)
bb = P.boundingBox
result = {"lumps": P.lumps.count, "solid": P.isSolid, "shells": P.shells.count, "faces": P.faces.count, "volume L": round(P.volume / 1000, 1), "failed": bad, "size": [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1), round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], "secs": round(time.time() - t1, 1)}
em.execute(em.createFusionArchiveExportOptions(o + "studywall-print.f3d"))
