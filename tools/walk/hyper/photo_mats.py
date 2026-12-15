# Two materials taken straight from the owner's photographs, for the vanity and the side tables:
#   stone — the beige-gold slab (assets/refs/stone-ref-3-…): the upright slab squared up, evened, 2.30 × 1.50 m → beige_{col,rel}.jpg
#   burl  — the 9292 sheet (assets/refs/veneer-9292-cream-burl.jpg), the wetted half of it, where the figure is strongest, 1.10 × 1.26 m, dyed:
#           burlr_* dark and RED for the vanity's ends, burlt_* the red-brown of the side table's photograph
# The photographs hold about half a pixel to the millimetre, so each is enlarged four times with its edges kept hard: the figure is the
# photograph's own; only the finest grain, which no phone could see from there, is added.
#   tools/.venv/bin/python tools/walk/hyper/photo_mats.py
import numpy as np, os, warnings
from PIL import Image, ImageFilter
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"; O = root + "tools/walk/tex/hyper/"; rg = np.random.default_rng(9292); warnings.filterwarnings('ignore')
def square(f, src, size):
    W, H = size; M, m = [], []
    for (X, Y), (x, y) in zip([(0, 0), (W, 0), (W, H), (0, H)], src): M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; m += [x, y]
    return np.asarray(Image.open(root + f).convert("RGB").transform((W, H), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(m, float)), Image.BICUBIC), np.float32) / 255
def blur(a, s):
    """a wide, smooth blur, done small; edges mirrored"""
    k = max(1, int(s / 3)); p = int(4 * s / k) * k + k; q = np.pad(a, p, mode="reflect") if min(a.shape) > p else np.pad(a, p, mode="symmetric"); h, w = q.shape
    i = Image.fromarray(q.astype(np.float32)).resize((max(8, w // k), max(8, h // k)), Image.BOX); g = np.asarray(i, np.float32); r = int(3 * s / k) + 1; e = np.exp(-.5 * (np.arange(-r, r + 1) * k / s) ** 2); e /= e.sum()
    for ax in (0, 1): z = np.pad(g, [(r, r) if q_ == ax else (0, 0) for q_ in (0, 1)], mode="edge"); g = sum(c * (z[j:j + g.shape[0]] if ax == 0 else z[:, j:j + g.shape[1]]) for j, c in enumerate(e))
    return np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC), np.float32)[p:-p, p:-p]
def up(a, f): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((a.shape[1] * f, a.shape[0] * f), Image.BICUBIC), np.float32)
def nz(sh, s, n=4, sy=None):
    """soft noise, −1…1, of size s px (sy the other way), n octaves"""
    out = np.zeros(sh, np.float32); amp = 1
    for _ in range(n):
        a, b = max(3, int(sh[0] / (sy or s)) + 3), max(3, int(sh[1] / s) + 3); out += amp * np.asarray(Image.fromarray(rg.normal(0, 1, (a, b)).astype(np.float32)).resize((sh[1], sh[0]), Image.BICUBIC)); amp *= .55; s = max(1.2, s / 2); sy = max(1.2, sy / 2) if sy else None
    return out / out.std()
