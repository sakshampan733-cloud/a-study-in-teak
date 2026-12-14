// Bathroom vanity — AST-DR-019 (the normal version), -020 (scheme B), -021 (scheme C).
//
// The vanity is 5 ft by 2 ft at 33 in, and its faucet was plumbed 6 in right of centre, for a marble
// shelf on the left that is no longer wanted. The bowl has to sit under the faucet. The schemes differ
// only in how much of the top is marble, and so where the marble's centre falls:
//   normal — marble the full 5 ft; the bowl sits 6 in right of the vanity's centre.
//   B      — a 1 ft veneer cupboard on the left; 4 ft of marble, centred on the faucet.
//   C      — 1 ft 6 on the left, 6 in on the right; 3 ft of marble, centred on the faucet.
// Taking width off the left moves the marble's centre by half of it, so B and C both land dead on.
// Real-world units are mm; x runs from the vanity's LEFT end, h up from the floor, d out from the wall.

window.DRAWINGS = window.DRAWINGS || {};

const VANITY = {
  date: "23.09.2026",
  L: 1524, D: 610, AX: 914,            // 5 ft × 2 ft; the faucet 3 ft from the left end, as plumbed
  clear: 152,                          // 6 in clear under the carcass
  top: 800, counter: 838,              // carcass top; top of the marble (33 in)
  over: 25,                            // the marble oversails the front 1 in
  slab: 18, sub: 20,                   // marble slab on a ply sub-top; a mitred 38 apron hides both
  stile: 38, rail: 38, midRail: 25, muntin: 25,
  top2: [610, 762], big: [190, 584],   // drawer openings, floor to top
  bowl: { d: 406, h: 127, c: 254 },    // vessel bowl Ø16 in × 5 in, its centre 10 in off the wall — ASSUMED
  spout: { h: 1045, reach: 229 },      // wall spout — ASSUMED from the sketch
  setback: 76,                         // the support stands 3 in back from the front
  trap: 457,                           // wall waste outlet, 18 in
  // the drawer within the big drawer: its own front 22 behind the big one, riding at the top,
  // notched round the trap like the big box so the pipe clears whichever drawer is shut
  inner: { h0: 460, h1: 555, bot: 470, side: 545, back: 115, notch: 125, notchD: 355 },
  bigSide: 430,                        // the big drawer's sides stop here, so the inner one rides clear above
  pullOut: { outer: 450, inner: 410 }, // the inner one comes out behind the big front, never through it
};

// The inner drawer's outline in plan — a U, or an L where the pipe leaves one arm too thin to keep.
function innerOutline(open, AX, D = VANITY.D) {
  const K = VANITY, I = K.inner, x0 = open[0] + 13 + 28, x1 = open[1] - 13 - 28, d0 = I.back, d1 = D - 58;
  const n0 = AX - I.notch, n1 = AX + I.notch, nd = I.notchD;
  if (x1 - n1 < 80) return { x0, x1, d0, d1, arm: "right", path: `M ${x0} ${d0} L ${n0} ${d0} L ${n0} ${nd} L ${x1} ${nd} L ${x1} ${d1} L ${x0} ${d1} Z` };
  if (n0 - x0 < 80) return { x0, x1, d0, d1, arm: "left", path: `M ${x0} ${nd} L ${n1} ${nd} L ${n1} ${d0} L ${x1} ${d0} L ${x1} ${d1} L ${x0} ${d1} Z` };
  return { x0, x1, d0, d1, arm: "", path: `M ${x0} ${d0} L ${n0} ${d0} L ${n0} ${nd} L ${n1} ${nd} L ${n1} ${d0} L ${x1} ${d0} L ${x1} ${d1} L ${x0} ${d1} Z` };
}

// Scheme C, as chosen (30.09), revised 8 Oct (owner): the marble bank keeps its marble face frame and drawer fronts, but
// no longer runs to the floor — there is a floor drain under it. The whole row now hangs 6 in off the floor, the bank
// level with the two end pull-outs (which stay veneer), on the wall cleat and concealed steel brackets: no support under
// it. So the bank's drawers have less height than when it stood on the floor. The veneer is the 9292 burl, polished dark
// and red, as the owner's first vanity photo.
// Owner, 2 Oct: the top and the front meet as ONE mitred marble corner — no lip, no step. The fronts come forward
// the 1 in the marble used to oversail, so every drawer front is flush with the edge of the top (2 ft 1 in deep).
// The top mitres into a fixed marble strip across the top of the bank; the drawers start under it, push-to-open.
// Owner, 14 Dec: the body is 2 ft tall (it was 2 ft 3), hung 6 in clear; the bowl is 4 in, so body and bowl read 2 ft 4.
// The 3 in came off the drawers in proportion: 1 in off the top pair, 2 in off the big one. And the marble stands proud:
// the bank's front is 1 in in front of the two burl ends, on the plan as in the model — the ends stop at 2 ft, the
// marble at 2 ft 1.
// Owner, 14 Dec (rev 7): no borders. The face frame, its stiles and rails are gone: every front is full size and covers the
// whole cabinet behind it, edge to edge, with nothing but a 2 mm hairline joint between one front and the next. The fixed
// marble strip is now only the edge of the top itself (1½ in), so its joint runs level with the top of the burl ends.
// The left end is a cupboard with a hinged door (hinges on the left, its handle by the marble, on the edge that opens);
// the right end is a pull-out (its handle across the middle, near the top).
const VANITY_C = {
  D: 635, over: 0, mitre: true, endBack: 25, full: true, joint: 2, front: 25,   // a marble front: 18 slab on 7 ply, its edges turned back 1 in
  top: 724, counter: 762,
  top2: [546, 724], big: [152, 546],
  door: { x: 412, h: 560, len: 160 }, pullOutHandle: { h: 650, len: 96 },       // bar handles: centre of the bar, floor up
  swing: 95,
  bowl: { d: 406, h: 102, c: 254 },
  spout: { h: 944, reach: 229 },
  inner: { h0: 393, h1: 520, bot: 356, side: 516, back: 115, notch: 125, notchD: 355 },
  bigSide: 330,
};
window.VANITY_FINAL = { ...VANITY, ...VANITY_C, bank: [457, 1371] };   // for the big-print pages and the models

