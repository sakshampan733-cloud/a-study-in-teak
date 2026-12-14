# Dark Diva Crown (OHBF-607), second growth (owner, 15 Dec: "the colour is fine, the texture is not"). What the owner's sample shows,
# and the first one did not: leaves about 0.22 m wide laid side by side, each a slice from the same log, so the crowns repeat with
# small changes; crowns drawn in hair-thin, slightly ragged lines; broad soft bands of uneven width that taper, wander and stop dead
# at a pin knot; and an even, very fine grain. That grain is real: the Poly Haven scan of sapele veneer (1 m square) already in tex/ph.
#   tools/.venv/bin/python tools/walk/hyper/wood_tex.py   → tex/hyper/diva_{col,band}.jpg (1.32 × 2.64 m), diva_micro.jpg (0.25 m)
import numpy as np, os
from PIL import Image, ImageFilter
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(os.path.dirname(here))); out = os.path.join(root, "tools/walk/tex/hyper"); os.makedirs(out, exist_ok=True)
W, H, LW, LH, LEAF = 4096, 8192, 1.32, 2.64, .22
rg = np.random.default_rng(607)
def field(sx, sy, w=W, h=H, lw=LW, lh=LH, sharp=0.0):
    f = np.fft.rfft2(rg.standard_normal((h, w)).astype(np.float32)); ky = np.fft.fftfreq(h)[:, None] * h / lh; kx = np.fft.rfftfreq(w)[None, :] * w / lw
    q = (kx * sx) ** 2 + (ky * sy) ** 2; f *= np.exp(-q * 1.2) if not sharp else (1 + q) ** (-sharp); g = np.fft.irfft2(f, s=(h, w)).astype(np.float32); return g / g.std()
