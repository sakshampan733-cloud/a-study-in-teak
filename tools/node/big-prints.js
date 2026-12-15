// The big-print A4 sets (owner, 14 Dec 2026: "bare eye, I cannot see a single measurement … if a carpenter has thick
// glasses, how will he see my drawing?"). One view to a page, few figures and all of them large, feet and inches only;
// nothing on a page is lettered under 4 mm. Drawn from the same geometry as the A3 sheets: window.VANITY_FINAL in
// drawings/vanity.js and window.SW2ART / SW2GEOM in drawings/studywall2.js.
//
//   node tools/node/big-prints.js <out folder> [vanity] [studywall]
//
// The study wall's pages carry pictures from the Fusion model: tools/fusion/studywall_pics.py, then tools/node/study-pics.js.
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..", "..");
const PK = require("./printkit");
const { C, FONT, COND, f, esc, T, rect, line, dimT, dimPlain, tw, writePdf, writeImage, browser } = PK;
const DATE = "14 Dec 2026";
const COL = { teak: "#f0dcc3", teakDeep: "#e0c09a", glass: "#dbe9ef", burl: "#c88d6c", marble: "#f4eee1", chrome: "#e4eaec", hatch: "#9a6a45", grey: "#eceae6", ink: "#17130f" };
global.window = {};
require(path.join(ROOT, "drawings/kit.js")); require(path.join(ROOT, "drawings/iso.js"));
require(path.join(ROOT, "drawings/vanity.js")); require(path.join(ROOT, "drawings/studywall2.js"));
const V = window.VANITY_FINAL, A = window.SW2ART, G = window.SW2GEOM, K = G.K, M = K.prof;

