# The books' spines: one atlas of real bindings — leather with raised bands and labels, ribbed cloth, paper jackets of the
# 1930s, and a few sets — with gilt lettering that is its own metal mask. 6 px a mm. Old world literature, no print is copied.
#   tools/.venv/bin/python tools/walk/hyper/book_tex.py  → tex/hyper/books_{col,gold,h}.jpg + books.json
import numpy as np, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(os.path.dirname(here))); out = os.path.join(root, "tools/walk/tex/hyper")
K = 6; rng = random.Random(1936); ng = np.random.default_rng(1936); F = "/System/Library/Fonts/Supplemental/"
FONTS = [("Baskerville.ttc", 0), ("Didot.ttc", 0), ("Bodoni 72.ttc", 0), ("BigCaslon.ttf", 0), ("Cochin.ttc", 0), ("Hoefler Text.ttc", 0), ("Copperplate.ttc", 0)]
def font(i, px): n, k = FONTS[i % len(FONTS)]; return ImageFont.truetype(F + n, max(8, int(px)), index=k)
ONE = [("The Republic", "Plato"), ("Meditations", "Marcus Aurelius"), ("Arthashastra", "Kautilya"), ("Gitanjali", "Tagore"), ("Moby-Dick", "Melville"), ("Les Misérables", "Hugo"), ("The Odyssey", "Homer"), ("The Iliad", "Homer"),
  ("Don Quixote", "Cervantes"), ("Crime and Punishment", "Dostoevsky"), ("Faust", "Goethe"), ("The Prince", "Machiavelli"), ("Candide", "Voltaire"), ("Walden", "Thoreau"), ("Leaves of Grass", "Whitman"), ("The Histories", "Herodotus"),
  ("Elements", "Euclid"), ("Rubáiyát", "Omar Khayyám"), ("Shakuntala", "Kalidasa"), ("The Divine Comedy", "Dante"), ("The Aeneid", "Virgil"), ("Essays", "Montaigne"), ("The Art of War", "Sun Tzu"), ("The Ramayana", "Valmiki"),
  ("Four Books on Architecture", "Palladio"), ("On Architecture", "Vitruvius"), ("Anna Karenina", "Tolstoy"), ("Fathers and Sons", "Turgenev"), ("Dead Souls", "Gogol"), ("The Trial", "Kafka"), ("Swann's Way", "Proust"), ("Germinal", "Zola"),
  ("Madame Bovary", "Flaubert"), ("The Red and the Black", "Stendhal"), ("Père Goriot", "Balzac"), ("Metamorphoses", "Ovid"), ("Ethics", "Spinoza"), ("The Wealth of Nations", "Smith"), ("Politics", "Aristotle"), ("Confessions", "Augustine"),
  ("The Decameron", "Boccaccio"), ("Sonnets", "Petrarch"), ("Siddhartha", "Hesse"), ("Buddenbrooks", "Mann"), ("Peer Gynt", "Ibsen"), ("Hunger", "Hamsun"), ("Letters", "Cicero"), ("Lives", "Plutarch"), ("The Scarlet Letter", "Hawthorne"),
  ("Tales", "Poe"), ("Walking", "Thoreau"), ("Panchatantra", "Vishnu Sharma"), ("Meghaduta", "Kalidasa"), ("The Conference of the Birds", "Attar"), ("Travels", "Ibn Battuta"), ("Optics", "Ibn al-Haytham"), ("Mathematics", "Aryabhata")]
SETS = [("History of Rome", "Mommsen", 5, "leather", (92, 34, 24), 38, 214), ("The Mahabharata", "Vyasa", 8, "cloth", (34, 48, 40), 33, 205), ("War and Peace", "Tolstoy", 4, "leather", (30, 44, 36), 40, 198), ("Works", "Tchekhov", 6, "leather", (84, 56, 30), 30, 190),
  ("Mythology", "Grimm", 4, "cloth", (116, 98, 66), 31, 210), ("Comédies", "Molière", 5, "leather", (120, 88, 54), 27, 178), ("Natural History", "Pliny", 6, "leather", (44, 22, 18), 36, 222)]
LEA = [(96, 36, 24), (70, 28, 20), (44, 26, 20), (32, 44, 34), (30, 36, 50), (118, 78, 44), (134, 100, 62), (56, 18, 22)]; CLO = [(38, 52, 46), (92, 34, 30), (44, 52, 70), (128, 110, 78), (70, 62, 52), (24, 24, 26), (110, 66, 36), (86, 92, 78), (150, 138, 112)]
JAC = [(214, 202, 172), (196, 180, 144), (132, 52, 40), (58, 84, 92), (206, 166, 92), (120, 132, 112)]
specs = []
for t, a, n, kind, col, w, h in SETS:
    seed = rng.randrange(9999)
    for i in range(n): specs.append(dict(t=t, a=a, vol=i + 1, kind=kind, col=col, w=w + rng.uniform(-3, 3), h=h, seed=seed, d=h * .66, set=t))
