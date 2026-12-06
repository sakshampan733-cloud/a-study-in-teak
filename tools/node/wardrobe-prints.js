// The wardrobe print set (owner, 6 Dec 2026): two A3 wall charts — the left wall and the right wall — and one A4 page
// for each cupboard (L1 L2 L3 R1 R2 R3), drawn straight from the plan in drawings/wardrobe-interiors.js. The bay by the
// mirror on the right wall is left out until the owner has designed it; it will get its own A4 page then.
// Scale 1:12 on every page — one inch on the paper is one foot — so a ruler reads the drawing. Feet and inches only,
// large figures with small "ft" and "in" after them, colour-keyed fittings and heavy lines and fills, for an embossed
// (raised) print.
//
//   node tools/node/wardrobe-prints.js [folder]
//
// Writes, for the site's large-print viewer: cad/print/wardrobe-interiors.pdf (A3, both walls),
// cad/print/wardrobe-interiors-a4.pdf (A4, the seven cupboards), the page images wardrobe-interiors-NN.webp and the
// set's entry in cad/print/index.json / index.js. With a folder, also the two sets and one PDF per page there, named
// for the print shop.
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..", "..");
global.window = {};
require(path.join(ROOT, "drawings/kit.js"));
require(path.join(ROOT, "drawings/wardrobe-interiors.js"));
const P = window.WARDROBE_PLAN;

// ── the cupboards, mm, z up from the floor (as drawings/wardrobe-interiors.js) ──
const H = 2743.2, CEIL = 2768.6, S = 18, BD = 22, PL = 101.6, TOPI = H - S, HOOK = 60, SC = 12;
const MOUTH = P.mouth, DOORTOP = MOUTH - 10, DOORW = 790, PACK = 100;
const IN = 25.4;
const BAYS = { L: ["L1", "L2", "L3"], R: ["R3", "R2", "R1"] };   // as you face each wall
const WHERE = { L1: "Left wall · by the bathroom door", L2: "Left wall · the middle", L3: "Left wall · by the mirror",
  R1: "Right wall · by the bedroom wall", R2: "Right wall · second from the bedroom", R3: "Right wall · third from the bedroom",
  R4: "Right wall · by the mirror · the tunnel bay" };
const DWG = { L: "AST-DR-048", R: "AST-DR-050" };
const DATE = "6 December 2026";

// ── colour: each kind of fitting its own; dimensions deep red ──
const C = {
  ink: "#1c1915", soft: "#4f4840", mute: "#857d72", paper: "#ffffff",
  carc: "#6a4327", plinth: "#3f2b1b", board: "#a8703d", boardEdge: "#3b2614",
  back: "#f4f0ea", backLit: "#fbf0dc",
  drawer: "#ecd9b3", pull: "#7d5c22",
  hang: "#e1ebf3", rail: "#a07a32", railEdge: "#5c4413", cloth: "#f8fafc", clothEdge: "#8ea4b6",
  display: "#fff0cf", led: "#e0901f", bottle: "#cfe1e6", bottleEdge: "#6f8d95",
  shoe: "#6b4f3c", loft: "#ebe4d8", loftEdge: "#a2967f",
  door: "#dce4d2", doorEdge: "#7f8e70", pack: "#d8cfc1",
  dim: "#a3261e", teak: "#7a4a24", red: "#b3261e",
};
const FONT = `'Avenir Next', 'Helvetica Neue', Helvetica, Arial, sans-serif`;
const COND = `'Avenir Next Condensed', 'Avenir Next', 'Helvetica Neue', Arial, sans-serif`;
const f = (n) => +(+n).toFixed(2);
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);

function T(x, y, inner, o = {}) {
  return `<text x="${f(x)}" y="${f(y)}" font-family="${o.cond ? COND : FONT}" font-size="${f(o.size || 4)}" font-weight="${o.weight || 500}" fill="${o.fill || C.ink}"` +
    `${o.anchor ? ` text-anchor="${o.anchor}"` : ""}${o.ls ? ` letter-spacing="${o.ls}"` : ""}${o.rot ? ` transform="rotate(${o.rot} ${f(x)} ${f(y)})"` : ""}>${inner}</text>`;
}
const rect = (x, y, w, h, a) => `<rect x="${f(x)}" y="${f(y)}" width="${f(Math.max(0, w))}" height="${f(Math.max(0, h))}" ${a}/>`;
const line = (x1, y1, x2, y2, a) => `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" ${a}/>`;
const fs_ = (fill, stroke, w) => `fill="${fill}" stroke="${stroke}" stroke-width="${w}"`;

// ── feet and inches: big figures, small "ft" / "in", proper fractions ──
function parts(mm) {
  let q = Math.round(Math.abs(mm) / IN * 8);
  const ft = Math.floor(q / 96); q -= ft * 96;
  const whole = Math.floor(q / 8); let e = q % 8, den = 8;
  while (e && e % 2 === 0) { e /= 2; den /= 2; }
  return { ft, whole, e, den };
}
function dimT(mm, s) {   // tspans, inside a <text> of font-size s
  const { ft, whole, e, den } = parts(mm), k = s * 0.58;
  const n = (t, dx) => `<tspan font-weight="700"${dx ? ` dx="${f(dx)}"` : ""}>${t}</tspan>`;
  const u = (t) => `<tspan font-size="${f(k)}" font-weight="500" dx="${f(s * 0.07)}">${t}</tspan>`;
  const fr = `<tspan font-size="${f(k)}" font-weight="700" dy="${f(-s * 0.36)}" dx="${f(s * 0.04)}">${e}</tspan>` +
    `<tspan font-size="${f(k)}" font-weight="500" dy="${f(s * 0.18)}">/</tspan><tspan font-size="${f(k)}" font-weight="700" dy="${f(s * 0.18)}">${den}</tspan>`;
  let o = "";
  if (ft) o += n(ft) + u("ft");
  if (!ft || whole || e) {
    if (whole || !e || ft) o += n(whole, ft ? s * 0.3 : 0);
    if (e) o += fr;
    o += u("in");
  }
  return o;
}
function dimPlain(mm) {   // the same, as plain text, for sizing and prose
  const { ft, whole, e, den } = parts(mm);
  const fr = e ? ({ "1/2": "½", "1/4": "¼", "3/4": "¾" }[`${e}/${den}`] || `${e}/${den}`) : "";
  return (ft ? `${ft} ft` : "") + (!ft || whole || e ? `${ft ? " " : ""}${whole || !e || ft ? whole : ""}${fr} in` : "");
}
const tw = (str, s, k = 0.56) => String(str).length * s * k;   // rough text width

