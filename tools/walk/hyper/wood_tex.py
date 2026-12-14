# Dark Diva Crown (OHBF-607) as a texture fit for a close camera: one veneer leaf 0.60 × 2.40 m at 0.15 × 0.29 mm a pixel.
# The figure is grown, not painted: growth rings of a leaning, tapering log cut flat, so the cathedrals come out as they do in
# the owner's sample; then pores, ray fleck and ribbon stripe. The colours are sampled from the owner's photo: its dry stained
# part (wine brown) and the patch wet with polish (deep mahogany with amber in it), which is what lacquer does to it.
#   tools/.venv/bin/python tools/walk/hyper/wood_tex.py        → tools/walk/tex/hyper/diva_{col,h}.jpg
import numpy as np, os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(os.path.dirname(here))); out = os.path.join(root, "tools/walk/tex/hyper"); os.makedirs(out, exist_ok=True)
W, H, LW, LH = 4096, 8192, 0.60, 2.40
rg = np.random.default_rng(607)
def field(sx, sy, beta=0.0, w=W, h=H):
    """smooth noise whose features are sx × sy metres, normalised to ±1ish, tiling"""
    n = rg.standard_normal((h, w)).astype(np.float32); f = np.fft.rfft2(n)
    ky = np.fft.fftfreq(h)[:, None] * h / LH; kx = np.fft.rfftfreq(w)[None, :] * w / LW
    q = (kx * sx) ** 2 + (ky * sy) ** 2; f *= np.exp(-q * 1.2) if beta == 0 else (1 + q) ** (-beta)
    g = np.fft.irfft2(f, s=(h, w)).astype(np.float32); return g / g.std()
def low(sx, sy, beta=0.0):                                              # big soft things at a quarter of the size
    g = field(sx, sy, beta, W // 8, H // 8); im = Image.fromarray(g).resize((W, H), Image.BICUBIC); return np.asarray(im, np.float32)
x = (np.arange(W, dtype=np.float32) + .5) / W * LW; z = (np.arange(H, dtype=np.float32) + .5) / H * LH; X, Z = np.meshgrid(x, z)
# the log: its heart runs a little behind the sheet and wanders, so the rings surface as stacked arches
px = LW * .5 + .030 * np.sin(2 * np.pi * Z / LH + .6) + .012 * low(.5, .55); dep = .050 + .030 * np.sin(2 * np.pi * Z / LH * 1 + 2.1) + .016 * np.sin(2 * np.pi * Z / LH * 3 + .4) + .0045 * low(.12, .30)
r = np.sqrt((X - px) ** 2 + dep ** 2) + .0016 * low(.05, .22) + .0005 * low(.012, .10); del px, dep
t = r / .0052 + .55 * np.sin(r * 160); ph = t - np.floor(t); ring = np.floor(t).astype(np.int32); del t, r
rv = rg.random(400).astype(np.float32)[np.clip(ring, 0, 399)]
late = np.clip((ph - .55) / .40, 0, 1) ** 2.2 * np.clip((1 - ph) / .05, 0, 1); late *= .35 + .65 * rv; del ph, ring   # each ring: pale wood darkening to a fine hard line
# pores: short dark dashes along the grain, 0.2 × 4–9 mm, in drifts
p = field(.00022, .0042); dens = low(.018, .25) * .25 + (late - .3) * .5; pore = np.clip((p - 1.55 + dens * .6) / .7, 0, 1); p = field(.00016, .0016); pore = np.maximum(pore, .6 * np.clip((p - 2.1) / .6, 0, 1)); del p, dens
fib = field(.00035, .05); fib2 = field(.0016, .16)                                  # fibre streaks
rib = low(.016, .9) * .6 + low(.045, 1.4) * .8                                          # ribbon stripe, what turns amber to brown as you walk past
mot = low(.06, .05)                                                                   # a little mottle across the grain
v = .52 + .060 * rib + .035 * fib2 + .035 * fib + .010 * mot - .34 * late                  # 0 dark … 1 amber
v = np.clip(v, 0, 1)
stop = [(0, (31, 11, 9)), (.28, (52, 20, 15)), (.5, (74, 31, 21)), (.72, (99, 46, 27)), (1, (132, 68, 38))]
col = np.stack([np.interp(v, [s[0] for s in stop], [s[1][k] for s in stop]).astype(np.float32) for k in range(3)], -1); del v
col *= (1 - .42 * pore)[..., None]
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(os.path.join(out, "diva_col.jpg"), quality=95); del col
h = .72 - .45 * pore + .05 * fib - .06 * late; Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "diva_h.jpg"), quality=95)
# the ribbon, kept apart: the shader shifts it with the viewing angle
Image.fromarray(np.clip(127 + 46 * (rib / rib.std()), 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(out, "diva_rib.jpg"), quality=92)
