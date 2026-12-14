# Plain shaded pictures of the study wall for the drawings: every moulding up close, each edge drawn, no wood grain, so they
# print well in black and white. Runs after studywall.py in the same design:
#   python3 tools/fusion/run.py tools/fusion/studywall.py tools/fusion/studywall_pics.py
import os
o = ROOT + "/build/fusion/pics/"; os.makedirs(o, exist_ok=True)
def weld(cn, *starts):                                                                  # one board in the room: no joint line in the picture
    cc = next(q for q in des.allComponents if q.name.startswith(cn)); t = None; old = [b for b in cc.bRepBodies if b.name.startswith(starts)]
    for b in old: k = tb.copy(b); t = k if t is None else union(t, k)
    for b in old: b.deleteMe()
    put(cc, "face", t, "plaster")
weld("Bookcase", "flat underside", "panel over it", "side", "back"); weld("Middle", "underside", "panel over it"); weld("Window", "flat underside", "side by", "panel over")
for cc in des.allComponents:
    for b in cc.bRepBodies:
        if b.appearance.name == "glass": b.isLightBulbOn = False
        else: b.appearance = LOOK["plaster"]
for oc in des.rootComponent.occurrences: oc.isLightBulbOn = not oc.component.name.startswith("Room wall")
vp = app.activeViewport; R = {}
def style(n): vp.visualStyle = n
EDGES_ON, PLAIN = ac.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle, ac.VisualStyles.ShadedVisualStyle
style(PLAIN)
shot(o + "front.png", (WW / 2, 9000, 1380), (WW / 2, 0, 1380), 4800, 3000, persp=False, ext=4700)      # goes under the elevation
style(EDGES_ON)
def near(name, target, off, ext, w=2400, h=1800): shot(o + name + ".png", tuple(t + d for t, d in zip(target, off)), target, w, h, ext=ext)
shot(o + "whole.png", (6700, 7600, 2700), (2400, 100, 1360), 3600, 2100)
near("niches", (760, 150, yOpen), (500, 1500, -900), 1250, 2400, 1500)                  # the lights' niches, from below
near("lamp", ((x1a + x1b) / 2, 330, 1310), (500, 1300, 120), 560)
near("edge", (1480, 300, 615), (-520, 950, 330), 420)                                   # the edge turning round a pedestal
near("cornice", (1500, 330, 2600), (-620, 1050, -620), 560)                              # over a pillar, from below
near("frame", (fa0 + 82, 25, fb1 - 78), (210, 620, 190), 235)                            # eggs, darts, pearls
near("frame-long", (pcx, 25, pcy), (900, 2600, 250), 1500)
near("head", ((x1a + x1b) / 2, 300, 2380), (-420, 950, -260), 420)
near("foot", ((x1a + x1b) / 2, 300, 745), (-420, 950, 420), 400)
near("door", (728 - 120, 262, 596 - 120), (-260, 800, 240), 360)                         # a door's corner and its handle
near("band", (60 + 120, 285, yEnt - 45 - 90), (330, 800, 240), 330)                      # a long frame's corner
near("trim", (wx0 + 20, 290, yWin + 10), (420, 820, -300), 330)                          # the window trim's corner
near("skirting", (1729 + 190, 60, TOPC + 120), (420, 800, 330), 420)
near("plinth", (x1a - 20, 320, 70), (-420, 900, 330), 330)
near("shelf", (330, 200, 1526), (520, 1100, -330), 620)
result = {"pics": len(os.listdir(o))}