// ── a bay's geometry and pieces ──
function geo(id) {
  const W = P.widths[id[0]], inner = W - 2 * S, tunnel = id === "R4";
  const pack = tunnel ? inner - DOORW : id === "L3" ? PACK : 0, packSide = tunnel ? "R" : id === "L3" ? "L" : null;
  const x0 = S + (packSide === "L" ? pack : 0), x1 = W - S - (packSide === "R" ? pack : 0), B = P.bays[id], lit = B.lit && !tunnel;
  const fits = B.fits.slice().sort((a, b) => a.z - b.z), loft = fits.find((x) => x.type === "loft");
  const floor = tunnel ? 0 : PL, gaps = [];
  let cur = floor;
  fits.forEach((x) => { if (x.z > cur + 1) gaps.push([cur, x.z]); cur = Math.max(cur, x.z + x.h); });
  if (TOPI > cur + 1) gaps.push([cur, TOPI]);
  return { id, B, W, inner, pack, packSide, x0, x1, usable: x1 - x0, tunnel, lit, floor, fits, loft, gaps,
    depth: tunnel ? 260 : 686 - 22 - (lit ? 58 : 0) - 4 };
}
const isTop = (x) => x.type === "shelf" && /^top of/.test(x.label);
function nameOf(x) {
  if (x.type === "drawer") return x.h <= 160 ? "SMALL DRAWER" : x.h <= 250 ? "MEDIUM DRAWER" : "LARGE DRAWER";
  if (isTop(x)) return "FIXED BOARD";
  return { loft: "LOFT SHELF", shelf: "SHELF", display: "DISPLAY SHELF, LIT", longHang: "LONG HANGING", shortHang: "SHORT HANGING",
    trouser: "TROUSER PULL-OUT", shoeRack: "SLOPED SHOE SHELVES", boots: "BOOT SPACE" }[x.type] || x.type.toUpperCase();
}
function rnd(seed) { let s = 0; for (const c of seed) s = (s * 31 + c.charCodeAt(0)) | 0; return () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; }; }