function buildVanity(V) {
  const { INK, THIN, DIM, f, text, mmToFt, view, chainH, chainV, bubble, note, heading, cutMark, frame, titleBlock, sheet } = window.DK;
  const K = { ...VANITY, ...(V.dims || {}) }, L = K.L, D = K.D, AX = K.AX;
  const FLOOR = !!V.toFloor, BOT = FLOOR ? 0 : K.clear;             // where the drawer bank starts
  const ft = (mm) => mmToFt(mm).replace("'-", " ft ").replace('"', " in").replace(/^0 ft /, "").replace(/ 0 in$/, "");
  const bank = V.bank, mid = (bank[0] + bank[1]) / 2;
  const SP = Math.abs(mid - AX) < 3 ? AX : mid;                        // the drawers split on the bank's centre
  const SIDE = K.full ? 18 : K.stile, open = [bank[0] + SIDE, bank[1] - SIDE];   // between the bank's sides (no face frame)
  const MARBLE = "#efede7", VEN = "#9a7266", id = V.key.replace(/\W/g, "");
  const MF = FLOOR || !!V.marbleFront;                                  // the bank faced in marble
  const FF = MF ? MARBLE : VEN;                                         // the bank's face frame and fronts

  const TOPH = 1130, E = (h) => TOPH - h;                                  // elevation and section: y down from 1130
  const LN = (a, b, c, d, w, x = "") => `<line x1="${f(a)}" y1="${f(b)}" x2="${f(c)}" y2="${f(d)}" stroke-width="${f(w)}" ${x}/>`;
  const RC = (a, b, c, d, w, fl = "none", x = "") => `<rect x="${f(Math.min(a, c))}" y="${f(Math.min(b, d))}" width="${f(Math.abs(c - a))}" height="${f(Math.abs(d - b))}" fill="${fl}" stroke-width="${f(w)}" ${x}/>`;
  const RE = (x0, h0, x1, h1, w, fl, x) => RC(x0, E(h1), x1, E(h0), w, fl, x);   // a rect by heights
  const PT = (d, w, fl = "none", x = "") => `<path d="${d}" fill="${fl}" stroke-width="${f(w)}" ${x}/>`;
  const dash = (t) => `stroke-dasharray="${f(t * 6)} ${f(t * 4)}"`;
  const cen = (t) => `stroke-dasharray="${f(t * 16)} ${f(t * 4)} ${f(t * 3)} ${f(t * 4)}"`;

  // ── the fronts: every door and drawer, numbered, so the schedule can carry their sizes ──
  const FRONTS = [];
  const gap = K.full ? K.joint / 2 : 3, EB = K.endBack || 0, DE = D - EB;                      // the veneer ends stand EB behind the marble
  (V.doors || []).forEach(([a, b, kind]) => FRONTS.push({ kind, x0: a, x1: b, h0: K.clear, h1: K.top }));
  FRONTS.push({ kind: "top", x0: bank[0], x1: SP, h0: K.top2[0], h1: K.top2[1] });
  FRONTS.push({ kind: "top", x0: SP, x1: bank[1], h0: K.top2[0], h1: K.top2[1] });
  FRONTS.push({ kind: "big", x0: bank[0], x1: bank[1], h0: K.big[0], h1: K.big[1] });
  FRONTS.forEach((F) => { F.w = F.x1 - F.x0 - 2 * gap; F.h = F.h1 - F.h0 - 2 * gap; });

  // a bar handle, centred on (x, h): upright on the door, across on the pull-out
  const bar = (x, h, len, up, t) => { const a = up ? 6 : len / 2 + 14, b = up ? len / 2 + 14 : 6;
    return `<rect x="${f(x - a)}" y="${f(E(h) - b)}" width="${f(2 * a)}" height="${f(2 * b)}" rx="6" fill="#fff" stroke-width="${f(t * 1.5)}"/>`; };
  // the vessel bowl in profile, sitting on the counter
  const bowl = (xc, t, toX) => {
    const r = K.bowl.d / 2, b = K.counter, h = K.bowl.h, X = toX;
    return PT(`M ${f(X(xc - r))} ${f(E(b + h))} L ${f(X(xc + r))} ${f(E(b + h))} C ${f(X(xc + r))} ${f(E(b + h * 0.35))} ${f(X(xc + r * 0.55))} ${f(E(b))} ${f(X(xc + r * 0.3))} ${f(E(b))} L ${f(X(xc - r * 0.3))} ${f(E(b))} C ${f(X(xc - r * 0.55))} ${f(E(b))} ${f(X(xc - r))} ${f(E(b + h * 0.35))} ${f(X(xc - r))} ${f(E(b + h))} Z`, t * 1.2, "#fff")
      + LN(X(xc - r + 12), E(b + h - 12), X(xc + r - 12), E(b + h - 12), t * 0.5);
  };

  // ═════════════ FRONT ELEVATION ═════════════
  function front(t) {
    let o = "";
    if (V.support) o += RE(V.support[0], 0, V.support[1], K.clear, t, "#fff", dash(t));
    if (FLOOR) {                                                                          // veneer ends, marble bank to the floor
      o += RE(0, K.clear, bank[0], K.top, t * 1.3, VEN) + RE(bank[1], K.clear, L, K.top, t * 1.3, VEN);
      o += RE(bank[0], 0, bank[1], K.top, t * 1.3, MARBLE);
    } else o += RE(0, K.clear, L, K.top, t * 1.3, VEN) + (MF ? RE(bank[0], K.clear, bank[1], K.top, t * (EB ? 2.4 : 1.3), MARBLE) : "");   // the carcass; the bank faced in marble, 6 in off the floor
    o += RE(V.marble[0], K.mitre ? K.top2[1] : K.top, V.marble[1], K.counter, t * (EB ? 2.4 : 1.3), MARBLE);   // the marble over the bank (mitred: the top and its strip read as one)
    FRONTS.forEach((F) => {                                                                // full size: one line where two fronts meet, no border
      const burl = F.kind === "door" || F.kind === "pullout";
      o += RE(F.x0, F.h0, F.x1, F.h1, t * 1.1, burl ? VEN : FF);
      if (F.kind === "door") o += bar(K.door.x, K.door.h, K.door.len, true, t);
      if (F.kind === "pullout") o += bar((F.x0 + F.x1) / 2, K.pullOutHandle.h, K.pullOutHandle.len, false, t);   // the marble drawers have no handles: push-to-open
    });
    if (MF && EB) o += RE(bank[0], K.clear, bank[1], K.counter, t * 2.4, "none");             // the marble's outline: it stands 1 in proud
    o += bowl(AX, t, (x) => x);
    o += RE(AX - 30, K.spout.h - 15, AX + 30, K.spout.h + 45, t, "#fff") + RE(AX - 11, K.spout.h - 40, AX + 11, K.spout.h - 15, t, "#fff");
    o += LN(-150, E(0), L + 150, E(0), t * 3.5);                                           // floor
    o += LN(AX, E(K.spout.h + 90), AX, E(K.counter - 20), t * 0.6, `stroke="${DIM}" ${cen(t)}`);
    if (SP !== AX) o += LN(SP, E(K.spout.h + 90), SP, E(K.counter - 20), t * 0.6, `stroke="${THIN}" ${cen(t)}`);
    return o;
  }

  // ═════════════ PLAN ═════════════
  function plan(t) {
    let o = RC(-150, -40, L + 150, 0, 0, `url(#hatchV${id})`, 'stroke="none"') + LN(-150, 0, L + 150, 0, t * 1.6);
    o += RC(0, 0, L, DE, t * 1.2, VEN);
    o += RC(V.marble[0], 0, V.marble[1], D + K.over, t * (EB ? 2.4 : 1.3), MARBLE);
    if (EB) o += LN(V.marble[0], D - K.slab, V.marble[1], D - K.slab, t * 0.6, `stroke="${THIN}" ${dash(t)}`);   // the marble front's thickness, under the top
    (V.doors || []).forEach(([a, b, kind]) => {                                            // the door's and the pull-out's fronts, their handles
      o += LN(a, DE - 18, b, DE - 18, t * 0.6, dash(t));
      if (kind === "door") { const w = b - a, n = 20, P = (k) => { const u = (k / n) * Math.PI / 2; return [a + w * Math.cos(u), DE + w * Math.sin(u)]; };
        if (V.swing) o += PT(`M ${Array.from({ length: n + 1 }, (_, k) => P(k).map(f).join(" ")).join(" L ")} L ${a} ${DE}`, t * 0.7, "none", dash(t));
        o += RC(K.door.x - 6, DE + 24, K.door.x + 6, DE + 36, t, "#fff") + LN(K.door.x, DE, K.door.x, DE + 24, t); }
      else { const c = (a + b) / 2, l = K.pullOutHandle.len / 2; o += RC(c - l - 14, DE + 24, c + l + 14, DE + 36, t, "#fff") + LN(c - l, DE, c - l, DE + 24, t) + LN(c + l, DE, c + l, DE + 24, t); }
    });
    const r = K.bowl.d / 2;
    o += `<circle cx="${AX}" cy="${K.bowl.c}" r="${r}" fill="#fff" stroke-width="${f(t * 1.2)}"/><circle cx="${AX}" cy="${K.bowl.c}" r="${r - 12}" stroke-width="${f(t * 0.5)}"/>`;
    o += `<circle cx="${AX}" cy="${K.bowl.c}" r="22" stroke-width="${f(t * 0.8)}"/>`;
    o += RC(AX - 11, 0, AX + 11, K.spout.reach, t, "#fff");
    o += LN(AX, -90, AX, D + K.over + 90, t * 0.6, `stroke="${DIM}" ${cen(t)}`);
    if (SP !== AX) o += LN(SP, -90, SP, D + K.over + 90, t * 0.6, `stroke="${THIN}" ${cen(t)}`);
    return o;
  }

  // the mitred corner (scheme C): ply sub-top, the slab mitred at its front edge, and a fixed marble strip the same
  // thickness running down the front from the counter to the top drawers, mitred to meet it — one corner, flush
  function mitreCorner(x0, t) {
    const T = K.slab, s0 = K.top2[1];
    let o = RE(x0, K.top, D - T, K.top + K.sub, t * 0.8, VEN);                                       // ply sub-top
    o += PT(`M ${f(x0)} ${f(E(K.counter))} L ${f(D)} ${f(E(K.counter))} L ${f(D - T)} ${f(E(K.counter - T))} L ${f(x0)} ${f(E(K.counter - T))} Z`, t * 1.2, MARBLE);   // the slab
    o += PT(`M ${f(D - T)} ${f(E(K.counter - T))} L ${f(D)} ${f(E(K.counter))} L ${f(D)} ${f(E(s0))} L ${f(D - T)} ${f(E(s0))} Z`, t * 1.2, MARBLE);   // the front strip
    return o;
  }

  // ═════════════ SECTION A–A, on the faucet axis ═════════════
  function section(t) {
    const P = (d) => d;                                                    // depth from the wall is x here
    let o = RC(-60, E(K.spout.h + 120), 0, E(0), 0, `url(#hatchV${id})`, 'stroke="none"') + LN(0, E(K.spout.h + 120), 0, E(0), t * 1.6);
    o += LN(-60, E(0), D + 60, E(0), t * 3.5);
    // hanging rail, back, top, bottom, face
    o += RE(0, K.top - 100, 18, K.top - 40, t, VEN);
    o += RE(18, BOT + 18, 30, K.top - 18, t * 0.8, VEN);
    o += RE(0, K.top - 18, K.mitre ? D - K.slab : D, K.top, t, VEN) + RE(0, BOT, D - K.front, BOT + 18, t, VEN);
    if (K.mitre) o += mitreCorner(0, t);
    else {
      // sub-top, slab, and the mitred apron that hides both edges
      o += RE(0, K.top, D + K.over - K.slab, K.top + K.sub, t * 0.8, VEN);
      o += PT(`M 0 ${f(E(K.counter))} L ${f(D + K.over)} ${f(E(K.counter))} L ${f(D + K.over)} ${f(E(K.top))} L ${f(D + K.over - K.slab)} ${f(E(K.top))} L ${f(D + K.over - K.slab)} ${f(E(K.counter - K.slab))} L 0 ${f(E(K.counter - K.slab))} Z`, t * 1.2, MARBLE);
      o += LN(D + K.over - K.slab, E(K.counter - K.slab), D + K.over, E(K.counter), t * 0.6);
    }
    // top drawer: cut if the pipe goes through it, seen beyond if the pipe drops beside it
    const box = (h0, h1, cut, low) => {
      let g = RE(D - 18, h0 + gap, D, h1 - gap, t, FF) + RE(D - K.front, h0 + gap, D - 18, h1 - gap, t * 0.7, VEN);   // the front: marble on its backing, full size
      const b0 = h0 + 30, b1 = low || h1 - 30;
      if (cut) g += RE(330, b0, D - K.front, b0 + 12, t * 0.8, VEN) + RE(330, b0, 345, b1, t * 0.8, VEN)
        + RE(92, b0, 330, b1, t * 0.6, "none", dash(t));
      else g += RE(92, b0, D - K.front, b1, t * 0.6, "none", dash(t));
      return g;
    };
    o += box(K.top2[0], K.top2[1], SP !== AX);
    o += box(K.big[0], K.big[1], true, K.bigSide);
    { const I = K.inner;
      o += RE(D - 58, I.h0, D - 40, I.h1, t, VEN);                                          // its front (inside — veneer)
      o += RE(I.notchD, I.bot, D - 58, I.bot + 12, t * 0.8, VEN) + RE(I.notchD, I.bot, I.notchD + 12, I.side, t * 0.8, VEN);
      o += RE(I.back, I.bot, I.notchD, I.side, t * 0.6, "none", dash(t)); }
    // waste and trap, back to the wall
    const c = K.bowl.c, wr = 20;
    o += PT(`M ${c - wr} ${f(E(K.counter))} L ${c - wr} ${f(E(430))} A 70 70 0 0 0 ${c - 140 + wr} ${f(E(430))} L ${c - 140 + wr} ${f(E(K.trap - wr))} L 0 ${f(E(K.trap - wr))}`
      + ` M ${c + wr} ${f(E(K.counter))} L ${c + wr} ${f(E(430))} A 110 110 0 0 1 ${c - 140 - wr} ${f(E(430))} L ${c - 140 - wr} ${f(E(K.trap + wr))} L 0 ${f(E(K.trap + wr))}`, t * 0.9, "none", `stroke="${THIN}"`);
    if (EB) o += LN(DE, E(K.clear), DE, E(K.top), t * 0.9, `stroke="${DIM}" ${dash(t * 1.2)}`);   // the burl end beyond: its front, 1 in behind the marble
    // bowl, spout, support
    o += bowl(c, t, (x) => x);
    o += PT(`M 0 ${f(E(K.spout.h + 30))} L ${K.spout.reach - 25} ${f(E(K.spout.h + 30))} Q ${K.spout.reach} ${f(E(K.spout.h + 30))} ${K.spout.reach} ${f(E(K.spout.h))} L ${K.spout.reach} ${f(E(K.spout.h - 25))} L ${K.spout.reach - 22} ${f(E(K.spout.h - 25))} L ${K.spout.reach - 22} ${f(E(K.spout.h + 8))} L 0 ${f(E(K.spout.h + 8))} Z`, t, "#fff");
    if (V.support) o += RE(0, 0, D - K.setback, K.clear, t, "#fff", dash(t));
    return o;
  }

  // ═════════════ DETAIL 1 — the marble edge, 1:2 ═════════════
  function edge(t) {
    const x0 = D - 70, x1 = D + K.over;
    if (K.mitre) {
      let o = RE(x0, K.top - 18, D - K.front - 1, K.top, t, VEN);                                // carcass top, stopping behind the strip
      o += mitreCorner(x0, t);
      o += RE(D - 18, K.top2[1] - 28, D, K.top2[1] - gap, t, FF) + RE(D - K.front, K.top2[1] - 28, D - 18, K.top2[1] - gap, t * 0.7, VEN);   // the top drawer's front, straight under it
      o += LN(x0, E(K.counter + 6), x0, E(K.top2[1] - 30), t * 0.5, dash(t));               // break line
      if (EB) o += LN(DE, E(K.counter), DE, E(K.top2[1] - 30), t * 0.9, `stroke="${DIM}" ${dash(t * 1.3)}`);   // the burl end's front, beyond
      return o;
    }
    let o = RE(x0, K.top - 18, D, K.top, t, VEN);                                          // carcass top
    o += RE(D - 18, K.top - K.rail, D, K.top - 18, t, FF);                                // top rail
    o += RE(D - 18, K.top - 55, D, K.top - K.rail - gap, t, FF, dash(t));                // drawer front, below
    o += RE(x0, K.top, x1 - K.slab, K.top + K.sub, t * 0.8, VEN);                         // ply sub-top
    o += PT(`M ${x0} ${f(E(K.counter))} L ${x1} ${f(E(K.counter))} L ${x1} ${f(E(K.top))} L ${x1 - K.slab} ${f(E(K.top))} L ${x1 - K.slab} ${f(E(K.counter - K.slab))} L ${x0} ${f(E(K.counter - K.slab))}`, t * 1.2, MARBLE);
    o += LN(x1 - K.slab, E(K.counter - K.slab), x1, E(K.counter), t * 0.7);              // the mitre
    o += LN(x0, E(K.counter + 6), x0, E(K.top - 60), t * 0.5, dash(t));                  // break line
    return o;
  }

  // ═════════════ DETAIL 2 — the big drawer in plan, notched round the trap ═════════════
  function udrawer(t) {
    const x0 = open[0] + 13, x1 = open[1] - 13, d0 = 92, d1 = D - K.front, n0 = AX - 100, n1 = AX + 100, nd = 330;
    let o = PT(`M ${x0} ${d0} L ${n0} ${d0} L ${n0} ${nd} L ${n1} ${nd} L ${n1} ${d0} L ${x1} ${d0} L ${x1} ${d1} L ${x0} ${d1} Z`, t * 1.2, VEN);
    o += PT(`M ${x0 + 15} ${d0 + 15} L ${n0 - 15} ${d0 + 15} L ${n0 - 15} ${nd + 15} L ${n1 + 15} ${nd + 15} L ${n1 + 15} ${d0 + 15} L ${x1 - 15} ${d0 + 15} L ${x1 - 15} ${d1 - 15} L ${x0 + 15} ${d1 - 15} Z`, t * 0.5);
    o += RC(bank[0], D - 18, bank[1], D, t, FF) + RC(bank[0], d1, bank[1], D - 18, t * 0.7, VEN);                                   // the front
    { const io = innerOutline(open, AX, D);
      o += PT(io.path, t * 0.9, "none", `stroke="${DIM}" ${dash(t)}`) + RC(x0 + 18, D - 58, x1 - 18, D - 40, t * 0.9, "none", `stroke="${DIM}"`); }
    o += `<circle cx="${AX}" cy="${K.bowl.c}" r="20" fill="#fff" stroke-width="${f(t)}"/>`;
    o += PT(`M ${AX} ${K.bowl.c} L ${AX} ${K.bowl.c - 140} L ${AX} 0`, t * 2.6, "none", `stroke="${THIN}"`);
    o += LN(open[0] - 60, 0, open[1] + 60, 0, t * 1.6);
    o += LN(AX, -40, AX, D + 40, t * 0.6, `stroke="${DIM}" ${cen(t)}`);
    return o;
  }

  // ═════════════ SHEET ═════════════
  window.DK.begin(V.key);
  let s = frame();
  s += `<defs><pattern id="hatchV${id}" patternUnits="userSpaceOnUse" width="40" height="40" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="40" stroke="#9a9a9a" stroke-width="5"/></pattern></defs>`;

  // FRONT 1:10
  const sc = 10, oyE = 30;
  s += heading(18, 17, "FRONT", `1:${sc} · ${V.headline}`, 170);
  const v = view(34, oyE, sc, "Vanity front"), t = v.w(0.12);
  s += v.g(front(t), 0.3);
  const yF = v.Y(E(0));
  s += chainH(V.stations.map(v.X), yF + 5.5, V.spans, { from: yF + 1, size: 1.25 });
  s += chainH([bank[0], SP, bank[1]].map(v.X), yF + 11.5, [SP - bank[0], bank[1] - SP], { from: yF + 1, size: 1.25 });
  s += chainH([v.X(0), v.X(L)], yF + 17.5, [`${L} OVERALL`], { from: yF + 1, size: 1.35 });
  const hs = FLOOR ? [0, K.big[0], K.big[1], K.top2[0], K.top2[1], K.top, K.counter] : [0, K.clear, K.big[1], K.top, K.counter];
  s += chainV(hs.map((h) => v.Y(E(h))), v.X(L) + 6, hs.slice(1).map((h, i) => h - hs[i]), { from: v.X(L) + 1, size: 1.25 });
  if (EB) {
    s += chainV([0, K.clear, K.counter, K.counter + K.bowl.h].map((h) => v.Y(E(h))), v.X(L) + 14, [`${K.clear}`, `${K.counter - K.clear} VANITY`, `${K.bowl.h}`], { from: v.X(L) + 1, size: 1.4 });
    s += chainV([K.clear, K.counter + K.bowl.h].map((h) => v.Y(E(h))), v.X(L) + 21, [`${K.counter + K.bowl.h - K.clear} WITH THE SINK`], { from: v.X(L) + 15, size: 1.4 });
  } else s += chainV([v.Y(E(0)), v.Y(E(K.counter)), v.Y(E(K.counter + K.bowl.h))], v.X(L) + 14, [`${K.counter} COUNTER`, K.bowl.h], { from: v.X(L) + 1, size: 1.3 });
  FRONTS.forEach((F, i) => (s += bubble(v.X((F.x0 + F.x1) / 2), v.Y(E((F.h0 + F.h1) / 2)), i + 1)));
  s += text(v.X(AX) + 1.2, v.Y(E(K.spout.h + 90)) + 1.5, "FAUCET AXIS", { size: 1.35, fill: DIM });
  if (SP !== AX) s += text(v.X(SP) - 1.2, v.Y(E(K.spout.h + 90)) + 1.5, "VANITY CENTRE", { size: 1.35, fill: THIN, anchor: "end" });

  // SECTION A–A 1:10
  s += heading(214, 17, "SECTION A–A", "ON THE FAUCET AXIS · 1:10", 76);
  const vs = view(228, oyE, sc, "Vanity section"), ts = vs.w(0.12);
  s += vs.g(section(ts), 0.3);
  s += EB ? chainH([vs.X(0), vs.X(DE), vs.X(D)], yF + 5.5, [`${DE} BURL ENDS`, EB], { from: yF + 1, size: 1.2 }) : chainH([vs.X(0), vs.X(D - K.setback), vs.X(D), vs.X(D + K.over)], yF + 5.5, V.support ? [D - K.setback, K.setback, K.over] : ["", "", K.over || ""], { from: yF + 1, size: 1.2 });
  s += chainH([vs.X(0), vs.X(D)], yF + 11.5, [`${D} MARBLE`], { from: yF + 1, size: 1.3 });
  s += chainV([0, K.trap, K.top - 100, K.top - 40].map((h) => vs.Y(E(h))), vs.X(0) - 9, [K.trap, "", 60], { from: vs.X(0) - 7, size: 1.15 });
  if (EB) s += chainV([0, K.counter, K.counter + K.bowl.h].map((h) => vs.Y(E(h))), vs.X(D) + 6, [`${K.counter} TO THE MARBLE`, K.bowl.h], { from: vs.X(D) + 1, size: 1.2 });
  [[1, 9, K.top - 70], [2, 470, (K.big[0] + K.bigSide) / 2 + 20], [3, 150, 520 + 14], [4, 260, 95], [5, 150, K.spout.h + 70], [6, 400, K.top + 10], [7, 470, (K.inner.h0 + K.inner.h1) / 2]].forEach(([n, d, h]) => {
    if (n === 4 && !V.support) return;
    s += bubble(vs.X(d), vs.Y(E(h)), String.fromCharCode(64 + n));
  });

  // PLAN 1:10
  s += heading(18, 170, "PLAN", `1:${sc} · FROM ABOVE · WALL AT THE TOP`, 170);
  const vp = view(34, 184, sc, "Vanity plan"), tp = vp.w(0.12);
  s += vp.g(plan(tp), 0.3);
  s += cutMark(vp.X(AX) - 3, vp.Y(-55), "A", "up") + cutMark(vp.X(AX) - 3, vp.Y(D + K.over + 45), "A", "down");
  s += K.over ? chainV([vp.Y(0), vp.Y(D), vp.Y(D + K.over)], vp.X(0) - 5, [D, K.over], { from: vp.X(0) - 1, size: 1.2 })
    : EB ? chainV([vp.Y(0), vp.Y(DE)], vp.X(0) - 5, [`${DE} BURL ENDS`], { from: vp.X(0) - 1, size: 1.3 }) + chainV([vp.Y(0), vp.Y(D)], vp.X(L) + 6, [`${D} MARBLE`], { from: vp.X(V.marble[1]) + 1, size: 1.3 })
      + chainV([vp.Y(DE), vp.Y(D)], vp.X(V.marble[0]) - 10, [EB], { from: vp.X(V.marble[0]) - 8, size: 1.3 })
      + note(vp.X(V.marble[1]), vp.Y(D - 10), vp.X(V.marble[1]) + 6, vp.Y(D) + 5, "MARBLE STANDS 1 IN PROUD", "OF THE BURL ENDS")
    : chainV([vp.Y(0), vp.Y(D)], vp.X(0) - 5, [`${D} TOP AND FRONTS FLUSH`], { from: vp.X(0) - 1, size: 1.2 });
  if (SP !== AX) s += chainH([vp.X(SP), vp.X(AX)], vp.Y(570), [`${AX - SP} OFF CENTRE`], { from: vp.Y(560), size: 1.25 });
  else s += chainH([vp.X(V.marble[0]), vp.X(AX), vp.X(V.marble[1])], vp.Y(570), [AX - V.marble[0], V.marble[1] - AX], { from: vp.Y(560), size: 1.25 });

  // DETAIL 2 — U drawer, 1:15
  s += heading(214, 170, "DETAIL 2 · THE BIG DRAWER", "PLAN · 1:15 · INNER DRAWER DASHED", 76);
  const vu = view(214 + (76 - (open[1] - open[0] + 120) / 15) / 2 - (open[0] - 60) / 15, 190, 15, "Vanity drawer"), tu = vu.w(0.12);
  s += vu.g(udrawer(tu), 0.3);
  s += chainH([vu.X(AX - 100), vu.X(AX + 100)], vu.Y(0) - 2.5, [200], { from: vu.Y(0) - 0.5, size: 1.1 });
  s += chainV([vu.Y(92), vu.Y(330)], vu.X(open[1] + 13) + 4, [238], { from: vu.X(open[1] - 13) + 1, size: 1.1 });

  // ── the right-hand column: detail 1, fronts, materials, open ──
  const RX = 302;
  s += heading(RX, 17, "DETAIL 1 · THE MARBLE EDGE", K.mitre ? EB ? "SECTION · 1:2 · ONE MITRED CORNER · THE BURL END BEYOND, 1 IN BEHIND" : "SECTION · 1:2 · ONE MITRED CORNER, FRONTS FLUSH" : "SECTION · 1:2", 108);
  const ve = view(RX + 4 - (D - 70) / 2, 30 - E(K.counter + 10) / 2, 2, "Vanity edge"), te = ve.w(0.12);
  s += ve.g(edge(te), 0.3);
  s += chainV([ve.Y(E(K.top)), ve.Y(E(K.top + K.sub)), ve.Y(E(K.counter))], ve.X(D + K.over) + 5, [K.sub, K.slab], { from: ve.X(D + K.over) + 1, size: 1.15 });
  s += chainV([ve.Y(E(K.top)), ve.Y(E(K.counter))], ve.X(D + K.over) + 11, [K.counter - K.top], { from: ve.X(D + K.over) + 1, size: 1.2 });
  if (K.over) s += chainH([ve.X(D), ve.X(D + K.over)], ve.Y(E(K.top)) + 5, [K.over], { from: ve.Y(E(K.top)) + 1, size: 1.15 });
  if (EB) s += chainH([ve.X(DE), ve.X(D)], ve.Y(E(K.counter)) - 2.5, [EB], { from: ve.Y(E(K.counter)) - 0.5, size: 1.3 });
  if (K.mitre) s += chainV([ve.Y(E(K.top2[1])), ve.Y(E(K.counter))], ve.X(D) + 17, [`${K.counter - K.top2[1]} STRIP`], { from: ve.X(D) + 1, size: 1.2 });
  (K.mitre
    ? [["MARBLE SLAB 18, MITRED", ve.X(D - 40), ve.Y(E(K.counter - 9))], ["BWP PLY SUB-TOP 20", ve.X(D - 40), ve.Y(E(K.top + 10))], [`FIXED MARBLE STRIP 18 × ${K.counter - K.top2[1]}`, ve.X(D - 9), ve.Y(E(K.top + 10))],
       ["CARCASS TOP 18", ve.X(D - 40), ve.Y(E(K.top - 9))], ["TOP DRAWER, FULL SIZE, FLUSH", ve.X(D - 9), ve.Y(E(K.top2[1] - 16))]]
    : [["MARBLE SLAB 18", ve.X(D - 40), ve.Y(E(K.counter - 9))], ["BWP PLY SUB-TOP 20", ve.X(D - 40), ve.Y(E(K.top + 10))], ["MITRED APRON, 18 × 38", ve.X(D + K.over - 9), ve.Y(E(K.top + 12))],
       ["CARCASS TOP 18", ve.X(D - 40), ve.Y(E(K.top - 9))], ["TOP RAIL", ve.X(D - 9), ve.Y(E(K.top - 28))]]).forEach(([l, x, y], i) => {
    const ty = 36 + i * 5;
    s += `<path d="M ${f(x)} ${f(y)} L ${RX + 66} ${f(ty - 0.6)} L ${RX + 69} ${f(ty - 0.6)}" fill="none" stroke="${INK}" stroke-width="0.12"/><circle cx="${f(x)}" cy="${f(y)}" r="0.4" fill="${INK}"/>`;
    s += text(RX + 70, ty, l, { size: 1.45 });
  });

  s += heading(RX, 90, "FRONTS", "FULL SIZE, NO BORDERS · ONLY A 1/16 IN HAIRLINE BETWEEN THEM", 108);
  s += text(RX, 102, "No.", { size: 1.4, fill: THIN }) + text(RX + 8, 102, "WHAT", { size: 1.4, fill: THIN }) + text(RX + 60, 102, "W × H", { size: 1.4, fill: THIN }) + text(RX + 108, 102, "FT-IN", { size: 1.4, fill: THIN, anchor: "end" });
  FRONTS.forEach((F, i) => {
    const y = 106.5 + i * 4.1, what = F.kind === "door" ? "Cupboard door, upright handle" : F.kind === "pullout" ? "Pull-out, handle across" : (F.kind === "top" ? "Top drawer, push-open" : "Big drawer, U-box, push-open") + (MF ? " · marble" : "");
    s += text(RX, y, String(i + 1), { size: 1.55, weight: 700 }) + text(RX + 8, y, what, { size: 1.55 });
    s += text(RX + 60, y, `${Math.round(F.w)} × ${Math.round(F.h)}`, { size: 1.55 });
    s += text(RX + 108, y, `${mmToFt(F.w)} × ${mmToFt(F.h)}`, { size: 1.45, fill: THIN, anchor: "end" });
  });

  { const y = 106.5 + FRONTS.length * 4.1, iw = open[1] - open[0] - 62, ih = K.inner.h1 - K.inner.h0;
    s += text(RX, y, `${FRONTS.length}a`, { size: 1.55, weight: 700 }) + text(RX + 8, y, "Inner drawer, finger scoop", { size: 1.55, fill: DIM });
    s += text(RX + 60, y, `${iw} × ${ih}`, { size: 1.55, fill: DIM }) + text(RX + 108, y, `${mmToFt(iw)} × ${mmToFt(ih)}`, { size: 1.45, fill: THIN, anchor: "end" }); }
  const my = 110 + (FRONTS.length + 1) * 4.1 + 6;
  s += heading(RX, my, "MATERIALS", "THE ROOM'S PALETTE — NOTHING NEW", 108);
  (V.materials || [["Top", "Beige-gold marble, the bathroom stone. 18 slab"],
   ["", "on a 20 BWP sub-top, mitred 38 apron, polished."],
   ["Carcass", "18 BWP / marine ply, teak veneer both faces."],
   ["", "Every edge sealed — it stands in a wet room."],
   ["Fronts", "18 BWP, teak veneer, 6 solid teak lipping."],
   ...(V.ledges ? [["Ledge", `The ${V.ledges} veneer top: solid teak nosing,`], ["", "sealed like a worktop. Marble stops at the bank."]] : []),
   ["Runners", "Undermount, full extension. Drawers push-to-open —"],
   ["", "no handles on them; the doors keep cup pulls."],
   ["Fittings", "Chrome — already bought. Door cup pulls to match."],
   ["Hanging", "18 ply cleat on the wall, 700–760 high."],
   ["Inner", "A U-box on its own runners, above the big"],
   ["", "drawer's low sides."]])
    .forEach(([a, b], i) => (s += text(RX, my + 11 + i * 3.9, a, { size: 1.5, weight: 700 }) + text(RX + 15, my + 11 + i * 3.9, b, { size: 1.5 })));

  // key to the section, and notes, along the foot
  s += heading(18, 262, "SECTION KEY", "", 70);
  [["A", "Hanging cleat"], ["B", "Big drawer, U-box"], ["C", "Waste Ø40 and P-trap"], ["D", "Support, set back 76"], ["E", "Wall spout"], ["F", "Ply sub-top"], ["G", "Inner drawer"]]
    .filter(([k]) => V.support || k !== "D")
    .forEach(([k, l], i) => (s += bubble(20 + (i % 3) * 24, 270 + Math.floor(i / 3) * 6, k) + text(23.5 + (i % 3) * 24, 270.7 + Math.floor(i / 3) * 6, l, { size: 1.4 })));

  s += heading(96, 262, "NOTES", `REVISION ${V.rev.split(" ")[0]}`, 190);
  V.notes.forEach((n, i) => (s += text(96 + (i >= 4 ? 96 : 0), 270 + (i % 4) * 4.2, n, { size: 1.45, fill: n.startsWith("OPEN") ? "#b3261e" : INK })));

  s += titleBlock({ title: V.title, sub: V.sub, date: V.date || K.date, rev: V.rev, dwg: V.dwg, scale: "AS NOTED @ A3" });
  window.DRAWINGS[V.key] = { title: `${V.name} · ${V.dwg}`, svg: sheet(s), model: true };
}

