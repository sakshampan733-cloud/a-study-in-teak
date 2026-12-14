// The study wall's big-print pages — see big-prints.js. Owner, 14 Dec 2026 (second look): keep them big, but "a bit better
// and detailed as they are … those details should also pop up … capture all the details". So: the real drawing with its
// shading, books and all; a numbered bubble on each detail that says which page has it big; and for every moulding a picture
// of it in place beside its true shape, cut through.
const B = require("./big-prints"), { page, art, call, say, dH, dV, chainV, pic, RC, defs, COL, BIG, MID, WORD, A, G, K, M } = B;
const { C, f, T, rect, line, dimT, esc } = require("./printkit");
const set = "STUDY WALL", H = K.H, OF = 17, GA = "AST-DR-041", DET = "AST-DR-052";
const P = [];
const add = (o, body) => P.push(page({ n: P.length + 1, of: OF, set, dwg: GA, ...o }, HAT + body));
const HAT = `<defs><pattern id="cutT" patternUnits="userSpaceOnUse" width="2.6" height="2.6" patternTransform="rotate(45)"><rect width="2.6" height="2.6" fill="#f3dfc4"/><line x1="0" y1="0" x2="0" y2="2.6" stroke="#b58455" stroke-width="0.7"/></pattern></defs>`;
const tint = (svg, base = COL.teak) => svg.replace(/fill="#fff"/g, `fill="${base}"`);

// the elevation between x0 and x1, its floor line at oy, shaded from the model
function wallArt(ox, oy, s, x0, x1, o = {}) {
  const th = (o.th || 0.28) * s, X = (x) => ox + (x - x0) / s, top = oy - H / s, w = (x1 - x0) / s, id = "wa" + (wallArt.n = (wallArt.n || 0) + 1), h0 = o.h0 || 0, h1 = o.h1 || H;
  const under = RC(x0, 0, x1, H, COL.teak) + RC(G.xSh[0], H - G.yOpen, G.xSh[1], H - G.yTop, "#e6c9a4") + RC(G.xWin[0], H - G.yWin, G.xWin[1], H - K.win.sill, COL.glass);
  const box = [X(x0) - 0.2, oy - h1 / s - 0.4, w + 0.4, (h1 - h0) / s + 0.8];
  return `<clipPath id="${id}"><rect x="${f(box[0])}" y="${f(box[1])}" width="${f(box[2])}" height="${f(box[3])}"/></clipPath><g clip-path="url(#${id})">` +
    art(ox - x0 / s, top, s, under + tint(A.elevation(th)), o.lw || 0.4) + pic("front", ox - x0 / s, top, K.W / s, H / s, { fit: "none", bare: 1, x: 'style="mix-blend-mode:multiply"' }) + "</g>" +
    rect(X(x0), oy - h1 / s, w, (h1 - h0) / s, `fill="none" stroke="${COL.ink}" stroke-width="0.7"`);
}
// a figure standing on the drawing: red on a white plate
function plate(x, y, mm, o = {}) {
  const s = o.size || MID, w = B.dw(mm, s, o.den) + (o.word ? o.word.length * WORD * 0.6 + 2 : 0) + (o.den ? 12 : 7), h = s * 1.28;
  return rect(x - w / 2, y - h / 2, w, h, `rx="1.6" fill="#fff" stroke="${C.dim}" stroke-width="0.35"`) + T(x, y + s * 0.35, dimT(mm, s, o.den) + (o.word ? `<tspan font-size="${WORD}" font-weight="600" dx="1.2">${esc(o.word)}</tspan>` : ""), { size: s, fill: C.dim, anchor: "middle" });
}
const tag = (x, y, txt, o = {}) => { const s = o.size || 5.4, w = txt.length * s * 0.66 + 5, h = s * 1.5; return rect(x - w / 2, y - h / 2, w, h, `rx="1.6" fill="#fff" stroke="${COL.ink}" stroke-width="0.35"`) + T(x, y + s * 0.36, esc(txt), { size: s, weight: 700, anchor: "middle" }); };
// "this piece is drawn big on page n"
const bub = (x, y, n) => `<circle cx="${f(x)}" cy="${f(y)}" r="4.3" fill="${C.teak}" stroke="#fff" stroke-width="0.9"/>` + T(x, y + 2, String(n), { size: 5.8, weight: 700, fill: "#fff", anchor: "middle" });
const key = (x, y, t = "The page where that piece is drawn big") => bub(x, y - 1.6, "9") .replace(">9<", ">n<") + say(x + 7, y + 0.2, t, { size: 4.8, weight: 500 });
// a shape cut through: [out, up] upright, or [across, proud] lying down
const cut = (pts, X, Y) => `<path d="M ${pts.map(([a, b]) => `${f(X(a))} ${f(Y(b))}`).join(" L ")} Z" fill="url(#cutT)" stroke="${COL.ink}" stroke-width="0.9" stroke-linejoin="round"/>`;
const up = (pts, s, ox, oy) => { const X = (d) => ox + d / s, Y = (h) => oy - h / s; return { X, Y, svg: cut(pts, X, Y) }; };
const small = (x, y, t, o = {}) => say(x, y, t, { size: 4.8, weight: 500, fill: C.soft, ...o });
const PG = { edge: 10, crown: 11, frame: 12, pil: 13, pan: 14, trim: 15, shelf: 16, light: 17 };