// the bay itself, in paper mm: bx = its left edge, fy = the floor line
function art(g, bx, fy, opt = {}) {
  const X = (x) => bx + x / SC, Y = (z) => fy - z / SC, r = rnd(g.id);
  const R = (x0, z0, x1, z1, a) => rect(X(x0), Y(z1), (x1 - x0) / SC, (z1 - z0) / SC, a);
  let o = "";
  o += line(X(-60), Y(CEIL), X(g.W + 60), Y(CEIL), `stroke="${C.mute}" stroke-width="0.35" stroke-dasharray="2 1.4"`);
  o += R(S, g.tunnel ? MOUTH : g.floor, g.W - S, TOPI, `fill="${g.lit ? C.backLit : C.back}"`);
  if (g.tunnel) {
    o += R(S, 0, g.W - S, MOUTH, `fill="${C.back}"`);
    o += R(g.x0, 0, g.x1, DOORTOP, fs_(C.door, C.ink, 0.5)) + R(g.x0 + 45, 45, g.x1 - 45, DOORTOP - 45, `fill="none" stroke="${C.doorEdge}" stroke-width="0.35"`);
    o += `<circle cx="${f(X(g.x1 - 40))}" cy="${f(Y(1240))}" r="1.3" ${fs_("#fff", C.doorEdge, 0.4)}/>`;   // the touch latch, between two shelves
  }
  if (g.pack) {   // folded doors parked along one side (and in R4 the fixed upright beside the hidden door)
    const px = g.packSide === "L" ? S : g.W - S - g.pack, z0 = g.tunnel ? 0 : g.floor;
    o += R(px, z0, px + g.pack, TOPI, `fill="${C.pack}"`);
    const x0p = X(px), x1p = X(px + g.pack), y0p = Y(TOPI), y1p = Y(z0);
    o += `<clipPath id="pk${g.id}"><rect x="${f(x0p)}" y="${f(y0p)}" width="${f(x1p - x0p)}" height="${f(y1p - y0p)}"/></clipPath><g clip-path="url(#pk${g.id})" stroke="#fff" stroke-width="0.5">`;
    for (let yy = y0p - (x1p - x0p); yy < y1p; yy += 3.2) o += line(x0p, yy + (x1p - x0p), x1p, yy, "");
    o += `</g>` + R(px, z0, px + g.pack, TOPI, `fill="none" stroke="${C.soft}" stroke-width="0.3"`);
  }
  g.fits.forEach((x) => {
    const x0 = g.x0, x1 = g.x1, w = x1 - x0, z = x.z, h = x.h, top = z + h, cx = (x0 + x1) / 2;
    switch (x.type) {
      case "loft": {
        o += R(x0, z + BD, x1, TOPI, `fill="${C.loft}"`);
        const lh = TOPI - z - BD;
        [[0.07, 0.42, 0.5], [0.52, 0.9, 0.36]].forEach(([a, b, k]) => (o += R(x0 + w * a, z + BD, x0 + w * b, z + BD + lh * k, `fill="none" stroke="${C.loftEdge}" stroke-width="0.35" stroke-dasharray="1.6 1"`)));
        o += R(x0, z, x1, z + BD, fs_(C.board, C.boardEdge, 0.3));
        break;
      }
      case "shelf": o += R(x0, z, x1, z + BD, fs_(C.board, C.boardEdge, 0.3)); break;
      case "drawer": {
        const pl = Math.min(220, w * 0.3);
        o += R(x0 + 4, z + 4, x1 - 4, top - 4, fs_(C.drawer, C.ink, 0.45));
        const zp = opt.topPulls ? top - 24 : z + h / 2, pw2 = opt.topPulls ? Math.min(160, w * 0.22) : pl;
        o += line(X(cx - pw2 / 2), Y(zp), X(cx + pw2 / 2), Y(zp), `stroke="${C.pull}" stroke-width="${opt.topPulls ? 1.2 : 1.5}" stroke-linecap="round"`);
        break;
      }
      case "longHang": case "shortHang": {
        const rail = top - HOOK, drop = h - HOOK, n = Math.max(4, Math.floor((w - 60) / (x.type === "longHang" ? 70 : 64)));
        o += R(x0, z, x1, top, `fill="${C.hang}"`);
        for (let k = 0; k < n; k++) {
          const gx = x0 + 30 + (k + 0.5) * ((w - 60) / n) + (r() - 0.5) * 8, gw = 30 + r() * 16;
          const len = drop * (x.type === "longHang" ? 0.62 + r() * 0.34 : 0.74 + r() * 0.22), zt = rail - 34;
          o += line(X(gx), Y(rail + 8), X(gx), Y(zt), `stroke="${C.clothEdge}" stroke-width="0.25"`);
          const pts = [[gx - 5, zt], [gx + 5, zt], [gx + gw / 2, zt - 70], [gx + gw / 2 - 4, zt - len], [gx - gw / 2 + 4, zt - len], [gx - gw / 2, zt - 70]];
          o += `<path d="M ${pts.map(([a, b]) => `${f(X(a))} ${f(Y(b))}`).join(" L ")} Z" ${fs_(C.cloth, C.clothEdge, 0.25)}/>`;
        }
        o += line(X(x0 + 15), Y(z + 6), X(x1 - 15), Y(z + 6), `stroke="${C.clothEdge}" stroke-width="0.35" stroke-dasharray="1.6 1"`);
        o += R(x0, rail - 13, x1, rail + 13, fs_(C.rail, C.railEdge, 0.3)) + R(x0, rail - 32, x0 + 16, rail + 32, fs_(C.rail, C.railEdge, 0.3)) + R(x1 - 16, rail - 32, x1, rail + 32, fs_(C.rail, C.railEdge, 0.3));
        break;
      }
      case "trouser": {
        const bar = top - 22;
        o += R(x0, z, x1, top, `fill="${C.hang}"`);
        for (let k = 0; k < 6; k++) {
          const tx = x0 + 95 + k * ((w - 160) / 5), len = (bar - z) * (0.8 + r() * 0.14);
          o += R(tx - 17, bar - 11 - len, tx + 17, bar - 11, fs_(C.cloth, C.clothEdge, 0.25));
        }
        o += R(x0 + 4, bar - 11, x1 - 4, bar + 11, fs_("#7d7a75", C.ink, 0.3)) + R(x0 + 4, z + 8, x0 + 34, bar - 11, fs_("#9a958d", C.ink, 0.3));
        break;
      }
      case "shoeRack": {
        const n = Math.max(1, Math.round(h / 200)), p = h / n;
        for (let k = 0; k < n; k++) {
          const zb = z + k * p;
          o += line(X(x0 + 10), Y(zb + 96), X(x1 - 10), Y(zb + 96), `stroke="#8a8378" stroke-width="0.5"`);   // the heel rail, behind the shoes
          if (k % 3 !== 2) for (let j = 0; j < 4; j++) {
            const sx = x0 + 75 + j * ((w - 150) / 3), sh = 60 + r() * 40;
            o += `<rect x="${f(X(sx - 46))}" y="${f(Y(zb + 34 + sh))}" width="${f(92 / SC)}" height="${f(sh / SC)}" rx="2.2" fill="${C.shoe}"/>`;
          }
          o += R(x0, zb + 14, x1, zb + 34, fs_(C.board, C.boardEdge, 0.3));
        }
        break;
      }
      case "display": {
        o += R(x0, z + BD, x1, top, `fill="${C.display}"`);
        let bx2 = x0 + 50;
        while (bx2 < x1 - 100) {
          const bw = 60 + r() * 40, bh = 120 + r() * 120;
          o += `<rect x="${f(X(bx2))}" y="${f(Y(z + BD + bh))}" width="${f(bw / SC)}" height="${f(bh / SC)}" rx="1.4" ${fs_(C.bottle, C.bottleEdge, 0.3)}/>` +
            R(bx2 + bw / 2 - 13, z + BD + bh, bx2 + bw / 2 + 13, z + BD + bh + 24, fs_(C.rail, C.railEdge, 0.2));
          bx2 += bw + 34 + r() * 30;
        }
        o += line(X(x0 + 14), Y(top - 12), X(x1 - 14), Y(top - 12), `stroke="${C.led}" stroke-width="1.1" stroke-dasharray="2.4 1.2"`);
        o += R(x0, z, x1, z + BD, fs_(C.board, C.boardEdge, 0.3));
        break;
      }
      default: o += R(x0 + 4, z + 4, x1 - 4, top - 4, fs_(C.drawer, C.ink, 0.45));
    }
  });
  if (g.tunnel) o += line(X(S), Y(MOUTH), X(g.W - S), Y(MOUTH), `stroke="${C.ink}" stroke-width="0.45" stroke-dasharray="2.4 1.2"`);
  // the carcase over it all: sides, top, plinth, the floor
  o += R(0, 0, S, H, fs_(C.carc, C.ink, 0.3)) + R(g.W - S, 0, g.W, H, fs_(C.carc, C.ink, 0.3)) + R(S, TOPI, g.W - S, H, fs_(C.carc, C.ink, 0.3));
  if (!g.tunnel) o += R(S, 0, g.W - S, PL, fs_(C.plinth, C.ink, 0.3));
  o += R(0, 0, g.W, H, `fill="none" stroke="${C.ink}" stroke-width="0.9"`);
  o += line(X(-60), Y(0), X(g.W + 60), Y(0), `stroke="${C.ink}" stroke-width="1.1"`);
  return o;
}

