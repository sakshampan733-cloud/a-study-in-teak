// The touch screen in R2's left door — a carpenter's set (owner, 13 Dec 2026): an iPad mini, upright, flush in the door of
// the daily-wear cupboard, charged from a socket in R2's loft, for the wardrobe app to come. AST-DR-051, four A4 pages:
//   1  where it goes: the front of R2, doors shut, 1:12
//   2  the pocket: sections through the door — across it full size, down it 1:2
//   3  a full-size cutting template to tape on the door
//   4  power and cable, inside R2, 1:16, and what to do now / later / buy
// The pocket takes any iPad mini from the 4th generation on (203.2 × 134.8 × 7.5 mm and under); the front frame is
// cut to the iPad once it is bought. R2 because it is daily wear; not L3 (its doors fold), not R1 (the dressing-room
// door, open, stands in front of it). Any other hinged door takes the same measurements.
//   node tools/node/wardrobe-screen.js [folder]
// Writes cad/print/wardrobe-screen.pdf (not linked on the site) and, for checking, page images in build/screen/;
// with a folder, a copy of the PDF there too.
const fs = require("fs"), path = require("path");
const { IN, C, f, esc, T, rect, line, fs_, dimT, chainH, keyPlan, scaleBar, footer, writePdf, writeImage, browser } = require("./printkit");
const ROOT = path.join(__dirname, "..", "..");
const DWG = "AST-DR-051", DATE = "13 December 2026", OF = 4;

// ── the measurements, mm ──
const R2 = { W: 939.75, H: 2743.2, CEIL: 2768.6, PL: 101.6, loft: 2184.4, side: 18 };
const DOOR = { t: 20, gap: 3 };                                     // ¾ in ply, as the doors are being made
const CX = 9 * IN, CZ = 58 * IN;                                    // centre: 9 in from the hinge edge, 4 ft 10 in from the floor
const HOLE = { w: 5.75 * IN, h: 9.5 * IN }, REB = { w: 6.75 * IN, h: 10.5 * IN, d: 0.125 * IN };
const PLATE = { w: 7.75 * IN, h: 11.5 * IN, t: 0.125 * IN };
const PAD = { w: 134.8, h: 195.4, t: 6.3, lap: 1.5 };               // iPad mini 6 and A17 Pro; the frame laps its edge 1.5
const TOPGAP = 3;                                                   // iPad to the top of the hole
const GROOVE = { w: 0.5 * IN, d: 0.375 * IN, up: IN };              // on the back; centre 1 in above the bottom of the hole
const PLY = "#e3d0b0", PLYE = "#8a6a44", ALU = "#c9ced2", FOAM = "#e8e0f0", SCREEN = "#20262a", CABLE = "#2f6fb0";