buildVanity({
  key: "vanity-c", dwg: "AST-DR-021", name: "Vanity — scheme C (final)", date: "14.12.2026", rev: "7 — full-size fronts; door left, pull-out right",
  title: "VANITY — SCHEME C", sub: "Floating · 2 ft tall, 2 ft 4 in with the sink · marble 1 in proud",
  headline: "FLOATING, 6 IN OFF THE FLOOR · 2 FT TALL, 2 FT 4 IN WITH THE SINK · THE MARBLE BANK STANDS 1 IN PROUD OF THE BURL ENDS",
  bank: [457, 1371], marble: [457, 1371], support: null, marbleFront: true, ledges: "two", pullouts: true, dims: VANITY_C,
  doors: [[0, 457, "door"], [1371, 1524, "pullout"]],
  stations: [0, 457, 1371, 1524], spans: [457, "914 MARBLE", 153],
  materials: [
    ["Top", "Beige-gold marble, the bathroom stone. 18 slab"], ["", "on a 20 BWP sub-top, mitred at the front edge into"],
    ["", "a fixed 18 marble strip: one corner."],
    ["Bank", "The same beige marble on every drawer front, full"], ["", "size, 18 on 7 ply, the edges turned back 1 in and"],
    ["", "mitred, so a front reads as solid 1 in stone."],
    ["Ends", "9292 burl veneer, polished dark and red, gloss,"], ["", "edges sealed. Left a door, right a pull-out."],
    ["Hanging", `18 ply cleat ${VANITY_C.top - 100}–${VANITY_C.top - 40} and concealed steel brackets`], ["", "into the wall: the stone is heavy. Nothing on the floor."],
    ["Ledges", "The two veneer tops: solid nosing, sealed."],
    ["Runners", "Drawers: undermount, push-to-open. Pull-outs:"], ["", "heavy full-extension. Door: 3 soft-close hinges."],
    ["Handles", "Chrome bars: upright on the door, across the pull-out."]],
  notes: [
    "Rev 7 (owner, 14 Dec): no borders. Every front is full",
    "size, edge to edge; one 1/16 in hairline between fronts.",
    "The left end is a cupboard: hinges on the left, handle",
    "by the marble. The right end pulls out, handle across.",
    "Floats 6 in off the floor; 2 ft tall, 2 ft 4 in with the",
    "sink. The marble stands 1 in proud — see sheet 2.",
    "OPEN — marble front thickness and its bond to the drawer",
    "boxes, and the brackets' size: stone supplier to confirm.",
  ],
});