// ── dimensions: a vertical chain beside the bay; a width line under it ──
function edgesOf(g) {
  const E = [0]; if (g.floor) E.push(g.floor);
  let c = g.floor;
  g.fits.forEach((x) => { if (x.z > c + 0.5) E.push(x.z); E.push(x.z + x.h); c = x.z + x.h; });
  if (TOPI > c + 0.5) E.push(TOPI);
  E.push(H);
  return [...new Set(E.map((e) => Math.round(e * 10) / 10))].sort((a, b) => a - b);
}
function chainV(g, x, fy, o) {   // o: { size, labelSide: "left"|"rot", minLabel }
  const Y = (z) => fy - z / SC, E = edgesOf(g);
  let s = line(x, Y(E[E.length - 1]) - 1.5, x, Y(0) + 1.5, `stroke="${C.dim}" stroke-width="0.35"`);
  E.forEach((e) => {
    s += line(x - 1.6, Y(e), x + 3.2, Y(e), `stroke="${C.dim}" stroke-width="0.35"`) + line(x - 1.1, Y(e) + 1.1, x + 1.1, Y(e) - 1.1, `stroke="${C.dim}" stroke-width="0.55"`);
  });
  E.slice(1).forEach((e, i) => {
    const a = E[i], hh = e - a, ph = hh / SC, ym = (Y(a) + Y(e)) / 2;
    if (hh < 40) return;                                             // boards and slivers — all ⅞ in, said once in the notes
    const size = Math.min(o.size, Math.max(2.6, ph * (o.rot ? 0.9 : 0.62)));
    if (o.rot) { if (tw(dimPlain(hh), size) > ph - 1) return; s += T(x - 1.8, ym, dimT(hh, size), { size, anchor: "middle", fill: C.dim, rot: -90 }); }
    else { if (ph < size * 0.8) return; s += T(x - 2.8, ym + size * 0.36, dimT(hh, size), { size, anchor: "end", fill: C.dim }); }
  });
  return s;
}
function chainOverall(g, x, fy, size) {
  const Y = (z) => fy - z / SC, lz = g.loft ? g.loft.z : TOPI, E = [0, lz, H];
  let s = line(x, Y(H) - 1.5, x, Y(0) + 1.5, `stroke="${C.dim}" stroke-width="0.35"`);
  E.forEach((e) => (s += line(x - 1.6, Y(e), x + 3.2, Y(e), `stroke="${C.dim}" stroke-width="0.35"`) + line(x - 1.1, Y(e) + 1.1, x + 1.1, Y(e) - 1.1, `stroke="${C.dim}" stroke-width="0.55"`)));
  s += T(x - 1.8, (Y(0) + Y(lz)) / 2, dimT(lz, size) + `<tspan font-size="${f(size * 0.62)}" font-weight="600" dx="${f(size * 0.4)}">${g.tunnel ? "TO THE TUNNEL HEAD" : "TO THE LOFT SHELF"}</tspan>`, { size, anchor: "middle", fill: C.dim, rot: -90 });
  s += T(x - 1.8, (Y(lz) + Y(H)) / 2, dimT(H - lz, size * 0.85) + `<tspan font-size="${f(size * 0.55)}" font-weight="600" dx="${f(size * 0.3)}">LOFT</tspan>`, { size: size * 0.85, anchor: "middle", fill: C.dim, rot: -90 });
  return s;
}
function chainH(xa, xb, y, mm, word, size) {
  let s = line(xa - 1.5, y, xb + 1.5, y, `stroke="${C.dim}" stroke-width="0.35"`);
  [xa, xb].forEach((x) => (s += line(x, y - 3.2, x, y + 1.6, `stroke="${C.dim}" stroke-width="0.35"`) + line(x - 1.1, y + 1.1, x + 1.1, y - 1.1, `stroke="${C.dim}" stroke-width="0.55"`)));
  return s + T((xa + xb) / 2, y - 1.4, dimT(mm, size) + `<tspan font-size="${f(size * 0.62)}" font-weight="600" dx="${f(size * 0.35)}">${word}</tspan>`, { size, anchor: "middle", fill: C.dim });
}

// ── what each piece is: name, what it holds, its size and height ──
function about(g, x) {
  const above = (() => { const nx = g.fits.find((y) => y !== x && y.z >= x.z + x.h - 0.5); return (nx ? nx.z : TOPI) - (x.z + x.h); })();
  const pur = isTop(x) ? cap(x.label) : x.label ? cap(x.label) : "";
  let spec;
  switch (x.type) {
    case "loft": spec = [[x.z, " up"], [TOPI - x.z - BD, " clear above"]]; break;
    case "shelf": spec = isTop(x) ? [[x.z, " up · fixed"]] : g.tunnel ? [[x.z, " up · 10¼ in deep"]] : [[x.z, " up"], [above, " clear above"]]; break;
    case "drawer": spec = [[x.h, " front"], [x.z, " up"]]; break;
    case "longHang": case "shortHang": spec = [["rail ", x.z + x.h - HOOK, " up"], [x.h - HOOK, " drop"]]; break;
    case "trouser": spec = [[x.h, " high"], [x.z, " up"]]; break;
    case "shoeRack": { const n = Math.round(x.h / 200); spec = [[`${n} shelves, `, x.h / n, " apart"]]; break; }
    case "display": spec = [[x.h - BD, " clear"], ["LED strip"]]; break;
    default: spec = [[x.h, " high"], [x.z, " up"]];
  }
  return { name: g.tunnel && x.type === "shelf" ? "SHELF ON THE DOOR" : nameOf(x), pur, spec };
}
function specT(spec, s) {   // [[mm, words] | [words, mm, words] | [words]] → tspans, joined by " · "
  return spec.map((p) => p.map((v) => (typeof v === "number" ? dimT(v, s) : `<tspan font-weight="500">${esc(v)}</tspan>`)).join("")).join(`<tspan font-weight="500" fill="${C.mute}"> · </tspan>`);
}
const specPlain = (spec) => spec.map((p) => p.map((v) => (typeof v === "number" ? dimPlain(v) : v)).join("")).join(" · ");

