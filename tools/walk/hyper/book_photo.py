# Real bindings (owner, 15 Dec: "they don't look like real books… take a reference of a library"). Every spine here is cut from a
# photograph of a real library shelf (tex/books_src, two free Unsplash photos: Eilis Garvey fhOQfT1eVEA, Peter Herrmann aT88kga0g_M),
# squared up, and cleaned of the photo's own light, so that the room lights it. Out: atlas colour + gilt mask + relief, and books.json.
#   tools/.venv/bin/python tools/walk/hyper/book_photo.py
import numpy as np, os, json
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(os.path.dirname(here))); src = os.path.join(root, "tools/walk/tex/books_src"); out = os.path.join(root, "tools/walk/tex/hyper")
P1 = np.asarray(Image.open(src + "/lib1.jpg").convert("RGB"), np.float32) / 255; P2 = np.asarray(Image.open(src + "/lib2.jpg").convert("RGB"), np.float32) / 255
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
lum = lambda a: a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
K1, K2 = 1.7457, 5877 / 1998                                                # ruler picture → photo
# run: photo, name, x0, x1, how many, top, bottom (ruler coordinates), height in mm, target mean reflectance (or None)
RUNS = [(1, "lytton", 322, 496, 3, 193, 541, 212), (1, "alison gold", 496, 1587, 20, 207, 545, 206), (1, "stars", 292, 422, 2, 616, 1009, 232), (1, "thackeray green", 422, 889, 7, 663, 1011, 208), (1, "alison red", 889, 1465, 12, 667, 1011, 207),
        (1, "calf", 294, 1569, 24, 1089, 1438, 210), (1, "year round", 293, 1018, 12, 1483, 1932, 240), (1, "fielding", 1018, 1580, 9, 1531, 1930, 214), (1, "lytton b", 46, 222, 3, 194, 541, 212), (1, "temple", 76, 221, 2, 603, 1006, 228), (1, "lever", 40, 192, 2, 1060, 1472, 236), (1, "lever b", 50, 203, 2, 1519, 1929, 234),
        (1, "works", 1667, 1763, 2, 234, 578, 205), (1, "hood", 1664, 1813, 2, 643, 1007, 222), (1, "waverley", 1664, 1827, 2, 1058, 1470, 236), (1, "waverley b", 1732, 1812, 1, 1518, 1929, 234),
        (2, "r1 gilt", 600, 694, 3, 234, 373, 186), (2, "r1 a", 568, 600, 1, 226, 373, 196), (2, "r1 red", 729, 753, 1, 213, 373, 205), (2, "r1 b", 882, 931, 2, 221, 371, 190), (2, "r1 fr", 1016, 1045, 1, 228, 372, 188), (2, "r1 c", 1077, 1105, 1, 214, 372, 205),
        (2, "r2 tan", 471, 499, 1, 431, 622, 226), (2, "r2 or", 636, 672, 1, 447, 618, 214), (2, "r2 oval", 673, 694, 1, 507, 617, 160), (2, "r2 wine", 750, 785, 1, 456, 617, 204), (2, "r2 big", 860, 904, 1, 449, 615, 210), (2, "r2 small", 1001, 1062, 4, 475, 615, 178), (2, "r2 dark", 1135, 1216, 4, 452, 614, 202),
        (2, "r3 brown", 87, 197, 6, 731, 866, 176), (2, "r3 gilt", 290, 374, 3, 711, 866, 200), (2, "r3 rust", 416, 470, 3, 702, 866, 208), (2, "r3 fine", 1311, 1359, 2, 719, 857, 180),
        (2, "r4 gilt", 1142, 1222, 2, 935, 1100, 218), (2, "r4 wine", 1226, 1277, 1, 906, 1101, 244), (2, "r4 wine b", 1280, 1344, 1, 913, 1100, 238), (2, "r4 left", 23, 291, 9, 946, 1110, 214), (2, "r4 flower", 550, 583, 1, 946, 1104, 212), (2, "r4 tall", 295, 347, 1, 903, 1106, 246)]
def cuts(Y, n):
    """the n+1 dark gaps of a run: the darkest set of columns whose spacing stays sensible (dynamic programming)"""
    w = Y.shape[1]; c = np.log(Y + .01).mean(0); k = np.ones(3) / 3; c = np.convolve(np.pad(c, 1, "edge"), k, "valid"); base = np.convolve(np.pad(c, 20, "edge"), np.ones(41) / 41, "valid"); c = c - base; m = w / n; lo, hi = int(m * .62), int(m * 1.5)
    if n == 1: return [0, w - 1]
    cost = np.full((n + 1, w), 1e9); back = np.zeros((n + 1, w), int); e = max(3, int(m * .10)); cost[0, :e] = c[:e]
    for i in range(1, n + 1):
        for x in range(lo, w):
            a, b = max(0, x - hi), x - lo + 1
            if b <= a: continue
            j = a + int(np.argmin(cost[i - 1, a:b])); q = cost[i - 1, j] + c[x] + .10 * ((x - j) / m - 1) ** 2
            if q < cost[i, x]: cost[i, x] = q; back[i, x] = j
    x = w - e + int(np.argmin(cost[n, w - e:])); r = [x]
    for i in range(n, 0, -1): x = back[i, x]; r.append(x)
    return r[::-1]