for t, a in ONE + ONE + rng.sample(ONE, 30):
    kind = rng.choices(["leather", "cloth", "jacket"], [3, 5, 2])[0]; h = rng.choice([168, 176, 184, 190, 198, 206, 214, 224, 232]) + rng.uniform(-2, 2)
    specs.append(dict(t=t, a=a, vol=0, kind=kind, col=rng.choice({"leather": LEA, "cloth": CLO, "jacket": JAC}[kind]), w=rng.choice([17, 20, 23, 26, 29, 33, 37, 42, 48]) + rng.uniform(-1.5, 1.5), h=h, seed=rng.randrange(9999), d=h * rng.uniform(.62, .70), set=""))
AW = 8192; x = y = 0; rowh = 0
for s in specs:
    w, h = int(s["w"] * K * 1.25) + 8, int(s["h"] * K) + 8                        # the spine is round: 1.25 × its width of cloth
    if x + w > AW: x = 0; y += rowh; rowh = 0
    s["px"] = (x, y, w - 8, h - 8); x += w; rowh = max(rowh, h)
AH = y + rowh; print("atlas", AW, AH, len(specs))
C = Image.new("RGB", (AW, AH), (60, 40, 30)); G = Image.new("L", (AW, AH), 0); Hh = Image.new("L", (AW, AH), 128)
def noise(w, h, sx, sy, oct=3):
    o = np.zeros((h, w), np.float32)
    for k in range(oct): a = ng.standard_normal((max(2, int(h / sy * 2 ** k)) + 1, max(2, int(w / sx * 2 ** k)) + 1)).astype(np.float32); o += np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC)) / 1.7 ** k
    return o
def fit(txt, i, maxw, px):
    while px > 9 and font(i, px).getlength(txt) > maxw: px *= .94
    return font(i, px)
def lines(txt, i, maxw, px):
    ws = txt.split(); out = []; cur = ""
    for w in ws:
        if cur and font(i, px).getlength(cur + " " + w) > maxw: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + [cur]