// ── lettering and dimensions: figures BIG, red, always upright ──
const BIG = 8, MID = 6.8, WORD = 4.6;
const halo = (s, w = 1.9) => `<g paint-order="stroke" stroke="#fff" stroke-width="${w}" stroke-linejoin="round">${s}</g>`;
const dw = (mm, s, d) => { const t = dimPlain(mm, d).replace(/[⅛¼⅜½⅝¾⅞]|\d+\/\d+/g, "00"); return [...t].reduce((a, c) => a + (/\d/.test(c) ? 0.62 : c === " " ? 0.14 : 0.34), 0) * s; };   // about how wide a figure prints
const RED = `stroke="${C.dim}"`;
const tick = (x, y) => line(x - 1.5, y + 1.5, x + 1.5, y - 1.5, `${RED} stroke-width="0.9"`);
function dH(x0, x1, y, mm, o = {}) {                          // along: the figure over the line, or beside it when it will not fit
  const s = o.size || BIG, w = dw(mm, s, o.den), word = o.word || "", gap = Math.abs(x1 - x0), both = word && gap > w + tw(word, WORD, 0.6) + 4;
  let g = line(x0, y, x1, y, `${RED} stroke-width="0.5"`) + [x0, x1].map((x) => line(x, o.from ?? y - 3, x, y + 2, `${RED} stroke-width="0.35"`) + tick(x, y)).join("");
  if (o.beside || w + 1 > gap) { const r = o.beside !== "l", tx = r ? Math.max(x0, x1) + 3 : Math.min(x0, x1) - 3;
    return g + halo(T(tx, y + s * 0.36, dimT(mm, s, o.den) + (word ? `<tspan font-size="${WORD}" font-weight="600" dx="1.5">${esc(word)}</tspan>` : ""), { size: s, fill: C.dim, anchor: r ? "start" : "end" })); }
  g += halo(T((x0 + x1) / 2, y - 1.8, dimT(mm, s, o.den) + (both ? `<tspan font-size="${WORD}" font-weight="600" dx="1.8">${esc(word)}</tspan>` : ""), { size: s, fill: C.dim, anchor: "middle" }));
  if (word && !both) g += halo(T((x0 + x1) / 2, y + WORD + 1.2, esc(word), { size: WORD, fill: C.dim, weight: 600, anchor: "middle" }));
  return g;
}
function dV(x, y0, y1, mm, o = {}) {                          // up: the figure stands beside the line, never turned
  const s = o.size || BIG, r = o.side === "r", tx = x + (r ? 3 : -3), an = r ? "start" : "end", cy = o.at ?? (y0 + y1) / 2, word = o.word;
  let g = line(x, y0, x, y1, `${RED} stroke-width="0.5"`) + [y0, y1].map((y) => line(o.from ?? x - 2, y, x + (r ? 2 : 2), y, `${RED} stroke-width="0.35"`) + tick(x, y)).join("");
  g += halo(T(tx, cy + s * 0.36 - (word ? WORD * 0.55 : 0), dimT(mm, s, o.den), { size: s, fill: C.dim, anchor: an }));
  if (word) g += halo(T(tx, cy + s * 0.36 + WORD * 0.75, esc(word), { size: WORD, fill: C.dim, weight: 600, anchor: an }));
  return g;
}
const chainV = (x, Y, hs, o = {}) => hs.slice(1).map((h, i) => (o.skip || []).includes(i) ? "" : dV(x, Y(hs[i]), Y(h), h - hs[i], { ...o, word: (o.words || [])[i], at: (o.at || [])[i], size: (o.sizes || [])[i] || o.size })).join("");
const say = (x, y, txt, o = {}) => halo(T(x, y, txt.includes("<") ? txt : esc(txt), { size: 5.4, weight: 700, ...o }), o.halo ?? 1.9);
function call(x, y, tx, ty, l1, l2, o = {}) {                 // a thick pointer with a dot, a bold line and a plain one; it leaves from whichever side of the words faces the dot
  const an = o.anchor || "start", W = Math.max(tw(l1, 5.4, 0.68), l2 ? tw(l2, 4.6, 0.52) : 0), x0 = an === "end" ? tx - W : an === "middle" ? tx - W / 2 : tx, x1 = x0 + W, top = ty - 5.5, bot = ty + (l2 ? 7.8 : 1.8);
  const inside = x > x0 - 8 && x < x1 + 8, q = o.end || (inside || x < x0 === false && x > x1 === false ? (y < top ? "top" : "bottom") : x < x0 ? "left" : "right");
  const [ex, ey] = q === "top" ? [Math.min(x1 - 3, Math.max(x0 + 3, x)), top] : q === "bottom" ? [Math.min(x1 - 3, Math.max(x0 + 3, x)), bot] : q === "left" ? [x0 - 1.8, ty - 1.9] : [x1 + 1.8, ty - 1.9];
  return line(x, y, ex, ey, `stroke="${COL.ink}" stroke-width="0.5"`) + `<circle cx="${f(x)}" cy="${f(y)}" r="1.1" fill="${COL.ink}"/>` +
    say(tx, ty, l1, { anchor: an }) + (l2 ? say(tx, ty + 5.8, l2, { anchor: an, size: 4.6, weight: 500, fill: C.soft }) : "");
}
// ── the page: a big title, what it shows, the drawing number and page at the foot ──
function page(o, body) {
  const [w, h] = o.land ? [297, 210] : [210, 297];
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}mm" height="${h}mm"><rect width="${w}" height="${h}" fill="#fff"/>`;
  s += rect(10, 9, 13, 13, `rx="2" fill="${C.teak}"`) + T(16.5, 18.8, String(o.n), { size: 9, weight: 700, fill: "#fff", anchor: "middle", cond: true });
  s += T(27, 16.6, esc(o.title), { size: 9.6, weight: 700, cond: true, ls: 0.2 }) + T(27, 22.6, esc(o.sub), { size: 4.8, fill: C.soft });
  s += body;
  s += line(10, h - 12, w - 10, h - 12, `stroke="${COL.ink}" stroke-width="0.5"`) + T(10, h - 6.2, `<tspan font-weight="700">${esc(o.set)}</tspan> · ${o.scale ? esc(o.scale) + " · " : ""}print at 100%`, { size: 4.2 });
  s += T(w - 10, h - 6.2, `${esc(o.dwg)} · ${o.date || DATE} · page ${o.n} of ${o.of}`, { size: 4.2, anchor: "end" });
  return { svg: s + "</svg>", w, h };
}
// real mm drawn at 1:s with its origin at (ox, oy), its lines in paper mm
const art = (ox, oy, s, inner, lw = 0.45, clip) => { const id = "c" + (art.n = (art.n || 0) + 1);
  return (clip ? `<clipPath id="${id}"><rect x="${f(clip[0])}" y="${f(clip[1])}" width="${f(clip[2])}" height="${f(clip[3])}"/></clipPath><g clip-path="url(#${id})">` : "") +
    `<g transform="translate(${f(ox)} ${f(oy)}) scale(${1 / s})" stroke="${COL.ink}" stroke-width="${lw * s}" fill="none" stroke-linejoin="round" stroke-linecap="round">${inner}</g>` + (clip ? "</g>" : ""); };