// ── the room in plan, the bays named, some highlighted ──
function keyPlan(x, y, w, hi) {
  const W = 2819, D = 3759, k = w / (W + 700), d = 686, X = (v) => x + v * k, Y = (v) => y + v * k, Lb = 2845 / 3, Rb = D / 4;
  let s = rect(X(0), Y(0), W * k, D * k, fs_("#fff", C.ink, 0.35));
  s += rect(X((W - 1067) / 2), Y(40), 1067 * k, 90 * k, `fill="${C.soft}"`);
  const bay = (id, bx, by, bw, bh) => rect(X(bx), Y(by), bw * k, bh * k, fs_(hi.includes(id) ? C.teak : "#e9e2d6", "#fff", 0.3)) +
    T(X(bx + bw / 2), Y(by + bh / 2) + 1, id, { size: Math.min(2.6, bw * k * 0.42), anchor: "middle", weight: 700, fill: hi.includes(id) ? "#fff" : C.soft });
  ["L3", "L2", "L1"].forEach((id, i) => (s += bay(id, 0, i * Lb, d, Lb)));
  s += rect(X(W - d), Y(0), d * k, Rb * k, fs_("#f1ede6", "#fff", 0.3));
  ["R3", "R2", "R1"].forEach((id, i) => (s += bay(id, W - d, (i + 1) * Rb, d, Rb)));
  s += T(X(W / 2), Y(420), "MIRROR", { size: 1.7, anchor: "middle", fill: C.mute, weight: 600 });
  s += T(X(W / 2), Y(D - 180), "BEDROOM", { size: 1.7, anchor: "middle", fill: C.mute, weight: 600 });
  return s;
}
function scaleBar(x, y, feet) {   // 1:12 — a foot on the floor is an inch on the paper
  let s = "";
  for (let i = 0; i < feet * 2; i++) s += rect(x + i * 12.7, y, 12.7, 2.2, `fill="${i % 2 ? "#fff" : C.ink}" stroke="${C.ink}" stroke-width="0.25"`);
  for (let n = 0; n <= feet; n++) s += T(x + n * 25.4, y - 1.2, `${n}<tspan font-size="2" dx="0.3">ft</tspan>`, { size: 2.8, anchor: "middle", weight: 700 });
  return s + T(x, y + 6.2, "SCALE 1:12 · 1 in on paper = 1 ft", { size: 2.7, weight: 600, fill: C.soft });
}
function footer(pw, ph, dwg, what, n, of, y = ph - 18) {
  return line(10, y, pw - 10, y, `stroke="${C.ink}" stroke-width="0.4"`) +
    T(10, y + 5.2, `<tspan font-weight="700">A STUDY IN TEAK</tspan> · ${pw > 300 ? "Dressing room wardrobes — the insides" : "Wardrobe interiors"}`, { size: 3.2 }) +
    T(pw - 10, y + 5.2, `<tspan font-weight="700">${dwg}</tspan> · ${esc(what)} · ${pw > 300 ? DATE : DATE.replace(/ember|ecember/, "ec")} · page ${n} of ${of}`, { size: 3.2, anchor: "end" }) +
    T(10, y + 10, "PRINT AT 100% (ACTUAL SIZE) · FEET AND INCHES · HEIGHTS FROM THE FINISHED FLOOR · SIZES MAY MOVE ½ IN ON SITE", { size: 2.55, fill: C.red, weight: 600 });
}
const KEY = { drawer: ["Drawer front", C.drawer, C.ink], board: ["Shelf · board ⅞ in", C.board, C.boardEdge], hang: ["Hanging", C.hang, C.clothEdge],
  display: ["Lit display", C.display, C.led], shoes: ["Shoes", C.shoe, C.shoe], loft: ["Loft", C.loft, C.loftEdge], door: ["Hidden door", C.door, C.doorEdge],
  pack: ["Folded doors, parked", C.pack, C.soft], carc: ["Carcase", C.carc, C.ink] };
const LEGEND_FOR = { L: ["drawer", "board", "hang", "display", "loft", "pack", "carc"], R: ["drawer", "board", "hang", "shoes", "loft", "carc"] };
function legend(x, y, cols, cw, size, run) {
  return LEGEND_FOR[run].map((k) => KEY[k]).map(([t, fill, st], i) => {
    const cx = x + (i % cols) * cw, cy = y + Math.floor(i / cols) * (size * 1.9);
    return rect(cx, cy - size * 0.82, size * 1.7, size * 1.05, fs_(fill, st, 0.3)) + T(cx + size * 2.1, cy, esc(t), { size, weight: 600 });
  }).join("");
}

