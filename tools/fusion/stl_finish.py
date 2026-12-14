"""Fusion's real-size STL → a model at 1:scale, standing on z = 0 and centred, its points welded; says whether it is watertight.
  python3 tools/fusion/stl_finish.py in.stl out.stl 20      (needs numpy + trimesh)"""
import sys, numpy as np, trimesh
src, out, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
m = trimesh.load(src, process=False); v = np.asarray(m.vertices)
span = v.max(0) - v.min(0); unit = 1.0 if span[0] > 2000 else 10.0                     # mm, or cm
v = v * unit / k; q = np.round(v, 5); u, inv = np.unique(q, axis=0, return_inverse=True); f = inv.reshape(-1)[np.asarray(m.faces)]
f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
u = u - [(u[:, 0].min() + u[:, 0].max()) / 2, (u[:, 1].min() + u[:, 1].max()) / 2, u[:, 2].min()]
w = trimesh.Trimesh(u, f, process=False)
e = np.sort(w.edges, axis=1); _, c = np.unique(e, axis=0, return_counts=True)
w.export(out)
print("size mm", np.round(w.extents, 2), "triangles", len(w.faces), "| watertight", w.is_watertight, "| winding ok", w.is_winding_consistent, "| edges not shared by two", int((c != 2).sum()), "| volume cm3", round(w.volume / 1000, 1), "| pieces", w.body_count)