const RC = (x0, y0, x1, y1, fill, sw, x = "") => `<rect x="${f(Math.min(x0, x1))}" y="${f(Math.min(y0, y1))}" width="${f(Math.abs(x1 - x0))}" height="${f(Math.abs(y1 - y0))}" fill="${fill}"${sw ? ` stroke-width="${f(sw)}"` : ""} ${x}/>`;
// a picture filling its box: from the Fusion model (tools/node/study-pics.js), or the vanity's (tools/walk/vanity_picture.py)
const pic = (name, x, y, w, h, o = {}) => { const p = [`build/fusion/pics/out/${name}.jpg`, `build/vanity/${name}`].map((q) => path.join(ROOT, q)).find((q) => fs.existsSync(q));
  return `<image x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" preserveAspectRatio="${o.fit || "xMidYMid slice"}" ${o.x || ""} href="data:image/jpeg;base64,${fs.readFileSync(p).toString("base64")}"/>` + (o.bare ? "" : rect(x, y, w, h, `fill="none" stroke="${COL.ink}" stroke-width="0.6"`)); };
const FTIN = (s) => `1 ${s} on paper = 1 ft`;

// ═════════════════════════════════════ THE VANITY ═════════════════════════════════════
function vanity() {
  const set = "BATHROOM VANITY", dwg = "AST-DR-021", date = "15 Dec 2026", of = 6, L = V.L, D = V.D, DE = D - V.endBack, [b0, b1] = V.bank, AX = V.AX, P = [];
  const E = (h) => -h, OUT = [];
  const bowl = (xc, sw) => { const r = V.bowl.d / 2, b = V.counter, h = V.bowl.h; return `<path d="M ${xc - r} ${E(b + h)} L ${xc + r} ${E(b + h)} C ${xc + r} ${E(b + h * 0.35)} ${xc + r * 0.55} ${E(b)} ${xc + r * 0.3} ${E(b)} L ${xc - r * 0.3} ${E(b)} C ${xc - r * 0.55} ${E(b)} ${xc - r} ${E(b + h * 0.35)} ${xc - r} ${E(b + h)} Z" fill="#fff"/>`; };
  const spoutF = () => RC(AX - 30, E(V.spout.h - 15), AX + 30, E(V.spout.h + 45), COL.chrome) + RC(AX - 11, E(V.spout.h - 40), AX + 11, E(V.spout.h - 15), COL.chrome);
  const hand = (s) => { const d = V.leftHandle, p = V.pullOutHandle, c = (b1 + L) / 2; return RC(d.x - d.len / 2 - 14, E(d.h - 6), d.x + d.len / 2 + 14, E(d.h + 6), COL.chrome, 0.45 * s, 'rx="6"') + RC(c - p.len / 2 - 14, E(p.h - 6), c + p.len / 2 + 14, E(p.h + 6), COL.chrome, 0.45 * s, 'rx="6"'); };
  const fronts = (s) => RC(0, E(V.clear), b0, E(V.top), COL.burl) + RC(b1, E(V.clear), L, E(V.top), COL.burl) +
    RC(b0, E(V.clear), b1, E(V.counter), COL.marble, 0.9 * s) + `<path d="M ${b0} ${E(V.top)} L ${b1} ${E(V.top)} M ${b0} ${E(V.big[1])} L ${b1} ${E(V.big[1])} M ${AX} ${E(V.big[1])} L ${AX} ${E(V.top)}" stroke-width="${0.45 * s}"/>` + hand(s);

  { // 1 — the front
    const s = 8, ox = 52, oy = 160, X = (x) => ox + x / s, Y = (h) => oy - h / s;
    let o = art(ox, oy, s, fronts(s) + bowl(AX) + spoutF());
    o += line(ox - 14, oy, X(L) + 14, oy, `stroke="${COL.ink}" stroke-width="1.4"`) + say(X(AX), oy - 5.5, "FLOATS — NOTHING ON THE FLOOR", { anchor: "middle", size: 5 });
    o += say(X(b0 / 2), Y(400), "BURL", { anchor: "middle", size: 6.5, halo: 0 }) + say(X(AX), Y(330), "MARBLE", { anchor: "middle", size: 6.5, halo: 0 }) + `<g transform="rotate(-90 ${f(X((b1 + L) / 2))} ${f(Y(380))})">${say(X((b1 + L) / 2), Y(380) + 2.2, "BURL", { anchor: "middle", size: 6.5, halo: 0 })}</g>`;
    o += chainV(X(0) - 6, Y, [0, V.clear, V.counter, V.counter + V.bowl.h], { words: ["off the floor", "body", "sink"], from: X(0) - 1 });
    o += chainV(X(L) + 7, Y, [0, V.clear, V.big[1], V.top, V.counter], { side: "r", from: X(L) + 1, words: ["", "big drawer", "", "marble top"], sizes: [BIG, BIG, BIG, MID], at: [null, null, null, Y(V.counter) - 5] });
    o += dH(X(0), X(b0), oy + 13, b0, { from: oy + 1 }) + dH(X(b0), X(b1), oy + 13, b1 - b0, { from: oy + 1 }) + dH(X(b1), X(L), oy + 13, L - b1, { from: oy + 1 });
    o += dH(X(0), X(L), oy + 27, L, { from: oy + 14, word: "in all" });
    P.push(page({ n: 1, of, set, dwg, date, land: 1, title: "THE FRONT", sub: "2 ft tall, 2 ft 4 in with the sink, hung 6 in off the floor", scale: "1:8" }, o));
  }
  { // 2 — the fronts, each with its own size and how it opens
    const s = 7.5, ox = 20, oy = 146, X = (x) => ox + x / s, Y = (h) => oy - (h - V.clear) / s;
    let o = art(ox, oy + V.clear / s, s, fronts(s));
    const size = (cx, cy, name, how, w, h) => say(cx, cy - 8, name, { anchor: "middle", size: 6, halo: 0 }) + say(cx, cy - 2, how, { anchor: "middle", size: 4.6, weight: 600, fill: C.soft, halo: 0 }) +
      T(cx, cy + 6.5, dimT(w, MID), { size: MID, anchor: "middle", fill: C.dim }) + (h ? T(cx, cy + 15, `<tspan font-size="4.6" font-weight="600">by </tspan>` + dimT(h, MID), { size: MID, anchor: "middle", fill: C.dim }) : "");
    o += size(X(b0 / 2), Y(440), "BIG DRAWER", "pulls straight out", b0, V.top - V.clear);
    o += size(X(AX), Y(350), "BIG DRAWER", "push to open", b1 - b0, V.big[1] - V.big[0]);
    [[b0 + AX, 2], [b1 + AX, 2]].forEach(([q, n]) => { const cx = X(q / n), cy = Y(635); o += say(cx, cy - 3, "DRAWER · push to open", { anchor: "middle", size: 4.6, halo: 0 }) + T(cx, cy + 6, dimT(b0, 6.2) + `<tspan font-size="4.6" font-weight="600" dx="1.6">by </tspan>` + dimT(V.top - V.big[1], 6.2).replace("<tspan ", `<tspan dx="1.6" `), { size: 6.2, anchor: "middle", fill: C.dim }); });
    o += call(X((b1 + L) / 2), Y(400), X(L) + 7, Y(440), "PULL-OUT", "pulls straight out") + T(X(L) + 7, Y(440) + 15.5, dimT(L - b1, MID), { size: MID, fill: C.dim }) + T(X(L) + 7, Y(440) + 24, `<tspan font-size="4.6" font-weight="600">by </tspan>` + dimT(V.top - V.clear, MID), { size: MID, fill: C.dim });
    o += call(X(V.leftHandle.x), Y(V.leftHandle.h), X(V.leftHandle.x), Y(V.top) - 17, "HANDLE ACROSS", "in the middle, near the top", { anchor: "middle" });
    o += call(X(b0 / 2), Y(V.clear + 30), X(b0 / 2 + 40), oy + 14, "ONE DEEP DRAWER", "full height: no door, no shelf", { anchor: "middle" });
    o += call(X((b1 + L) / 2), Y(V.pullOutHandle.h) , X(L) - 4, Y(V.top) - 17, "HANDLE ACROSS", "in the middle, near the top", { anchor: "middle" });
    o += call(X(AX + 200), Y(V.big[0] + 30), X(AX + 330), oy + 14, "FULL-SIZE FRONTS, NO BORDERS", "only a hairline, 1/16 in, between one and the next", { anchor: "middle" });
    P.push(page({ n: 2, of, set, dwg, date, land: 1, title: "THE FRONTS", sub: "What each one is, its size, and how it opens", scale: "1:7½" }, o));
  }
  { // 3 — the pictures
    let o = pic("vanity_closed.jpg", 10, 30, 190, 119) + pic("vanity_open.jpg", 10, 160, 190, 119);
    o += say(15, 143, "CLOSED", { size: 7 }) + say(15, 273, "OPEN", { size: 7 });
    P.push(page({ n: 3, of, set, dwg, date, title: "WHAT IT LOOKS LIKE", sub: "Both burl ends pull straight out · marble: push to open" }, o));
  }
  { // 4 — from above
    const s = 8, ox = 52, oy = 60, X = (x) => ox + x / s, Y = (d) => oy + d / s;
    let g = RC(-110, -56, L + 110, 0, "url(#hatB)", 0, 'stroke="none"') + `<path d="M -110 0 L ${L + 110} 0" stroke-width="${0.8 * s}"/>`;
    g += RC(0, 0, b0, DE, COL.burl) + RC(b1, 0, L, DE, COL.burl) + RC(b0, 0, b1, D, COL.marble, 0.9 * s);
    const d = V.leftHandle, p = V.pullOutHandle, c = (b1 + L) / 2;
    g += RC(d.x - d.len / 2 - 14, DE + 24, d.x + d.len / 2 + 14, DE + 36, COL.chrome) + `<path d="M ${d.x - d.len / 2} ${DE} L ${d.x - d.len / 2} ${DE + 24} M ${d.x + d.len / 2} ${DE} L ${d.x + d.len / 2} ${DE + 24} M ${c - p.len / 2} ${DE} L ${c - p.len / 2} ${DE + 24} M ${c + p.len / 2} ${DE} L ${c + p.len / 2} ${DE + 24}"/>` + RC(c - p.len / 2 - 14, DE + 24, c + p.len / 2 + 14, DE + 36, COL.chrome);
    g += `<circle cx="${AX}" cy="${V.bowl.c}" r="${V.bowl.d / 2}" fill="#fff"/><circle cx="${AX}" cy="${V.bowl.c}" r="${V.bowl.d / 2 - 12}"/><circle cx="${AX}" cy="${V.bowl.c}" r="22"/>` + RC(AX - 11, 0, AX + 11, V.spout.reach, COL.chrome);
    let o = defs() + art(ox, oy, s, g);
    o += say(X(150), oy - 1.6, "WALL", { anchor: "middle", size: 5 });
    o += say(X(b0 / 2), Y(330), "BURL", { anchor: "middle", size: 6.5, halo: 0 }) + say(X(AX), Y(560), "MARBLE", { anchor: "middle", size: 6.5, halo: 0 }) + say(X(1250), Y(300), "SINK", { anchor: "middle", size: 5.4, halo: 0 }) + T(X(1250), Y(300) + 7.5, dimT(V.bowl.d, MID), { size: MID, anchor: "middle", fill: C.dim }) + T(X(1250), Y(300) + 13, "across", { size: WORD, anchor: "middle", weight: 600, fill: C.dim });
    o += dV(X(0) - 6, Y(0), Y(DE), DE, { word: "burl ends", from: X(0) - 1 }) + dV(X(L) + 7, Y(0), Y(D), D, { side: "r", word: "marble", from: X(b1) + 1 });
    const y1 = Y(D) + 16;
    o += dH(X(0), X(AX), oy - 13, AX, { from: oy - 1, word: "to the middle of the tap" }) + dH(X(AX), X(L), oy - 13, L - AX, { from: oy - 1 });
    o += dH(X(0), X(b0), y1, b0, { from: Y(DE) + 6 }) + dH(X(b0), X(b1), y1, b1 - b0, { from: Y(D) + 1, word: "marble" }) + dH(X(b1), X(L), y1, L - b1, { from: Y(DE) + 6 });
    o += call(X(b0), Y(DE + 13), X(b0) + 8, y1 + 16, "THE MARBLE STANDS 1 IN IN FRONT", "of the burl, on both sides");
    P.push(page({ n: 4, of, set, dwg, date, land: 1, title: "FROM ABOVE", sub: "Looking straight down · 5 ft wide, the sink under the tap", scale: "1:8" }, o));
  }
  { // 5 — cut through the middle, from the side
    const s = 7, ox = 62, oy = 176, X = (d) => ox + d / s, Y = (h) => oy - h / s, I = V.inner, T1 = V.slab;
    const r = (d0, h0, d1, h1, fill, sw) => RC(d0, E(h0), d1, E(h1), fill, sw), ply = COL.teakDeep, mb = COL.marble;
    let g = r(-70, 0, 0, 1040, "url(#hatB)", 0) + `<path d="M 0 0 L 0 ${E(1040)}" stroke-width="${0.8 * s}"/>`;
    g += r(0, V.top - 100, 18, V.top - 40, ply) + r(18, V.clear + 18, 30, V.top - 18, ply) + r(0, V.clear, D - V.front - 1, V.clear + 18, ply) + r(0, V.top - 18, D - V.front - 1, V.top, ply) + r(0, V.top, D - T1, V.top + V.sub, ply);
    g += `<path d="M 0 ${E(V.counter)} L ${D} ${E(V.counter)} L ${D} ${E(V.top)} L ${D - T1} ${E(V.top)} L ${D - T1} ${E(V.counter - T1)} L 0 ${E(V.counter - T1)} Z" fill="${mb}"/>`;
    const fr = (h0, h1) => r(D - V.front, h0 + 1, D - 18, h1 - 1, ply) + r(D - 18, h0 + 1, D, h1 - 1, mb);
    g += fr(V.top2[0], V.top2[1]) + fr(V.big[0], V.big[1]);
    g += r(92, V.top2[0] + 30, D - V.front, V.top2[1] - 36, "#fff", 0.35 * s) + r(330, V.big[0] + 30, D - V.front, V.big[0] + 42, ply) + r(330, V.big[0] + 30, 345, V.bigSide, ply);
    g += r(D - 58, I.h0, D - 40, I.h1, ply) + r(I.notchD, I.bot, D - 58, I.bot + 12, ply) + r(I.notchD, I.bot, I.notchD + 12, I.side, ply);
    const c = V.bowl.c, w = 20; g += `<path d="M ${c - w} ${E(V.counter)} L ${c - w} ${E(430)} A 70 70 0 0 0 ${c - 140 + w} ${E(430)} L ${c - 140 + w} ${E(V.trap - w)} L 0 ${E(V.trap - w)} L 0 ${E(V.trap + w)} L ${c - 140 - w} ${E(V.trap + w)} L ${c - 140 - w} ${E(430)} A 110 110 0 0 0 ${c + w} ${E(430)} L ${c + w} ${E(V.counter)} Z" fill="#fff"/>`;
    g += bowl(c) + `<path d="M 0 ${E(V.spout.h + 30)} L ${V.spout.reach - 25} ${E(V.spout.h + 30)} Q ${V.spout.reach} ${E(V.spout.h + 30)} ${V.spout.reach} ${E(V.spout.h)} L ${V.spout.reach} ${E(V.spout.h - 25)} L ${V.spout.reach - 22} ${E(V.spout.h - 25)} L ${V.spout.reach - 22} ${E(V.spout.h + 8)} L 0 ${E(V.spout.h + 8)} Z" fill="${COL.chrome}"/>`;
    let o = defs() + art(ox, oy, s, g, 0.45) + line(ox - 14, oy, X(D) + 20, oy, `stroke="${COL.ink}" stroke-width="1.4"`);
    o += chainV(ox - 15, Y, [0, V.clear, V.counter, V.counter + V.bowl.h], { from: ox - 12, words: ["off the floor", "body", "sink"], at: [null, Y(610), null] });
    o += call(X(40), Y(V.trap), 10, Y(380), "PIPE", "") + T(10, Y(380) + 7.5, dimT(V.trap, MID) + `<tspan font-size="${WORD}" font-weight="600" dx="1">up</tspan>`, { size: MID, fill: C.dim });
    const Lx = 172;
    [[200, V.spout.h + 20, "TAP, FROM THE WALL", "", 38], [V.bowl.c + 150, V.counter + 70, "SINK, SITS ON TOP", "", 51], [D - 9, V.counter - 9, "MARBLE, FOLDED OVER THE EDGE", "top and front meet in one corner", 64],
      [D - 110, V.top2[0] + 90, "SMALL DRAWER", "one each side of the pipe", 82], [D - 49, (I.h0 + I.h1) / 2, "INNER DRAWER", "hidden: opens after the big one", 100], [D - 110, V.big[0] + 60, "BIG DRAWER", "cut round the pipe", 118],
      [9, V.top - 70, "HUNG ON THE WALL", "plywood rail and steel brackets", 136]].forEach(([d, h, a, b, y], i) => { if (i < 6) o += call(X(d), Y(h), Lx, y, a, b, { end: "left" }); });
    o += say(Lx, 138, "IT HANGS ON THE WALL", {}) + say(Lx, 143.8, "plywood rail and steel brackets behind", { size: 4.6, weight: 500, fill: C.soft });
    o += dH(X(0), X(D), oy + 15, D, { from: oy + 2 });
    P.push(page({ n: 5, of, set, dwg, date, land: 1, title: "FROM THE SIDE", sub: "Cut through the middle, so you see the inside", scale: "1:7" }, o));
  }
  { // 6 — the step between marble and burl, half size
    const s = 2, j = 130; let o = defs();
    { const ox = 24, oy = 46 - (DE - 100) / s, X = (x) => ox + x / s, Y = (d) => oy + d / s;
      let g = RC(0, DE - 18, j - 2, DE, COL.burl) + RC(j - 20, DE - 92, j - 2, DE - 21, COL.burl) + RC(j, DE - 92, j + 18, D - V.front - 2, COL.teakDeep) + RC(j + 18, D - V.front, j + 130, D - 18, COL.teakDeep);
      g += `<path d="M ${j} ${D} L ${j} ${D - V.front} L ${j + 18} ${D - V.front} L ${j + 18} ${D - 18} Z M ${j} ${D} L ${j + 18} ${D - 18} L ${j + 130} ${D - 18} L ${j + 130} ${D} Z" fill="${COL.marble}" stroke-width="${0.7 * s}"/>`;
      o += art(ox, oy, s, g) + line(X(0), Y(D), X(j), Y(D), `stroke="${C.mute}" stroke-width="0.4" stroke-dasharray="2 1.6"`);
      o += dV(X(0) + 8, Y(DE), Y(D), V.endBack, { side: "r", size: BIG, at: Y(D) + 10 });
      o += say(X(2), 40, "FROM ABOVE", { size: 6 }) + call(X(45), Y(DE - 9), X(0), Y(DE) - 27, "BURL DRAWER") + call(X(j + 90), Y(D - 9), X(j + 18), Y(D) + 16, "MARBLE DRAWER", "its edge folded back,") + say(X(j + 18), Y(D) + 27.6, "so it looks solid", { size: 4.6, weight: 500, fill: C.soft }); }
    { const ox = 180 - (D - 150) / s, oy = 46 + (V.counter) / s, X = (d) => ox + d / s, Y = (h) => oy - h / s, h0 = V.counter - 230;
      const r = (d0, h00, d1, h1, fill, sw) => RC(d0, E(h00), d1, E(h1), fill, sw);
      let g = r(D - 150, h0, D, V.counter, COL.marble, 0.7 * s) + r(D - 150, V.top - 18, DE - 18, V.top, COL.burl) + r(DE - 18, h0, DE, V.top, COL.burl);
      o += art(ox, oy, s, g);
      o += dV(X(D) + 6, Y(V.top), Y(V.counter), V.counter - V.top, { side: "r", from: X(DE) + 1 }) + dH(X(DE), X(D), Y(h0) + 13, V.endBack, { from: Y(h0) + 1, beside: "r" });
      o += say(X(D - 150), 40, "FROM THE SIDE", { size: 6 }) + call(X(D - 100), Y(V.top - 9), X(D - 146), Y(V.top) + 24, "BURL TOP", "lower than the marble") + say(X(D - 146), Y(V.counter) + 10, "MARBLE BEHIND", { size: 5.4, halo: 0 }); }
    P.push(page({ n: 6, of, set, dwg, date, land: 1, title: "WHERE MARBLE MEETS BURL", sub: "The marble stands 1 in forward and 1½ in higher", scale: "half real size" }, o));
  }
  return P;
}
function defs() { return `<defs><pattern id="hatB" patternUnits="userSpaceOnUse" width="26" height="26" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="26" stroke="#b9b2a8" stroke-width="7"/></pattern></defs>`; }

