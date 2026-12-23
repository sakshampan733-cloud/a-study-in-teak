# The last step on a rendered picture: python finish.py <in> <out> [frame number]. A light sharpen, a little fall-off to the corners, fine film grain. No AI, no colour change.
import sys, numpy as np
from PIL import Image, ImageFilter
im = Image.open(sys.argv[1]).convert("RGB"); w, h = im.size; k = w / 2560
a = np.asarray(im.filter(ImageFilter.UnsharpMask(radius=max(.6, 1.1 * k), percent=45, threshold=2))).astype(np.float32) / 255
y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 + ((y / h - .5) * h / w) ** 2) / (.25 + .25 * (h / w) ** 2); a *= (1 - .10 * r ** 1.5)[..., None]
g = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0).normal(0, 1, (h, w)).astype(np.float32); g = sum(k_ * np.roll(g, (i, j), (0, 1)) for i, j, k_ in ((0, 0, 1), (0, 1, .35), (1, 0, .35), (1, 1, .12))); g /= g.std()   # grains a little wider than a pixel
l = a.mean(2); a += (g * .005 * (.35 + 2.6 * l * (1 - l)))[..., None]                       # least in the blacks and the whites, as on film
Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2])
