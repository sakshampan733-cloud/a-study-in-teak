// Study wall — the scheme to build: NO ARCHES (owner, 14 Dec 2026). Plain line, no colour.
//   studywall-flat            AST-DR-041  elevation · plan
//   studywall-flat-sections   AST-DR-044  sections A–A (bookcase), B–B (centre), C–C (window)
//   studywall-details2        AST-DR-043  the niches, the counter moulding full size and in 3D
//   studywall-mouldings       AST-DR-052  every other moulding, section and face
// The arched scheme (AST-DR-040/042, 7–9 Oct) is gone from here; it is in git before 14 Dec.
// What stays from it: the three deep niches with a focus light in each, now in a FLAT underside over the bookcase and over
// the window; the window's top rail hidden (only glass shows); curtains on hidden tracks; the centre bay untouched.
//
// Every moulding is defined ONCE, in SW2.prof, as its true shape in mm. The elevation, the sections, the details and the
// printed model (tools/walk/studywall_print.py, through window.SW2GEOM) all read it there, so they cannot disagree.
// Real units mm. Elevation: x along the wall from the left corner, y UP from the floor. Plan: y = depth into the room.

window.DRAWINGS = window.DRAWINGS || {};

const SW2 = {
  rev: "6 — one big S-curve above the cupboards, even shelves",
  date: "14.12.2026",
  W: 4547, H: 2769,                          // 14 ft 11 in wall, 9 ft 1 in ceiling (measured)
  base: { h: 596, top: 90, d: 255, over: 25, plinth: 100, plinthBack: 30, door: 22 },   // cupboards, then the 3½ in edge; counter 686
  book: { w: 1489, d: 280, stile: 60, shelves: [966, 1246, 1526, 1806], st: 24, back: 18 },   // boards of two 12 mm plies: five equal spaces of 256
  // pilasters: shaft 240 wide, 40 proud; pedestal 25 wider each side and 50 further out than the counter; the counter
  // oversails the pedestal 25 all round, as it does the cupboards
  pil: { w: 240, proj: 40, flutes: 9, fw: 16.33, capH: 120, baseH: 62, d: 280, ped: 25, pedF: 330, ctr: 25, f0: 105, f1: 40 },
  centre: { back: 25, skirt: 120, skirtT: 20, inset: 80, frameW: 70, frameP: 25, painting: [860, 640], gilt: 50, band: 360, rail: 40 },
  win: { w: 1219, sill: 737, head: 2388, rail: 51, arch: 70, wall: 230, set: 280, glass: -115, frameD: 70 },
  // the crown (owner's photo): stepped architrave, plain frieze, bed mould, dentils, cove, cyma, fillet
  ent: { arch: 40, frieze: 120, bed: 25, dentil: 22, cove: 35, crown: 50, fillet: 15, proj: 120, dW: 12, dH: 16, dPitch: 20, brk: 22 },
  // three deep niches in each underside, a focus light (3000 K) in the middle of each; the same margins in both bays, so
  // the window's are 2 in shorter than the bookcase's (its underside is 6 in shorter)
  niche: { n: 3, gap: 57, wid: 180, depth: 90, ply: 12, cB: 149, cW: 140, light: 52 },
  lamp: { y: 1290, span: 160 },
  curtain: { sheerS: -50, velS: 22 },
  spots: { d: 150, dx: 300 },                // the two small spots over the painting (owner, 9 Oct)
};