for s in specs:
    X, Y, w, h = s["px"]; r = random.Random(s["seed"]); fi = r.randrange(7); kind = s["kind"]; g = Image.new("L", (w, h), 0); d = ImageDraw.Draw(g); hh = np.full((h, w), 128, np.float32); col = np.array(s["col"], np.float32)
    n = noise(w, h, 60, 90); base = np.ones((h, w, 3), np.float32) * col; mid = w / 2; face = w * .70; label = None; bands = []
    up = s["w"] < 25 and kind != "leather"
    if kind == "leather":
        bands = [h * q for q in (.17, .33, .49, .65, .81)]; grain = noise(w, h, 5, 5, 2); base *= (1 + .05 * n + .06 * grain)[..., None]; hh += grain * 9
        for b in bands: [d.line([(0, b + o), (w, b + o)], fill=210, width=2) for o in (-13, 13)]
        for q0, q1, lc in ((.17, .33, r.choice([(96, 22, 18), (22, 34, 28), (20, 20, 22)])), (.49, .65, None)):
            if lc: label = (int(h * q0 + 18), int(h * q1 - 18), lc)
        if r.random() < .75:                                                            # a small gilt flower in the empty panels
            for a0, a1 in zip([0.02, .33, .65, .81], [.17, .49, .81, .98]):
                cy = h * (a0 + a1) / 2; R_ = min(face * .16, 17)
                for k in range(8): a = k * np.pi / 4; d.line([(mid, cy), (mid + R_ * np.cos(a), cy + R_ * np.sin(a))], fill=200, width=2)
                d.ellipse([mid - 4, cy - 4, mid + 4, cy + 4], fill=220); d.rectangle([mid - face * .44, h * a0 + 20, mid + face * .44, h * a1 - 20], outline=150, width=1)
        t0, t1 = h * .17 + 20, h * .33 - 20
    else:
        yy, xx = np.mgrid[0:h, 0:w]; weave = (np.sin(xx * 2 * np.pi / 3.4) * .5 + np.sin(yy * 2 * np.pi / 3.1) * .5) if kind == "cloth" else noise(w, h, 3, 3, 1) * .2
        base *= (1 + .04 * n + (.055 if kind == "cloth" else .02) * weave)[..., None]; hh += weave * (16 if kind == "cloth" else 2); t0, t1 = h * .10, h * .42
        if kind == "cloth" and r.random() < .6: [d.line([(0, h * q), (w, h * q)], fill=215, width=r.choice([2, 4])) for q in (.045, .06, .94, .955)]
        if kind == "jacket": base[int(h * .70):int(h * .86)] = np.array(r.choice(JAC), np.float32) * .8
    txt = s["t"].upper() if r.random() < .7 else s["t"]
    if up:                                                                               # thin books: the title runs along the spine
        t = Image.new("L", (int(h * .62), w), 0); dt = ImageDraw.Draw(t); f = fit(txt, fi, h * .60, min(face * .62, 70)); dt.text((h * .31, w / 2), txt, font=f, fill=235, anchor="mm"); g.paste(t.rotate(-90, expand=True), (0, int(h * .08)))
        f = fit(s["a"].upper(), fi, face * .92, 26); d = ImageDraw.Draw(g); d.text((mid, h * .86), s["a"].upper(), font=f, fill=225, anchor="mm")
    else:
        px = min(face * .30, 46); ls = lines(txt, fi, face * .92, px)
        while (len(ls) * px * 1.12 > t1 - t0 or max(font(fi, px).getlength(q) for q in ls) > face * .94) and px > 10: px *= .93; ls = lines(txt, fi, face * .94, px)
        y0 = (t0 + t1) / 2 - (len(ls) - 1) * px * .56; [d.text((mid, y0 + i * px * 1.12), q, font=font(fi, px), fill=240, anchor="mm") for i, q in enumerate(ls)]
        d.text((mid, h * (.57 if kind == "leather" else .53)), s["a"].upper() if kind != "leather" or not s["vol"] else str(s["vol"]), font=fit(s["a"].upper(), fi, face * .9, px * .72) if not s["vol"] or kind != "leather" else font(fi, min(face * .3, 52)), fill=230, anchor="mm")
        if s["vol"] and kind != "leather": d.text((mid, h * .68), str(s["vol"]), font=font(fi, min(face * .3, 48)), fill=230, anchor="mm")
        d.text((mid, h * .915), r.choice(["MCMXXXVI", "1931", "MCMXXIX", "1938", "1934"]), font=font(fi, 17), fill=200, anchor="mm")
    if label: base[label[0]:label[1], int(mid - face * .5):int(mid + face * .5)] = np.array(label[2], np.float32) * (1 + .06 * n[label[0]:label[1], int(mid - face * .5):int(mid + face * .5), None])
    # years on a shelf: the head and foot rubbed, the back sunned, specks of gilt gone
    e = np.minimum(np.arange(h), np.arange(h)[::-1]).astype(np.float32)[:, None] / K; rub = np.clip(1.4 - e / 2.2 + .9 * noise(w, h, 16, 10), 0, 1) * np.clip(1.2 - e / 5, 0, 1)
    for b in bands: rub = np.maximum(rub, np.clip(.75 - np.abs(np.arange(h)[:, None] - b) / 9 + .5 * noise(w, h, 22, 8), 0, .7))
    pale = base * .55 + np.array((168, 140, 104), np.float32) * .45; base = base * (1 - rub[..., None] * .75) + pale * rub[..., None] * .75
    yy = np.linspace(0, 1, w)[None, :, None]; base *= .90 + .16 * np.exp(-((yy - .5) / .28) ** 2); ga = np.asarray(g, np.float32) / 255 * np.clip(1.12 - .55 * np.clip(noise(w, h, 8, 8), 0, 2) ** 1.5 - rub * .7, 0, 1)
    if kind == "jacket": ink = np.array((46, 30, 24) if sum(s["col"]) > 330 else (226, 212, 180), np.float32); base = base * (1 - ga[..., None]) + ink * ga[..., None]; ga = ga * 0
    else: base = base * (1 - ga[..., None]) + np.array((196, 150, 78), np.float32) * ga[..., None]; hh -= 26 * (ga > .4)
    C.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)), (X, Y)); G.paste(Image.fromarray((np.clip(ga, 0, 1) * 255).astype(np.uint8)), (X, Y)); Hh.paste(Image.fromarray(np.clip(hh, 0, 255).astype(np.uint8)), (X, Y))
    s["uv"] = [X / AW, 1 - (Y + h) / AH, (X + w) / AW, 1 - Y / AH]; s["bands"] = [1 - b / h for b in bands]
C.save(os.path.join(out, "books_col.jpg"), quality=94); G.save(os.path.join(out, "books_gold.jpg"), quality=92); Hh.save(os.path.join(out, "books_h.jpg"), quality=92)
json.dump(specs, open(os.path.join(out, "books.json"), "w"))
C.crop((0, 0, 2800, 1500)).resize((1866, 1000)).save(os.path.join(root, "build/hyper/books.jpg"))