const svg = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}mm" height="${h}mm"><defs>
  <pattern id="ply" patternUnits="userSpaceOnUse" width="3" height="3" patternTransform="rotate(45)"><rect width="3" height="3" fill="${PLY}"/><line x1="0" y1="0" x2="0" y2="3" stroke="${PLYE}" stroke-width="0.5" stroke-opacity="0.55"/></pattern>
  <linearGradient id="screenG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f383e"/><stop offset="1" stop-color="#161b1e"/></linearGradient></defs>
  <rect width="${w}" height="${h}" fill="#fff"/>${body}</svg>`;
function head(title, sub, facts) {
  return rect(10, 8, 22, 20, `rx="2.2" fill="${C.teak}"`) + T(21, 23.2, "R2", { size: 13, weight: 700, fill: "#fff", anchor: "middle", cond: true }) +
    T(37, 18.5, title, { size: 9, weight: 700, cond: true, ls: 0.2 }) + T(37, 24.6, sub, { size: 3.7, fill: C.soft }) + T(37, 29.4, facts, { size: 3.3, fill: C.soft });
}
// callouts: name, what it is, its sizes; leaders from the piece, pushed apart so none touch
function callouts(items, col, yMin, yMax) {
  items.forEach((it) => (it.h = 4.9 + (it.pur ? 4.3 : 0) + (it.spec ? 4.2 : 0) + (it.spec2 ? 4.2 : 0)));
  items.sort((a, b) => a.ay - b.ay);
  let y = yMin;
  items.forEach((it) => { it.y = Math.max(it.ay - 3, y); y = it.y + it.h + 2.2; });
  if (y - 2.2 > yMax) { let t = yMax; for (let i = items.length - 1; i >= 0; i--) { items[i].y = Math.min(items[i].y, t - items[i].h); t = items[i].y - 2.2; } }
  return items.map((it) => {
    const ty = it.y + 3.6; let o = "";
    o += `<path d="M ${f(it.ax)} ${f(it.ay)} L ${f(col - 3)} ${f(ty - 1.2)} L ${f(col - 0.8)} ${f(ty - 1.2)}" fill="none" stroke="${C.soft}" stroke-width="0.3"/><circle cx="${f(it.ax)}" cy="${f(it.ay)}" r="0.75" fill="${C.ink}"/>`;
    o += T(col, ty, it.name, { size: 4, weight: 700, cond: true, ls: 0.12 });
    let ly = ty;
    if (it.pur) { ly += 4.3; o += T(col, ly, it.pur, { size: 3.4, weight: 600, fill: C.teak }); }
    if (it.spec) { ly += 4.2; o += T(col, ly, it.spec, { size: 3.3, fill: C.soft }); }
    if (it.spec2) { ly += 4.2; o += T(col, ly, it.spec2, { size: 3.3, fill: C.soft }); }
    return o;
  }).join("");
}
const D = (mm, s) => dimT(mm, s);
const redLine = (x1, y1, x2, y2, w = 0.35) => line(x1, y1, x2, y2, `stroke="${C.dim}" stroke-width="${w}"`);
const tick = (x, y) => line(x - 1.1, y + 1.1, x + 1.1, y - 1.1, `stroke="${C.dim}" stroke-width="0.55"`);
function dimV(x, ya, yb, mm, size, ext) {   // a vertical dimension, its figure rotated
  let o = redLine(x, ya, x, yb) + tick(x, ya) + tick(x, yb);
  if (ext) o += redLine(x - 1.5, ya, ext, ya, 0.25) + redLine(x - 1.5, yb, ext, yb, 0.25);
  return o + T(x - 1.8, (ya + yb) / 2, D(mm, size), { size, anchor: "middle", fill: C.dim, rot: -90 });
}
function dimHz(xa, xb, y, mm, size, word, ext) {
  let o = redLine(xa, y, xb, y) + tick(xa, y) + tick(xb, y);
  if (ext != null) o += redLine(xa, y + 1.5, xa, ext, 0.25) + redLine(xb, y + 1.5, xb, ext, 0.25);
  return o + T((xa + xb) / 2, y - 1.4, D(mm, size) + (word ? `<tspan font-size="${f(size * 0.62)}" font-weight="600" dx="1.2">${word}</tspan>` : ""), { size, anchor: "middle", fill: C.dim });
}

// ═══ 1 — where it goes ═══
function page1() {
  const pw = 210, ph = 297, SC = 12, bx = 46, ceilY = 32.5, fy = ceilY + R2.CEIL / SC, X = (x) => bx + x / SC, Y = (z) => fy - z / SC;
  const R = (x0, z0, x1, z1, a) => rect(X(x0), Y(z1), (x1 - x0) / SC, (z1 - z0) / SC, a);
  let s = head("TOUCH SCREEN IN THE DOOR", "The left door of R2 (daily wear), as you face it", "iPad mini, upright, flush with the door · charged from a socket in R2's loft");
  s += keyPlan(178, 6, 24, ["R2"]);
  s += line(X(-60), Y(R2.CEIL), X(R2.W + 60), Y(R2.CEIL), `stroke="${C.mute}" stroke-width="0.35" stroke-dasharray="2 1.4"`);
  s += R(0, 0, R2.W, R2.H, fs_(C.carc, C.ink, 0.4)) + R(R2.side, 0, R2.W - R2.side, R2.PL, fs_(C.plinth, C.ink, 0.3));
  const leaf = (x0, x1) => {   // a door, veneer with its grain
    let o = R(x0, R2.PL + 4, x1, R2.H - 6, fs_("#c89f6f", C.ink, 0.5));
    for (let x = x0 + 24; x < x1 - 10; x += 34) o += line(X(x), Y(R2.PL + 20), X(x + 6), Y(R2.H - 22), `stroke="#a97f50" stroke-width="0.25" stroke-opacity="0.7"`);
    return o;
  };
  const mid = R2.W / 2;
  s += leaf(DOOR.gap, mid - 1.5) + leaf(mid + 1.5, R2.W - DOOR.gap);
  const handle = (x) => R(x - 19, 975, x + 19, 1425, fs_(C.rail, C.railEdge, 0.35));
  s += handle(mid - 1.5 - 40) + handle(mid + 1.5 + 40);
  // the screen
  const hx = DOOR.gap + CX, pTop = CZ + HOLE.h / 2 - TOPGAP;
  s += R(hx - REB.w / 2, CZ - REB.h / 2, hx + REB.w / 2, CZ + REB.h / 2, fs_("#d8b27e", C.ink, 0.5));
  s += R(hx - PAD.w / 2 + PAD.lap, pTop - PAD.h + PAD.lap, hx + PAD.w / 2 - PAD.lap, pTop - PAD.lap, fs_("url(#screenG)", C.ink, 0.4));
  const sx = X(hx), sy = Y(pTop - PAD.h / 2);
  s += `<path d="M ${f(sx)} ${f(sy - 3.2)} q 1.4 0 1.4 -1.2 q 0 -1.2 -1.4 -1.2 q -1.4 0 -1.4 1.2 M ${f(sx)} ${f(sy - 3.2)} L ${f(sx)} ${f(sy - 2)} L ${f(sx + 5)} ${f(sy + 1.4)} L ${f(sx - 5)} ${f(sy + 1.4)} Z" fill="none" stroke="#e8c88f" stroke-width="0.45"/>`;
  s += R(0, 0, R2.W, R2.H, `fill="none" stroke="${C.ink}" stroke-width="0.9"`) + line(X(-60), Y(0), X(R2.W + 60), Y(0), `stroke="${C.ink}" stroke-width="1.1"`);
  // the two dimensions that place it
  const cy = Y(CZ), dx = X(0) - 12;
  s += line(X(hx - 110), cy, X(hx + 110), cy, `stroke="${C.dim}" stroke-width="0.3" stroke-dasharray="1.4 0.8"`) + line(X(hx), Y(CZ + 160), X(hx), Y(CZ - 160), `stroke="${C.dim}" stroke-width="0.3" stroke-dasharray="1.4 0.8"`);
  s += redLine(dx, cy, dx, Y(0)) + tick(dx, cy) + tick(dx, Y(0)) + redLine(dx - 1.5, cy, X(hx - 110), cy, 0.25);
  s += T(dx - 2, (cy + Y(0)) / 2, D(CZ, 5.4) + `<tspan font-size="3.2" font-weight="600" dx="1.4">TO THE CENTRE</tspan>`, { size: 5.4, anchor: "middle", fill: C.dim, rot: -90 });
  const dy = Y(CZ + REB.h / 2) - 6;
  s += redLine(X(DOOR.gap), dy, X(hx), dy) + tick(X(DOOR.gap), dy) + tick(X(hx), dy) + redLine(X(hx), dy - 1.5, X(hx), Y(CZ + 160), 0.25);
  s += T((X(DOOR.gap) + X(hx)) / 2, dy - 1.6, D(CX, 5), { size: 5, anchor: "middle", fill: C.dim });
  s += T(X(DOOR.gap) + 1.6, dy - 7.4, "FROM THE HINGE EDGE", { size: 2.4, fill: C.dim, weight: 700 });
  s += chainH(X(0), X(R2.W), fy + 8, R2.W, "BAY", 4.2) + scaleBar(142, fy + 5.5, 2);
  s += callouts([
    { ax: X(hx + PAD.w / 2 - 8), ay: Y(pTop - 40), name: "THE SCREEN", pur: "iPad mini, upright", spec: "runs the wardrobe app; touch it to", spec2: "see the outfits inside" },
    { ax: X(hx + REB.w / 2), ay: Y(CZ - 60), name: "FLUSH FRAME", pur: "Made once the iPad is bought", spec: D(REB.w, 3.3) + " × " + D(REB.h, 3.3) + " × " + D(REB.d, 3.3) },
    { ax: X(hx - HOLE.w / 2), ay: Y(CZ - HOLE.h / 2 + GROOVE.up), name: "CABLE TO THE HINGES", pur: "A groove on the back of the door", spec: "see pages 2 and 4" },
    { ax: X(mid - 1.5 - 22), ay: Y(1190), name: "HANDLE", pur: "Unchanged", spec: "clear of the screen" },
  ], X(R2.W) + 8, ceilY + 30, fy - 60);
  s += rect(10, fy - 42, pw - 20 - 6, 0, "fill=\"none\"");
  s += footer(pw, ph, DWG, "Where it goes", 1, OF, ph - 18, DATE);
  return svg(pw, ph, s);
}

// ═══ 2 — the pocket, cut through ═══
function page2() {
  const pw = 210, ph = 297;
  let s = head("THE POCKET", "Cut through the door: the frame in front, the iPad behind it, a plate on the back", "The iPad goes in and out from inside the cupboard — four screws, no tools on the front");
  // A — across the door at the middle of the screen, full size, seen from above, the room at the bottom
  s += T(10, 41, "A · ACROSS THE DOOR", { size: 5, weight: 700, cond: true, ls: 0.2 }) + T(62, 41, "full size · cut at the middle of the screen, seen from above", { size: 3.4, fill: C.soft });
  const cx = 105, yF = 80, yB = yF - DOOR.t, hL = cx - HOLE.w / 2, hR = cx + HOLE.w / 2, rL = cx - REB.w / 2, rR = cx + REB.w / 2;   // yF = front face, yB = back face
  const L0 = 8, R0 = 202;
  s += `<path d="M ${L0} ${f(yB)} L ${f(hL)} ${f(yB)} L ${f(hL)} ${f(yF - REB.d)} L ${f(rL)} ${f(yF - REB.d)} L ${f(rL)} ${f(yF)} L ${L0} ${f(yF)}" ${fs_("url(#ply)", C.ink, 0.45)}/>`;
  s += `<path d="M ${R0} ${f(yB)} L ${f(hR)} ${f(yB)} L ${f(hR)} ${f(yF - REB.d)} L ${f(rR)} ${f(yF - REB.d)} L ${f(rR)} ${f(yF)} L ${R0} ${f(yF)}" ${fs_("url(#ply)", C.ink, 0.45)}/>`;
  [L0, R0].forEach((x) => (s += `<path d="M ${x} ${f(yB - 2)} l 1.5 5 l -3 5 l 3 5 l -1.5 5 l 0 4" fill="none" stroke="#fff" stroke-width="2.4"/><path d="M ${x} ${f(yB - 2)} l 1.5 5 l -3 5 l 3 5 l -1.5 5 l 0 4" fill="none" stroke="${C.ink}" stroke-width="0.35"/>`));
  const opL = cx - PAD.w / 2 + PAD.lap, opR = cx + PAD.w / 2 - PAD.lap;
  s += rect(rL + 0.3, yF - REB.d, opL - rL - 0.3, REB.d, fs_(C.rail, C.railEdge, 0.4)) + rect(opR, yF - REB.d, rR - 0.3 - opR, REB.d, fs_(C.rail, C.railEdge, 0.4));
  const yiB = yF - REB.d - PAD.t;
  s += `<rect x="${f(cx - PAD.w / 2)}" y="${f(yiB)}" width="${f(PAD.w)}" height="${f(PAD.t)}" rx="1.6" ${fs_("#3a4247", C.ink, 0.4)}/>` + rect(opL, yF - REB.d - 0.9, opR - opL, 0.9, `fill="${SCREEN}"`);
  [cx - PAD.w / 2 + 8, cx + PAD.w / 2 - 22].forEach((x) => (s += rect(x, yB, 14, yiB - yB, fs_(FOAM, "#9d8fb0", 0.35))));
  s += rect(cx - PLATE.w / 2, yB - PLATE.t, PLATE.w, PLATE.t, fs_(ALU, C.ink, 0.45));
  [cx - PLATE.w / 2 + 7, cx + PLATE.w / 2 - 7].forEach((x) => (s += rect(x - 1.4, yB - PLATE.t - 1.6, 2.8, 1.6, fs_(C.rail, C.railEdge, 0.3)) + rect(x - 0.7, yB - PLATE.t, 1.4, 11, fs_(C.rail, C.railEdge, 0.2))));
  s += T(105, yB - PLATE.t - 9, "INSIDE THE CUPBOARD", { size: 3, weight: 700, fill: C.mute, anchor: "middle" }) + T(105, yF + 6.5, "THE ROOM", { size: 3, weight: 700, fill: C.mute, anchor: "middle" });
  // numbered parts, each with a short leader, and their key under the dimensions
  const bal = (n, ax, ay, bx, by) => line(ax, ay, bx, by, `stroke="${C.ink}" stroke-width="0.3"`) + `<circle cx="${f(ax)}" cy="${f(ay)}" r="0.7" fill="${C.ink}"/><circle cx="${f(bx)}" cy="${f(by)}" r="2.9" ${fs_("#fff", C.ink, 0.45)}/>` + T(bx, by + 1.45, String(n), { size: 4, weight: 700, anchor: "middle" });
  s += bal(1, 16, yF - 7, 20, yF + 9) + bal(2, rL + 5, yF - REB.d / 2, rL + 14, yF + 9) + bal(3, cx + 30, yiB + PAD.t / 2, cx + 42, yF + 9);
  s += bal(4, cx - 36, (yB + yiB) / 2, cx - 36, yB - PLATE.t - 8) + bal(5, cx + PLATE.w / 2 - 34, yB - PLATE.t / 2, cx + PLATE.w / 2 - 34, yB - PLATE.t - 8) + bal(6, cx + PLATE.w / 2 - 7, yB - PLATE.t - 0.8, cx + PLATE.w / 2 - 14, yB - PLATE.t - 8);
  s += dimHz(hL, hR, yF + 18, HOLE.w, 4.8, "THE HOLE", yF + 1) + dimHz(rL, rR, yF + 26, REB.w, 4.8, "THE FRAME'S REBATE, FRONT ONLY", yF + 1);
  const kx = [10, 76, 142], ky = yF + 36;
  [[1, "DOOR", "ply, " + D(0.75 * IN, 3.3) + " — as being made"], [2, "FLUSH FRAME", D(REB.d, 3.3) + ", brass or veneer, cut later"], [3, "iPAD MINI", D(PAD.t, 3.3) + " thick, its glass to the frame"],
   [4, "AIR AND FOAM PADS", "the pads hold the iPad forward"], [5, "BACK PLATE", D(PLATE.t, 3.3) + " aluminium, " + D(PLATE.w, 3.3) + " × " + D(PLATE.h, 3.3)], [6, "FOUR SCREWS", "from inside the cupboard"]]
    .forEach(([n, a, b], i) => { const x = kx[i % 3], y = ky + Math.floor(i / 3) * 13;
      s += `<circle cx="${x + 2.9}" cy="${y}" r="2.9" ${fs_("#fff", C.ink, 0.45)}/>` + T(x + 2.9, y + 1.45, String(n), { size: 4, weight: 700, anchor: "middle" }) + T(x + 8, y + 0.2, a, { size: 3.9, weight: 700, cond: true }) + T(x + 8, y + 4.8, b, { size: 3.3, fill: C.soft }); });
  // B — down the door, 1:3, the room on the left
  const oy = 148, K = 3, X0 = 34;
  s += T(10, oy, "B · DOWN THE DOOR", { size: 5, weight: 700, cond: true, ls: 0.2 }) + T(56, oy, "1:3 · cut through the middle, the room on the left", { size: 3.4, fill: C.soft });
  const hTop = oy + 12 + 14 / K, hBot = hTop + HOLE.h / K, xF = X0, xB = X0 + DOOR.t / K, dBot = hBot + 26 / K, dTop = hTop - 14 / K;
  const rTop = hTop - (REB.h - HOLE.h) / 2 / K, rBot = hBot + (REB.h - HOLE.h) / 2 / K, rd = REB.d / K;
  s += `<path d="M ${f(xF)} ${f(dTop)} L ${f(xB)} ${f(dTop)} L ${f(xB)} ${f(hTop)} L ${f(xF + rd)} ${f(hTop)} L ${f(xF + rd)} ${f(rTop)} L ${f(xF)} ${f(rTop)} Z" ${fs_("url(#ply)", C.ink, 0.4)}/>`;
  s += `<path d="M ${f(xF)} ${f(dBot)} L ${f(xB)} ${f(dBot)} L ${f(xB)} ${f(hBot)} L ${f(xF + rd)} ${f(hBot)} L ${f(xF + rd)} ${f(rBot)} L ${f(xF)} ${f(rBot)} Z" ${fs_("url(#ply)", C.ink, 0.4)}/>`;
  const pT = hTop + TOPGAP / K, pB = pT + PAD.h / K, oT = pT + PAD.lap / K, oB = pB - PAD.lap / K;
  s += rect(xF, rTop + 0.1, rd, oT - rTop - 0.1, fs_(C.rail, C.railEdge, 0.3)) + rect(xF, oB, rd, rBot - 0.1 - oB, fs_(C.rail, C.railEdge, 0.3));
  s += `<rect x="${f(xF + rd)}" y="${f(pT)}" width="${f(PAD.t / K)}" height="${f(pB - pT)}" rx="0.8" ${fs_("#3a4247", C.ink, 0.3)}/>`;
  const xi = xF + rd + PAD.t / K;
  [pT + 3, pB - 8].forEach((y) => (s += rect(xi, y, xB - xi, 5, fs_(FOAM, "#9d8fb0", 0.3))));
  const pl0 = hTop - (PLATE.h - HOLE.h) / 2 / K, pl1 = hBot + (PLATE.h - HOLE.h) / 2 / K, slots = [pl0 + 7, pl0 + 10, pl1 - 10, pl1 - 7].map((y) => [y, y + 1.2]);
  let py = pl0; slots.forEach(([a, b]) => { s += rect(xB, py, PLATE.t / K, a - py, fs_(ALU, C.ink, 0.3)); py = b; });
  s += rect(xB, py, PLATE.t / K, pl1 - py, fs_(ALU, C.ink, 0.3));
  const px = xF + rd + PAD.t / K / 2, gz = hBot - GROOVE.up / K;
  s += rect(px - 1.1, pB, 2.2, 2.2, fs_("#ddd", C.ink, 0.25)) + rect(px - 1.1, pB + 2.2, 4.4, 2, fs_("#ddd", C.ink, 0.25));
  s += `<path d="M ${f(px + 3.3)} ${f(pB + 3.2)} q 1.2 0 1.2 2 L ${f(px + 4.5)} ${f(gz)}" fill="none" stroke="${CABLE}" stroke-width="0.9"/><circle cx="${f(px + 4.5)}" cy="${f(gz)}" r="1" ${fs_("#fff", CABLE, 0.6)}/>`;
  s += dimV(X0 - 8, hTop, hBot, HOLE.h, 4.6, X0);
  s += callouts([
    { ax: xF + rd / 2, ay: rTop + 1.5, name: "FRAME, FLUSH WITH THE DOOR", spec: D(REB.h, 3.3) + " high, in the rebate" },
    { ax: px, ay: pT + 16, name: "iPAD MINI, UPRIGHT", spec: D(TOPGAP, 3.3) + " below the top of the hole" },
    { ax: xB + PLATE.t / K / 2, ay: slots[0][0] + 0.6, name: "VENT SLOTS IN THE PLATE", pur: "It runs warm — let it breathe", spec: "three at the top, three at the bottom, " + D(0.25 * IN, 3.3) + " × " + D(2 * IN, 3.3) },
    { ax: px, ay: pB + 3.2, name: "ROOM FOR THE PLUG", pur: "A right-angled USB-C plug", spec: D(1.75 * IN, 3.3) + " below the iPad" },
    { ax: px + 4.5, ay: gz, name: "CABLE GROOVE", pur: "On the back, to the hinge edge", spec: D(GROOVE.w, 3.3) + " wide × " + D(GROOVE.d, 3.3) + " deep, " + D(GROOVE.up, 3.3) + " above the hole's bottom", spec2: "covered with a strip, flush" },
  ], 62, dTop - 4, dBot + 14);
  s += footer(pw, ph, DWG, "The pocket", 2, OF, ph - 18, DATE);
  return svg(pw, ph, s);
}

// ═══ 3 — the template, full size ═══
function page3() {
  const pw = 210, ph = 297, cx = 105, top = 16, cy = top + REB.h / 2;
  const hx0 = cx - HOLE.w / 2, hx1 = cx + HOLE.w / 2, hy0 = cy - HOLE.h / 2, hy1 = cy + HOLE.h / 2, rx0 = cx - REB.w / 2, ry0 = cy - REB.h / 2, ry1 = cy + REB.h / 2;
  let s = T(10, 9.5, "CUTTING TEMPLATE — FULL SIZE", { size: 6, weight: 700, cond: true, ls: 0.3 }) + T(92, 9.5, "Tape it on the FRONT of R2's left door. Print at 100% (actual size).", { size: 3.6, weight: 600, fill: C.red });
  // centre lines, out to the paper's edges
  s += line(0, cy, pw, cy, `stroke="${C.dim}" stroke-width="0.3" stroke-dasharray="6 1.5 1 1.5"`) + line(cx, 12.5, cx, ph, `stroke="${C.dim}" stroke-width="0.3" stroke-dasharray="6 1.5 1 1.5"`);
  // the rebate and the hole
  s += rect(rx0, ry0, REB.w, REB.h, `fill="none" stroke="${CABLE}" stroke-width="0.6" stroke-dasharray="4 2"`);
  s += rect(hx0, hy0, HOLE.w, HOLE.h, `fill="#fff" stroke="${C.ink}" stroke-width="1"`);
  s += rect(cx - PAD.w / 2, hy0 + TOPGAP, PAD.w, PAD.h, `rx="9" fill="none" stroke="#b9b2a6" stroke-width="0.35" stroke-dasharray="1.5 1.5"`);
  s += line(cx - 14, cy, cx + 14, cy, `stroke="${C.dim}" stroke-width="0.5"`) + line(cx, cy - 14, cx, cy + 14, `stroke="${C.dim}" stroke-width="0.5"`);
  s += line(hx0, cy, hx0 + 6, cy, `stroke="${C.dim}" stroke-width="0.5"`) + line(hx1 - 6, cy, hx1, cy, `stroke="${C.dim}" stroke-width="0.5"`) + line(cx, hy0, cx, hy0 + 6, `stroke="${C.dim}" stroke-width="0.5"`) + line(cx, hy1 - 6, cx, hy1, `stroke="${C.dim}" stroke-width="0.5"`);
  s += T(cx - PAD.w / 2 + 8, hy0 + TOPGAP + PAD.h - 5, "iPad mini, upright", { size: 3, fill: C.mute });
  // which way round
  s += `<path d="M ${f(rx0 - 1)} ${f(cy + 28)} L 3 ${f(cy + 28)} M 3 ${f(cy + 28)} l 5 -3.4 M 3 ${f(cy + 28)} l 5 3.4" fill="none" stroke="${C.ink}" stroke-width="1"/>`;
  s += T(rx0 - 3.5, cy + 58, "HINGE SIDE", { size: 5.4, weight: 700, cond: true, rot: -90, anchor: "middle" });
  s += T(rx0 + REB.w + 8.5, cy - 40, "HANDLE SIDE", { size: 4.4, weight: 700, cond: true, rot: 90, anchor: "middle", fill: C.soft });
  // the groove's line, on the back
  const gy = hy1 - GROOVE.up;
  s += rect(0, gy - GROOVE.w / 2, hx0, GROOVE.w, `fill="${CABLE}" fill-opacity="0.14" stroke="${CABLE}" stroke-width="0.4" stroke-dasharray="2 1.2"`);
  s += T(3, gy - 0.8, "GROOVE", { size: 4, weight: 700, cond: true, fill: CABLE }) + T(3, gy + 3.6, "on the back", { size: 3.2, weight: 600, fill: CABLE });
  // what each line means, inside the hole (it is cut away)
  const tx = hx0 + 8; let ty = hy0 + 22;
  const say = (n, a, b) => { s += T(tx, ty, `<tspan font-weight="700">${n}</tspan>  ${a}`, { size: 4.6, weight: 600 }); if (b) s += T(tx + 8, ty + 5.4, b, { size: 3.8, fill: C.soft }); ty += b ? 15 : 9; };
  s += T(tx, hy0 + 11, "CUT THIS OUT", { size: 9, weight: 700, cond: true, ls: 0.3 });
  say("1", "Centre lines: " + D(CZ, 4.6) + " from the floor,", "and " + D(CX, 3.8) + " from the hinge edge.");
  say("2", "Cut right through on the thick black line:", D(HOLE.w, 3.8) + " × " + D(HOLE.h, 3.8) + ". Corners may be rounded, ¼ in at most.");
  say("3", "Rebate the FRONT to the dashed blue line:", D(REB.d, 3.8) + " deep, " + D(REB.w, 3.8) + " × " + D(REB.h, 3.8) + " — the frame sits in it, flush.");
  say("4", "On the BACK: a groove to the hinge edge,", D(GROOVE.w, 3.8) + " wide × " + D(GROOVE.d, 3.8) + " deep, its centre " + D(GROOVE.up, 3.8) + " above the hole.");
  say("5", "Fit a plain ⅛ in panel in the rebate for now.", "The frame comes when the iPad does.");
  // check the print
  const ky = hy1 - 14;
  s += line(cx - 63.5, ky, cx + 63.5, ky, `stroke="${C.red}" stroke-width="0.7"`);
  for (let i = 0; i <= 5; i++) s += line(cx - 63.5 + i * 25.4, ky - 3, cx - 63.5 + i * 25.4, ky + 3, `stroke="${C.red}" stroke-width="0.5"`);
  s += T(cx, ky - 4.5, "CHECK WITH A RULER: this must measure exactly 5 inches. If not, do not cut.", { size: 3.4, weight: 700, fill: C.red, anchor: "middle" });
  s += T(cx - 2, cy - 2, "CENTRE", { size: 3.2, weight: 700, fill: C.dim, anchor: "end" });
  s += T(10, ph - 5, `${DWG} · template · page 3 of ${OF} · ${DATE}`, { size: 2.8, fill: C.soft });
  return svg(pw, ph, s);
}

// ═══ 4 — power and cable ═══
function page4() {
  const pw = 210, ph = 297, SC = 16, bx = 56, ceilY = 34, fy = ceilY + R2.CEIL / SC, X = (x) => bx + x / SC, Y = (z) => fy - z / SC;
  const R = (x0, z0, x1, z1, a) => rect(X(x0), Y(z1), (x1 - x0) / SC, (z1 - z0) / SC, a);
  let s = head("POWER AND CABLE", "Inside R2, its left door open: you see the door's back", "One socket in the loft; the cable goes down the side, across the hinges, to the iPad");
  // inside R2, quietly: boards, drawers, the rail
  s += R(0, 0, R2.W, R2.H, fs_("#f3ece0", C.ink, 0.4));
  const IN4 = (v) => v * IN;
  s += R(R2.side, R2.PL, R2.W - R2.side, IN4(36), fs_("#ebdfc8", "#a89a80", 0.3)) + [16, 28].map((z) => line(X(R2.side), Y(IN4(z)), X(R2.W - R2.side), Y(IN4(z)), `stroke="#a89a80" stroke-width="0.3"`)).join("");
  s += R(R2.side, IN4(36), R2.W - R2.side, IN4(36) + 22, fs_(C.board, C.boardEdge, 0.3)) + R(R2.side, R2.loft, R2.W - R2.side, R2.loft + 22, fs_(C.board, C.boardEdge, 0.3));
  s += R(R2.side, IN4(78) - 13, R2.W - R2.side, IN4(78) + 13, fs_(C.rail, C.railEdge, 0.3));
  for (let k = 0; k < 11; k++) { const gx = 70 + k * 78; s += `<path d="M ${f(X(gx - 16))} ${f(Y(IN4(78) - 70))} L ${f(X(gx))} ${f(Y(IN4(78) - 30))} L ${f(X(gx + 16))} ${f(Y(IN4(78) - 70))} L ${f(X(gx + 14))} ${f(Y(IN4(40) + (k % 3) * 60))} L ${f(X(gx - 14))} ${f(Y(IN4(40) + (k % 3) * 60))} Z" ${fs_("#fbfaf7", "#b5ada0", 0.25)}/>`; }
  s += R(0, 0, R2.side, R2.H, fs_(C.carc, C.ink, 0.3)) + R(R2.W - R2.side, 0, R2.W, R2.H, fs_(C.carc, C.ink, 0.3)) + R(R2.side, R2.H - 18, R2.W - R2.side, R2.H, fs_(C.carc, C.ink, 0.3)) + R(R2.side, 0, R2.W - R2.side, R2.PL, fs_(C.plinth, C.ink, 0.3));
  // the left door, swung open: its back face, hinge edge against the cupboard
  const dw = R2.W / 2 - 4.5, dz0 = R2.PL + 4, dz1 = R2.H - 6;
  s += R(-dw - 6, dz0, -6, dz1, fs_("#d9bd95", C.ink, 0.5));
  const hx = -6 - CX;   // the screen's centre, from the hinge edge
  s += R(hx - PLATE.w / 2, CZ - PLATE.h / 2, hx + PLATE.w / 2, CZ + PLATE.h / 2, fs_(ALU, C.ink, 0.45));
  [-1, 1].forEach((sg) => [-1, 0, 1].forEach((k) => (s += R(hx + k * 62 - 25, CZ + sg * 108 - 3, hx + k * 62 + 25, CZ + sg * 108 + 3, `fill="#fff" stroke="${C.ink}" stroke-width="0.2"`))));
  const gz = CZ - HOLE.h / 2 + GROOVE.up;
  s += R(hx + HOLE.w / 2, gz - GROOVE.w / 2, -6, gz + GROOVE.w / 2, fs_("#e8f0f8", CABLE, 0.35));
  // the cable: groove, loop, up the side panel, through the loft shelf, to the socket
  const cbl = `fill="none" stroke="${CABLE}" stroke-width="1" stroke-linecap="round"`;
  const sxp = X(R2.side + 14);
  s += `<path d="M ${f(X(hx + HOLE.w / 2))} ${f(Y(gz))} L ${f(X(-10))} ${f(Y(gz))} C ${f(X(40))} ${f(Y(gz - 120))} ${f(sxp)} ${f(Y(gz - 110))} ${f(sxp)} ${f(Y(gz + 40))} L ${f(sxp)} ${f(Y(R2.loft + 130))} L ${f(X(R2.side + 60))} ${f(Y(R2.loft + 130))}" ${cbl}/>`;
  s += rect(X(R2.side + 60), Y(R2.loft + 165), 6.5, 5, fs_("#fff", C.ink, 0.4)) + `<circle cx="${f(X(R2.side + 60) + 2.1)}" cy="${f(Y(R2.loft + 165) + 2.5)}" r="0.5" fill="${C.ink}"/><circle cx="${f(X(R2.side + 60) + 4.3)}" cy="${f(Y(R2.loft + 165) + 2.5)}" r="0.5" fill="${C.ink}"/>`;
  s += line(X(-60 - dw), Y(0), X(R2.W + 40), Y(0), `stroke="${C.ink}" stroke-width="1"`);
  s += T(X(hx), Y(CZ - PLATE.h / 2) + 4.6, "BACK PLATE", { size: 2.6, weight: 700, anchor: "middle", fill: C.soft });
  s += T(X(-dw / 2 - 6), Y(dz1) + 5.5, "LEFT DOOR, OPEN", { size: 2.8, weight: 700, anchor: "middle", fill: C.soft }) + T(X(R2.W / 2), Y(2500), "LOFT", { size: 3, weight: 700, anchor: "middle", fill: C.mute });
  // what each is, on the right
  const col = X(R2.W) + 7;
  s += callouts([
    { ax: X(R2.side + 60) + 6.5, ay: Y(R2.loft + 165) + 2.5, name: "SOCKET — ELECTRICIAN", pur: "One 5 A socket in R2's loft", spec: "back left corner, 4 in above the shelf" },
    { ax: X(R2.side + 60) + 3, ay: Y(R2.loft + 110), name: "CHARGER ON A TIMER", pur: "20 W, USB-C", spec: "2 to 3 hours a day — never always on" },
    { ax: sxp, ay: Y(R2.loft + 10), name: "HOLE IN THE LOFT SHELF", spec: "½ in, against the left side" },
    { ax: sxp, ay: Y(1850), name: "CABLE UP THE SIDE", pur: "In a slim ½ in channel", spec: "2 in back from the front edge" },
    { ax: X(18), ay: Y(gz - 78), name: "LOOP AT THE HINGES", pur: "In a braided sleeve, 6 in slack", spec: "a clip each side, clear of the hinges" },
    { ax: X(-40), ay: Y(gz), name: "GROOVE ON THE DOOR", spec: "½ × ⅜ in, with a flush cover strip" },
  ], col, ceilY + 4, fy - 30);
  // now, later, to buy
  const by = fy + 8, cw = 63;
  const colm = (x, t, rows, fill) => T(x, by + 5, t, { size: 4.6, weight: 700, cond: true, ls: 0.2, fill: fill || C.ink }) + line(x, by + 7, x + cw - 5, by + 7, `stroke="${fill || C.ink}" stroke-width="0.5"`) +
    rows.map((r, i) => T(x, by + 13 + i * 5.6, "• " + r, { size: 3.5 })).join("");
  s += colm(10, "NOW, WHILE BUILDING", ["Carpenter: hole, rebate, groove", "Carpenter: channel, loft-shelf hole", "Carpenter: blank ⅛ in panel", "Electrician: the loft socket"], C.red);
  s += colm(10 + cw + 1, "LATER, WITH THE iPAD", ["Frame cut to the iPad", "Foam pads, back plate, four screws", "Cable through, charger on timer", "The wardrobe app"]);
  s += colm(10 + 2 * (cw + 1), "TO BUY", ["iPad mini A17 Pro, or mini 6", "20 W USB-C charger, plug timer", "Right-angle USB-C cable, 10 ft", "Braided sleeve, clips, foam pads"]);
  const wy = by + 42;
  s += rect(10, wy, pw - 20, 22, `rx="1.8" fill="#fdf3f1" stroke="${C.red}" stroke-width="0.5"`) + T(15, wy + 7.2, "BATTERY SAFETY", { size: 4.4, weight: 700, cond: true, fill: C.red, ls: 0.2 }) +
    T(52, wy + 7, "A tablet charging all day wears out its battery, and an old one can swell.", { size: 3.4, weight: 600 }) +
    T(15, wy + 13, "Keep the charger on the timer, 2 to 3 hours a day.", { size: 3.4 }) +
    T(15, wy + 18, "If the screen pushes out or the frame lifts: unplug it, undo the four screws, take the iPad out.", { size: 3.4 });
  s += footer(pw, ph, DWG, "Power and cable", 4, OF, ph - 15, DATE);
  return svg(pw, ph, s);
}

(async () => {
  const shop = process.argv[2], pages = [page1(), page2(), page3(), page4()];
  const b = await browser(), pg = await b.newPage(), OUT = path.join(ROOT, "cad", "print");
  await writePdf(pg, pages, 210, 297, path.join(OUT, "wardrobe-screen.pdf"));
  const chk = path.join(ROOT, "build", "screen"); fs.mkdirSync(chk, { recursive: true });
  for (let i = 0; i < pages.length; i++) await writeImage(pg, pages[i], 1404, 1985, path.join(chk, `page-${i + 1}.webp`));
  if (shop) { fs.mkdirSync(shop, { recursive: true }); fs.copyFileSync(path.join(OUT, "wardrobe-screen.pdf"), path.join(shop, "Touch screen in R2's door — carpenter (4 pages).pdf")); }
  await b.close();
  console.log("wardrobe screen: 4 pages");
})();