up = lambda g: np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC), np.float32)
low = lambda sx, sy, sharp=0.0: up(field(sx, sy, W // 8, H // 8, sharp=sharp))
x = (np.arange(W, dtype=np.float32) + .5) / W * LW; z = (np.arange(H, dtype=np.float32) + .5) / H * LH
nl = int(round(LW / LEAF)); leaf = np.minimum((x / LEAF).astype(int), nl - 1); xl = x - leaf * LEAF                                  # which leaf, and where in it
X = np.broadcast_to(xl, (H, W)); Z = np.broadcast_to(z[:, None], (H, W))
# noises that belong to the log are the same in every leaf; a slice later they have moved a hair
lw = int(round(W / nl)); cols = np.minimum((xl / LEAF * lw).astype(int), lw - 1)
def log(sx, sy, sharp=0.0, drift=.0):
    g = field(sx, sy, lw // 4 * 4 // 4, H // 4, LEAF, LH, sharp); g = np.asarray(Image.fromarray(g).resize((lw, H), Image.BICUBIC), np.float32); o = np.empty((H, W), np.float32)
    for i in range(nl): m = leaf == i; o[:, m] = np.roll(g, int(i * drift / LH * H), 0)[:, cols[m]]
    return o
slice_ = leaf.astype(np.float32)[None, :]
# the log: heart behind the sheet, leaning, so each ring surfaces as a long narrow crown; two reversals in 2.6 m
px = LEAF * .5 + .012 * np.sin(2 * np.pi * Z / LH + .8) + .006 * log(.4, .5); dep = .052 + .038 * np.sin(2 * np.pi * Z / LH + 2.0) + .007 * np.sin(4 * np.pi * Z / LH + .7) + .0030 * log(.10, .20) + .00055 * slice_
r = np.sqrt((X - px) ** 2 * (1 + .25 * np.tanh((X - px) / .05)) + dep ** 2) + .0011 * log(.030, .20, 0, .004) + .00020 * log(.005, .022, 0, .004) + .00016 * low(.0014, .010); del px, dep
t = r / .0036 + .9 * np.sin(r * 95) + .5 * np.sin(r * 231); ph = t - np.floor(t); ring = np.clip(np.floor(t).astype(np.int32), 0, 599); gr = np.abs(np.gradient(t, axis=1)) + np.abs(np.gradient(t, axis=0)); del t, r
rv = rg.random(600).astype(np.float32) ** 2.2; rw = .05 + .10 * rg.random(600).astype(np.float32)                                     # most rings whisper, a few speak
line = np.exp(-((ph - .5) / rw[ring]) ** 2) * (.22 + .78 * rv[ring]) * np.where(rg.random(600) < .35, -.75, 1).astype(np.float32)[ring]; shade = np.clip((ph - .05) / .45, 0, 1) * (ph < .5) * rv[ring]; del ph, gr
line *= np.clip(.75 + .35 * low(.01, .06), .15, 1.2)
# the bands: light taken one way by leaning fibre. Uneven widths, long tapers; each pin knot cuts one short
b = .45 * log(.009, .40, 0, .006) + .70 * log(.030, .60, 0, .006) + .22 * low(.006, .30) + .75 * low(.075, .55); b /= b.std(); knots = []
for k in range(15):                                                                                                                       # in the log, so every leaf has them
    kx, kz = rg.uniform(.03, .19), rg.uniform(0, LH); s = rg.choice([-1, 1]); wd = rg.uniform(.004, .009); ln = rg.uniform(.10, .30); amp = rg.uniform(.7, 1.5)
    for i in range(nl):
        if rg.random() < .55: continue
        cx = i * LEAF + kx + rg.normal(0, .0012); cz = (kz + i * .006 + rg.normal(0, .002)) % LH; knots.append((cx, cz))
        j0, j1 = np.searchsorted(x, (cx - .035, cx + .035)); dz = (Z[:, j0:j1] - cz + LH / 2) % LH - LH / 2; dx = X[:, j0:j1] + i * LEAF - cx + .05 * dz * s * .3
        dz = dz - s * 55 * dx ** 2; b[:, j0:j1] += amp * s * np.exp(-(dx / wd) ** 2) * np.where(dz * s > 0, np.exp(-np.abs(dz) / ln) * np.clip(np.abs(dz) / .007, 0, 1), 0)
band = np.tanh(b * .85)
# the real grain
S = Image.open(os.path.join(root, "tools/walk/tex/ph/sapele_veneer_02_diff_2k.jpg")).convert("RGB").rotate(90); A = np.asarray(S, np.float32); sl = .35 * A[..., 0] + .50 * A[..., 1] + .15 * A[..., 2]
def blur(a, r): k = np.fft.fftfreq(2048)[:, None] ** 2 + np.fft.rfftfreq(2048)[None, :] ** 2; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * k), s=a.shape).astype(np.float32)      # the scan tiles, so wrap
hi = sl - blur(sl, 26); hi = np.clip(hi / hi.std(), -4, 4); wm = A[..., 0] - A[..., 2]; wm = wm - blur(wm, 26); wm = np.clip(wm / wm.std(), -4, 4)
Zi = (z / 1.0 * 2048).astype(np.float32); gi = np.empty((H, W), np.float32); wi = np.empty((H, W), np.float32)
from math import floor
def samp(a, u, v):                                                     # bilinear, wrapping
    u0 = np.floor(u).astype(int); v0 = np.floor(v).astype(int); fu = (u - u0)[None, :]; fv = (v - v0)[:, None]; g = lambda i, j: a[np.ix_(j % 2048, i % 2048)]
    return (g(u0, v0) * (1 - fu) + g(u0 + 1, v0) * fu) * (1 - fv) + (g(u0, v0 + 1) * (1 - fu) + g(u0 + 1, v0 + 1) * fu) * fv
for i in range(nl):
    m = np.where(leaf == i)[0]; off = 310 + i * 3.1; gi[:, m] = samp(hi, off + xl[m] * 2048, Zi + i * 9); wi[:, m] = samp(wm, off + xl[m] * 2048, Zi + i * 9)
# pores: the scan stops at half a millimetre, these go below it
def micro(n=2048, L=.25):
    p = field(.00020, .0050, n, n, L, L); q = field(.00014, .0019, n, n, L, L); dr = field(.012, .05, n, n, L, L); f = field(.00028, .03, n, n, L, L)
    pore = np.maximum(np.clip((p - 1.45 + .30 * dr) / .55, 0, 1), .7 * np.clip((q - 2.0 + .22 * dr) / .5, 0, 1)); return np.clip(.72 - .66 * pore + .085 * f, 0, 1)
Image.fromarray((micro() * 255).astype(np.uint8)).save(os.path.join(out, "diva_micro.jpg"), quality=95)
# colour (owner, 15 Dec: "Dark Diva is darker, and more red"): a wine red, measured on the stained end of the sample photograph, (57, 21, 26)
# in its darker fifth with the glare of the shop lights taken off; only the brightest threads of the figure still turn towards amber
v = .53 + .100 * band + .098 * gi + .035 * low(.09, .35)
stop = [(0, (30, 7, 10)), (.25, (45, 9, 12)), (.5, (63, 14, 17)), (.75, (88, 23, 23)), (1, (122, 42, 31))]
col = np.stack([np.interp(v, [s[0] for s in stop], [s[1][k] for s in stop]).astype(np.float32) for k in range(3)], -1); del v
col *= (1 + .035 * wi)[..., None] * np.array([1, .35, 0], np.float32) + np.array([0, .65, 1], np.float32)
col *= (1 - .40 * line - .10 * shade)[..., None]
for cx, cz in knots:                                                   # a pin knot: a dark seed in a small pale swirl
    i0, i1 = np.searchsorted(x, (cx - .012, cx + .012)); j0, j1 = np.searchsorted(z, (cz - .016, cz + .016)); dx, dz = np.meshgrid(x[i0:i1] - cx, z[j0:j1] - cz); s = rg.uniform(.6, 1.0)
    d = np.hypot(dx / .0009, dz / .0015); hal = np.exp(-np.hypot(dx / .004, dz / .0065) ** 2); col[j0:j1, i0:i1] *= (1 + .16 * s * hal - .75 * s * np.exp(-d ** 2))[..., None]
seam = np.minimum(xl, LEAF - xl); col *= (1 - .16 * np.exp(-(seam / .00035) ** 2) + .02 * np.sin(slice_[0] * 2.4))[None, :, None]              # leaves meet in a line you only find by looking
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(os.path.join(out, "diva_col.jpg"), quality=95)
# what the hand feels, and what breaks the light: early wood stands a little lower and drinks more polish than the hard ring lines
g_ = np.clip(.52 + .115 * gi + .20 * np.abs(line) + .05 * band, 0, 1); Image.fromarray((g_ * 255).astype(np.uint8)).save(os.path.join(out, "diva_rel.jpg"), quality=95); del g_
print("mean", col.reshape(-1, 3).mean(0).round(1), "std", col.reshape(-1, 3).std(0).round(1))
Image.fromarray(np.clip(127 + 100 * band, 0, 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(out, "diva_band.jpg"), quality=94)