def save(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(O + n, quality=95, subsampling=0); print(n, a.shape, [round(float(v), 3) for v in np.atleast_1d(a.reshape(-1, a.shape[-1] if a.ndim == 3 else 1).mean(0, dtype=np.float64))])
lum = np.array([.3, .55, .15], np.float32)
def stone():
    a = square("assets/refs/stone-ref-3-beige-gold-bathroom-marble.jpg", [(152, 206), (890, 404), (776, 790), (152, 812)], (1150, 750)); L = np.log(a @ lum + .02); tone = a.reshape(-1, 3).mean(0, dtype=np.float64).astype(np.float32); print("slab in the photograph", tone)
    tone = np.array([.784, .726, .652], np.float32)                                              # the photograph was taken in blue shade; this is the stone by lamplight: beige-gold
    cr = a / (a @ lum)[..., None]; cr = np.stack([blur(cr[..., i], 9) / blur(cr[..., i], 160) * cr[..., i].mean() for i in range(3)], -1); fl = L - blur(L, 130)                             # daylight falls off along the slab: taken out
    cloud = blur(fl, 4.5); line = fl - blur(fl, 5.0); s_ = line.std(); F = 4; C, N_ = up(cloud, F), up(line, F) / s_; sh = C.shape; N_ = N_ + .10 * nz(sh, 14, 3)
    Y, X = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); wy, wx = nz(sh, 16, 4) * 2.6 + nz(sh, 60, 2) * 2.0, nz(sh, 16, 4) * 2.6 + nz(sh, 60, 2) * 2.0; N_ = N_[np.clip(Y + wy, 0, sh[0] - 1).astype(int), np.clip(X + wx, 0, sh[1] - 1).astype(int)]; N_ = blur(N_, 1.0); del Y, X, wy, wx      # a thread in stone is never smooth-edged
    st = lambda a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((N_ - a) / (b - a), 0, 1)); halo = np.clip((N_ - .4) / 2.6, 0, 1); n1, n2 = nz(sh, 210, 5), nz(sh, 120, 5); near = blur(np.clip(N_ - .5, 0, 2), 34); near = near / np.percentile(near, 96)
    hair = np.exp(-(n1 / .020) ** 2) * np.clip(n2 * .7 + .1, 0, 1) * np.clip(near, 0, 1) + .8 * np.exp(-(n2 / .026) ** 2) * np.clip(near - .35, 0, 1)                        # hairlines: too fine for the phone, they run where the photograph shows its threads
    vein = np.clip(.42 * halo + .58 * st(1.5, 2.5) * np.clip(.75 + .25 * nz(sh, 9, 2), 0, 1) + .45 * hair, 0, 1); dark = np.clip((-N_ - 1.5) / 2.2, 0, 1)
    fine = nz(sh, 7, 3) * .008 + nz(sh, 34, 4) * .013 + nz(sh, 2.2, 1) * .007 + nz(sh, 110, 4) * .010                                                             # the crystal of the stone, under the polish
    l = 1.05 * C + fine + .085 * vein - .07 * dark; rgb = np.stack([up(cr[..., i], F) for i in range(3)], -1); rgb = .35 * rgb + .65 * rgb.reshape(-1, 3).mean(0, dtype=np.float64).astype(np.float32); rgb /= (rgb @ lum)[..., None]; v = np.exp(l - l.mean(dtype=np.float64))
    base = tone / (tone @ lum); col = rgb / rgb.reshape(-1, 3).mean(0, dtype=np.float64).astype(np.float32) * base * v[..., None]; col = col * (1 - .30 * vein[..., None]) + .30 * vein[..., None] * v[..., None] * np.array([1.06, 1.0, .91], np.float32); col *= .790 / (col @ lum).mean(dtype=np.float64)
    save("beige_col.jpg", col); save("beige_rel.jpg", np.clip(.5 + 2.2 * (l - blur(l, 60)), 0, 1))
def burl():
    a = square("assets/refs/veneer-9292-cream-burl.jpg", [(131, 486), (886, 486), (826, 1302), (146, 1302)], (720, 826)); L = np.log(a @ lum + .05); fl = L - .80 * blur(L, 150); F = 4
    soft = blur(fl, 2.2); hard = fl - soft; S, K = up(soft, F), up(hard, F) / hard.std(); sh = S.shape; K = np.sign(K) * np.abs(K) ** 1.12; t = S + .9 * hard.std() * np.clip(K, -4, 2.2)
    lo, hi = np.percentile(t, (1.2, 98.5)); t = np.clip((t - lo) / (hi - lo), 0, 1); gy, gx = np.gradient(blur(t, 10)); curl = np.sin((up(blur(fl, 6), F) * 46 + nz(sh, 190, 3) * 1.1) * 2.6); fibre = nz(sh, 3, 2, 26) * .018 + nz(sh, 26, 2, 3) * .010       # the satin shimmer between the eyes follows the figure
    t = np.clip(t - .16 * np.clip(nz(sh, 520, 3) * .5 + .3, 0, 1) + .05 * curl * np.clip(t * 1.6 - .3, 0, 1) + fibre, 0, 1); x = [0, .22, .48, .74, 1]
    for n, ramp, g_ in (("burlr", [(21, 6, 7), (31, 8, 9), (48, 11, 12), (67, 16, 15), (90, 25, 20)], 1.15), ("burlt", [(22, 10, 8), (34, 14, 11), (53, 22, 15), (75, 33, 21), (101, 48, 28)], 1.15)):
        q = t ** g_; save(n + "_col.jpg", np.stack([np.interp(q, x, [c[i] / 255 for c in ramp]) for i in range(3)], -1).astype(np.float32))
    save("burlr_rel.jpg", t); save("burlt_rel.jpg", t)
import sys; [f() for f in (stone, burl) if len(sys.argv) < 2 or f.__name__ in sys.argv]