// ═══ A4 — one cupboard ═══
function pageA4(id, n, of) {
  const g = geo(id), pw = 210, ph = 297, bx = 46, ceilY = 31.5, fy = ceilY + CEIL / SC, BX = (x) => bx + x / SC, BY = (z) => fy - z / SC;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${pw} ${ph}" width="${pw}mm" height="${ph}mm"><rect width="${pw}" height="${ph}" fill="#fff"/>`;
  // header
  s += rect(10, 8, 22, 20, `rx="2.2" fill="${C.teak}"`) + T(21, 23.2, id, { size: 13, weight: 700, fill: "#fff", anchor: "middle", cond: true });
  s += T(37, 18.5, esc(g.B.label.toUpperCase()), { size: 10, weight: 700, cond: true, ls: 0.2 });
  s += T(37, 24.6, esc(WHERE[id]) + " · doors off, seen from the room", { size: 3.7, fill: C.soft, weight: 500 });
  s += T(37, 29.4, `Inside ` + dimT(g.usable, 3.3) + ` wide × ` + dimT(g.depth, 3.3) + ` deep` + (g.tunnel ? " (shelves on the door)" : g.lit ? " · lit back" : " · no lit back") + (g.B.edgeLed ? " · door-edge LED" : ""), { size: 3.3, fill: C.soft });
  s += keyPlan(178, 6, 24, [id]);
  // drawing
  s += art(g, bx, fy);
  // the clear spaces
  g.gaps.forEach(([a, b]) => {
    const ph2 = (b - a) / SC; if (ph2 < 7) return;
    const inLoft = g.loft && a >= g.loft.z;
    s += T(BX((g.x0 + g.x1) / 2), BY(inLoft ? a + (b - a) * 0.75 : (a + b) / 2) + 1.4, (inLoft ? "LOFT · " : "") + dimT(b - a, 3.9) + `<tspan font-size="2.6" font-weight="600" dx="0.8">CLEAR</tspan>`, { size: 3.9, anchor: "middle", fill: C.soft });
  });
  if (g.pack) s += T(BX(g.packSide === "L" ? S + g.pack / 2 : g.W - S - g.pack / 2) + 1, BY(TOPI / 2), g.tunnel ? "FIXED UPRIGHT · FOLDED DOORS" : "FOLDED DOORS PARK HERE", { size: 2.6, anchor: "middle", fill: C.soft, weight: 700, rot: -90 });
  // dimensions
  s += chainV(g, bx - 4, fy, { size: 4.2 });
  s += chainOverall(g, 13, fy, 4);
  s += chainH(BX(0), BX(g.W), fy + 8, g.W, "BAY", 4.2) + scaleBar(142, fy + 5.5, 2);
  // callouts, right of the bay
  const items = g.fits.map((x) => ({ x, ay: BY(x.z + x.h / 2), ...about(g, x) }));
  if (g.tunnel) items.push({ ay: BY(170), name: "THE HIDDEN DOOR", pur: "Push to open — the tunnel behind", spec: [[DOORTOP, " high"], ["⅜ in under the head"]] });
  items.forEach((it) => (it.h = 5.2 + (it.pur ? 4.6 : 0) + 4.4));
  items.sort((a, b) => a.ay - b.ay);
  const col = BX(g.W) + 8, top0 = ceilY + 2, bot0 = fy - 2, gap = 2.4;
  let yy = top0;
  items.forEach((it) => { it.y = Math.max(it.ay - 3.4, yy); yy = it.y + it.h + gap; });
  if (yy - gap > bot0) { let t = bot0; for (let i = items.length - 1; i >= 0; i--) { items[i].y = Math.min(items[i].y, t - items[i].h); t = items[i].y - gap; } }
  items.forEach((it) => {
    const ty = it.y + 3.9, axp = BX(g.W) - 1;
    s += `<path d="M ${f(BX(g.x1) - 2)} ${f(it.ay)} L ${f(axp + 3)} ${f(it.ay)} L ${f(col - 2.5)} ${f(ty - 1.3)} L ${f(col - 0.8)} ${f(ty - 1.3)}" fill="none" stroke="${C.soft}" stroke-width="0.3"/>` +
      `<circle cx="${f(BX(g.x1) - 2)}" cy="${f(it.ay)}" r="0.75" fill="${C.ink}"/>`;
    s += T(col, ty, esc(it.name), { size: 4.3, weight: 700, cond: true, ls: 0.15 });
    let ly = ty;
    if (it.pur) { ly += 4.6; s += T(col, ly, esc(it.pur), { size: 3.7, weight: 600, fill: C.teak }); }
    ly += 4.4; s += T(col, ly, specT(it.spec, 3.5), { size: 3.5, fill: C.soft });
  });
  s += footer(pw, ph, DWG[id[0]], id, n, of) + `</svg>`;
  return s;
}