def box1(a, r, ax):                                                         # running mean
    p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], "edge").cumsum(ax, dtype=np.float64); n = a.shape[ax]; t = lambda s: tuple(slice(s, s + n) if i == ax else slice(None) for i in range(a.ndim)); return ((p[t(2 * r + 1)] - p[t(0)]) / (2 * r + 1)).astype(np.float32)
box = lambda a, r: box1(box1(a, r, 0), r, 1)
def guided(I, p, r, e): mI, mp = box(I, r), box(p, r); cov = box(I * p, r) - mI * mp; var = box(I * I, r) - mI * mI; a = cov / (var + e); b = mp - a * mI; return box(a, r) * I + box(b, r)
PX = 4.0; tiles = []; meta = []
def grab(P, xa, xb, ya, yb, w, h):
    """a spine squared up: its edges may lean, so each row is cut between its own two edges"""
    H_, W_ = int(h * PX), int(w * PX); v = (np.arange(H_) + .5) / H_; y = ya + (yb - ya) * v; x = (xa[0] + (xa[1] - xa[0]) * v)[:, None] * (1 - (np.arange(W_) + .5) / W_)[None] + (xb[0] + (xb[1] - xb[0]) * v)[:, None] * ((np.arange(W_) + .5) / W_)[None]
    y = np.broadcast_to(y[:, None], x.shape); x0 = np.clip(np.floor(x - .5).astype(int), 0, P.shape[1] - 2); y0 = np.clip(np.floor(y - .5).astype(int), 0, P.shape[0] - 2); fx = np.clip(x - .5 - x0, 0, 1)[..., None]; fy = np.clip(y - .5 - y0, 0, 1)[..., None]
    fx = fx * fx * (3 - 2 * fx) * .4 + fx * .6; fy = fy * fy * (3 - 2 * fy) * .4 + fy * .6; return ((P[y0, x0] * (1 - fx) + P[y0, x0 + 1] * fx) * (1 - fy) + (P[y0 + 1, x0] * (1 - fx) + P[y0 + 1, x0 + 1] * fx) * fy).astype(np.float32)
for ph, name, x0, x1, n, t, b, hmm in RUNS:
    P, K = (P1, K1) if ph == 1 else (P2, K2); X0, X1, T, B = [int(round(v * K)) for v in (x0, x1, t, b)]; pad = 5 if n > 1 else 0; X0 -= pad; X1 += pad; Y = lum(lin(P[T:B, X0:X1])); h = B - T; mm = hmm / h
    c = cuts(Y[int(h * .12):int(h * .88)], n); up_, dn = [], []
    for x in c:                                                             # each gap again, near the top and near the foot
        for part, res in ((Y[int(h * .06):int(h * .30)], up_), (Y[int(h * .70):int(h * .94)], dn)): a = max(0, x - 5); res.append(a + int(np.argmin(part[:, a:x + 6].mean(0))) if n > 1 else x)
    run = []
    for i in range(n):
        u0, u1, d0, d1 = [X0 + q for q in (up_[i], up_[i + 1], dn[i], dn[i + 1])]; s = (u0 - d0) / .64; s2 = (u1 - d1) / .64; e0, e1 = (2.2, 2.6) if n > 1 else (1.5, 1.5); xa = (u0 + s * .18 + e0, d0 - s * .18 + e0); xb = (u1 + s2 * .18 - e1, d1 - s2 * .18 - e1); w = ((xb[0] - xa[0]) + (xb[1] - xa[1])) / 2 * mm
        run.append((w, lin(grab(P, xa, xb, T, B, w, hmm))))
    # the photo's light: how bright a spine of this run is from edge to edge, taken out
    q = np.linspace(0, 1, 64); prof = np.mean([np.interp(q, np.linspace(0, 1, a.shape[1]), np.median(lum(a), 0)) for w, a in run], 0); prof = np.convolve(np.pad(prof, 4, "edge"), np.ones(9) / 9, "valid"); prof = prof / np.percentile(prof, 80)
    for i, (w, a) in enumerate(run):
        a = a / np.clip(np.interp(np.linspace(0, 1, a.shape[1]), q, prof), .30, 1.3)[None, :, None] ** .85
        wb = np.array((.76, 1.0, .92) if ph == 1 else (1.0, 1.0, .80), np.float32); a = a * wb
        Yl = np.sqrt(np.clip(lum(a), 0, 4)); Ys = guided(Yl, Yl, 2, .0007); chroma = np.stack([guided(Yl, np.sqrt(np.clip(a[..., k], 0, 4)) / (Yl + .02), 7, .004) for k in range(3)], -1); a = (chroma * (Ys[..., None] + .02)) ** 2; a = np.clip(a, 0, None)
        Y_ = lum(a); loc = box(Y_, 14); r_ = (Y_ - loc) / (loc + .015); yel = np.clip((a[..., 0] - a[..., 2] * 1.5) / (a[..., 0] + .01) * 3, 0, 1); gold = np.clip((r_ - .16) / .42, 0, 1) * yel * np.clip((Y_ - .035) / .07, 0, 1); gold = gold * gold * (3 - 2 * gold); eu = np.linspace(0, 1, a.shape[1]); gold *= np.clip(np.minimum(eu, 1 - eu) / .05 - .4, 0, 1)[None, :]
        rows = box1((box1(Y_ - box1(Y_, 40, 0), 2, 0)[:, int(a.shape[1] * .2):int(a.shape[1] * .8)] / (loc[:, int(a.shape[1] * .2):int(a.shape[1] * .8)] + .02)).mean(1)[:, None], 5, 0)[:, 0]; rows = np.clip(rows / (np.percentile(rows, 96) + 1e-4), 0, 1)
        rel = np.clip(.5 + .35 * (Ys - box(Ys, 9)) / .10 - .12 * gold, 0, 1); tiles.append((a, gold, rel)); H_ = a.shape[0]
        meta.append({"run": name, "i": i, "w": round(w, 2), "h": hmm, "src": ph, "rows": [round(float(v), 3) for v in np.interp(np.linspace(0, 1, 97), np.linspace(0, 1, H_), rows[::-1])], "edge": None})