(function () {
  const { INK, THIN, f, text, view, chainH, chainV, note, labels, heading, frame, titleBlock, sheet } = window.DK;
  const K = SW2, B = K.base, BK = K.book, PL = K.pil, C = K.centre, WN = K.win, E = K.ent, N = K.niche;

  // ═════════════ THE MOULDINGS — true shapes, mm ═════════════
  const bez = (a, b, c, d, n = 12) => Array.from({ length: n }, (_, i) => { const t = (i + 1) / n, u = 1 - t; return [0, 1].map((k) => +(u * u * u * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t * t * t * d[k]).toFixed(3)); });
  const arcP = (cx, cy, r, a0, a1, n = 8) => Array.from({ length: n + 1 }, (_, i) => { const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180; return [+(cx + r * Math.cos(a)).toFixed(3), +(cy + r * Math.sin(a)).toFixed(3)]; });
  const arcE = (cx, cy, rx, ry, a0, a1, n = 12) => Array.from({ length: n + 1 }, (_, i) => { const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180; return [+(cx + rx * Math.cos(a)).toFixed(3), +(cy + ry * Math.sin(a)).toFixed(3)]; });
  const wave = (p, q, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return [+(p[0] + (q[0] - p[0]) * (0.5 - 0.5 * Math.cos(Math.PI * u))).toFixed(3), +(p[1] + (q[1] - p[1]) * u).toFixed(3)]; });
  // a panel moulding: a rounded outer bead, then an ogee falling to the panel. [across, proud]
  const ogee = (w, h) => [[0, 0], [0, h * 0.45], ...Array.from({ length: 6 }, (_, i) => { const t = ((i + 1) * Math.PI) / 12; return [w * 0.18 * (1 - Math.cos(t)), h * 0.45 + h * 0.55 * Math.sin(t)]; }),
    ...Array.from({ length: 12 }, (_, i) => { const u = (i + 1) / 12; return [w * 0.18 + w * 0.82 * u, h * (1 - 0.5 * (1 - Math.cos(Math.PI * u))) * 0.92 + h * 0.08 * (1 - u)]; })].map((p) => p.map((v) => +v.toFixed(3)));
  K.prof = {
    // [proud of the frieze plane, height above the crown's foot]; the dentils stand on it, 12 × 16 and 12 proud
    crown: [[0, 0], [12, 0], [12, 14], [20, 14], [20, 40], [10, 40], [10, 160], ...bez([10, 160], [22, 164], [18, 179], [30, 185]), [30, 207], [42, 207],
      ...bez([42, 207], [46, 233], [66, 242], [80, 242]), ...bez([80, 242], [98, 248], [96, 282], [116, 292]), [120, 292], [120, 307], [0, 307]],
    crownLines: [0, 14, 40, 160, 185, 207, 242, 292, 307],
    // the counter's edge, the owner's pick of four (14 Dec): a fillet, a half-round, a step, one big S-curve, a flat, the top
    // arris eased. [beyond the counter's outermost edge, height]; 90 high, 25 out, as the crown's shape turned to a counter
    counter: [[0, 0], [3, 0], [3, 8], ...arcE(3, 14, 6.5, 6, -90, 90, 12).slice(1), [3, 25], [6, 25], [6, 31], ...wave([6, 31], [21, 76], 22).slice(1), [25, 76], [25, 88], [23, 90]].map(([d, h]) => [+(d - 25).toFixed(3), h]),
    counterLines: [8, 20, 25, 31, 76, 88],
    // the pilaster's foot on the counter: three members, each with a rounded top edge. [proud of the shaft, height]
    base: [[0, 0], [18, 0], ...arcP(14, 26, 4, 0, 90, 5), [12, 30], ...arcP(8, 44, 4, 0, 90, 5), [6, 48], ...arcP(3, 59, 3, 0, 90, 4), [0, 62]],
    baseLines: [30, 48, 62],
    // the capital: fillet, astragal, fillet, a plain neck, an ovolo, then the abacus in two steps
    cap: [[0, 0], [4, 0], [4, 4], ...arcP(4, 9, 5, -90, 90, 10), [4, 18], [0, 18], [0, 50], ...bez([0, 50], [2, 64], [12, 72], [12, 80], 10), [16, 80], [16, 94], [22, 94], [22, 120], [0, 120]],
    capLines: [4, 14, 18, 50, 80, 94],
    // the pedestal's plinth: a flat, a hollow, a fillet. [proud of the pedestal, height]
    plinth: [[0, 0], [12, 0], [12, 70], ...bez([12, 70], [11, 80], [6, 88], [4, 90], 8), [4, 100], [0, 100]],
    plinthLines: [70, 90, 100],
    door: { inset: 38, pts: ogee(24, 14), field: [71, 95, 9] },      // [across, proud]; the raised field: its bevel starts, ends, its height
    ped: { inset: 30, pts: ogee(24, 12) },
    band: { inset: 0, pts: ogee(32, 14), field: [37, 45, 6] },
    // the painting's frame (owner's photo): two steps, then a flat between two fine fillets carrying the egg-and-dart;
    // the string of pearls sits just inside it, on the panel
    frame: [[0, 0], [0, 25], [14, 25], [14, 18], [30, 18], [30, 10], [38, 10], [38, 12], [39.5, 13.5], [41.5, 13.5], [43, 12], [43, 10], [62, 10], [62, 12], [63.5, 13.5], [65.5, 13.5], [67, 12], [67, 10], [70, 10], [70, 0]],
    frameLines: [0, 14, 30, 38, 43, 62, 67, 70],
    egg: { at: 52.5, lift: 10, pitch: 25, a: 6.5, b: 7.5, h: 5.5, shell: 1.6, shellOff: 1.4, shellH: 3, dartW: 2.8, dartL: 16, dartH: 4, rosette: 8.5 },
    pearl: { at: 80, d: 8, pitch: 12 },
    skirt: [[0, 0], [20, 0], [20, 112], [12, 120], [0, 120]],
    // the window's architrave, from its outer edge in to the opening: three flats stepping back toward the glass
    arch: [[0, 0], [0, 15], ...arcP(3, 15, 3, 180, 90, 4), [20, 18], [20, 12], [40, 12], [40, 6], [70, 6], [70, 0]],
    archLines: [20, 40],
    rail: { h: 40, p: 4 },                                           // the rail over the bookcase and the centre opening
  };
  const M = K.prof;

  // ── along the wall ──
  const xBook = [0, BK.w], xP1 = [BK.w, BK.w + PL.w];
  const zoneW = WN.arch + WN.w, xZone = [K.W - zoneW, K.W], xP2 = [xZone[0] - PL.w, xZone[0]];
  const xPanel = [xP1[1], xP2[0]], PNW = xPanel[1] - xPanel[0];
  const xWin = [xZone[0] + WN.arch, K.W], winC = (xWin[0] + xWin[1]) / 2, xSh = [BK.stile, BK.w - BK.stile];
  // ── heights ──
  const yTop = B.h + B.top;
  const entH = E.arch + E.frieze + E.bed + E.dentil + E.cove + E.crown + E.fillet;
  const yEnt = K.H - entH, yCap = yEnt - PL.capH;
  const yBand = yEnt - C.band, yOpen = yBand - C.rail;                // the flat underside over the bookcase and the centre
  const yWin = WN.head - WN.rail;                                     // the flat underside over the window: level with the bottom of its 2 in top rail, so only glass shows
  const fa0 = xPanel[0] + C.inset, fa1 = xPanel[1] - C.inset, fb0 = yTop + C.skirt + 60, fb1 = yOpen - 60;
  const pcx = (xPanel[0] + xPanel[1]) / 2, pcy = (fb0 + fb1) / 2, [pw, ph] = C.painting;
  const dF = PL.d + PL.proj;                                          // the pilaster's face, 320 off the wall
  const ctrF = B.d + B.over, ctrS = ctrF, pedC = PL.pedF + PL.ctr;   // the counter's edge, and the edge round a pedestal

  // the three niches along a flat underside
  const nichesOf = ([a, b]) => { const len = (b - a - (N.n + 1) * N.gap) / N.n; return Array.from({ length: N.n }, (_, i) => { const x = a + N.gap + i * (len + N.gap); return [x, x + len]; }); };
  const nB = nichesOf(xSh), nW = nichesOf(xWin);

  // the crown's plan: along the bays' face, breaking forward 40 over each pilaster. Each piece as [x0, x1] at its plane.
  const brk = [xP1, xP2].map(([a, b]) => [a - E.brk, b + E.brk]);
  // where the dentils stand: {x, plane} along the fronts, {x, d, side} on the short returns
  const dentils = (() => {
    const run = (a, b) => { const n = Math.max(2, Math.round((b - a - E.dW) / E.dPitch) + 1), p = (b - a - E.dW) / (n - 1); return Array.from({ length: n }, (_, i) => a + i * p); };
    const out = [], o = 42;
    const bays = [[8, brk[0][0] - o - 8], [brk[0][1] + o + 8, brk[1][0] - o - 8], [brk[1][1] + o + 8, K.W - 8]];
    bays.forEach(([a, b]) => run(a, b).forEach((x) => out.push({ x, plane: PL.d })));
    brk.forEach(([a, b]) => run(a - o, b + o).forEach((x) => out.push({ x, plane: dF })));
    return out;
  })();

  const ey = (y) => K.H - y;
  const R = (x0, y0, x1, y1, a = "") => `<rect x="${f(Math.min(x0, x1))}" y="${f(ey(Math.max(y0, y1)))}" width="${f(Math.abs(x1 - x0))}" height="${f(Math.abs(y1 - y0))}" ${a}/>`;
  const Ln = (x0, y0, x1, y1, a = "") => `<line x1="${f(x0)}" y1="${f(ey(y0))}" x2="${f(x1)}" y2="${f(ey(y1))}" ${a}/>`;
  const W = (th) => `stroke-width="${f(th)}"`;
  const P = (pts, a = "", close = false) => `<path d="M ${pts.map(([x, y]) => `${f(x)} ${f(ey(y))}`).join(" L ")}${close ? " Z" : ""}" ${a}/>`;

  // a moulded member seen from the front, returning round both its ends: its outline is its own profile each side
  function member(x0, x1, y0, prof, lines, th, a = 'fill="#fff"') {
    const at = (h) => { let d = 0; for (let i = 0; i < prof.length - 1; i++) { const [d0, h0] = prof[i], [d1, h1] = prof[i + 1]; if (h >= Math.min(h0, h1) - 1e-6 && h <= Math.max(h0, h1) + 1e-6) d = Math.max(d, h1 === h0 ? Math.max(d0, d1) : d0 + ((d1 - d0) * (h - h0)) / (h1 - h0)); } return d; };
    return P([...prof.map(([d, h]) => [x0 - d, y0 + h]), ...prof.slice().reverse().map(([d, h]) => [x1 + d, y0 + h])], a, true) +
      `<g ${W(th)}>${lines.map((h) => { const d = at(h); return Ln(x0 - d, y0 + h, x1 + d, y0 + h); }).join("")}</g>`;
  }
  // a mitred frame of moulding: rectangles at each line of its profile, and the mitres at the corners
  function framed(x0, y0, x1, y1, ins, w, th, main = 1) {
    let o = R(x0, y0, x1, y1, main ? "" : W(th)) + `<g ${W(th)}>${ins.map((k) => R(x0 + k, y0 + k, x1 - k, y1 - k)).join("")}`;
    [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].forEach(([a, b, sx, sy]) => (o += Ln(a, b, a + sx * w, b + sy * w)));
    return o + "</g>";
  }
  const ogL = (w) => [w * 0.18, w];                                    // the lines an ogee shows: the bead's top, its foot

  // ── pilaster: panelled pedestal with its plinth, the counter wrapping it, foot, fluted shaft, capital ──
  function pilaster(x0, th) {
    const x1 = x0 + PL.w, p0 = x0 - PL.ped, p1 = x1 + PL.ped;
    let o = R(p0, 0, p1, B.h, 'fill="#fff"') + member(p0, p1, 0, M.plinth, M.plinthLines, th);
    const q = M.ped, yq0 = 140, yq1 = B.h - 40;
    o += framed(p0 + q.inset, yq0, p1 - q.inset, yq1, ogL(24), 24, th, 0);
    o += member(p0, p1, B.h, M.counter.map(([d, h]) => [d + PL.ctr, h]), M.counterLines, th * 0.8);
    o += R(x0, yTop, x1, yEnt, 'fill="#fff"') + member(x0, x1, yTop, M.base, M.baseLines, th);
    const n = PL.flutes, pitch = (PL.w - 30) / n, f0 = yTop + PL.f0, f1 = yCap - PL.f1;
    for (let i = 0; i < n; i++) { const xc = x0 + 15 + pitch * (i + 0.5); o += `<rect ${W(th)} x="${f(xc - PL.fw / 2)}" y="${f(ey(f1))}" width="${f(PL.fw)}" height="${f(f1 - f0)}" rx="${f(PL.fw / 2)}"/>`; }
    return o + member(x0, x1, yCap, M.cap, M.capLines, th);
  }

  // ── the wall lamp (owner's photo): octagonal brass backplate, two scrolled arms, ceramic collars, small shades ──
  function lamp(cx, th) {
    const y = K.lamp.y, sp = K.lamp.span;
    let o = `<path d="M ${f(cx - 22)} ${f(ey(y + 70))} L ${f(cx + 22)} ${f(ey(y + 70))} L ${f(cx + 34)} ${f(ey(y + 50))} L ${f(cx + 34)} ${f(ey(y - 50))} L ${f(cx + 22)} ${f(ey(y - 70))} L ${f(cx - 22)} ${f(ey(y - 70))} L ${f(cx - 34)} ${f(ey(y - 50))} L ${f(cx - 34)} ${f(ey(y + 50))} Z" fill="#fff"/>`;
    o += `<path d="M ${f(cx - 22)} ${f(ey(y + 54))} L ${f(cx + 22)} ${f(ey(y + 54))} L ${f(cx + 24)} ${f(ey(y - 54))} L ${f(cx - 24)} ${f(ey(y - 54))} Z" fill="none" ${W(th * 0.7)}/><circle cx="${f(cx)}" cy="${f(ey(y))}" r="12" fill="#fff"/>`;
    [-1, 1].forEach((m) => {
      const ax = cx + m * sp;
      o += `<path fill="none" d="M ${f(cx + m * 12)} ${f(ey(y))} C ${f(cx + m * 60)} ${f(ey(y - 10))} ${f(cx + m * 80)} ${f(ey(y - 90))} ${f(cx + m * 110)} ${f(ey(y - 80))} C ${f(ax - m * 10)} ${f(ey(y - 70))} ${f(ax)} ${f(ey(y - 30))} ${f(ax)} ${f(ey(y + 40))}"/>`;
      o += `<path fill="none" ${W(th * 0.8)} d="M ${f(cx + m * 70)} ${f(ey(y - 40))} C ${f(cx + m * 90)} ${f(ey(y + 20))} ${f(cx + m * 70)} ${f(ey(y + 70))} ${f(cx + m * 50)} ${f(ey(y + 90))} c ${f(-m * 14)} ${f(-8)} ${f(-m * 4)} ${f(-24)} ${f(m * 8)} ${f(-14)}"/>`;
      o += `<circle cx="${f(cx + m * 75)}" cy="${f(ey(y + 95))}" r="9" fill="#fff" ${W(th * 0.7)}/><ellipse cx="${f(ax)}" cy="${f(ey(y + 62))}" rx="30" ry="20" fill="#fff"/>`;
      o += R(ax - 22, y + 82, ax + 22, y + 96, 'fill="#fff"');
      o += `<path d="M ${f(ax - 70)} ${f(ey(y + 96))} L ${f(ax + 70)} ${f(ey(y + 96))} L ${f(ax + 50)} ${f(ey(y + 206))} L ${f(ax - 50)} ${f(ey(y + 206))} Z" fill="#fff"/><g ${W(th * 0.6)}>${Ln(ax - 68, y + 108, ax + 68, y + 108)}${Ln(ax - 52, y + 194, ax + 52, y + 194)}</g>`;
    });
    return o;
  }

  // ── cupboards: two doors a bay, each a moulded frame round a raised field; the counter with its moulded edge over all ──
  const doorY = [B.plinth + 20, B.h - 20];
  const doorsX = [xBook, xPanel, xZone].flatMap(([a, b], i) => { const a2 = a + (i ? PL.ped : 0) + 20, b2 = b - (i < 2 ? PL.ped : 0) - 20, m = (a2 + b2) / 2; return [[a2, m - 4, 1], [m + 4, b2, -1]]; });
  function door(x0, x1, y0, y1, th, hs) {
    const q = M.door, i = q.inset;
    let o = R(x0, y0, x1, y1) + framed(x0 + i, y0 + i, x1 - i, y1 - i, ogL(24), 24, th);
    o += `<g ${W(th)}>${R(x0 + q.field[0], y0 + q.field[0], x1 - q.field[0], y1 - q.field[0])}${R(x0 + q.field[1], y0 + q.field[1], x1 - q.field[1], y1 - q.field[1])}</g>`;
    const k = q.field; [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].forEach(([a, b, sx, sy]) => (o += Ln(a + sx * k[0], b + sy * k[0], a + sx * k[1], b + sy * k[1], W(th * 0.7))));
    const hx = hs > 0 ? x1 - 19 : x0 + 19, hy = y1 - 130;
    return o + `<circle cx="${f(hx)}" cy="${f(ey(hy))}" r="7" ${W(th)}/><path ${W(th)} d="M ${f(hx - 9)} ${f(ey(hy) + 4)} Q ${f(hx)} ${f(ey(hy) + 22)} ${f(hx + 9)} ${f(ey(hy) + 4)}"/>`;
  }
  function baseBand(th) {
    let o = "";
    [xBook, xPanel, xZone].forEach(([a, b]) => {
      o += R(a, 0, b, B.h) + Ln(a, B.plinth, b, B.plinth, W(th * 1.4)) + R(a, B.h, b, yTop) + `<g ${W(th * 0.8)}>${M.counterLines.map((d) => Ln(a, B.h + d, b, B.h + d)).join("")}</g>`;
    });
    doorsX.forEach(([a, b, h]) => (o += door(a, b, doorY[0], doorY[1], th, h)));
    return o;
  }

  // ── the crown, full width: every member, its dentils, and its breaks forward over the pilasters with mitred returns ──
  function entablature(x0, x1, th) {
    let o = R(x0, yEnt, x1, K.H, 'fill="#fff"') + `<g ${W(th)}>${M.crownLines.slice(1, -1).map((h) => Ln(x0, yEnt + h, x1, yEnt + h)).join("")}${Ln(x0, yEnt + 222, x1, yEnt + 222, W(th * 0.5))}${Ln(x0, yEnt + 268, x1, yEnt + 268, W(th * 0.5))}</g>`;
    const dent = (pl) => dentils.filter((q) => q.plane === pl).map((q) => `<rect ${W(th * 0.8)} x="${f(q.x)}" y="${f(ey(yEnt + 204))}" width="${E.dW}" height="${E.dH}"/>`).join("");
    o += dent(PL.d);
    brk.forEach(([a, b]) => (o += member(a, b, yEnt, M.crown, M.crownLines.slice(1, -1), th) + `<g ${W(th * 0.5)}>${Ln(a - 47, yEnt + 222, b + 47, yEnt + 222)}${Ln(a - 98, yEnt + 268, b + 98, yEnt + 268)}</g>`));
    return o + dent(dF);
  }

  function books(x0, x1, y0, y1, th) {
    if (window.SW2_NOBOOKS) return "";                                   // the big-print pages: nothing behind the figures
    let o = "", x = x0 + 20;
    while (x < x1 - 40) { const bw = 22 + ((x * 7) % 18), bh = Math.min(250, y1 - y0 - 30) - ((x * 13) % 50); o += R(x, y0, x + bw, y0 + bh, `${W(th * 0.6)}`); x += bw + 2; }
    return o;
  }
  // the moulded band panel over the bookcase and the centre, and the rail under it
  const bandBox = ([a, b]) => [a + 60, yBand + 45, b - 60, yEnt - 45];
  function bandPanel(bay, th) {
    const [x0, y0, x1, y1] = bandBox(bay), q = M.band;
    let o = R(bay[0], yOpen, bay[1], yBand) + framed(x0, y0, x1, y1, [...ogL(32), q.field[0]], 32, th) + R(x0 + q.field[1], y0 + q.field[1], x1 - q.field[1], y1 - q.field[1]);
    return o;
  }
  const dashN = (list, y, th) => list.map(([a, b]) => R(a, y, b, y + N.depth, `${W(th * 0.8)} stroke-dasharray="${f(th * 6)} ${f(th * 4)}"`)).join("");
  function bookcase(th) {
    const [x0, x1] = xBook, [xi0, xi1] = xSh;
    let o = R(x0, yTop, x1, yEnt) + R(xi0, yTop, xi1, yOpen);
    BK.shelves.forEach((y) => { o += R(xi0, y - BK.st, xi1, y, W(th)) + Ln(xi0 + 20, y - BK.st - 4, xi1 - 20, y - BK.st - 4, `${W(th * 0.6)} stroke-dasharray="14 8"`); });   // each shelf, the strip light under it
    [yTop, ...BK.shelves].forEach((y, i) => (o += books(xi0, xi1, y, i < BK.shelves.length ? BK.shelves[i] - BK.st : yOpen, th)));
    return o + bandPanel(xBook, th) + dashN(nB, yOpen, th);
  }

  // the egg-and-dart and the pearls round the painting's frame: their places, shared with the details and the model
  const ring = (at, pitch, corner) => {
    const a0 = fa0 + at, a1 = fa1 - at, b0 = fb0 + at, b1 = fb1 - at, out = [];
    const side = (p, q, dir) => { const L = Math.hypot(q[0] - p[0], q[1] - p[1]) - 2 * corner, n = Math.round(L / pitch), u = [(q[0] - p[0]) / (L + 2 * corner), (q[1] - p[1]) / (L + 2 * corner)];
      for (let i = 0; i < n; i++) out.push({ c: [p[0] + u[0] * (corner + (L * (i + 0.5)) / n), p[1] + u[1] * (corner + (L * (i + 0.5)) / n)], dir, pitch: L / n, last: i === n - 1 }); };
    side([a0, b0], [a1, b0], "h"); side([a1, b0], [a1, b1], "v"); side([a1, b1], [a0, b1], "h"); side([a0, b1], [a0, b0], "v");
    return { items: out, corners: [[a0, b0], [a1, b0], [a1, b1], [a0, b1]] };
  };
  const eggs = ring(M.egg.at, M.egg.pitch, 14), pearls = ring(M.pearl.at, M.pearl.pitch, 6);

  // ── centre bay: unchanged — panel at the wall plane, plain skirting, the carved frame, the painting ──
  function centrePanel(th) {
    const [x0, x1] = xPanel;
    let o = R(x0, yTop, x1, yEnt, W(th)) + bandPanel(xPanel, th);
    o += R(x0, yTop, x1, yTop + C.skirt) + Ln(x0, yTop + C.skirt - 8, x1, yTop + C.skirt - 8, W(th));
    o += framed(fa0, fb0, fa1, fb1, M.frameLines.slice(1), 70, th * 0.8);
    const g = M.egg;
    eggs.items.forEach(({ c, dir }) => (o += `<ellipse cx="${f(c[0])}" cy="${f(ey(c[1]))}" rx="${dir === "h" ? g.a : g.b}" ry="${dir === "h" ? g.b : g.a}" ${W(th * 0.5)}/>`));
    eggs.corners.forEach(([x, y]) => (o += `<circle cx="${f(x)}" cy="${f(ey(y))}" r="${g.rosette}" ${W(th * 0.6)}/>`));
    [...pearls.items.map((q) => q.c), ...pearls.corners].forEach((c) => (o += `<circle cx="${f(c[0])}" cy="${f(ey(c[1]))}" r="${M.pearl.d / 2}" ${W(th * 0.5)}/>`));
    const gw = C.gilt, px0 = pcx - pw / 2, px1 = pcx + pw / 2, py0 = pcy - ph / 2, py1 = pcy + ph / 2;
    o += R(px0, py0, px1, py1, 'fill="#fff"') + `<g ${W(th * 0.8)}>${R(px0 + 14, py0 + 14, px1 - 14, py1 - 14)}${R(px0 + gw, py0 + gw, px1 - gw, py1 - gw)}</g>`;
    o += `<g ${W(th * 0.5)} fill="none"><path d="M ${f(px0 + gw)} ${f(ey(py0 + ph * 0.42))} C ${f(px0 + 250)} ${f(ey(py0 + ph * 0.55))} ${f(px0 + 420)} ${f(ey(py0 + ph * 0.38))} ${f(px1 - gw)} ${f(ey(py0 + ph * 0.47))}"/><path d="M ${f(px0 + 120)} ${f(ey(py0 + ph * 0.42))} L ${f(px0 + 160)} ${f(ey(py0 + ph * 0.66))} L ${f(px0 + 200)} ${f(ey(py0 + ph * 0.44))}"/><path d="M ${f(px1 - 220)} ${f(ey(py0 + ph * 0.45))} C ${f(px1 - 200)} ${f(ey(py0 + ph * 0.7))} ${f(px1 - 140)} ${f(ey(py0 + ph * 0.7))} ${f(px1 - 120)} ${f(ey(py0 + ph * 0.46))}"/></g>`;
    return o + R(pcx - 230, py1 + 70, pcx + 230, py1 + 92, 'fill="#fff"') + Ln(pcx, py1 + 70, pcx, py1 + 30, W(th));
  }

  // ── window bay: the square opening, its architrave down the left and across the top; the casements behind ──
  function windowZone(th) {
    const [z0, z1] = xZone, [w0, w1] = xWin, ar = WN.arch;
    let o = R(z0, yTop, z1, yEnt) + R(w0, yTop, w1, yWin) + Ln(w0, WN.sill, w1, WN.sill);
    // the architrave: an L, mitred at its corner; it dies into the side wall on the right
    const el = (k) => P([[w0 - ar + k, yTop], [w0 - ar + k, yWin + ar - k], [w1, yWin + ar - k]], k ? W(th) : "");
    o += el(0) + M.archLines.map(el).join("") + Ln(w0 - ar, yWin + ar, w0, yWin, W(th));
    const mid = (w0 + w1) / 2, hgt = WN.head - WN.sill - 2 * WN.rail, r = WN.rail;
    [[w0 + r, mid - 5], [mid + 5, w1 - r]].forEach(([a, b]) => {
      o += `<g ${W(th)}>${Ln(a, WN.sill + r, a, yWin)}${Ln(b, WN.sill + r, b, yWin)}${Ln(a, WN.sill + r, b, WN.sill + r)}`;
      for (let k = 1; k < 3; k++) { const y = WN.sill + r + (hgt * k) / 3; o += Ln(a, y - 9, b, y - 9) + Ln(a, y + 9, b, y + 9); }
      const c = (a + b) / 2; o += Ln(c - 9, WN.sill + r, c - 9, yWin) + Ln(c + 9, WN.sill + r, c + 9, yWin) + "</g>";
    });
    return o + dashN(nW, yWin, th);
  }

  function elevation(th) {
    return baseBand(th) + bookcase(th) + centrePanel(th) + windowZone(th) + pilaster(xP1[0], th) + pilaster(xP2[0], th) +
      entablature(0, K.W, th) + lamp((xP1[0] + xP1[1]) / 2, th) + lamp((xP2[0] + xP2[1]) / 2, th) +
      `<line x1="-150" y1="${ey(0)}" x2="${K.W + 150}" y2="${ey(0)}" stroke-width="${f(th * 5)}"/><line x1="-150" y1="${ey(K.H)}" x2="${K.W + 150}" y2="${ey(K.H)}" stroke-width="${f(th * 3)}" stroke-dasharray="40 20"/>`;
  }

  // the shaft's section in plan: nine half-round flutes in its face. y = depth
  const shaftPts = (a, deep = PL.d) => { const pitch = (PL.w - 30) / PL.flutes, o = [[a, deep], [a, dF]];
    for (let i = 0; i < PL.flutes; i++) { const xc = a + 15 + pitch * (i + 0.5); o.push(...arcP(xc, dF, PL.fw / 2, 180, 360, 12)); }
    return [...o, [a + PL.w, dF], [a + PL.w, deep]]; };

  // ── PLAN, cut at 1200; y = depth from the wall face, into the room ──
  function plan(th, dash) {
    const hatch = `fill="url(#hatchW2)" stroke="none"`, dsh = `stroke-dasharray="${dash}" ${W(th)}`;
    let o = `<rect x="-150" y="${-WN.wall}" width="${K.W + 300}" height="${WN.wall}" ${hatch}/><rect x="${K.W}" y="0" width="150" height="420" ${hatch}/>`;
    o += `<rect x="${xWin[0]}" y="${-WN.wall}" width="${WN.w}" height="${WN.wall}" fill="#fff" stroke="none"/>`;
    o += `<path d="M -150 0 L ${xWin[0]} 0 L ${xWin[0]} ${-WN.wall} M -150 ${-WN.wall} L ${xWin[0]} ${-WN.wall} M ${K.W} 420 L ${K.W} ${-WN.wall}" stroke-width="${f(th * 3)}" fill="none"/>`;
    o += `<rect x="${xWin[0]}" y="${WN.glass - 35}" width="${WN.w}" height="${WN.frameD}" ${W(th * 1.2)}/><line x1="${xWin[0]}" y1="${WN.glass}" x2="${K.W}" y2="${WN.glass}" ${W(th)}/><line x1="${winC}" y1="${WN.glass - 35}" x2="${winC}" y2="${WN.glass + 35}" ${W(th)}/>`;
    o += `<rect x="0" y="0" width="${K.W}" height="${ctrF}" ${dsh}/>`;                              // the counter below
    o += `<rect x="0" y="0" width="${BK.w}" height="${BK.d}" fill="#fff"/><rect x="0" y="0" width="${BK.w}" height="${BK.back}" ${hatch}/>`;
    o += `<rect x="0" y="${BK.back}" width="${BK.stile}" height="${BK.d - BK.back}" ${hatch}/><rect x="${BK.w - BK.stile}" y="${BK.back}" width="${BK.stile}" height="${BK.d - BK.back}" ${hatch}/>`;
    o += `<rect x="${BK.stile}" y="${BK.back}" width="${BK.w - 2 * BK.stile}" height="${BK.d - BK.back - 6}" ${W(th * 0.7)}/>`;
    const over = (list, yc) => list.map(([a, b]) => `<rect x="${f(a)}" y="${f(yc - N.wid / 2)}" width="${f(b - a)}" height="${N.wid}" ${dsh}/><circle cx="${f((a + b) / 2)}" cy="${yc}" r="${N.light / 2}" ${W(th * 0.7)}/>`).join("");
    o += over(nB, N.cB) + over(nW, N.cW);                                                           // the niches overhead, a light in each
    [xP1, xP2].forEach(([a, b]) => {
      o += `<rect x="${a}" y="0" width="${PL.w}" height="${PL.d}" ${hatch}/><rect x="${a}" y="0" width="${PL.w}" height="${PL.d}" fill="none"/>`;
      o += `<rect x="${a - PL.ped - PL.ctr}" y="0" width="${PL.w + 2 * PL.ped + 2 * PL.ctr}" height="${pedC}" ${dsh}/>`;
      o += `<path d="M ${shaftPts(a).map(([x, y]) => `${f(x)} ${f(y)}`).join(" L ")}" fill="#fff"/>`;
    });
    o += `<rect x="${xPanel[0]}" y="7" width="${PNW}" height="18" ${hatch}/><rect x="${xPanel[0]}" y="0" width="${PNW}" height="${C.back}" fill="none" ${W(th)}/>`;
    [[fa0, 1], [fa1, -1]].forEach(([x, s]) => (o += `<path d="M ${M.frame.map(([w, d]) => `${f(x + s * w)} ${f(C.back + d)}`).join(" L ")} Z" fill="url(#hatchW2)" ${W(th)}/>`));
    o += `<rect x="${f(pcx - pw / 2)}" y="${C.back + 8}" width="${pw}" height="40" fill="#fff" ${W(th)}/>`;
    [-1, 1].forEach((s) => (o += `<circle cx="${f(pcx + s * K.spots.dx)}" cy="${K.spots.d}" r="26" ${dsh}/>`));   // the two spots over the painting
    o += `<rect x="${xZone[0]}" y="0" width="${WN.arch}" height="${WN.set}" ${hatch}/><rect x="${xZone[0]}" y="0" width="${WN.arch}" height="${WN.set}" fill="none"/>`;
    o += `<path d="M ${M.arch.map(([w, d]) => `${f(xZone[0] + w)} ${f(WN.set + d)}`).join(" L ")} Z" fill="url(#hatchW2)" ${W(th)}/>`;
    o += `<path d="M ${xWin[0]} ${WN.set} L ${xWin[0]} ${WN.glass + 35}" ${W(th * 1.2)}/>`;
    o += `<rect x="${K.W - 12}" y="${WN.glass + 35}" width="12" height="${WN.set - WN.glass - 35}" ${hatch}/><rect x="${K.W - 12}" y="${WN.glass + 35}" width="12" height="${WN.set - WN.glass - 35}" fill="none" ${W(th)}/>`;
    const CU = K.curtain;
    o += `<line x1="${xWin[0]}" y1="${CU.sheerS}" x2="${K.W}" y2="${CU.sheerS}" stroke-dasharray="${dash}" ${W(th * 1.2)}/><line x1="${xWin[0]}" y1="${CU.velS}" x2="${K.W}" y2="${CU.velS}" stroke-dasharray="${dash}" ${W(th * 2)}/>`;
    // the crown above, its breaks forward over the pilasters
    const c = BK.d + E.proj, cf = dF + E.proj, pr = E.proj;
    return o + `<path d="M 0 ${c} ${brk.map(([a, b]) => `L ${a - pr} ${c} L ${a - pr} ${cf} L ${b + pr} ${cf} L ${b + pr} ${c}`).join(" ")} L ${K.W} ${c}" fill="none" ${dsh}/>`;
  }

  // ═════════════ SHEETS ═════════════
  const defs = `<defs><pattern id="hatchW" patternUnits="userSpaceOnUse" width="40" height="40" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="40" stroke="#888" stroke-width="4"/></pattern><pattern id="hatchW2" patternUnits="userSpaceOnUse" width="22" height="22" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="22" stroke="#777" stroke-width="2.4"/></pattern>${[0.5, 1, 2, 5].map((k) => `<pattern id="hs${k * 10}" patternUnits="userSpaceOnUse" width="${1.5 * k}" height="${1.5 * k}" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="${1.5 * k}" stroke="#777" stroke-width="${0.2 * k}"/></pattern>`).join("")}</defs>`;
  const hs = (k) => `fill="url(#hs${k * 10})"`;                       // a section's hatch, the same on paper at any scale
  const mono = (svg) => svg.replace(/#8a3a22/g, "#1b1b1b");
  const revN = K.rev.split(" ")[0];

  (function ga() {
    const key = "studywall-flat", dwg = "AST-DR-041"; window.DK.begin(key);
    let s = frame() + defs;
    const sc = 20, vE = view(64, 32, sc, "Study wall elevation"), tE = vE.w(0.09);
    s += heading(18, 17, "ELEVATION — STUDY WALL", `SCALE 1:${sc} · SEEN FROM THE ROOM · CURTAINS NOT DRAWN`, 150);
    s += vE.g(elevation(tE), 0.25);
    const yb = vE.Y(ey(0));
    s += chainH([0, xBook[1], xP1[1], xPanel[1], xP2[1], K.W].map(vE.X), yb + 5, [BK.w, PL.w, PNW, PL.w, xZone[1] - xZone[0]], { from: yb + 1, size: 1.25 });
    s += chainH([vE.X(0), vE.X(K.W)], yb + 11, [`${K.W} WALL (14 FT 11 IN)`], { from: yb + 1, size: 1.35 });
    s += chainV([0, B.h, yTop, yOpen, yEnt, K.H].map((y) => vE.Y(ey(y))), vE.X(0) - 4, [B.h, B.top, yOpen - yTop, yEnt - yOpen, entH], { from: vE.X(0) - 1, size: 1.1 });
    s += chainV([0, WN.sill, yWin, yEnt, K.H].map((y) => vE.Y(ey(y))), vE.X(K.W) + 6, [WN.sill, `${yWin - WN.sill} GLASS SEEN`, yEnt - yWin, entH], { from: vE.X(K.W) + 1, size: 1.1 });
    s += chainV([vE.Y(ey(0)), vE.Y(ey(K.H))], vE.X(K.W) + 14, [`${K.H} CEILING (9 FT 1 IN)`], { from: vE.X(K.W) + 1, size: 1.25 });
    const EL = labels(54, "left", 30, 166), ER = labels(vE.X(K.W) + 26, "right", 30, 166);
    ER.add(vE.X(xPanel[0] + 620), vE.Y(ey(yEnt + 196)), "DENTIL CROWN, FULL WIDTH", "BREAKS FORWARD OVER EACH PILASTER — SHEET 052");
    ER.add(vE.X(xP2[1] + 10), vE.Y(ey(yCap + 88)), "MOULDED CAPITAL", "ASTRAGAL, OVOLO, ABACUS");
    ER.add(vE.X(nW[1][1] - 30), vE.Y(ey(yWin + 45)), "THREE DEEP NICHES IN ITS FLAT UNDERSIDE", "DASHED · A FOCUS LIGHT IN EACH — SHEET 043");
    ER.add(vE.X(xWin[0] + 700), vE.Y(ey(yWin - 4)), "SQUARE WINDOW HEAD, NO ARCH", "LEVEL WITH THE BOTTOM OF ITS 2 IN TOP RAIL: ONLY GLASS SHOWS");
    ER.add(vE.X(xWin[0] - 30), vE.Y(ey(1900)), "STEPPED ARCHITRAVE", "LEFT SIDE AND ACROSS THE TOP");
    ER.add(vE.X((xP2[0] + xP2[1]) / 2 + K.lamp.span), vE.Y(ey(K.lamp.y + 150)), "WALL LAMP ×2", "BRASS TWIN-ARM — OWNER'S PHOTO");
    ER.add(vE.X(xP2[0] + 60), vE.Y(ey(1000)), "FLUTED PILASTER ×2", "STANDS 11⅝ IN PROUD OF THE PANEL");
    ER.add(vE.X(xZone[1] - 250), vE.Y(ey(B.h + 20)), "S-CURVE MOULDING ABOVE THE CUPBOARDS", "EDGE TO EDGE, WRAPS BOTH PEDESTALS — SHEET 043");
    ER.add(vE.X(xZone[1] - 300), vE.Y(ey(350)), "CUPBOARDS UNDER ALL THREE BAYS", "MOULDED FRAME, RAISED FIELD");
    EL.add(vE.X(500), vE.Y(ey((yBand + yEnt) / 2)), "BAND PANEL", "OVER THE BOOKCASE AND THE CENTRE");
    EL.add(vE.X(nB[0][0] + 60), vE.Y(ey(yOpen + 45)), "THREE DEEP NICHES", "DASHED · A FOCUS LIGHT IN EACH");
    EL.add(vE.X(200), vE.Y(ey(yOpen)), "SQUARE HEAD, NO ARCH", "LEVEL WITH THE CENTRE BAY");
    EL.add(vE.X(300), vE.Y(ey(1300)), "FIVE EQUAL SPACES, 10 1/16 IN", "BOARDS 24 · A STRIP LIGHT UNDER EACH");
    EL.add(vE.X(fa0 + 52), vE.Y(ey(fb0 + 480)), "CARVED FRAME: EGG-AND-DART", "PEARLS JUST INSIDE IT — SHEET 052");
    EL.add(vE.X(pcx - 300), vE.Y(ey(pcy - 120)), "OIL LANDSCAPE, GILT FRAME", "STAND-IN — THE OWNER CHOOSES");
    EL.add(vE.X(xPanel[0] + 300), vE.Y(ey(yTop + 60)), "PLAIN SKIRTING", "A 9 IN SHELF ON THE COUNTER");
    s += EL.draw() + ER.draw();
    // plan
    const scP = 20, vP = view(64, 210, scP, "Study wall plan"), tP = vP.w(0.09);
    s += heading(18, 186, "PLAN", `CUT AT 1200 · SCALE 1:${scP} · WALL AT THE TOP · OVERHEAD AND BELOW DASHED`, 150);
    s += vP.g(plan(tP, `${vP.w(0.9)} ${vP.w(0.6)}`), 0.25);
    [[(xSh[0] + xSh[1]) / 2, "A"], [pcx, "B"], [winC, "C"]].forEach(([x, l]) => {
      const X = vP.X(x), y0 = vP.Y(-WN.wall) - 3, y1 = vP.Y(dF + E.proj) + 3;
      s += `<line x1="${X}" y1="${f(y0)}" x2="${X}" y2="${f(y1)}" stroke="${INK}" stroke-width="0.3" stroke-dasharray="3 1 0.6 1"/>`;
      [y0, y1].forEach((y) => (s += `<path d="M ${X} ${f(y)} l 4 0 m -1.2 -1 l 1.2 1 l -1.2 1" stroke="${INK}" stroke-width="0.35" fill="none"/>` + text(X + 5, y + 0.9, l, { size: 2.4, weight: 700 })));
    });
    s += chainV([vP.Y(0), vP.Y(C.back), vP.Y(BK.d), vP.Y(dF)], vP.X(-150) - 3, [C.back, BK.d - C.back, PL.proj], { from: vP.X(0) - 1, size: 1.1 });
    const PLb = labels(vP.X(K.W) + 16, "right", 194, 236);
    PLb.add(vP.X(xZone[0] + 500), vP.Y(K.curtain.velS), "CURTAIN TRACKS LET INTO THE UNDERSIDE", "NO RODS");
    PLb.add(vP.X(nW[2][1] - 40), vP.Y(N.cW + 60), "NICHES OVERHEAD", "A LIGHT IN THE MIDDLE OF EACH");
    PLb.add(vP.X(pcx + K.spots.dx), vP.Y(K.spots.d + 20), "TWO SPOTS OVER THE PAINTING", "");
    PLb.add(vP.X(K.W - 400), vP.Y(BK.d + E.proj), "THE CROWN OVERHEAD", "");
    s += PLb.draw();
    s += heading(18, 248, "NOTES", `REVISION ${revN}`, 120);
    ["Owner, 14 Dec: no arches. The bookcase and the window have square heads again; the middle is unchanged.",
     "The three deep niches stay, a focus light in each, now in a flat underside. The margins are the same in both bays, so the",
     "window's niches are 1 ft 1 in long and the bookcase's 1 ft 3 in. The window's underside sits level with the bottom of its 2 in top rail.",
     "The moulding above the cupboards is one big S-curve, 3½ in tall (the owner's pick, 14 Dec);",
     "it runs edge to edge and wraps both pedestals. Full size on AST-DR-043; the other mouldings on AST-DR-052.",
     "Sections: AST-DR-044. Curtains hang inside the window opening on hidden tracks; they are not drawn."]
      .forEach((n, i) => (s += text(18, 258 + i * 4.3, n, { size: 1.6 })));
    s += titleBlock({ title: "STUDY WALL", sub: "Elevation · Plan · no arches", date: K.date, rev: K.rev, dwg, scale: "1:20 @ A3" });
    window.DRAWINGS[key] = { title: `Study wall · ${dwg}`, svg: mono(sheet(s)), params: SW2 };
  })();

  // ═════════════ SECTIONS — all looking along the wall to the right; wall on the left, the room to the right ═════════════
  const hatchCut = `fill="url(#hatchW2)"`, hatchWall = `fill="url(#hatchW)"`;
  // the crown cut through a dentil, from the face `fx` back to the wall
  function crownSection(fx, th) {
    const i = M.crown.findIndex(([d, h]) => d === 30 && h === 207), q = M.crown.map(([d, h]) => [fx + d, yEnt + h]);
    const dent = [[fx + 30, yEnt + 188], [fx + 42, yEnt + 188], [fx + 42, yEnt + 204], [fx + 30, yEnt + 204]];
    const pts = [...q.slice(0, i), ...dent, ...q.slice(i, -1), [0, K.H], [0, yEnt]];
    return P(pts, hatchCut, true) + P(pts, `fill="none" ${W(th * 1.6)}`, true) + Ln(fx + 30, yEnt + 185, fx + 30, yEnt + 207, W(th * 0.6));
  }
  function counterSection(x0, face, th) {
    const slab = yTop - 40, back = B.d - B.door;                        // a 40 counter; the taller edge is a moulding planted on its front
    return P([[x0, slab], [back, slab], [back, B.h], ...M.counter.map(([d, h]) => [face + d, B.h + h]), [x0, yTop]], `${hatchCut} ${W(th * 1.4)}`, true);
  }
  function baseSection(th) {
    let o = R(18, 0, B.d - B.plinthBack, B.plinth, `${hatchCut} ${W(th)}`) + R(0, B.plinth, B.d, B.plinth + 18, `${hatchCut} ${W(th)}`);
    o += R(0, B.plinth + 18, 9, B.h, `${hatchCut} ${W(th)}`) + R(18, 360, B.d - B.door - 6, 378, `${hatchCut} ${W(th)}`);
    // the door, its moulding and raised field in profile top and bottom
    const q = M.door, [y0, y1] = doorY, half = (yo, s) => [...q.pts.map(([w, p]) => [B.d + p, yo + s * (q.inset + w)]), [B.d, yo + s * q.field[0]], [B.d + q.field[2], yo + s * q.field[1]]];
    o += P([[B.d - B.door, y0], [B.d, y0], ...half(y0, 1), ...half(y1, -1).reverse(), [B.d, y1], [B.d - B.door, y1]], `${hatchCut} ${W(th * 1.2)}`, true);
    return o + counterSection(0, ctrF, th);
  }
  function pilasterBeyond(th, from) {
    const t = th * 0.6, prof = (pr, y0, base) => P(pr.map(([d, h]) => [base + d, y0 + h]), `fill="none" ${W(t)}`);
    let o = R(from, 0, PL.pedF, B.h, W(t)) + prof(M.plinth, 0, PL.pedF) + P([[from, B.h], ...M.counter.map(([d, h]) => [pedC + d, B.h + h]), [from, yTop]], `fill="#fff" ${W(t)}`, true);
    o += R(from, yTop, dF, yCap, W(t)) + prof(M.base, yTop, dF) + prof(M.cap, yCap, dF) + Ln(dF - PL.fw / 2, yTop + PL.f0, dF - PL.fw / 2, yCap - PL.f1, `${W(t)} stroke-dasharray="20 12"`);
    return o + prof(M.crown.slice(0, -1), yEnt, dF);                                                 // the crown's break forward, beyond
  }
  const floorCeil = (xr) => `<line x1="-330" y1="${ey(0)}" x2="${xr}" y2="${ey(0)}" stroke-width="12"/><line x1="-330" y1="${ey(K.H)}" x2="${xr}" y2="${ey(K.H)}" stroke-width="8"/>`;
  // a flat head cut through the middle niche, with the niche's ply box and its light
  function headCut(x0, x1, y, yt, yc, th) {
    const n0 = yc - N.wid / 2, n1 = yc + N.wid / 2, p = N.ply, pts = [[x0, y], [n0, y], [n0, y + N.depth], [n1, y + N.depth], [n1, y], [x1, y]];
    let o = P([...pts, [x1, yt], [x0, yt]], `${hatchCut} ${W(th * 1.4)}`, true);
    o += P([[n0 - p, y], [n0 - p, y + N.depth + p], [n1 + p, y + N.depth + p], [n1 + p, y]], `fill="none" ${W(th * 0.6)}`);
    return o + R(yc - 20, y + N.depth + 2, yc + 20, y + N.depth + 50, `fill="#fff" ${W(th * 0.8)}`) + R(yc - N.light / 2, y + N.depth - 3, yc + N.light / 2, y + N.depth, `fill="#000" ${W(th * 0.5)}`);
  }
  const bandProfile = (th) => { const q = M.band, y0 = yBand + 45, y1 = yEnt - 45, half = (yo, s) => [...q.pts.map(([w, p]) => [BK.d + p, yo + s * w]), [BK.d, yo + s * q.field[0]], [BK.d + q.field[2], yo + s * q.field[1]]];
    return P([...half(y0, 1), ...half(y1, -1).reverse()], `${hatchCut} ${W(th * 1.1)}`, true); };
  const railProfile = (th) => R(BK.d, yOpen, BK.d + M.rail.p, yBand, `${hatchCut} ${W(th)}`);

  function secA(th) {
    let o = R(-230, 0, 0, K.H, `${hatchWall} ${W(th * 1.6)}`) + pilasterBeyond(th, 0) + baseSection(th);
    o += R(0, yTop, BK.back, yOpen, `${hatchCut} ${W(th)}`);
    BK.shelves.forEach((y) => (o += R(BK.back, y - BK.st, BK.d - 2, y, `${hatchCut} ${W(th * 1.2)}`) + R(BK.d - 54, y - BK.st, BK.d - 38, y - BK.st + 6, `fill="#fff" ${W(th * 0.7)}`)));
    [yTop, ...BK.shelves].forEach((y, i) => { const h = i === BK.shelves.length ? 230 : (BK.shelves[i] - BK.st - y) * 0.8; o += R(BK.back + 6, y, BK.back + 211, y + h, `fill="#fff" ${W(th * 0.6)}`); });
    o += Ln(BK.d, yTop, BK.d, yOpen, W(th * 0.6));
    // the flat head with its niche, the timber behind the band panel above it, the panel's moulding on the face
    o += headCut(0, BK.d, yOpen, yOpen + N.depth + 70, N.cB, th) + R(BK.d - 22, yOpen + N.depth + 70, BK.d, yEnt, `${hatchCut} ${W(th * 1.2)}`) + railProfile(th) + bandProfile(th);
    return o + crownSection(BK.d, th) + floorCeil(BK.d + 360);
  }
  function secB(th) {
    let o = R(-230, 0, 0, K.H, `${hatchWall} ${W(th * 1.6)}`) + pilasterBeyond(th, C.back) + baseSection(th);
    o += R(7, yTop, C.back, yEnt, `${hatchCut} ${W(th)}`);
    [900, 1450, 2000].forEach((y) => (o += R(0, y, 7, y + 45, `${W(th * 0.6)}`)));
    o += P(M.skirt.map(([d, h]) => [C.back + d, yTop + h]), `${hatchCut} ${W(th * 1.2)}`, true);
    const rail = (yo, s) => { const e = M.egg;
      return P(M.frame.map(([w, d]) => [C.back + d, yo + s * w]), `${hatchCut} ${W(th * 1.1)}`, true) +
        `<ellipse cx="${f(C.back + e.lift)}" cy="${f(ey(yo + s * e.at))}" rx="${e.h}" ry="${e.b}" fill="#fff" ${W(th * 0.7)}/><circle cx="${f(C.back + M.pearl.d / 2 - 1)}" cy="${f(ey(yo + s * M.pearl.at))}" r="${M.pearl.d / 2}" fill="#fff" ${W(th * 0.7)}/>`; };
    o += rail(fb0, 1) + rail(fb1, -1);
    const pf = (y0, y1) => R(C.back + 5, y0, C.back + 5 + C.gilt, y1, `${hatchCut} ${W(th * 1.1)}`), py0 = pcy - ph / 2, py1 = pcy + ph / 2;
    o += pf(py0, py0 + C.gilt) + pf(py1 - C.gilt, py1) + Ln(C.back + 35, py0 + C.gilt, C.back + 35, py1 - C.gilt, W(th * 0.8)) + R(C.back, py1 - 120, C.back + 5, py1 - 60, W(th));
    o += R(C.back, py1 + 60, C.back + 12, py1 + 100, W(th)) + Ln(C.back + 12, py1 + 80, C.back + 120, py1 + 80, W(th * 1.4)) + R(C.back + 100, py1 + 70, C.back + 180, py1 + 92, `fill="#fff" ${W(th)}`);
    o += R(C.back, yOpen, BK.d, yOpen + 18, `${hatchCut} ${W(th * 1.2)}`) + R(BK.d - 22, yOpen + 18, BK.d, yEnt, `${hatchCut} ${W(th * 1.2)}`) + railProfile(th) + bandProfile(th);
    o += R(K.spots.d - 20, yOpen + 1, K.spots.d + 20, yOpen + 55, `fill="#fff" ${W(th * 0.8)}`) + R(K.spots.d - 26, yOpen - 3, K.spots.d + 26, yOpen, `fill="#000" ${W(th * 0.5)}`);
    return o + crownSection(BK.d, th) + floorCeil(BK.d + 360);
  }
  function secC(th) {
    const fi = WN.glass + WN.frameD / 2, fo = WN.glass - WN.frameD / 2;
    let o = R(-230, 0, 0, WN.sill, `${hatchWall} ${W(th * 1.6)}`) + R(-230, WN.head, 0, K.H, `${hatchWall} ${W(th * 1.6)}`) + baseSection(th);
    o += R(fo, WN.sill, fi, WN.sill + WN.rail, `${hatchCut} ${W(th * 1.2)}`) + R(fo, yWin, fi, WN.head, `${hatchCut} ${W(th * 1.2)}`);
    o += R(fo + 10, WN.sill + WN.rail, fi - 10, yWin, W(th * 0.5)) + Ln(WN.glass, WN.sill + WN.rail, WN.glass, yWin, W(th * 1.4));
    o += R(fi, WN.sill - 16, 0, WN.sill, `${hatchCut} ${W(th)}`) + Ln(fi, WN.sill, fi, yWin, W(th * 0.6)) + Ln(WN.set, yTop, WN.set, yWin, W(th * 0.6));
    // the head: a lining under the brick, then solid to the face with the niche in it; the architrave on the face
    o += R(fi, yWin, 0, yWin + 18, `${hatchCut} ${W(th)}`) + R(fi, yWin + 18, 0, WN.head, `fill="none" ${W(th * 0.6)}`) + headCut(0, WN.set, yWin, yEnt, N.cW, th);
    o += P(M.arch.map(([w, d]) => [WN.set + d, yWin + WN.arch - w]), `${hatchCut} ${W(th * 1.2)}`, true);
    const CU = K.curtain;                                                                            // the two curtain tracks in the underside
    o += R(CU.sheerS - 8, yWin - 10, CU.sheerS + 8, yWin, `fill="#fff" ${W(th)}`) + R(CU.velS - 10, yWin, CU.velS + 10, yWin + 20, `fill="#fff" ${W(th)}`);
    return o + crownSection(WN.set, th) + floorCeil(WN.set + 400);
  }

  (function sections() {
    const key = "studywall-flat-sections", dwg = "AST-DR-044"; window.DK.begin(key);
    let s = frame() + defs;
    const sc = 15, top = 34, T = (v) => v.w(0.12), Y = (v, y) => v.Y(ey(y));
    const vA = view(52, top, sc, "Section A-A"), vB = view(178, top, sc, "Section B-B"), vC = view(306, top, sc, "Section C-C");
    s += heading(18, 17, "SECTION A–A", `THROUGH THE BOOKCASE · 1:${sc}`, 100) + heading(144, 17, "SECTION B–B", `THROUGH THE CENTRE BAY AND PAINTING · 1:${sc}`, 100) + heading(272, 17, "SECTION C–C", `THROUGH THE WINDOW · 1:${sc}`, 100);
    s += vA.g(secA(T(vA)), 0.25) + vB.g(secB(T(vB)), 0.25) + vC.g(secC(T(vC)), 0.25);
    s += chainV([0, B.h, yTop, yOpen, yOpen + N.depth, yEnt, K.H].map((y) => Y(vA, y)), vA.X(-230) - 3, [B.h, B.top, yOpen - yTop, N.depth, yEnt - yOpen - N.depth, entH], { from: vA.X(-230), size: 1.1 });
    s += chainH([vA.X(0), vA.X(BK.d), vA.X(BK.d + E.proj)], Y(vA, 0) + 5, [BK.d, E.proj], { from: Y(vA, 0) + 1, size: 1.1 });
    s += chainH([vA.X(N.cB - N.wid / 2), vA.X(N.cB + N.wid / 2)], Y(vA, yOpen) + 4, [`${N.wid} NICHE`], { from: Y(vA, yOpen) + 0.5, size: 1.05 });
    const LA = labels(vA.X(dF + E.proj) + 8, "right", 26, 214);
    LA.add(vA.X(BK.d + 60), Y(vA, K.H - 70), "DENTIL CROWN", "120 PROUD");
    LA.add(vA.X(BK.d + 12), Y(vA, yEnt - 60), "BAND PANEL'S MOULDING", "");
    LA.add(vA.X(N.cB), Y(vA, yOpen + N.depth - 30), "NICHE IN THE FLAT UNDERSIDE", `${Math.round(nB[0][1] - nB[0][0])} × ${N.wid}, ${N.depth} DEEP, A LIGHT IN IT`);
    LA.add(vA.X(dF - 10), Y(vA, 1560), "FLUTED PILASTER BEYOND", "");
    LA.add(vA.X(150), Y(vA, BK.shelves[1] - 12), "SPACES ALL EQUAL, 10 1/16 IN", "BOARDS 24, TWO 12 PLIES · A STRIP LIGHT IN EACH");
    LA.add(vA.X(ctrF - 4), Y(vA, B.h + 22), "COUNTER 40, ITS EDGE 90 TALL", "ONE BIG S-CURVE — SHEET 043");
    LA.add(vA.X(B.d + 8), Y(vA, doorY[0] + 60), "DOOR 22, MOULDED", "PLINTH SET BACK 30");
    s += LA.draw();
    s += chainV([0, B.h, yTop, yTop + C.skirt, fb0, fb1, yOpen, yEnt, K.H].map((y) => Y(vB, y)), vB.X(-230) - 3, [B.h, B.top, C.skirt, fb0 - yTop - C.skirt, fb1 - fb0, yOpen - fb1, yEnt - yOpen, entH], { from: vB.X(-230), size: 1.1 });
    s += chainH([vB.X(0), vB.X(ctrF)], Y(vB, 0) + 5, [ctrF], { from: Y(vB, 0) + 1, size: 1.1 });
    s += chainH([vB.X(C.back + C.frameP), vB.X(ctrF)], Y(vB, yTop) - 2.2, [`${ctrF - C.back - C.frameP} CLEAR`], { from: Y(vB, yTop), size: 1.0 });
    const LB = labels(vB.X(dF + E.proj) + 8, "right", 26, 214);
    LB.add(vB.X(BK.d - 9), Y(vB, yBand + 150), "HEADER AT THE CORNICE PLANE", "BAND PANEL ON ITS FACE");
    LB.add(vB.X(K.spots.d), Y(vB, yOpen + 20), "SPOT OVER THE PAINTING ×2", "");
    LB.add(vB.X(C.back + 12), Y(vB, fb1 - 22), "CARVED FRAME + PEARLS", "25 PROUD · SHEET 052");
    LB.add(vB.X(C.back + 140), Y(vB, pcy + ph / 2 + 81), "PICTURE LIGHT", "");
    LB.add(vB.X(C.back + 30), Y(vB, pcy + 200), "PAINTING, GILT FRAME 50", "ON A CLEAT");
    LB.add(vB.X(16), Y(vB, 1300), "PANEL 18 THICK, ON PACKERS", "25 OFF THE WALL");
    LB.add(vB.X(C.back + 8), Y(vB, yTop + 112), "PLAIN SKIRTING 120 × 20", "");
    s += LB.draw();
    const fi = WN.glass + WN.frameD / 2;
    s += chainV([0, WN.sill, yWin, yWin + N.depth, yEnt, K.H].map((y) => Y(vC, y)), vC.X(-230) - 3, [WN.sill, yWin - WN.sill, N.depth, yEnt - yWin - N.depth, entH], { from: vC.X(-230), size: 1.1 });
    s += chainH([vC.X(WN.glass), vC.X(fi), vC.X(0), vC.X(WN.set)], Y(vC, 0) + 5, ["", "", WN.set], { from: Y(vC, 0) + 1, size: 1.1 });
    s += chainH([vC.X(fi), vC.X(WN.set)], Y(vC, 0) + 10, [`${WN.set - fi} REVEAL`], { from: Y(vC, 0) + 1, size: 1.1 });
    const LC = labels(vC.X(WN.set + E.proj) + 10, "right", 26, 214);
    LC.add(vC.X(WN.set + 70), Y(vC, K.H - 70), "CROWN", "");
    LC.add(vC.X(N.cW), Y(vC, yWin + N.depth - 30), "NICHE IN THE FLAT UNDERSIDE", `${Math.round(nW[0][1] - nW[0][0])} × ${N.wid}, ${N.depth} DEEP, A LIGHT IN IT`);
    LC.add(vC.X(WN.set + 9), Y(vC, yWin + 30), "ARCHITRAVE", "");
    LC.add(vC.X(K.curtain.velS), Y(vC, yWin + 6), "CURTAIN TRACKS, HIDDEN", "VELVET LET IN, SHEER BY THE GLASS");
    LC.add(vC.X(fi - 20), Y(vC, yWin + 25), "THE WINDOW'S 2 IN TOP RAIL", "ABOVE THE UNDERSIDE, OUT OF SIGHT");
    LC.add(vC.X(WN.glass), Y(vC, 1400), "WINDOW, GLASS UNCHANGED", "");
    LC.add(vC.X(-40), Y(vC, WN.sill - 8), "REVEAL SILL, 2 IN ABOVE THE COUNTER", "");
    s += LC.draw();
    s += heading(18, 238, "NOTES", `REVISION ${revN}`, 120);
    ["All three cut looking along the wall to the right (cut lines on AST-DR-041's plan).",
     "The heads are flat: the niches are ply boxes let up into them, 90 deep, lined in the same veneer, a 3000 K focus light in each.",
     "The window's underside is level with the bottom of its top rail, so from the room only glass shows. Niches sit in front of the brick lintel.",
     "Centre: unchanged — panel at the wall plane, header at the cornice plane, a 9 in shelf on the counter."]
      .forEach((n, i) => (s += text(18, 248 + i * 4.3, n, { size: 1.6 })));
    s += titleBlock({ title: "STUDY WALL — SECTIONS", sub: "A–A bookcase · B–B centre · C–C window", date: K.date, rev: K.rev, dwg, scale: "1:15 @ A3" });
    window.DRAWINGS[key] = { title: `Study wall — sections · ${dwg}`, svg: mono(sheet(s)), params: SW2 };
  })();

  // the moulding sheets are dimensioned to the sixteenth of an inch (the kit's eighths are too coarse for an 8 mm bead)
  const in16 = (mm) => { const n = Math.round((mm / 25.4) * 16), w = Math.floor(n / 16), r = n % 16, g = { 2: "⅛", 4: "¼", 6: "⅜", 8: "½", 10: "⅝", 12: "¾", 14: "⅞" }[r] || (r ? `${r}/16` : ""); return `${w || !r ? w : ""}${w && r % 2 ? " " : ""}${g}"`; };
  const fine = (fn) => (a, b, l, o) => fn(a, b, l.map((q) => (q === "" ? q : "\u200b" + (typeof q === "number" ? in16(q) : q))), o);   // the zero-width space keeps the kit from reading it as mm
  const fineH = fine(chainH), fineV = fine(chainV);

  // ═════════════ AST-DR-043 — the niches, and the counter moulding full size and in 3D ═════════════
  const pathOf = (pts) => `M ${pts.map(([x, y]) => `${f(x)} ${f(y)}`).join(" L ")}`;
  (function details() {
    const key = "studywall-details2", dwg = "AST-DR-043"; window.DK.begin(key);
    let s = frame() + defs;
    const soffit = (list, [xa, xb], d0, d1, c, ox, oy, sc, name, extra = () => "") => {
      const v = view(ox, oy, sc, name), th = v.w(0.09), L = xb - xa, nn = list.map(([a, b]) => [a - xa, b - xa]), p = N.ply;
      let o = `<rect x="0" y="${d0}" width="${f(L)}" height="${d1 - d0}" ${W(th * 1.4)}/>` + extra(th, L);
      nn.forEach(([u0, u1]) => { const y0 = c - N.wid / 2, y1 = c + N.wid / 2, cx = (u0 + u1) / 2;
        o += `<rect x="${f(u0)}" y="${y0}" width="${f(u1 - u0)}" height="${N.wid}" ${W(th * 1.4)}/><rect x="${f(u0 + p)}" y="${y0 + p}" width="${f(u1 - u0 - 2 * p)}" height="${N.wid - 2 * p}" ${W(th * 0.6)}/>`;
        [[u0, y0, 1, 1], [u1, y0, -1, 1], [u0, y1, 1, -1], [u1, y1, -1, -1]].forEach(([a, b, sx, sy]) => (o += `<line x1="${f(a)}" y1="${b}" x2="${f(a + sx * p)}" y2="${b + sy * p}" ${W(th * 0.6)}/>`));
        o += `<circle cx="${f(cx)}" cy="${c}" r="26" fill="#fff" ${W(th)}/><circle cx="${f(cx)}" cy="${c}" r="16" ${W(th * 0.6)} fill="none"/><path d="M ${f(cx - 11)} ${c - 11} L ${f(cx + 11)} ${c + 11} M ${f(cx - 11)} ${c + 11} L ${f(cx + 11)} ${c - 11}" ${W(th * 0.5)}/>`; });
      s += v.g(o, 0.25);
      s += chainH([0, ...nn.flat(), L].map(v.X), v.Y(d1) + 5, [N.gap, Math.round(nn[0][1] - nn[0][0]), N.gap, Math.round(nn[0][1] - nn[0][0]), N.gap, Math.round(nn[0][1] - nn[0][0]), N.gap], { from: v.Y(d1) + 1, size: 1.2 });
      s += chainH([v.X(0), v.X(L)], v.Y(d1) + 10.5, [L], { from: v.Y(d1) + 1, size: 1.3 });
      s += chainV([d0, c - N.wid / 2, c + N.wid / 2, d1].map(v.Y), v.X(L) + 4, [c - N.wid / 2 - d0, N.wid, d1 - c - N.wid / 2], { from: v.X(L) + 0.5, size: 1.2 });
    };
    s += heading(18, 17, "1 · OVER THE BOOKCASE — LOOKING UP", "ITS FLAT UNDERSIDE · 1:12 · WALL AT THE TOP, ROOM BELOW", 125);
    soffit(nB, xSh, BK.back, BK.d, N.cB, 20, 30, 12, "Bookcase underside");
    s += heading(160, 17, "2 · OVER THE WINDOW — LOOKING UP", "ITS FLAT UNDERSIDE · 1:12 · GLASS AT THE TOP, ROOM BELOW", 122);
    soffit(nW, xWin, WN.glass + WN.frameD / 2, WN.set, N.cW, 162, 34, 12, "Window underside", (th, L) =>
      `<line x1="0" y1="${K.curtain.sheerS}" x2="${f(L)}" y2="${K.curtain.sheerS}" ${W(th * 1.6)}/><rect x="0" y="${K.curtain.velS - 10}" width="${f(L)}" height="20" fill="#fff" ${W(th * 1.2)}/>`);
    s += text(164, 34 - 12 / 12, "CURTAIN TRACKS: THE SHEER BY THE GLASS, THEN THE VELVET", { size: 1.3, fill: THIN });

    // 3 — a niche in section
    s += heading(300, 17, "3 · A NICHE IN SECTION", "THROUGH THE BOOKCASE HEAD · 1:5", 108);
    {
      const sc = 5, v = view(318, 30 + 200 / sc, sc, "Niche section"), th = v.w(0.09), hd = 170, n0 = N.cB - N.wid / 2, n1 = N.cB + N.wid / 2, p = N.ply, Y = (y) => -y, dsh = `stroke-dasharray="${v.w(0.8)} ${v.w(0.5)}"`;
      const H2 = hs(5), RR = (a, y0, b, y1, x) => `<rect x="${a}" y="${Y(y1)}" width="${b - a}" height="${y1 - y0}" ${x}/>`;
      let o = RR(-40, -20, 0, hd, `fill="url(#hatchW2)" stroke="none"`) + `<line x1="0" y1="${Y(-20)}" x2="0" y2="${Y(hd)}" ${W(th * 2)}/>` + RR(0, -20, BK.back, hd, `${H2} ${W(th)}`);
      o += RR(BK.back, 0, n0 - p, 18, `${H2} ${W(th * 1.2)}`) + RR(n1 + p, 0, BK.d - 22, 18, `${H2} ${W(th * 1.2)}`) + RR(BK.d - 22, 0, BK.d, hd, `${H2} ${W(th * 1.2)}`) + RR(BK.d, 0, BK.d + M.rail.p, 40, `${H2} ${W(th)}`);
      o += `<path d="${pathOf([[n0 - p, Y(0)], [n0 - p, Y(N.depth + p)], [n1 + p, Y(N.depth + p)], [n1 + p, Y(0)], [n1, Y(0)], [n1, Y(N.depth)], [n0, Y(N.depth)], [n0, Y(0)]])} Z" ${H2} ${W(th * 1.2)}/>`;
      const lc = N.cB; o += RR(lc - 20, N.depth + p, lc + 20, N.depth + 62, `fill="#fff" ${W(th)}`) + RR(lc - 26, N.depth - 4, lc + 26, N.depth, `fill="#000" ${W(th * 0.5)}`);
      o += `<path d="M ${lc - 8} ${Y(N.depth - 4)} L ${lc - 40} ${Y(-40)} M ${lc + 8} ${Y(N.depth - 4)} L ${lc + 40} ${Y(-40)}" ${dsh} ${W(th * 0.5)} fill="none"/>`;
      s += v.g(o, 0.25);
      s += chainH([BK.back, n0, n1, BK.d].map(v.X), v.Y(0) + 5, [n0 - BK.back, N.wid, BK.d - n1], { from: v.Y(0) + 0.5, size: 1.2 });
      s += chainV([v.Y(-N.depth), v.Y(0)], v.X(BK.d) + 5, [N.depth], { from: v.X(BK.d) + 0.5, size: 1.2 });
      const L3 = labels(v.X(BK.d) + 13, "right", 30, 80);
      L3.add(v.X(lc + 18), v.Y(-N.depth - 40), "FOCUS LIGHT", "3000 K, ONE IN EACH");
      L3.add(v.X(n1 + 6), v.Y(-N.depth + 10), "NICHE BOX, 12 PLY", "SAME VENEER");
      L3.add(v.X(n1 + 25), v.Y(-9), "FLAT UNDERSIDE", "18 PLY");
      s += L3.draw();
    }

    // 4 — the moulding above the cupboards, full size: section and face
    s += heading(18, 98, "4 · THE MOULDING ABOVE THE CUPBOARDS", "THE COUNTER'S EDGE · SECTION AND FACE · 1:1 · ONE BIG S-CURVE · RUNS EDGE TO EDGE", 170);
    {
      const v = view(44, 112, 1, "Counter moulding"), th = v.w(0.16), top = B.top, face = 60, X = (d) => face + d, Y = (h) => top - h;
      const prof = M.counter.map(([d, h]) => [X(d), Y(h)]);
      let o = `<path d="${pathOf([[0, Y(50)], [13, Y(50)], [13, Y(0)], ...prof, [0, Y(top)]])} Z" ${hs(1)} ${W(th * 2.2)}/><path d="M 0 ${Y(46)} L 0 ${Y(top + 4)}" ${W(th)} stroke-dasharray="2 1.4"/><path d="M ${X(-25)} ${Y(0)} L ${X(-25)} ${Y(-8)}" ${W(th * 1.4)} stroke-dasharray="3 1.6"/>`;
      const x0 = 96, x1 = 136;                                                                      // its face, from the front
      o += `<rect x="${x0}" y="0" width="${x1 - x0}" height="${top}" ${W(th * 1.6)}/>`;
      M.counterLines.forEach((h) => (o += `<line x1="${x0}" y1="${Y(h)}" x2="${x1}" y2="${Y(h)}" ${W(th * 1.1)}/>`));
      [10, 11.5, 13.5, 16.5, 18.5, 34, 37, 40, 43, 46, 49, 52, 56, 61, 67, 73].forEach((h) => (o += `<line x1="${x0}" y1="${f(Y(h))}" x2="${x1}" y2="${f(Y(h))}" ${W(th * 0.35)}/>`));
      s += v.g(o, 0.2);
      s += fineV([90, 76, 31, 20, 8, 0].map((h) => v.Y(Y(h))), v.X(0) - 6, [14, 45, 11, 12, 8], { from: v.X(0) - 1, size: 1.6 });
      s += fineV([v.Y(Y(90)), v.Y(Y(0))], v.X(X(0)) + 7, [top], { from: v.X(X(0)) + 0.5, size: 1.8 });
      s += fineH([v.X(X(-25)), v.X(X(0))], v.Y(Y(90)) - 3, [25], { from: v.Y(Y(90)) - 0.5, size: 1.5 });
      s += text(v.X(X(-25)) + 2, v.Y(Y(0)) + 6.5, "THE CUPBOARDS' FACE", { size: 1.5, fill: THIN }) + text(v.X(14), v.Y(Y(0)) + 6.5, "SECTION", { size: 1.5, fill: THIN }) + text(v.X(x0), v.Y(Y(0)) + 5, "FACE", { size: 1.5, fill: THIN });
    }
    s += text(22, 213, "From the bottom: a small flat, a half-round, a step, one big S-curve, a flat lip with its top corner eased.", { size: 1.8 });
    s += text(22, 217.5, "One unbroken length across each bay; it turns the corners of both pedestals on a mitre and dies into the side walls.", { size: 1.8 });

    // 5 — the same moulding in 3D where it wraps a pedestal
    s += heading(200, 98, "5 · IT WRAPS THE PEDESTALS — IN 3D", "ISOMETRIC · THE CORNER OF A PEDESTAL UP CLOSE, AND THE WHOLE FOOT OF THE PILASTER", 208);
    if (window.ISO) {
      const a = 300, b = a + PL.w, p0 = a - PL.ped, p1 = b + PL.ped, q0 = p0 - PL.ctr, q1 = p1 + PL.ctr;
      const neg = (pts) => pts.map(([x, d]) => [x, -d]), rg = (x0, d0, x1, d1) => neg([[x0, d1], [x1, d1], [x1, d0], [x0, d0]]);
      // a piece of the wall's foot between X0 and X1, from depth D0 out; `n` slices to a member
      const foot = (X0, X1, D0, zL, zT, n) => {
        const S = [], add = (g, z0, z1, o = {}) => S.push({ ring: g, z0, z1, ...o }), L = X0 < q0;
        add(rg(X0, D0, X1, B.d - 2), zL, B.h); add(rg(L ? p0 : X0, D0, p1, PL.pedF), zL, B.h);      // cupboards, the pedestal
        const ctr = (o) => neg([...(L ? [[X0, ctrF + o], [q0 - o, ctrF + o], [q0 - o, pedC + o]] : [[X0, pedC + o]]), [q1 + o, pedC + o], [q1 + o, ctrF + o], [X1, ctrF + o], [X1, D0], [X0, D0]]);
        const hs2 = [0, 8, ...Array.from({ length: n }, (_, k) => 8 + (12 * (k + 1)) / n), 25, 31, ...Array.from({ length: 2 * n }, (_, k) => 31 + (45 * (k + 1)) / (2 * n)), 88, 90];
        const outAt = (h) => { const p = M.counter; for (let i = 0; i < p.length - 1; i++) if (h > p[i][1] && h <= p[i + 1][1]) return p[i][0] + ((p[i + 1][0] - p[i][0]) * (h - p[i][1])) / (p[i + 1][1] - p[i][1]); return p[0][0]; };
        hs2.slice(1).forEach((h1, i) => { const h0 = hs2[i]; add(ctr(outAt((h0 + h1) / 2)), B.h + h0, B.h + h1, { hatch: false }); });
        const xa = L ? a : X0, left = L ? 1 : 0;
        [[0, 26, 18], [26, 30, 15.5], [30, 44, 12], [44, 48, 9.5], [48, 59, 6], [59, 62, 3.5]].forEach(([h0, h1, o]) => add(rg(xa - o * left, D0, b + o, dF + o), yTop + h0, yTop + h1, { hatch: false }));
        add(rg(xa, D0, b, dF), yTop + 62, Math.min(zT, yTop + PL.f0), { hatch: false });
        if (zT > yTop + PL.f0) add(neg(shaftPts(a, D0)), yTop + PL.f0, zT, { flutes: true, hatch: false });
        return S;
      };
      const place = (S, dec, sc, x, y, ls) => { const m = window.ISO.render({ faces: window.ISO.build(S, dec), beads: [], lines: [] }, { scale: sc, eps: 0.15, lineScale: ls });
        const ox = x - m.bbox[0], oy = y - m.bbox[1]; s += `<g transform="translate(${f(ox)} ${f(oy)})">${m.svg}</g>`;
        const say = (p, dx, dy, l1, l2, an) => { const e = window.ISO.proj([p[0], -p[1], p[2]]), X = ox + e[0] / sc, Y = oy + e[1] / sc; s += note(X, Y, X + dx, Y + dy, l1, l2, an); };
        return { say, w: m.bbox[2] - m.bbox[0], h: m.bbox[3] - m.bbox[1] }; };
      // up close: the moulding turning the pedestal's corner, the pilaster's foot standing on it
      const c = place(foot(b - 40, q1 + 75, ctrS - 50, B.h - 14, yTop + 82, 6), [], 2.9, 206, 122, 0.55);
      c.say([q1, pedC - 18, B.h + 24], -18, 24, "THE MOULDING TURNS THE CORNER", "MITRED");
      c.say([q1 + 50, ctrF, B.h + 24], -9, 24, "AND RUNS ON", "OVER THE CUPBOARDS");
      c.say([b + 17, dF - 20, yTop + 18], 26, -34, "THE PILASTER'S FOOT", "THREE ROUNDED STEPS");
      // the whole foot
      const q = M.ped, zL = 470, fr = (k) => ({ n: [0, -1, 0], closed: true, w: 0, pts: [[p0 + q.inset + k, -PL.pedF, zL + 2], [p1 - q.inset - k, -PL.pedF, zL + 2], [p1 - q.inset - k, -PL.pedF, B.h - 40 - k], [p0 + q.inset + k, -PL.pedF, B.h - 40 - k]] });
      place(foot(q0 - 110, q1 + 110, 130, zL, yTop + 210, 3), [0, 4.3, 24].map(fr), 7.2, 316, 120, 0.7);
    }
    s += heading(18, 228, "NOTES", `REVISION ${revN}`, 120);
    ["The niches are as approved — 180 wide, 90 deep, veneered inside, one small 3000 K focus light in the middle of each — but flat now, not on a curve.",
     "Over the bookcase they are 418 long; over the window 330, because its opening is narrower: the wood round them is the same 57 in both."]
      .forEach((n, i) => (s += text(18, 238 + i * 4.3, n.replace("418", String(Math.round(nB[0][1] - nB[0][0]))).replace("330", String(Math.round(nW[0][1] - nW[0][0]))), { size: 1.6 })));
    s += titleBlock({ title: "STUDY WALL — NICHES, COUNTER", sub: "The flat undersides · the moulding above the cupboards", date: K.date, rev: K.rev, dwg, scale: "AS NOTED @ A3" });
    window.DRAWINGS[key] = { title: `Study wall — niches and counter moulding · ${dwg}`, svg: mono(sheet(s)), params: SW2 };
  })();

  // ═════════════ AST-DR-052 — every other moulding, its true shape ═════════════
  (function mouldings() {
    const key = "studywall-mouldings", dwg = "AST-DR-052"; window.DK.begin(key);
    let s = frame() + defs;
    // 1 — the crown, 1:2: section, and its face with the dentils
    s += heading(18, 17, "1 · THE CROWN", "SECTION AND FACE · 1:2 · OWNER'S PHOTO · RUNS THE FULL WIDTH", 128);
    {
      const v = view(24, 30, 2, "Crown"), th = v.w(0.16), Y = (h) => entH - h;
      const i = M.crown.findIndex(([d, h]) => d === 30 && h === 207), q = M.crown.map(([d, h]) => [d + 24, Y(h)]);
      const pts = [...q.slice(0, i), [54, Y(188)], [66, Y(188)], [66, Y(204)], [54, Y(204)], ...q.slice(i, -1), [0, Y(307)], [0, Y(0)]];
      let o = `<path d="${pathOf(pts)} Z" ${hs(2)} ${W(th * 2)}/><line x1="54" y1="${Y(185)}" x2="54" y2="${Y(207)}" ${W(th * 0.7)}/>`;
      const x0 = 172, x1 = 236; o += `<rect x="${x0}" y="0" width="${x1 - x0}" height="${entH}" ${W(th * 1.4)}/>` + M.crownLines.slice(1, -1).map((h) => `<line x1="${x0}" y1="${Y(h)}" x2="${x1}" y2="${Y(h)}" ${W(th)}/>`).join("");
      [222, 232, 254, 268, 280].forEach((h) => (o += `<line x1="${x0}" y1="${Y(h)}" x2="${x1}" y2="${Y(h)}" ${W(th * 0.4)}/>`));
      for (let x = x0 + 5; x + E.dW <= x1; x += E.dPitch) o += `<rect x="${x}" y="${Y(204)}" width="${E.dW}" height="${E.dH}" ${W(th)}/>`;
      s += v.g(o, 0.2);
      s += fineV([307, 292, 242, 207, 185, 160, 40, 0].map((h) => v.Y(Y(h))), v.X(144) + 6, [15, 50, 35, 22, 25, 120, 40], { from: v.X(144) + 1, size: 1.4 });
      s += fineH([v.X(24), v.X(44), v.X(66), v.X(144)], v.Y(0) - 2.5, [20, 22, 78], { from: v.Y(0) - 0.5, size: 1.3 });
      s += fineH([v.X(177), v.X(197)], v.Y(Y(188)) + 9, [20], { from: v.Y(Y(188)) + 0.8, size: 1.3 });
      const L = labels(v.X(x1) + 5, "right", 32, 186, { size: 1.8 });
      [["FILLET", "", 300], ["CYMA", "THE S-CURVE", 268], ["COVE", "THE HOLLOW", 222], [`DENTILS ${in16(12)} × ${in16(16)}`, `AT ${in16(20)} CENTRES, ${in16(12)} PROUD`, 196], ["BED MOULD", "", 172], ["PLAIN FRIEZE", "", 100], ["STEPPED ARCHITRAVE", "", 26]].forEach(([a, b, h]) => L.add(v.X(x1 - 4), v.Y(Y(h)), a, b));
      s += L.draw();
    }
    // a panel moulding in section, lying down: [across, proud]
    const lying = (x, y, sc, name, pts, o2 = {}) => {
      const v = view(x, y, sc, name), th = v.w(0.16), w1 = o2.to || pts[pts.length - 1][0] + 12, w0 = -(o2.before || 10), t = o2.t || 14;
      const line = [[w0, 0], ...pts.map(([a, b]) => [a, -b]), ...(o2.field ? [[o2.field[0], 0], [o2.field[1], -o2.field[2]], [w1, -o2.field[2]]] : [[w1, 0]])];
      let o = `<path d="${pathOf([...line, [w1, t], [w0, t]])} Z" ${hs(sc)} ${W(th * 2)}/>` + `<path d="M ${w0} ${-4} L ${w0} ${t + 3} M ${w1} ${-4 - (o2.field ? o2.field[2] : 0)} L ${w1} ${t + 3}" ${W(th * 0.8)} stroke-dasharray="${v.w(1)} ${v.w(0.7)}"/>` + (o2.extra ? o2.extra(th) : "");
      s += v.g(o, 0.2); return v;
    };
    // 2 — the painting's frame, full size: section, and a corner of its face with the carving
    s += heading(174, 17, "2 · THE PAINTING'S FRAME", "SECTION AND A CORNER OF ITS FACE · 1:1 · OWNER'S PHOTO", 114);
    {
      const e = M.egg, pe = M.pearl, v = lying(185, 62, 1, "Painting frame section", M.frame, { to: 94, extra: (th) =>
        `<path d="M ${e.at - e.b} ${-e.lift} A ${e.b} ${e.h} 0 0 1 ${e.at + e.b} ${-e.lift} Z" fill="#fff" ${W(th * 1.4)}/><circle cx="${pe.at}" cy="${-(pe.d / 2 - 1)}" r="${pe.d / 2}" fill="#fff" ${W(th * 1.4)}/>` });
      s += fineH([0, 14, 30, 70, 80].map(v.X), v.Y(14) + 5, [14, 16, 40, 10], { from: v.Y(14) + 0.5, size: 1.4 });
      s += fineV([v.Y(-25), v.Y(0)], v.X(-10) - 3, [25], { from: v.X(-1), size: 1.4 });
      s += note(v.X(e.at), v.Y(-e.lift - 4), v.X(60), v.Y(-27), "EGG-AND-DART", "CARVED, BETWEEN TWO FINE FILLETS");
      s += note(v.X(pe.at + 2), v.Y(-6), v.X(84), v.Y(-14), "PEARLS", `${in16(pe.d)} ROUND, AT ${in16(pe.pitch)} CENTRES`);
      // the face: the frame's top left corner
      const u = view(185, 92, 1, "Painting frame face"), th = u.w(0.16), XM = 97, YM = 92;
      let o = `<clipPath id="clipFr"><rect x="-1" y="-1" width="${XM}" height="${YM}"/></clipPath><g clip-path="url(#clipFr)">`;
      M.frameLines.forEach((k) => (o += `<path d="M ${k} 400 L ${k} ${k} L 400 ${k}" fill="none" ${W(th * (k === 0 || k === 70 ? 1.8 : 1))}/>`));
      o += `<line x1="0" y1="0" x2="70" y2="70" ${W(th)}/>`;
      const egg = (x, y, h) => { const r = (a, b, w, fill = "none") => `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${h ? a : b}" ry="${h ? b : a}" fill="${fill}" ${W(th * w)}/>`; return r(e.a + e.shellOff + e.shell, e.b + e.shellOff + 0.6, 0.8, "#fff") + r(e.a + e.shellOff, e.b + e.shellOff * 0.6, 0.8) + r(e.a, e.b, 1.3, "#fff"); };
      const dart = (x, y, h) => (h ? `<path d="M ${f(x - e.dartW / 2)} ${f(y - e.dartL / 2)} L ${f(x + e.dartW / 2)} ${f(y - e.dartL / 2)} L ${f(x)} ${f(y + e.dartL / 2)} Z" fill="#fff" ${W(th)}/>` : `<path d="M ${f(x - e.dartL / 2)} ${f(y - e.dartW / 2)} L ${f(x - e.dartL / 2)} ${f(y + e.dartW / 2)} L ${f(x + e.dartL / 2)} ${f(y)} Z" fill="#fff" ${W(th)}/>`);
      for (let i = 0; i < 6; i++) { const t = e.at + 14 + e.pitch * (i + 0.5); o += dart(t - e.pitch / 2, e.at, true) + dart(e.at, t - e.pitch / 2, false); }
      for (let i = 0; i < 6; i++) { const t = e.at + 14 + e.pitch * (i + 0.5); o += egg(t, e.at, true) + egg(e.at, t, false); }
      o += `<circle cx="${e.at}" cy="${e.at}" r="${e.rosette}" fill="#fff" ${W(th * 1.3)}/><circle cx="${e.at}" cy="${e.at}" r="2.6" ${W(th)}/>` + Array.from({ length: 8 }, (_, i) => { const a = (i * Math.PI) / 4; return `<line x1="${f(e.at + 2.6 * Math.cos(a))}" y1="${f(e.at + 2.6 * Math.sin(a))}" x2="${f(e.at + e.rosette * Math.cos(a))}" y2="${f(e.at + e.rosette * Math.sin(a))}" ${W(th * 0.7)}/>`; }).join("");
      o += `<circle cx="${pe.at}" cy="${pe.at}" r="${pe.d / 2}" fill="#fff" ${W(th * 1.2)}/>`;
      for (let t = pe.at + 6 + pe.pitch / 2; t < 200; t += pe.pitch) o += `<circle cx="${f(t)}" cy="${pe.at}" r="${pe.d / 2}" fill="#fff" ${W(th * 1.2)}/><circle cx="${pe.at}" cy="${f(t)}" r="${pe.d / 2}" fill="#fff" ${W(th * 1.2)}/>`;
      s += u.g(o + "</g>", 0.2);
      s += note(u.X(94), u.Y(pe.at), u.X(XM) + 3, u.Y(74), "PEARLS", "JUST INSIDE");
      s += note(u.X(91.5), u.Y(e.at - 3), u.X(XM) + 3, u.Y(46), "DART", "");
      s += note(u.X(79), u.Y(e.at - 4), u.X(XM) + 3, u.Y(34), "EGG", "");
    }
    // 3 — the cupboard door
    s += heading(302, 17, "3 · THE CUPBOARD DOORS", "SECTION · 1:1 · FRAME, MOULDING, RAISED FIELD", 108);
    { const q = M.door, v = lying(314, 51, 1, "Door moulding", q.pts, { to: 66, t: 17, field: q.field.map((k, i) => (i < 2 ? k - q.inset : k)) });
      s += fineH([0, 24, 33, 57].map(v.X), v.Y(17) + 5, [24, 9, 24], { from: v.Y(17) + 0.5, size: 1.3 }) + fineV([v.Y(-14), v.Y(0)], v.X(-10) - 3, [14], { from: v.X(-1), size: 1.3 });
      s += note(v.X(5), v.Y(-13), v.X(20), v.Y(-15), "BEAD, THEN AN OGEE", "ROUND EVERY DOOR") + note(v.X(50), v.Y(-7), v.X(70), v.Y(-11), "BEVEL TO THE FIELD", `${in16(9)} PROUD`); }
    // 4 — band panel and pedestal panel
    s += heading(302, 82, "4 · BAND PANEL · PEDESTAL PANEL", "SECTIONS · 1:1", 108);
    { const q = M.band, v = lying(314, 106, 1, "Band panel moulding", q.pts, { to: 54, t: 12, field: q.field }), u = lying(380, 106, 1, "Pedestal moulding", M.ped.pts, { to: 28, t: 12 });
      s += fineH([0, 32].map(v.X), v.Y(12) + 5, [32], { from: v.Y(12) + 0.5, size: 1.3 }) + fineH([0, 24].map(u.X), u.Y(12) + 5, [24], { from: u.Y(12) + 0.5, size: 1.3 });
      s += text(v.X(-8), v.Y(12) + 10, `OVER THE BOOKCASE AND THE CENTRE · ${in16(14)} PROUD`, { size: 1.4, fill: THIN }) + text(u.X(-10), u.Y(12) + 10, `PEDESTALS · ${in16(12)} PROUD`, { size: 1.4, fill: THIN }); }
    // 5 — window architrave, skirting
    s += heading(302, 140, "5 · WINDOW ARCHITRAVE · SKIRTING", "SECTIONS · 1:1 · THE SKIRTING AT HALF SIZE", 108);
    { const v = lying(312, 172, 1, "Window architrave", M.arch, { to: 70.01, before: 6, t: 12 });
      s += fineH([0, 20, 40, 70].map(v.X), v.Y(12) + 5, [20, 20, 30], { from: v.Y(12) + 0.5, size: 1.3 }) + fineV([v.Y(-18), v.Y(0)], v.X(-6) - 3, [18], { from: v.X(-1), size: 1.3 });
      s += text(v.X(40), v.Y(-22), "THE GLASS SIDE →", { size: 1.4, fill: THIN });
      const u = view(394, 157, 2, "Skirting"), th = u.w(0.16); s += u.g(`<rect x="-14" y="-6" width="14" height="132" fill="none" ${W(th * 0.7)}/><path d="${pathOf(M.skirt.map(([d, h]) => [d, 120 - h]))} Z" ${hs(2)} ${W(th * 2)}/>`, 0.2);
      s += text(v.X(0), v.Y(12) + 10, "ARCHITRAVE", { size: 1.6, weight: 700 }) + text(u.X(-14), u.Y(132), "SKIRTING, HALF SIZE", { size: 1.6, weight: 700 });
      s += fineV([u.Y(0), u.Y(120)], u.X(20) + 3.5, [120], { from: u.X(20) + 0.5, size: 1.3 }) + fineH([u.X(0), u.X(20)], u.Y(0) - 3, [20], { from: u.Y(0) - 0.5, size: 1.3 }); }
    // 6 — the pilaster: capital, foot, flutes, pedestal plinth
    s += heading(18, 198, "6 · THE PILASTER — CAPITAL, FOOT, PLINTH, FLUTES", "FROM THE FRONT · 1:2 · THE FLUTES IN PLAN", 270);
    {
      const half = (ox, oy, prof, lines, H, name, dx) => { const v = view(ox, oy, 2, name), th = v.w(0.16), Y = (h) => H - h, xr = 60;
        const at = (h) => Math.max(...prof.map(([d, k], i) => { const n = prof[i + 1]; if (!n) return 0; const lo = Math.min(k, n[1]), hi = Math.max(k, n[1]); return h >= lo - 1e-6 && h <= hi + 1e-6 ? (hi === lo ? Math.max(d, n[0]) : d + ((n[0] - d) * (h - k)) / (n[1] - k)) : 0; }));
        let o = `<path d="${pathOf([...prof.map(([d, h]) => [30 - d, Y(h)]), [xr, Y(H)], [xr, Y(0)]])} Z" fill="#fff" ${W(th * 1.8)}/>` + lines.map((h) => `<line x1="${f(30 - at(h))}" y1="${Y(h)}" x2="${xr}" y2="${Y(h)}" ${W(th)}/>`).join("") + `<path d="M ${xr} ${Y(H) - 6} L ${xr} ${Y(0) + 6}" ${W(th * 0.8)} stroke-dasharray="${v.w(1)} ${v.w(0.7)}"/>`;
        s += v.g(o, 0.2); return [v, Y]; };
      { const [v, Y] = half(22, 212, M.cap, M.capLines, 120, "Capital"); s += fineV([120, 94, 80, 50, 18, 0].map((h) => v.Y(Y(h))), v.X(60) + 5, [26, 14, 30, 32, 18], { from: v.X(60) + 0.5, size: 1.3 }); s += text(v.X(6), v.Y(Y(0)) + 6, "CAPITAL", { size: 1.6, weight: 700 }); }
      { const [v, Y] = half(76, 241, M.base, M.baseLines, 62, "Pilaster foot"); s += fineV([62, 48, 30, 0].map((h) => v.Y(Y(h))), v.X(60) + 5, [14, 18, 30], { from: v.X(60) + 0.5, size: 1.3 }); s += text(v.X(6), v.Y(Y(0)) + 6, "FOOT, ON THE COUNTER", { size: 1.6, weight: 700 }); }
      { const [v, Y] = half(128, 222, M.plinth, M.plinthLines, 100, "Pedestal plinth"); s += fineV([100, 90, 70, 0].map((h) => v.Y(Y(h))), v.X(60) + 5, [10, 20, 70], { from: v.X(60) + 0.5, size: 1.3 }); s += text(v.X(6), v.Y(Y(0)) + 6, "PEDESTAL'S PLINTH", { size: 1.6, weight: 700 }); }
      { const v = view(176, 236, 2, "Flutes"), th = v.w(0.16), pts = [[0, 0], ...shaftPts(0, 0).map(([x, d]) => [x, d - PL.d + 4]).filter(([, d]) => d > 0), [240, 0]];
        s += v.g(`<path d="${pathOf(pts)}" ${hs(2)} ${W(th * 2)}/><path d="M 0 0 L 240 0" ${W(th * 0.8)} stroke-dasharray="${v.w(1)} ${v.w(0.7)}"/>`, 0.2);
        s += fineH([v.X(0), v.X(240)], v.Y(44) + 5, [PL.w], { from: v.Y(44) + 0.5, size: 1.4 }) + fineV([v.Y(4), v.Y(44)], v.X(240) - 124, [PL.proj], { from: v.X(0) - 0.5, size: 1.3 });
        s += text(v.X(0), v.Y(0) - 3, `NINE HALF-ROUND FLUTES, ${in16(PL.fw)} WIDE, THE WALL SIDE AT THE TOP`, { size: 1.5, weight: 700 }); }
    }
    s += titleBlock({ title: "STUDY WALL — MOULDINGS", sub: "Every moulding's true shape", date: K.date, rev: K.rev, dwg, scale: "AS NOTED @ A3" });
    window.DRAWINGS[key] = { title: `Study wall — mouldings · ${dwg}`, svg: mono(sheet(s)), params: SW2 };
  })();

  // everything the printed model needs, in real mm (tools/walk/studywall_print.py reads this as JSON)
  window.SW2ART = { elevation, plan, secA, secB, secC, ey, defs };      // the drawing itself, for the big-print pages
  window.SW2GEOM = { K, xBook, xP1, xP2, xPanel, xZone, xWin, xSh, winC, yTop, yEnt, yCap, yBand, yOpen, yWin, entH, fa0, fa1, fb0, fb1, pcx, pcy, dF, ctrF, ctrS, pedC, nB, nW, brk, dentils, doorsX, doorY, eggs, pearls, bandB: bandBox(xBook), bandC: bandBox(xPanel) };
})();