// ═══ A3 — a whole wall ═══
function pageA3(run, n, of) {
  const ids = BAYS[run], pw = 420, ph = 297, ceilY = 40, fy = ceilY + CEIL / SC, gut = 17;
  const widths = ids.map((id) => P.widths[run] / SC);
  const total = ids.length * gut + widths.reduce((a, b) => a + b, 0);
  const x0 = 14;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${pw} ${ph}" width="${pw}mm" height="${ph}mm"><rect width="${pw}" height="${ph}" fill="#fff"/>`;
  // header
  s += T(12, 20, run === "L" ? "LEFT WALL" : "RIGHT WALL", { size: 12, weight: 700, cond: true, ls: 0.4 });
  s += T(12, 27.5, run === "L" ? "As you face it, doors off · L1 by the bathroom door, L3 by the mirror" : "As you face it, doors off · R1 by the bedroom wall", { size: 4.2, fill: C.soft, weight: 500 });
  s += legend(176, 14.5, 4, 50, 3.6, run);
  s += keyPlan(run === "L" ? 392 : 393, 5, 19, ids);
  // the bays
  let bx = x0 + gut;
  ids.forEach((id) => {
    const g = geo(id), BX = (x) => bx + x / SC, BY = (z) => fy - z / SC;
    s += rect(bx - 0.2, ceilY - 9.6, 11, 7.6, `rx="1.4" fill="${C.teak}"`) + T(bx + 5.3, ceilY - 3.8, id, { size: 5.6, weight: 700, fill: "#fff", anchor: "middle", cond: true });
    s += T(bx + 13, ceilY - 3.9, esc(g.B.label.toUpperCase()), { size: 5, weight: 700, cond: true, ls: 0.15 });
    s += art(g, bx, fy, { topPulls: true });
    // what each piece is, written on it
    const label = (zA, zB, l1, l2, back) => {
      const ph2 = (zB - zA) / SC, cxp = BX((g.x0 + g.x1) / 2), cy = BY((zA + zB) / 2);
      const two = l2 && ph2 >= 11.5, s1 = Math.min(4.1, Math.max(2.8, ph2 * 0.42)), s2 = 3.3;
      let o = "";
      if (back) { const bw = Math.max(tw(l1.plain, s1, 0.6), two ? tw(l2.plain, s2, 0.58) : 0) + 4, bh = two ? s1 + s2 + 3.2 : s1 + 2.2;
        o += rect(cxp - bw / 2, cy - bh / 2, bw, bh, `rx="1.2" fill="#fff" fill-opacity="0.88"`); }
      if (two) o += T(cxp, cy - 0.4, l1.html, { size: s1, weight: 700, anchor: "middle", cond: true, ls: 0.1 }) + T(cxp, cy + s2 + 0.6, l2.html, { size: s2, anchor: "middle", fill: C.soft });
      else o += T(cxp, cy + s1 * 0.36, l1.html + (l2 && ph2 >= 6 && !back ? `<tspan font-weight="500" fill="${C.soft}" font-size="${f(s2)}"> · </tspan>` + `<tspan font-size="${f(s2)}">${l2.html}</tspan>` : ""), { size: s1, weight: 700, anchor: "middle", cond: true });
      return o;
    };
    const L = (t) => ({ html: esc(t), plain: t });
    g.fits.forEach((x) => {
      const a = about(g, x);
      if (x.type === "drawer") s += label(x.z + 4, x.z + x.h - 42, L(a.name), { html: specT([[x.h, " front"], [x.z, " up"]], 3.3), plain: specPlain([[x.h, " front"], [x.z, " up"]]) }, false);
      else if (x.type === "longHang" || x.type === "shortHang") s += label(x.z + x.h * 0.35, x.z + x.h * 0.65, L(a.name + (a.pur ? " — " + a.pur.toUpperCase() : "")), { html: specT(a.spec, 3.3), plain: specPlain(a.spec) }, true);
      else if (x.type === "trouser" || x.type === "shoeRack") s += label(x.z + x.h * 0.35, x.z + x.h * 0.65, L(a.name), { html: specT(a.spec, 3.3), plain: specPlain(a.spec) }, true);
      else if (x.type === "display") s += label(x.z + x.h - 330, x.z + x.h - 40, L(a.name + (a.pur ? " — " + a.pur.toUpperCase() : "")), { html: specT(a.spec, 3.3), plain: specPlain(a.spec) }, true);
    });
    g.gaps.forEach(([zA, zB]) => {   // open spaces: clear height, and what the shelf below holds
      if ((zB - zA) / SC < 7) return;
      const below = g.fits.find((x) => Math.abs(x.z + x.h - zA) < 1);
      const inLoft = g.loft && zA >= g.loft.z, pur = inLoft ? (g.loft.label ? cap(g.loft.label) : "") : below && below.label && !isTop(below) && below.type === "shelf" ? cap(below.label) : "";
      const l1 = inLoft ? { html: "LOFT · " + dimT(zB - zA, 4) + `<tspan font-size="2.6" dx="0.6">CLEAR</tspan>`, plain: "LOFT · " + dimPlain(zB - zA) + " CLEAR" }
        : { html: dimT(zB - zA, 4) + `<tspan font-size="2.6" dx="0.6">CLEAR</tspan>`, plain: dimPlain(zB - zA) + " CLEAR" };
      const l2 = inLoft ? { html: (pur ? esc(pur) + " · " : "") + "from " + dimT(g.loft.z, 3.3), plain: (pur ? pur + " · " : "") + "from " + dimPlain(g.loft.z) } : pur ? L(pur) : null;
      s += label(inLoft ? zA + (zB - zA) * 0.3 : zA, inLoft ? zB : zB, l1, l2, false);
    });
    if (g.pack) s += T(BX(g.packSide === "L" ? S + g.pack / 2 : g.W - S - g.pack / 2) + 0.9, BY(TOPI / 2), g.tunnel ? "FIXED UPRIGHT · FOLDED DOORS" : "FOLDED DOORS PARK HERE", { size: 2.4, anchor: "middle", fill: C.soft, weight: 700, rot: -90 });
    if (g.tunnel) s += T(BX((g.x0 + g.x1) / 2), BY(60) - 0.6, "HIDDEN DOOR · PUSH TO OPEN", { size: 2.7, anchor: "middle", weight: 700, fill: C.doorEdge });
    s += chainV(g, bx - 3, fy, { size: 3.8, rot: true });
    s += chainH(BX(0), BX(g.W), fy + 7.5, g.W, "BAY", 3.8);
    bx += P.widths[run] / SC + gut;
  });
  // the spare column: sizes and notes
  {
    const cx = 328;
    s += T(cx, 52, "STANDARD SIZES", { size: 5.2, weight: 700, cond: true, ls: 0.3 }) + line(cx, 54, 408, 54, `stroke="${C.ink}" stroke-width="0.4"`);
    [["Small drawer", 5 * IN, " front"], ["Medium drawer", 8 * IN, " front"], ["Large drawer", 12 * IN, " front"], ["Shelf / board", 22, " thick"],
     ["Rail", 78 * IN, " up"], ["Loft shelf", 86 * IN, " up"], ["Plinth", PL, " high"], ["Bay", H, " high · 2 ft 3 in deep"]]
      .forEach(([t, mm, w], i) => (s += T(cx, 61 + i * 6.6, esc(t), { size: 3.9, weight: 600 }) + T(cx + 37, 61 + i * 6.6, dimT(mm, 3.9) + `<tspan font-weight="500" fill="${C.soft}" font-size="3.3">${esc(w)}</tspan>`, { size: 3.9, fill: C.dim })));
    s += T(cx, 122, "NOTES", { size: 5.2, weight: 700, cond: true, ls: 0.3 }) + line(cx, 124, 408, 124, `stroke="${C.ink}" stroke-width="0.4"`);
    const NOTES = run === "L" ? ["6 Dec: L2 now has a medium drawer over its",
      "large one; L3's boot space is a large drawer.",
      "Every shelf space in a cupboard is equal.",
      "Drawers soft-close, full-extension; shelves",
      "adjustable on pins; the board over a drawer",
      "stack is fixed, so hems and drawers clear it.",
      "L3's fold-slide doors park along the side by",
      "L2, so its fittings stop 4 in short of it.",
      "The lit back takes 2¼ in off the depth.",
      "Each cupboard has its own A4 page."]
      : ["R1 is all shoes: ten sloped shelves with",
      "heel rails, 8 in apart, 2 in left under the loft.",
      "R2 and R3 are daily wear: rails at 6 ft 6 in,",
      "over two large drawers and a medium (R2), or a",
      "trouser pull-out and a medium (R3).",
      "Drawers soft-close, full-extension; the board",
      "over a drawer stack is fixed, so hems and",
      "drawers clear it.",
      "The lit back takes 2¼ in off the depth.",
      "Each cupboard has its own A4 page."];
    NOTES.forEach((t, i) => (s += T(cx, 131 + i * 5.4, esc(t), { size: 3.55, fill: C.ink })));
    if (run === "L") s += T(cx, 190, "TO CONFIRM", { size: 3.6, weight: 700, fill: C.red }) + T(cx, 195.6, "What goes in L2's and L3's drawers.", { size: 3.55, fill: C.red });
  }
  s += scaleBar(236, ph - 12.2, 3) + footer(pw, ph, DWG[run], run === "L" ? "Left wall" : "Right wall", n, of, ph - 16) + `</svg>`;
  return s;
}