module.exports = { page, art, call, say, dH, dV, chainV, pic, RC, defs, halo, dw, COL, BIG, MID, WORD, V, A, G, K, M, vanity, ROOT };
if (require.main === module) (async () => {
  const [out, ...which] = process.argv.slice(2), all = which.length ? which : ["vanity", "studywall"];
  fs.mkdirSync(out, { recursive: true });
  const SETS = { vanity, ...(fs.existsSync(path.join(__dirname, "big-prints-study.js")) ? require("./big-prints-study") : {}) };
  const NAMES = { vanity: "Vanity — big print A4", studywall: "Study wall — big print A4" };
  const b = await browser(), pg = await b.newPage();
  for (const k of all) {
    const P = SETS[k]();
    // one PDF, pages of either orientation: each is a named @page
    await pg.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>@page l{size:297mm 210mm;margin:0}@page p{size:210mm 297mm;margin:0}html,body{margin:0}.l{page:l;width:297mm;height:210mm}.p{page:p;width:210mm;height:297mm}.l,.p{overflow:hidden;break-after:page}.l:last-child,.p:last-child{break-after:auto}svg{display:block}</style></head><body>${P.map((q) => `<div class="${q.w > q.h ? "l" : "p"}">${q.svg}</div>`).join("")}</body></html>`, { waitUntil: "load" });
    await pg.evaluate(() => document.fonts.ready);
    await pg.pdf({ path: path.join(out, NAMES[k] + ".pdf"), preferCSSPageSize: true, printBackground: true });
    fs.mkdirSync(path.join(out, "pages"), { recursive: true });
    for (let i = 0; i < P.length; i++) await writeImage(pg, P[i].svg, Math.round(P[i].w * 6), Math.round(P[i].h * 6), path.join(out, "pages", `${k}-${String(i + 1).padStart(2, "0")}.webp`));
    console.log(k, P.length, "pages");
  }
  await b.close();
})();