# one exposure for all: each run keeps its colour, its brightness is brought half-way to what leather reflects
names = list(dict.fromkeys(m["run"] for m in meta))
for nme in names:
    id_ = [i for i, m in enumerate(meta) if m["run"] == nme]; g = float(np.exp(np.mean([np.log(np.median(lum(tiles[i][0])) + .004) for i in id_]))); tgt = np.exp(.45 * np.log(g) + .55 * np.log(.075)); tgt = min(tgt, .125); k = tgt / g
    for i in id_:
        a, gd, r = tiles[i]; a = a * k; l = lum(a)[..., None]; a = l + (a - l) * .90; a = np.where(a > .42, .42 + (a - .42) * .35, a); tiles[i] = (np.clip(a, .004, .80), gd, r); e = np.median(a[:, 2:max(5, int(a.shape[1] * .10))].reshape(-1, 3), 0); meta[i]["edge"] = [round(float(v), 4) for v in e]
# the atlas
AW = 8192; x = y = rh = 0; pos = []; order = sorted(range(len(tiles)), key=lambda i: -tiles[i][0].shape[0]); at = {}
for i in order:
    h, w = tiles[i][0].shape[:2]
    if x + w + 8 > AW: x = 0; y += rh + 8; rh = 0
    at[i] = (x + 4, y + 4); x += w + 8; rh = max(rh, h)
AH = y + rh + 8; C = np.zeros((AH, AW, 3), np.float32); Gd = np.zeros((AH, AW), np.float32); Rl = np.full((AH, AW), .5, np.float32)
for i, (px, py) in at.items():
    a, g, r = tiles[i]; h, w = a.shape[:2]; idx = np.clip(np.arange(-4, w + 4), 0, w - 1); idy = np.clip(np.arange(-4, h + 4), 0, h - 1); C[py - 4:py + h + 4, px - 4:px + w + 4] = a[np.ix_(idy, idx)]; Gd[py - 4:py + h + 4, px - 4:px + w + 4] = g[np.ix_(idy, idx)]; Rl[py - 4:py + h + 4, px - 4:px + w + 4] = r[np.ix_(idy, idx)]
    meta[i]["uv"] = [px / AW, 1 - (py + h) / AH, (px + w) / AW, 1 - py / AH]
sv = lambda a, f, q: Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(os.path.join(out, f), quality=q)
sv(srgb(C), "shelf_col.jpg", 95); sv(Gd, "shelf_gold.jpg", 92); sv(Rl, "shelf_rel.jpg", 93); json.dump(meta, open(os.path.join(out, "shelf.json"), "w")); print(len(meta), "books", (AW, AH), "run of", round(sum(m["w"] for m in meta)), "mm"); 
for nme in names: print(nme, [round(m["w"]) for m in meta if m["run"] == nme])