function studywall() {
  P.length = 0;
  const zone = G.xZone[1] - G.xZone[0];
  { // 1 — the whole wall
    const s = 24, ox = 54, oy = 152, X = (x) => ox + x / s, Y = (h) => oy - h / s;
    let o = wallArt(ox, oy, s, 0, K.W, { lw: 0.3, th: 0.22 }) + line(ox - 10, oy, X(K.W) + 10, oy, `stroke="${COL.ink}" stroke-width="1.4"`);
    o += chainV(ox - 6, Y, [0, G.yTop, G.yOpen, G.yEnt, H], { words: ["cupboards", "open part", "top panel", "cornice"], from: ox - 1 });
    o += dV(X(K.W) + 7, Y(0), Y(H), H, { side: "r", word: "ceiling", from: X(K.W) + 1 });
    const xs = [0, G.xP1[0], G.xP1[1], G.xP2[0], G.xP2[1], K.W];
    xs.slice(1).forEach((x, i) => { const w = x - xs[i]; o += i % 2 ? dH(X(xs[i]), X(x), oy + 27, w, { from: oy + 2 }) : dH(X(xs[i]), X(x), oy + 13, w, { from: oy + 2 }); });
    o += dH(X(0), X(K.W), oy + 41, K.W, { from: oy + 14, word: "the whole wall" });
    [[760, 2640, PG.crown], [760, 2280, PG.pan], [220, 1105, PG.shelf], [1250, 2030, PG.shelf], [300, 641, PG.edge], [370, 350, PG.pan], [1609, 2395, PG.pil], [1609, 790, PG.pil], [1609, 1290, PG.light], [1850, 1780, PG.frame], [2373, 760, PG.trim], [3293, 1750, PG.trim], [3138, 60, PG.trim]]
      .forEach(([x, h, n]) => (o += bub(X(x), Y(h), n)));
    add({ land: 1, title: "THE WHOLE WALL", sub: "Seen from the room · bookcase, pillar, painting, pillar, window", scale: "½ in on paper = 1 ft" }, o + key(188, 17.5));
  }
  { // 2 — in 3D, every part named
    const w = 200, h = w / 1.3673, x = 51, y = 36, at = (u, v) => [x + u * w, y + v * h];
    let o = pic("whole", x, y, w, h, { fit: "xMidYMid meet", bare: 1 });
    const L = (u, v, tx, ty, a, n, an) => { const [px, py] = at(u, v); o += call(px, py, tx, ty, a, n ? `page ${n}` : "", { anchor: an, end: an === "end" ? "right" : "left" }); };
    L(0.06, 0.045, 48, 42, "CORNICE", PG.crown, "end"); L(0.10, 0.145, 48, 62, "LONG FRAME", PG.pan, "end"); L(0.07, 0.33, 48, 88, "BOOKCASE", 3, "end"); L(0.05, 0.63, 48, 130, "EDGE", PG.edge, "end"); L(0.09, 0.72, 48, 154, "CUPBOARDS", 7, "end");
    L(0.93, 0.065, 251, 42, "CORNICE", PG.crown); L(0.80, 0.145, 251, 62, "WINDOW TRIM", PG.trim); L(0.82, 0.36, 251, 86, "WINDOW", 5); L(0.655, 0.46, 251, 108, "WALL LAMPS", PG.light); L(0.62, 0.62, 251, 130, "PILLAR", 6); { const [px, py] = at(0.485, 0.40); o += tag(px, py - 4, "PAINTING", { size: 5 }) + small(px, py + 5.5, "page 4", { anchor: "middle", halo: 0, fill: C.ink }); }
    add({ land: 1, title: "HOW IT LOOKS", sub: "The parts by name, and the page each one is on" }, o);
  }
  const bay = (title, sub, x0, x1, draw) => { // a bay to itself, upright, an inch to the foot
    const s = 12, w = (x1 - x0) / s, ox = 52, oy = 262, X = (x) => ox + (x - x0) / s, Y = (h) => oy - h / s;
    const o = wallArt(ox, oy, s, x0, x1) + line(ox - 8, oy, ox + w + 8, oy, `stroke="${COL.ink}" stroke-width="1.4"`);
    add({ title, sub, scale: "1 in on paper = 1 ft" }, o + draw(X, Y, ox, oy, ox + w));
  };
  const common = (X, Y, ox) => chainV(ox - 6, Y, [0, G.yTop, G.yOpen, G.yEnt, H], { words: ["to the counter", "open", "top panel", "cornice"], from: ox - 1 });
  bay("LEFT: THE BOOKCASE", "Five equal spaces, each 10 1/16 in clear between the boards", ...G.xBook, (X, Y, ox, oy, xr) => {
    let o = common(X, Y, ox), cx = X((G.xSh[0] + G.xSh[1]) / 2), S = K.book.shelves;
    [G.yTop, ...S].forEach((y, i) => { const t = i < 4 ? S[i] - K.book.st : G.yOpen; o += plate(cx, (Y(y) + Y(t)) / 2, t - y, { size: 7.4, den: 16, word: "clear" }); });
    o += dV(xr + 5, Y(S[2] - K.book.st), Y(S[2]), K.book.st, { side: "r", size: MID, den: 16, word: "board", from: xr + 1 });
    o += dH(X(G.xSh[0]), X(G.xSh[1]), oy + 12, G.xSh[1] - G.xSh[0], { from: oy + 2, word: "opening", size: MID });
    return o + bub(X(250), Y(2640), PG.crown) + bub(X(744), Y(2280), PG.pan) + bub(X(1250), Y(2028), PG.shelf) + bub(X(180), Y(641), PG.edge) + bub(X(374), Y(350), PG.pan) + bub(xr + 12, Y(S[1]), PG.shelf); });
  bay("MIDDLE: THE PAINTING", "A carved frame on a flat panel, the painting in its middle", ...G.xPanel, (X, Y, ox, oy, xr) => {
    const [pw, ph] = K.centre.painting, cx = X(G.pcx), cy = Y(G.pcy);
    let o = chainV(ox - 6, Y, [0, G.yTop, G.fb0, G.fb1, G.yOpen, G.yEnt, H], { words: ["to the counter", "", "carved frame", "", "top panel", "cornice"], from: ox - 1, sizes: [BIG, MID, BIG, MID, BIG, BIG], skip: [3] });
    o += dH(X(G.fa0), X(G.fa1), oy + 12, G.fa1 - G.fa0, { from: oy + 2, word: "carved frame", size: MID });
    o += tag(cx, cy - 12, "PAINTING") + plate(cx, cy, pw, { size: 7.4, word: "wide" }) + plate(cx, cy + 12, ph, { size: 7.4, word: "high" });
    o += dV(xr + 6, Y(G.fb1), Y(G.yOpen), G.yOpen - G.fb1, { side: "r", from: xr + 1, size: MID });
    return o + bub(X(2000), Y(2640), PG.crown) + bub(X(G.pcx), Y(2280), PG.pan) + bub(X(G.fa0 + 45), Y(1780), PG.frame) + bub(X(G.pcx), Y(760), PG.trim) + bub(X(G.pcx), Y(641), PG.edge) + bub(X(2075), Y(350), PG.pan) + bub(X(2675), Y(350), PG.pan); });
  bay("RIGHT: THE WINDOW", "Square, no arch · a stepped trim down the left and over the top", ...G.xZone, (X, Y, ox, oy, xr) => {
    let o = chainV(ox - 6, Y, [0, K.win.sill, G.yWin, G.yEnt, H], { words: ["to the sill", "glass you see", "over it", "cornice"], from: ox - 1 });
    o += dH(X(G.xZone[0]), X(G.xWin[0]), oy + 12, K.win.arch, { from: oy + 2, size: MID, beside: "l", word: "trim" }) + dH(X(G.xWin[0]), X(G.xWin[1]), oy + 12, K.win.w, { from: oy + 2, word: "window" });
    return o + tag(X(G.winC), Y(1500), "GLASS", { size: 6 }) + bub(X(3900), Y(2640), PG.crown) + bub(X(G.xZone[0] + 35), Y(1700), PG.trim) + bub(X(3560), Y(2375), PG.shelf) + bub(X(G.winC), Y(641), PG.edge) + bub(X(3607), Y(350), PG.pan) + bub(X(4223), Y(350), PG.pan); });
  { // 6 — the pillar
    const s = 12, x0 = G.xP1[0] - 60, x1 = G.xP1[1] + 60, ox = 46, oy = 262, X = (x) => ox + (x - x0) / s, Y = (h) => oy - h / s, w = (x1 - x0) / s;
    let o = wallArt(ox, oy, s, x0, x1) + line(ox - 8, oy, ox + w + 8, oy, `stroke="${COL.ink}" stroke-width="1.4"`);
    o += chainV(ox - 6, Y, [0, G.yTop, G.yCap, G.yEnt, H], { words: ["to the counter", "pillar", "its head", "cornice"], from: ox - 1 });
    o += dH(X(G.xP1[0]), X(G.xP1[1]), oy + 12, K.pil.w, { from: oy + 2, word: "wide", beside: "r" });
    o += bub(X(G.xP1[0] + 120), Y(G.yCap + 60), PG.pil) + bub(X(G.xP1[0] + 120), Y(G.yTop + 80), PG.pil) + bub(X(G.xP1[0] + 120), Y(641), PG.edge) + bub(X(G.xP1[0] + 120), Y(350), PG.pan);
    o += pic("head", 100, 33, 100, 76) + pic("foot", 100, 183, 100, 79);
    const ym = 121; o += say(100, ym, "NINE GROOVES, each half round", { size: 5.6 }) + dimRow(100, ym + 10, K.pil.fw, "wide each") + dimRow(100, ym + 20, (K.pil.w - 30) / 9 - K.pil.fw, "flat between them");
    o += say(100, ym + 33, "IT STANDS FORWARD", { size: 5.6 }) + dimRow(100, ym + 43, G.dF - K.centre.back, "of the painting’s panel") + dimRow(100, ym + 53, K.pil.proj, "of the bookcase");
    add({ title: "THE PILLAR", sub: "There are two, the same", scale: "1 in on paper = 1 ft" }, o);
  }
  { // 7 — the cupboards under the bookcase
    const s = 7, x1 = 1489, ox = 46, oy = 152, X = (x) => ox + x / s, Y = (h) => oy - h / s, [d0, d1] = G.doorY, D = G.doorsX;
    let o = wallArt(ox, oy, s, 0, x1, { h1: 735, lw: 0.45 }) + line(ox - 10, oy, X(x1) + 10, oy, `stroke="${COL.ink}" stroke-width="1.4"`);
    o += dV(ox - 6, Y(0), Y(d0), d0, { from: ox - 1 }) + dV(ox - 6, Y(d0), Y(d1), d1 - d0, { word: "door", from: ox - 1 }) + dV(ox - 6, Y(K.base.h), Y(G.yTop), K.base.top, { word: "edge", from: ox - 1 });
    o += dV(X(x1) + 7, Y(0), Y(G.yTop), G.yTop, { side: "r", word: "to the top", from: X(x1) + 1 });
    D.slice(0, 2).forEach(([a, b]) => (o += dH(X(a), X(b), oy + 14, b - a, { from: oy + 2, word: "each door" })));
    const q = M.door; o += tag(X((D[0][0] + D[0][1]) / 2), Y((d0 + d1) / 2), "RAISED MIDDLE");
    o += call(X(D[1][0]) + 19 / s, Y(d1 - 138), X(1010), 33, "BRASS DROP HANDLES", "one on each door, at the middle", { anchor: "middle" });
    o += call(X(D[1][0] + q.inset + 10), Y(d0 + 60), X(1000), oy + 29, "MOULDING ROUND EACH DOOR", "starts 1½ in from the edge", { anchor: "middle" });
    o += call(X(330), Y(K.base.h + 50), X(300), 33, "THE EDGE", `one big S-curve, page ${PG.edge}`, { anchor: "middle" });
    o += small(46, oy + 29, "A ¾ in strip of frame shows", { size: 4.8 }) + small(46, oy + 35, "above and below the doors.", { size: 4.8 });
    add({ land: 1, title: "THE CUPBOARDS", sub: "Under the bookcase; the same under the painting and the window", scale: "1:7" }, o + bub(X(D[0][0] + q.inset + 12), Y(350), PG.pan) + bub(X(D[1][1] - q.inset - 12), Y(350), PG.pan));
  }
  { // 8 — how deep: three cuts
    const s = 12, oy = 262, Y = (h) => oy - h / s; let o = defs() + A.defs;
    const cutAt = (ox, fn, name, l2) => art(ox, oy - H / s, s, tint(fn(0.34 * s)), 0.45, [ox - 10, oy - H / s - 1, 46, H / s + 2]) + say(ox + 12, oy + 8, name, { anchor: "middle", size: 5.6 }) + say(ox + 12, oy + 14.5, l2, { anchor: "middle", size: 4.6, weight: 500, fill: C.soft });
    const a = 26, b = 88, c = 150; o += cutAt(a, A.secA, "BOOKCASE", "left") + cutAt(b, A.secB, "PAINTING", "middle") + cutAt(c, A.secC, "WINDOW", "right");
    const dp = (ox, h, d0, d1) => dH(ox + d0 / s, ox + d1 / s, Y(h), d1 - d0, { size: MID, beside: "r", from: Y(h) + 1 });
    o += dp(a, 1390, 0, K.book.d) + dp(a, G.yTop + 25, 0, G.ctrF) + dp(a, 320, 0, K.base.d) + dp(a, H - 310, 0, K.book.d + 120) + dp(b, 1800, K.centre.back, G.dF) + dp(b, G.yTop + 200, K.centre.back + 20, G.ctrF) + dp(c, 1500, 0, K.win.set);
    add({ title: "HOW DEEP — FROM THE SIDE", sub: "Cut from floor to ceiling; the wall is on the left", scale: "1 in on paper = 1 ft", dwg: "AST-DR-044" }, o);
  }
  { // 9 — from above, in two halves
    const s = 12.5; let o = defs() + A.defs;
    const row = (x0, x1, oy, n1) => { const ox = 34, X = (x) => ox + (x - x0) / s, Y = (d) => oy + d / s; return { X, Y, q: art(ox - x0 / s, oy, s, tint(A.plan(0.34 * s, "70 40")), 0.45, [ox, oy - 19, (x1 - x0) / s, 58]) + say(ox, oy - 22, n1, { size: 6 }) }; };
    const a = row(0, G.pcx, 58, "LEFT HALF"), b = row(G.pcx, K.W, 141, "RIGHT HALF"), W = (r, x, t, o2) => tag(r.X(x), r.Y(150), t, { size: 4.8, ...o2 });
    o += a.q + b.q + dV(a.X(0) - 4, a.Y(0), a.Y(K.book.d), K.book.d, { word: "deep" }) + dH(a.X(0), a.X(G.xP1[0]), a.Y(K.book.d) + 25, K.book.w, { from: a.Y(K.book.d) + 12 }) + dH(a.X(G.xP1[0]), a.X(G.xP1[1]), a.Y(K.book.d) + 25, K.pil.w, { from: a.Y(G.dF) + 10 });
    o += W(a, 750, "BOOKCASE") + W(a, G.xP1[0] + 120, "PILLAR", { size: 4 }) + W(a, 2080, "PANEL, PAINTING");
    o += dH(b.X(G.xP2[0]), b.X(G.xP2[1]), b.Y(K.book.d) + 25, K.pil.w, { from: b.Y(G.dF) + 10, beside: "l" }) + dH(b.X(G.xZone[0]), b.X(K.W), b.Y(K.book.d) + 25, zone, { from: b.Y(K.book.d) + 12 }) + W(b, G.xP2[0] + 120, "PILLAR", { size: 4 }) + W(b, 2650, "PANEL") + W(b, G.winC, "WINDOW") + dV(b.X(K.W) + 5, b.Y(0), b.Y(G.dF), G.dF, { side: "r", word: "pillar" });
    add({ land: 1, title: "FROM ABOVE", sub: "Cut at 4 ft up · dashed lines are the counter below and the cornice above", scale: "1:12½" }, o);
  }
  // ═══════ the mouldings: each one in place, then its true shape cut through ═══════
  { // 10 — the edge above the cupboards: the owner's pick
    let o = pic("edge", 10, 29, 190, 106) + small(10, 143, "It runs wall to wall in one line and turns round both pillars, cut at 45°.");
    const pts = M.counter.map(([d, h]) => [d + 25, h]), q = up([[-44, 0], ...pts, [-44, 90]], 0.82, 104, 271), { X, Y } = q; o += say(10, 153, "ITS SHAPE, CUT THROUGH", { size: 6 }) + q.svg;
    o += chainV(X(-44) - 5, Y, [0, 8, 20, 31, 76, 90], { size: MID, from: X(-44) - 1 });
    o += dV(X(25) + 8, Y(0), Y(90), 90, { side: "r", word: "high", from: X(25) + 1, at: Y(58) }) + dH(X(0), X(25), Y(90) - 6, 25, { word: "out", from: Y(90) - 1, beside: "r" });
    o += line(X(0), Y(0) + 1, X(0), Y(0) + 8, `stroke="${COL.ink}" stroke-width="0.6" stroke-dasharray="2 1.4"`) + small(X(0) + 3, Y(0) + 7, "the cupboards’ face is here");
    o += call(X(13), Y(52), X(40), Y(40), "BIG S-CURVE", "", {}) + call(X(9), Y(14), X(40), Y(17), "HALF ROUND", "");
    add({ title: "THE EDGE ABOVE THE CUPBOARDS", sub: "Your pick: one big S-curve, like the cornice", scale: "about real size", dwg: "AST-DR-043" }, o);
  }
  { // 11 — the cornice
    let o = pic("cornice", 10, 29, 190, 106);
    const q = up([[-70, 0], ...M.crown, [-70, 307]], 2.42, 84, 279), { X, Y } = q; o += q.svg + `<rect x="${f(X(30))}" y="${f(Y(204))}" width="${f(12 / 2.42)}" height="${f(16 / 2.42)}" fill="${COL.teak}" stroke="${COL.ink}" stroke-width="0.7"/>`;
    o += chainV(X(-70) - 5, Y, [0, 40, 160, 185, 207, 242, 292, 307], { size: 6.2, from: X(-70) - 1 });
    o += dH(X(0), X(120), Y(307) - 5, 120, { word: "out", from: Y(307) - 1 }) + dV(166, Y(0), Y(307), 307, { side: "r", word: "high", from: 158, at: Y(250) });
    o += call(X(42), Y(196), X(62), Y(150), "LITTLE BLOCKS", "½ in wide, ⅝ in high,") + small(X(62), Y(150) + 11.8, "one every ¾ in", { size: 4.6 }) + call(X(62), Y(236), X(124), Y(212), "HOLLOW", "") + call(X(20), Y(22), X(62), Y(40), "TWO FLAT STEPS", "");
    add({ title: "THE CORNICE", sub: "At the ceiling, the whole width; it steps out over each pillar", scale: "about ⅖ real size", dwg: DET }, o);
  }
  { // 12 — the painting's carved frame
    let o = pic("frame", 10, 29, 190, 122); const s = 0.66, ox = 30, oy = 216, X = (a) => ox + a / s, Y = (p) => oy - p / s, e = M.egg;
    o += say(10, 164, "ITS SHAPE, CUT THROUGH", { size: 6 }) + cut([[-9, -9], [-9, 0], ...M.frame, [96, 0], [96, -9]], X, Y) + line(X(0), Y(0), X(70), Y(0), `stroke="${COL.ink}" stroke-width="0.5"`);
    o += `<ellipse cx="${f(X(e.at))}" cy="${f(Y(10))}" rx="${f(e.b / s)}" ry="${f(e.h / s)}" fill="${COL.teak}" stroke="${COL.ink}" stroke-width="0.8"/><circle cx="${f(X(M.pearl.at))}" cy="${f(Y(3))}" r="${f(4 / s)}" fill="${COL.teak}" stroke="${COL.ink}" stroke-width="0.8"/>`;
    o += chainH(X, Y(-9) + 11, [0, 14, 30, 70], Y(-9) + 1) + dH(X(0), X(70), Y(-9) + 23, 70, { from: Y(-9) + 11, word: "wide" }) + dV(X(0) - 3, Y(0), Y(25), 25, { size: MID, from: X(0) - 1 });
    o += call(X(52.5), Y(13), X(40), Y(25) - 3, "EGG AND DART", "") + call(X(M.pearl.at), Y(6), X(84), Y(25) + 6, "PEARLS", "just inside");
    const y = 263; [["EGGS", "1", "in", "apart, a dart between"], ["PEARLS", "5/16", "in", "across"], ["PEARLS", "1/2", "in", "apart"]].forEach(([a, n, u, w], i) => { const x = [10, 92, 148][i]; o += say(x, y, a, { size: 5.4 }) + T(x, y + 9, `${n}<tspan font-size="4.4" font-weight="500" dx="0.8">${u}</tspan><tspan font-size="${WORD}" font-weight="600" dx="1.6">${w}</tspan>`, { size: 7, weight: 700, fill: C.dim }); });
    add({ title: "THE PAINTING’S FRAME", sub: "Two steps, a row of eggs, then a string of pearls", scale: "bigger than real size", dwg: DET }, o);
  }
  { // 13 — the pillar's head and foot
    let o = ""; const one = (name, l2, p, y, pts, H1, hs, out, s, oy, ox) => { const q = up([[-30, 0], ...pts, [-30, H1]], s, ox, oy);
      return say(10, y - 4, name, { size: 6 }) + small(10 + name.length * 4.4 + 3, y - 4, l2) + pic(p, 10, y, 96, 104) + q.svg + chainV(q.X(-30) - 4, q.Y, hs, { size: 6.2, from: q.X(-30) - 1 }) + dH(q.X(0), q.X(out), q.Y(H1) - 5, out, { from: q.Y(H1) - 1, beside: "r", word: "out", size: MID }) + dV(q.X(out) + 7, q.Y(0), q.Y(H1), H1, { side: "r", word: "in all", size: MID, from: q.X(out) + 1 }); };
    o += one("ITS HEAD", "under the cornice", "head", 39, M.cap, 120, [0, 18, 50, 80, 94, 120], 22, 1.3, 140, 153) + one("ITS FOOT", "on the counter", "foot", 163, M.base, 62, [0, 30, 48, 62], 18, 1.0, 250, 160);
    add({ title: "THE PILLAR’S HEAD AND FOOT", sub: "The shapes that run round it, and each one cut through", scale: "about real size", dwg: DET }, o);
  }
  const lying = (pts, field, s, ox, oy, w0, w1, t) => { const X = (a) => ox + a / s, Y = (p) => oy - p / s; return { X, Y, svg: cut([[w0, -t], [w0, 0], ...pts, ...(field ? [[field[0], 0], [field[1], field[2]], [w1, field[2]]] : [[w1, 0]]), [w1, -t]], X, Y) }; };
  { // 14 — the long frames and the cupboard doors
    let o = ""; const bd = M.band, dr = M.door;
    { const y = 39, q = lying(bd.pts, bd.field, 0.74, 124, 95, -9, 56, 12), { X, Y } = q;
      o += say(10, y - 4, "THE LONG FRAMES", { size: 6 }) + small(90, y - 4, "above the books and the painting") + pic("band", 10, y, 92, 104) + q.svg;
      o += dH(X(0), X(32), Y(-12) + 11, 32, { from: Y(-12) + 1, word: "wide" }) + dV(X(0) - 3, Y(0), Y(14), 14, { size: MID, from: X(0) - 1 }) + call(X(3), Y(13), X(14), Y(14) - 16, "ROUND BEAD", "then an S-curve") + call(X(50), Y(5), 200, Y(14) - 2, "FLAT MIDDLE", "", { anchor: "end", end: "bottom" });
      o += small(112, 133, "Outside size of each long frame:", { size: 4.6 }) + dimRow(112, 142.5, G.bandB[2] - G.bandB[0], "books", 6.4) + dimRow(160, 142.5, G.bandC[2] - G.bandC[0], "painting", 6.4); }
    { const y = 163, q = lying(dr.pts, dr.field.map((k, i) => (i < 2 ? k - dr.inset : k)), 0.88, 124, 214, -9, 66, 14), { X, Y } = q;
      o += say(10, y - 4, "THE CUPBOARD DOORS", { size: 6 }) + small(90, y - 4, "and the pillars’ lower panels") + pic("door", 10, y, 92, 104) + q.svg;
      o += dH(X(0), X(24), Y(-14) + 11, 24, { from: Y(-14) + 1, size: MID }) + dH(X(33), X(57), Y(-14) + 11, 24, { from: Y(-14) + 1, size: MID }) + dV(X(0) - 3, Y(0), Y(14), 14, { size: MID, from: X(0) - 1 }) + call(X(3), Y(13), X(14), Y(14) - 16, "ROUND BEAD", "then an S-curve") + call(X(48), Y(6), 200, Y(14) - 2, "SLOPE UP", "", { anchor: "end", end: "bottom" });
      o += small(112, 254, "It starts 1½ in from the door’s edge,", { size: 4.6 }) + small(112, 260, "1⅛ in on the pillars’ panels.", { size: 4.6 }) + small(112, 266, "The middle stands ⅜ in forward.", { size: 4.6 }); }
    add({ title: "LONG FRAMES AND DOORS", sub: "The moulding round each panel, and its shape cut through", scale: "bigger than real size", dwg: DET }, o);
  }
  { // 15 — window trim, skirting, the pillar's plinth
    let o = ""; const row = (i, name, l2, p) => { const y = 36 + i * 83; return say(10, y - 3, name, { size: 6 }) + small(14 + name.length * 4.35, y - 3, l2) + pic(p, 10, y, 90, 70); };
    o += row(0, "WINDOW TRIM", "three flat steps down to the glass", "trim") + row(1, "SKIRTING", "on the counter, behind the painting", "skirting") + row(2, "PILLAR’S PLINTH", "at the floor, round each pillar", "plinth");
    { const q = lying([...M.arch.slice(1, -1), [70, 0]], null, 0.96, 121, 70, 0, 70, 0.01), { X, Y } = q; o += q.svg + [[0, 20], [20, 40], [40, 70]].map(([a, b]) => dH(X(a), X(b), Y(0) + 11, b - a, { from: Y(0) + 1, size: 6 })).join("") + dH(X(0), X(70), Y(0) + 24, 70, { from: Y(0) + 11, word: "wide" }) + dV(X(0) - 2, Y(0), Y(18), 18, { size: 6, from: X(0) - 1 }) + small(X(44), Y(0) - 12, "glass side →", { size: 4.6 }); }
    { const q = up(M.skirt, 1.9, 146, 187), { X, Y } = q; o += q.svg + dV(X(0) - 5, Y(0), Y(120), 120, { word: "high", from: X(0) - 1 }) + dH(X(0), X(20), Y(120) - 4, 20, { from: Y(120) - 1, beside: "r", word: "thick", size: MID }); }
    { const q = up([[-30, 0], ...M.plinth.slice(1, -1), [-30, 100]], 1.58, 158, 268), { X, Y } = q; o += q.svg + chainV(X(-30) - 4, Y, [0, 70, 100], { size: MID, from: X(-30) - 1 }) + dV(X(12) + 5, Y(0), Y(100), 100, { side: "r", word: "high", size: MID, from: X(12) + 1 }) + dH(X(0), X(12), Y(100) - 4, 12, { from: Y(100) - 1, beside: "r", word: "out", size: MID }); }
    add({ title: "TRIM, SKIRTING AND PLINTH", sub: "Each one in place, and its shape cut through", scale: "as marked", dwg: DET }, o);
  }
  { // 16 — the shelves, and the niches over the books and the window
    let o = pic("shelf", 10, 36, 92, 60) + pic("niches", 108, 36, 92, 60) + say(10, 33, "THE SHELVES", { size: 6 }) + say(108, 33, "THE NICHES", { size: 6 });
    { const s = 1.62, ox = 22, oy = 125, X = (d) => ox + (d - 18) / s, Y = (h) => oy - h / s, st = K.book.st;   // a shelf cut through, the room to the right
      o += cut([[18, 0], [226, 0], [226, 6], [242, 6], [242, 0], [278, 0], [278, st], [18, st]], X, Y) + line(X(18), Y(st / 2), X(278), Y(st / 2), `stroke="${COL.ink}" stroke-width="0.6"`);
      o += dV(X(278) + 5, Y(0), Y(st), st, { side: "r", den: 16, size: MID, from: X(278) + 1 }) + dH(X(18), X(278), Y(0) + 20, 260, { from: Y(0) + 2, word: "deep" }) + call(X(234), Y(4), X(196), Y(0) + 9, "GROOVE FOR THE STRIP LIGHT", "", { anchor: "end", end: "right" }) + small(22, Y(st) - 4, "One shelf, cut through: two 12 mm plies glued together", { size: 4.8 }); }
    const N = K.niche; const soffit = (y, name, list, [xa, xb], d0, d1, c) => { const s = (xb - xa) / 158, ox = 14, X = (x) => ox + (x - xa) / s, Y = (d) => y + (d - d0) / s;
      let q = say(10, y - 4, name, { size: 5.6 }) + rect(X(xa), Y(d0), (xb - xa) / s, (d1 - d0) / s, `fill="${COL.teak}" stroke="${COL.ink}" stroke-width="0.8"`);
      list.forEach(([a, b]) => { const y0 = Y(c - N.wid / 2), w = (b - a) / s, h = N.wid / s; q += rect(X(a), y0, w, h, `fill="#d9b88e" stroke="${COL.ink}" stroke-width="0.8"`) + rect(X(a + 12), y0 + 12 / s, w - 24 / s, h - 24 / s, `fill="#e8cfad" stroke="${COL.ink}" stroke-width="0.4"`) + `<circle cx="${f(X((a + b) / 2))}" cy="${f(Y(c))}" r="${f(Math.max(2, N.light / 2 / s))}" fill="#fff" stroke="${COL.ink}" stroke-width="0.7"/>`; });
      return q + list.map(([a, b]) => dH(X(a), X(b), Y(d1) + 11, b - a, { from: Y(d1) + 1, size: MID })).join("") + dV(X(xb) + 4, Y(c - N.wid / 2), Y(c + N.wid / 2), N.wid, { side: "r", size: MID, from: X(xb) + 1 }); };
    o += soffit(165, "OVER THE BOOKS, looking up", G.nB, G.xSh, K.book.back, K.book.d, N.cB) + soffit(224, "OVER THE WINDOW, looking up", G.nW, G.xWin, 0, K.win.set, N.cW);
    o += dimRow(118, 161.4, N.depth, "up into the wood, each one", 6.4) + dimRow(118, 220.4, N.gap, "of wood between them", 6.4);
    add({ title: "SHELVES AND LIGHT NICHES", sub: "Three niches over the books, three over the window", scale: "as marked", dwg: "AST-DR-043" }, o);
  }
  { // 17 — the lights
    const s = 26, ox = 62, oy = 166, X = (x) => ox + x / s, Y = (h) => oy - h / s, y = K.lamp.y, dot = (x, h) => `<circle cx="${f(X(x))}" cy="${f(Y(h))}" r="1.9" fill="#ffcf4a" stroke="${COL.ink}" stroke-width="0.5"/>`;
    let o = wallArt(ox, oy, s, 0, K.W, { lw: 0.28, th: 0.2 }) + line(ox - 8, oy, X(K.W) + 8, oy, `stroke="${COL.ink}" stroke-width="1.2"`);
    const nb = G.nB.map(([a, b]) => (a + b) / 2), nw = G.nW.map(([a, b]) => (a + b) / 2); nb.forEach((x) => (o += dot(x, G.yOpen + 35))); nw.forEach((x) => (o += dot(x, G.yWin + 35)));
    K.book.shelves.forEach((h) => (o += line(X(90), Y(h - 34), X(1400), Y(h - 34), 'stroke="#f2a900" stroke-width="1.1"'))); [-1, 1].forEach((m) => (o += dot(G.pcx + m * K.spots.dx, G.yOpen - 14)));
    o += call(X(nb[0]), Y(G.yOpen + 35), 50, 48, "3 NICHE LIGHTS", "3000 K", { anchor: "end", end: "right" }) + call(X(120), Y(K.book.shelves[2] - 34), 50, 86, "4 STRIPS", "one under", { anchor: "end", end: "right" }) + say(50, 97.6, "each shelf", { size: 4.6, weight: 500, fill: C.soft, anchor: "end" });
    o += call(X(nw[2]), Y(G.yWin + 35), 246, 48, "3 NICHE LIGHTS", "3000 K", { end: "left" }) + call(X((G.xP2[0] + G.xP2[1]) / 2 + K.lamp.span + 30), Y(y + 150), 246, 94, "2 WALL LAMPS", "one on each", { end: "left" }) + say(246, 105.6, "pillar, 2700 K", { size: 4.6, weight: 500, fill: C.soft });
    o += call(X(G.pcx + K.spots.dx), Y(G.yOpen - 14), X(2950), 37, "2 SMALL SPOTS", `over the painting`, { end: "bottom" }) + call(X(G.pcx - 80), Y(G.pcy + K.centre.painting[1] / 2 + 80), X(1250), 37, "PICTURE LIGHT", "brass, above the painting", { end: "bottom" });
    const lx = X((G.xP2[0] + G.xP2[1]) / 2); o += line(lx, Y(y), X(K.W) + 8, Y(y), `${"stroke=\"" + C.dim + "\""} stroke-width="0.35"`) + dV(X(K.W) + 8, Y(0), Y(y), y, { side: "r", word: "middle of the lamp", from: X(K.W) + 1, at: Y(430) });
    o += dH(X(G.pcx - K.spots.dx), X(G.pcx + K.spots.dx), oy + 14, 2 * K.spots.dx, { from: oy + 2, word: "between the spots", size: MID });
    add({ land: 1, title: "THE LIGHTS", sub: "Where each one goes; strips and niches warm white", scale: "1:26" }, o);
  }
  return P;
}
// a red figure with its word, standing on its own
function dimRow(x, y, mm, word, size = MID) { return T(x, y, dimT(mm, size) + `<tspan font-size="${WORD}" font-weight="600" dx="1.6">${esc(word)}</tspan>`, { size, weight: 700, fill: C.dim }); }
const chainH = (X, y, xs, from) => xs.slice(1).map((x, i) => dH(X(xs[i]), X(x), y, x - xs[i], { from, size: 6 })).join("");
module.exports = { studywall };