// ═══ build ═══
(async () => {
  const shop = process.argv[2];
  const A3 = [pageA3("L", 1, 2), pageA3("R", 2, 2)];
  const order = ["L1", "L2", "L3", "R1", "R2", "R3"];
  const A4 = order.map((id, i) => pageA4(id, i + 1, order.length));
  const doc = (pages, w, h) => `<!doctype html><html><head><meta charset="utf-8"><style>@page { size: ${w}mm ${h}mm; margin: 0 }
    html, body { margin: 0; padding: 0; background: #fff } .pg { width: ${w}mm; height: ${h}mm; overflow: hidden; break-after: page } .pg:last-child { break-after: auto }
    svg { display: block }</style></head><body>${pages.map((p) => `<div class="pg">${p}</div>`).join("")}</body></html>`;
  const pup = require(path.join(__dirname, "node_modules", "puppeteer-core"));
  const b = await pup.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: "new" });
  const pg = await b.newPage();
  const pdf = async (pages, w, h, out) => {
    await pg.setContent(doc(pages, w, h), { waitUntil: "load" });
    await pg.evaluate(() => document.fonts.ready);
    await pg.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
  };
  const OUT = path.join(ROOT, "cad", "print");
  await pdf(A3, 420, 297, path.join(OUT, "wardrobe-interiors.pdf"));
  await pdf(A4, 210, 297, path.join(OUT, "wardrobe-interiors-a4.pdf"));
  // the pages as images, for the site's viewer: both walls, then the seven cupboards
  const all = A3.map((s) => [s, 1985, 1404, "l"]).concat(A4.map((s) => [s, 1404, 1985, "p"]));
  for (let i = 0; i < all.length; i++) {
    const [svg, w, h] = all[i];
    await pg.setViewport({ width: w, height: h });
    await pg.setContent(`<!doctype html><html><body style="margin:0">${svg.replace(/width="\d+mm" height="\d+mm"/, `width="${w}" height="${h}"`)}</body></html>`, { waitUntil: "load" });
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(OUT, `wardrobe-interiors-${String(i + 1).padStart(2, "0")}.webp`), type: "webp", quality: 88 });
  }
  for (let i = all.length + 1; i <= 40; i++) { const p = path.join(OUT, `wardrobe-interiors-${String(i).padStart(2, "0")}.webp`); if (fs.existsSync(p)) fs.unlinkSync(p); }
  // the set's entry for the site (kept in the order print-drawings.js wrote)
  const idxP = path.join(OUT, "index.json"), idx = JSON.parse(fs.readFileSync(idxP, "utf8"));
  idx["wardrobe-interiors"] = { title: "WARDROBE INTERIORS", dwgs: ["AST-DR-048", "AST-DR-050"], keys: ["wardrobe-interiors", "wardrobe-interiors-right"],
    starts: [0, 1], pages: all.length, pagesA4: A4.length, orient: all.map((a) => a[3]), pdfNames: ["A3 PDF · both walls", "A4 PDF · each cupboard"], own: "tools/node/wardrobe-prints.js" };
  fs.writeFileSync(idxP, JSON.stringify(idx, null, 1));
  fs.writeFileSync(path.join(OUT, "index.js"), `// Written by tools/node/print-drawings.js — the large-print sets the site offers.\nwindow.PRINTSETS = ${JSON.stringify(idx)};\n`);
  // for the print shop: the two sets, and one PDF per page
  if (shop) {
    fs.mkdirSync(path.join(shop, "One page each"), { recursive: true });
    fs.copyFileSync(path.join(OUT, "wardrobe-interiors.pdf"), path.join(shop, "A3 — both walls (2 pages).pdf"));
    fs.copyFileSync(path.join(OUT, "wardrobe-interiors-a4.pdf"), path.join(shop, `A4 — the ${order.length === 6 ? "six" : order.length} cupboards (${order.length} pages).pdf`));
    await pdf([A3[0]], 420, 297, path.join(shop, "One page each", `A3 — Left wall (${BAYS.L.join(" ")}).pdf`));
    await pdf([A3[1]], 420, 297, path.join(shop, "One page each", `A3 — Right wall (${BAYS.R.join(" ")}).pdf`));
    for (let i = 0; i < order.length; i++) await pdf([A4[i]], 210, 297, path.join(shop, "One page each", `A4 — ${order[i]} ${P.bays[order[i]].label.replace(/&/g, "and")}.pdf`));
  }
  await b.close();
  console.log(`wardrobe prints: A3 ${A3.length} pages, A4 ${A4.length} pages, ${all.length} page images${shop ? ", and the print-shop copies in " + shop : ""}`);
})();