// ═════════════ SHEET 2 — the step: the marble 1 in proud of the burl, in 3D and at half size ═════════════
(function () {
  if (!window.ISO) return;                                                // needs drawings/iso.js
  const { INK, THIN, f, text, view, chainH, chainV, note, heading, frame, titleBlock, sheet } = window.DK;
  const K = { ...VANITY, ...VANITY_C }, D = K.D, DE = D - K.endBack, L = K.L, b0 = 457, b1 = 1371, AX = K.AX, T = K.slab;
  const MARBLE = "#efede7", VEN = "#9a7266";
  window.DK.begin("vanity-c-details");
  let s = frame();

  // ── 3D, seen from above and to the right: every part a prism, hidden lines removed ──
  const ring = (x0, d0, x1, d1) => [[x0, -d1], [x1, -d1], [x1, -d0], [x0, -d0]];           // the room side faces the viewer (−y)
  const circ = (r, n = 48) => Array.from({ length: n }, (_, i) => [AX + r * Math.cos((2 * Math.PI * i) / n), -K.bowl.c + r * Math.sin((2 * Math.PI * i) / n)]);
  const S = [];
  const box = (x0, d0, z0, x1, d1, z1, o = {}) => S.push({ ring: ring(x0, d0, x1, d1), z0, z1, ...o });
  box(0, 0, K.clear, b0, DE, K.top); box(b1, 0, K.clear, L, DE, K.top);                     // the two burl ends
  box(b0, 0, K.clear, b1, D, K.counter);                                                  // the marble bank, 1 in proud, 1½ in taller
  const R = K.bowl.d / 2, H = K.bowl.h, prof = [[0.42, 0], [0.6, 0.06], [0.76, 0.18], [0.88, 0.36], [0.96, 0.6], [1, 0.85], [1, 1]];
  const spout = []; const boxS = (x0, d0, z0, x1, d1, z1) => spout.push({ ring: ring(x0, d0, x1, d1), z0, z1 });
  boxS(AX - 11, 0, K.spout.h + 8, AX + 11, K.spout.reach, K.spout.h + 30); boxS(AX - 11, K.spout.reach - 22, K.spout.h - 25, AX + 11, K.spout.reach, K.spout.h + 8);
  const ln = (x0, z0, x1, z1, d, w = 0) => ({ n: [0, -1, 0], w, pts: [[x0, -d, z0], [x1, -d, z1]] });
  const dec = [ln(b0, K.top, b1, K.top, D), ln(b0, K.top2[0], b1, K.top2[0], D), ln(AX, K.top2[0], AX, K.top, D)];    // the joints: one line each
  const hand = (x0, z0, x1, z1) => dec.push({ n: [0, -1, 0], closed: true, w: 1, pts: [[x0, -DE, z0], [x1, -DE, z0], [x1, -DE, z1], [x0, -DE, z1]] });
  hand(K.door.x - 7, K.door.h - 94, K.door.x + 7, K.door.h + 94); hand((b1 + L) / 2 - 62, K.pullOutHandle.h - 7, (b1 + L) / 2 + 62, K.pullOutHandle.h + 7);
  s += heading(18, 17, "FROM ABOVE, IN 3D", "ISOMETRIC · THE MARBLE STANDS IN FRONT OF THE BURL AND ABOVE IT", 262);
  const sc = 8.2, m = window.ISO.render({ faces: window.ISO.build(S, dec), beads: [], lines: [] }, { scale: sc, eps: 0.35, lineScale: 1 });
  const ox = 24 - m.bbox[0] + 24, oy = 34 - m.bbox[1], at = ([x, d, z]) => { const q = window.ISO.proj([x, -d, z]); return [ox + q[0] / sc, oy + q[1] / sc]; };
  s += `<g transform="translate(${f(ox)} ${f(oy)})">${m.svg}</g>`;
  // the bowl: the outline of its turned shape, its rim and the water line inside; then the spout over it
  { const hull = (pts) => { const q = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
      const half = (l) => { const h = []; l.forEach((p) => { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); }); h.pop(); return h; };
      return half(q).concat(half(q.reverse())); };
    const poly = (P, w, fill = "#fff") => `<path d="M ${P.map(([x, y]) => `${f(x)} ${f(y)}`).join(" L ")} Z" fill="${fill}" stroke="${INK}" stroke-width="${w}"/>`;
    const lvl = (r, z) => circ(r, 96).map(([x, y]) => at([x, -y, z]));
    s += poly(hull(prof.flatMap(([k, u]) => lvl(R * k, K.counter + H * u))), 0.38) + poly(lvl(R, K.counter + H), 0.25) + poly(lvl(R - 12, K.counter + H), 0.2) + poly(lvl(22, K.counter + 14), 0.13);
    const q = window.ISO.render({ faces: window.ISO.build(spout, []), beads: [], lines: [] }, { scale: sc, eps: 0.2, lineScale: 1 });
    spout.forEach((b) => (s += poly(hull(b.ring.flatMap(([x, y]) => [at([x, -y, b.z0]), at([x, -y, b.z1])])), 0.1)));
    s += `<g transform="translate(${f(ox)} ${f(oy)})">${q.svg}</g>`; }
  // the floor below, dashed, so the 6 in gap reads
  { const q = [[0, DE, 0], [b0, DE, 0], [b0, D, 0], [b1, D, 0], [b1, DE, 0], [L, DE, 0], [L, 0, 0]].map(at); s += `<path d="M ${q.map(([x, y]) => `${f(x)} ${f(y)}`).join(" L ")}" fill="none" stroke="${THIN}" stroke-width="0.2" stroke-dasharray="1.6 1.1"/>`;
    [[0, DE], [b0, D], [b1, D], [L, DE], [L, 0]].forEach(([x, d]) => { const a = at([x, d, 0]), b = at([x, d, K.clear]); s += `<line x1="${f(a[0])}" y1="${f(a[1])}" x2="${f(b[0])}" y2="${f(b[1])}" stroke="${THIN}" stroke-width="0.13" stroke-dasharray="0.8 0.8"/>`; }); }
  const say = (p, dx, dy, a, b, an) => { const [x, y] = at(p); s += note(x, y, x + dx, y + dy, a, b, an); };
  say([b1, D - 8, 420], -14, 62, "MARBLE STANDS 1 IN PROUD", "OF THE BURL ENDS, BOTH SIDES");
  say([b1, 330, 745], 40, -36, "AND 1½ IN ABOVE IT", "THE SLAB AND ITS STRIP");
  say([L, 200, K.clear - 70], 4, 26, "6 IN CLEAR", "THE FLOOR IS DASHED");
  say([200, DE, 300], -8, 46, "CUPBOARD", "HINGES LEFT, HANDLE BY THE MARBLE");
  say([(b1 + L) / 2, DE, 250], 24, 40, "PULL-OUT", "HANDLE ACROSS");
  say([700, D, 300], -10, 52, "MARBLE BANK", "FACE AND DRAWER FRONTS");

  // ── the step in plan, 1:2, cut at 400 up: the burl end's front, the bank's side, the marble and its return ──
  s += heading(302, 17, "THE STEP, FROM ABOVE", "PLAN · 1:2 · CUT THROUGH THE DRAWERS", 108);
  {
    const v = view(312 - 0, 33 - (D - 100) / 2, 2, "Vanity step plan"), t = v.w(0.12), X0 = -70;       // x from the joint, burl to the left
    const RC = (a, b, c, d, fill, w = 1.2, x = "") => `<rect x="${a}" y="${b}" width="${c - a}" height="${d - b}" fill="${fill}" stroke-width="${f(t * w)}" ${x}/>`;
    let o = RC(0 + 70 + X0 - X0 - 70, D - 90, 0, D - 90, "none");
    const j = 80;                                                                                   // where the joint falls on the detail
    o = RC(0, DE - 18, j - 2, DE, VEN) + RC(j - 20, D - 95, j - 2, DE - 21, VEN, 1);                   // the burl front, the end's own side
    o += RC(j, D - 95, j + 18, D - T, VEN, 1);                                                       // the bank's ply side
    o += `<path d="M ${j} ${D - T - 27} L ${j} ${D} L ${j + 80} ${D} L ${j + 80} ${D - T} L ${j + T} ${D - T} L ${j + T} ${D - T - 0.01} Z" fill="${MARBLE}" stroke-width="${f(t * 2)}"/>`;
    o = RC(0, DE - 18, j - 2, DE, VEN) + RC(j - 20, D - 95, j - 2, DE - 21, VEN, 1) + RC(j, D - 95, j + 18, D - K.front - 2, VEN, 1);   // the burl door, its side; the bank's side
    o += RC(j + T, D - K.front, j + 92, D - T, VEN, 0.8);                                             // the drawer front's backing
    o += `<path d="M ${j} ${D} L ${j} ${D - K.front} L ${j + T} ${D - K.front} L ${j + T} ${D - T} Z" fill="${MARBLE}" stroke-width="${f(t * 1.8)}"/>`;   // its edge turned back, mitred
    o += `<path d="M ${j} ${D} L ${j + T} ${D - T} L ${j + 92} ${D - T} L ${j + 92} ${D} Z" fill="${MARBLE}" stroke-width="${f(t * 1.8)}"/>`;         // the drawer front, to the very edge
    o += `<path d="M 0 ${DE - 28} L 0 ${DE + 10} M ${j + 92} ${D - T - 12} L ${j + 92} ${D + 8}" stroke-width="${f(t * 0.8)}" stroke-dasharray="${f(t * 6)} ${f(t * 4)}"/>`;
    s += v.g(o, 0.3);
    s += chainV([v.Y(DE), v.Y(D)], v.X(0) - 3, [K.endBack], { from: v.X(0) - 0.5, size: 1.7 });
    s += `<line x1="${f(v.X(0))}" y1="${f(v.Y(D))}" x2="${f(v.X(j))}" y2="${f(v.Y(D))}" stroke="${THIN}" stroke-width="0.12" stroke-dasharray="1 0.8"/>`;
    s += chainH([v.X(j), v.X(j + T)], v.Y(D) + 5, [T], { from: v.Y(D) + 0.5, size: 1.5 });
    s += note(v.X(30), v.Y(DE - 9), v.X(22), v.Y(D) + 12, "BURL DOOR, FULL SIZE", "2 FT FROM THE WALL", "start");
    s += note(v.X(j + 60), v.Y(D - 9), v.X(j + 40), v.Y(D) + 12, "MARBLE DRAWER, FULL SIZE", "2 FT 1 IN FROM THE WALL", "start");
    s += note(v.X(j + T / 2), v.Y(D - 22), v.X(j + 48), v.Y(D - 70), "ITS EDGE TURNED BACK 1 IN, MITRED", "SO IT READS AS SOLID STONE", "start");
  }

  // ── the same step from the front, 1:2: the slab's corner standing above the burl ledge ──
  s += heading(302, 118, "THE STEP, FROM THE SIDE", "SECTION THROUGH THE BURL END · 1:2 · THE MARBLE BEYOND", 108);
  {
    const E = (h) => K.counter + 20 - h, v = view(312 - (D - 130) / 2, 130, 2, "Vanity step side"), t = v.w(0.12), h0 = K.top - 120;
    const RE = (a, h1, b, h2, fill, w = 1.2, x = "") => `<rect x="${a}" y="${E(h2)}" width="${b - a}" height="${h2 - h1}" fill="${fill}" stroke-width="${f(t * w)}" ${x}/>`;
    let o = RE(D - 130, h0, D, K.counter, MARBLE, 2);                                                 // the marble bank's side, beyond
    o += `<line x1="${D - T}" y1="${E(K.counter - T)}" x2="${D}" y2="${E(K.counter)}" stroke-width="${f(t * 0.8)}"/><line x1="${D - 130}" y1="${E(K.counter - T)}" x2="${D - T}" y2="${E(K.counter - T)}" stroke-width="${f(t * 0.8)}"/><line x1="${D - T}" y1="${E(K.counter - T)}" x2="${D - T}" y2="${E(h0)}" stroke-width="${f(t * 0.6)}" stroke-dasharray="${f(t * 5)} ${f(t * 3)}"/>`;
    o += RE(D - 130, K.top - 18, DE - 18, K.top, VEN) + RE(DE - 18, h0, DE, K.top, VEN, 1.4);
    o += `<path d="M ${D - 130} ${E(K.counter) - 5} L ${D - 130} ${E(h0) + 5}" stroke-width="${f(t * 0.8)}" stroke-dasharray="${f(t * 6)} ${f(t * 4)}"/>`;
    s += v.g(o, 0.3);
    s += chainV([v.Y(E(K.top)), v.Y(E(K.counter))], v.X(D) + 5, [K.counter - K.top], { from: v.X(D) + 0.5, size: 1.6 });
    s += chainH([v.X(DE), v.X(D)], v.Y(E(h0)) + 5, [K.endBack], { from: v.Y(E(h0)) + 0.5, size: 1.6 });
    s += note(v.X(D - 60), v.Y(E(K.top - 9)), v.X(D - 100), v.Y(E(K.top - 105)), "BURL TOP, 18 PLY", "THE DOOR COVERS ITS EDGE", "end");
    s += note(v.X(D - 6), v.Y(E(K.top - 90)), v.X(D) + 14, v.Y(E(K.top - 95)), "MARBLE, 1 IN PROUD", "1½ IN ABOVE IT", "start");
  }
  s += titleBlock({ title: "VANITY — THE STEP", sub: "The marble 1 in proud of the burl ends", date: "14.12.2026", rev: "7 — full-size fronts; door left, pull-out right", dwg: "AST-DR-021 · 2", scale: "AS NOTED @ A3" });
  window.DRAWINGS["vanity-c-details"] = { title: "Vanity — the step · AST-DR-021 sheet 2", svg: sheet(s) };
})();
