# Every body of the study wall as a fine mesh for the film (tools/walk/hyper): build/fusion/mesh/<n>.bin + index.json.
#   python3 tools/fusion/run.py tools/fusion/studywall.py tools/fusion/studywall_mesh.py
# The eggs and the pearls go over as positions only (Fusion makes 67 million triangles of them): Blender places one shared bead.
import array, json as _j, os as _os
o = ROOT + "/build/fusion/mesh/"; _os.makedirs(o, exist_ok=True); idx = []
for cc in des.allComponents:
    if cc.name.startswith(("Lamp", "Room wall")): continue
    for b in cc.bRepBodies:
        if b.name in ("string of pearls", "egg and dart"): continue
        k = b.meshManager.createMeshCalculator(); k.surfaceTolerance = 0.004; k.maxNormalDeviation = 0.16   # cm, radians
        m = k.calculate(); n = len(idx)
        with open(f"{o}{n}.bin", "wb") as f:
            array.array("f", m.nodeCoordinatesAsFloat).tofile(f); array.array("f", m.normalVectorsAsFloat).tofile(f); array.array("i", m.nodeIndices).tofile(f)
        idx.append({"n": n, "comp": cc.name, "name": b.name, "look": b.appearance.name, "v": m.nodeCount, "t": m.triangleCount})
_e, _ec = round_rect(fa0, fb0, fa1, fb1, 52.5, 25, 14); _p, _pc = round_rect(fa0, fb0, fa1, fb1, 80, 12, 6)
_j.dump({"bodies": idx, "eggs": _e, "egg_corners": _ec, "pearls": [p[:2] for p in _p] + _pc}, open(o + "index.json", "w"), indent=0)
result = {"bodies": len(idx), "tris": sum(i["t"] for i in idx), "eggs": len(_e), "pearls": len(_p) + len(_pc)}
app.activeDocument.close(False)
