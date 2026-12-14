// Right wall — applied panel moulding (option C), dressing door, 2 ft 4 in corner to the door frame.
// AST-DR-007 general arrangement + details. Real-world units are mm; y measured UP from the floor, x from the study wall.

window.DRAWINGS = window.DRAWINGS || {};

const RWALL = {
  rev: "21 — the rail takes the study wall's new edge: one big S-curve, 3½ in tall",
  date: "14.12.2026",
  run: 4267,                   // study corner to the door LEAF: 18 ft 11 in overall less the 2 ft 6 in leaf and the
                               // 2 ft 5 in from the leaf to the bed-wall corner (2 ft 3 in of wall + the 2 in frame —
                               // owner, 27 Sept). Before that the drawing used the 25 Sept figures (2 ft 3 in leaf,
                               // 2 ft 4 in to the frame). OPEN: the frame now lands 13 ft 10 in from the study corner,
                               // 4 in off the 13 ft 6 in taped from that end on 18 Sept.
  H: 2769,                     // 9 ft 1 in ceiling, level throughout
  wall: 230,
  study: { w: 280, h: 596 },   // study unit 280 (11 in) deep; cupboards to 596, then the counter's S-curve edge 596–686
  skirt: { h: 102, t: 20 },          // white marble skirting, 4 in, already laid
  // the study counter's edge carried round the corner: the same 596–686 band, the same shape (owner, 14 Dec: "put your
  // chosen edge there too"). [off the wall, height] — drawings/studywall2.js prof.counter, its inner flat 6 off the wall
  dado: { y: 596, h: 90, proj: 28, pts: (() => { const r = (v) => +v.toFixed(3), arc = Array.from({ length: 12 }, (_, i) => { const a = ((-90 + 15 * (i + 1)) * Math.PI) / 180; return [r(6 + 6.5 * Math.cos(a)), r(14 + 6 * Math.sin(a))]; }),
    wave = Array.from({ length: 22 }, (_, i) => { const u = (i + 1) / 22; return [r(9 + 15 * (0.5 - 0.5 * Math.cos(Math.PI * u))), r(31 + 45 * u)]; });
    return [[0, 0], [6, 0], [6, 8], ...arc, [6, 25], [9, 25], [9, 31], ...wave, [28, 76], [28, 88], [26, 90], [0, 90]]; })(), lines: [8, 20, 25, 31, 76, 88] },
  mould: { w: 72, proj: 26 },          // panel moulding, painted the wall colour — the owner's layered French profile (8 Oct, his photos)
  stile: 150, edge: 100,               // gap between panels; margin beside the door architrave and at the corner
  bays: 5,
  lamps: [1, 3, 5],                    // lamps centred inside tall panels 1, 3 and 5
  short: { y0: 212, y1: 496 },            // 50 shorter than before, so the 4 in under the rail stays
  tall: { y0: 796, top: 139 },         // 2769 − 139 = 2630: panels stop level with the TOP OF THE CASING CROWN
  door: { w: 762, h: 2311, arch: 153, frame: 51 }, // dressing door: 2 ft 6 in leaf in a 2 in frame each side = 2 ft 10 in
                                       // frame to frame (owner, 27 Sept). 7 ft 7 in high. Casing 2 in lining + 4 in
                                       // moulding = 153 all round, outside the frame.
  ret: 737,                            // wall past the LEAF = 2 ft 5 in: 2 ft 3 in of wall to the corner plus the 2 in
                                       // frame (owner, 27 Sept).
  lamp: { y: 1290, span: 150, proj: 230 },   // twin-arm sconce, same height and family as the study wall
};

(function () {
  const { INK, THIN, f, text, view, chainH, chainV, note, labels, heading, frame, titleBlock, sheet } = window.DK;
  const K = RWALL, D = K.door, M = K.mould;

  // ── layout along the wall ──
  const L = K.run + D.w + K.ret;
  const aL = K.run - D.arch, aR = K.run + D.w + D.arch;          // architrave outer edges
  const pw = (aL - K.study.w - K.stile * K.bays - K.edge) / K.bays;
  const bays = Array.from({ length: K.bays }, (_, i) => { const x0 = K.study.w + K.stile + i * (pw + K.stile); return [x0, x0 + pw]; });
  const narrow = [aR + K.edge, L - K.edge];
  const yTall = K.H - K.tall.top, yDado = K.dado.y + K.dado.h;

  const ey = (y) => K.H - y;
  const R = (x0, y0, x1, y1, a = "") => `<rect x="${f(Math.min(x0, x1))}" y="${f(ey(Math.max(y0, y1)))}" width="${f(Math.abs(x1 - x0))}" height="${f(Math.abs(y1 - y0))}" ${a}/>`;
  const Ln = (x0, y0, x1, y1, a = "") => `<line x1="${f(x0)}" y1="${f(ey(y0))}" x2="${f(x1)}" y2="${f(ey(y1))}" ${a}/>`;
  const W = (th) => `stroke-width="${th}"`;

  // Panel: outer edge, two steps of the ogee, inner edge — the same profile as detail 1.
  function panel(x0, y0, x1, y1, th) {
    return R(x0, y0, x1, y1) + `<g ${W(th)}>${R(x0 + 18, y0 + 18, x1 - 18, y1 - 18)}${R(x0 + 34, y0 + 34, x1 - 34, y1 - 34)}</g>` + R(x0 + M.w, y0 + M.w, x1 - M.w, y1 - M.w);
  }

  // Twin-arm candle sconce with fabric shades (same as the study wall sconces).
  function sconce(cx, th) {
    const y = K.lamp.y, sp = K.lamp.span;
    let o = `<ellipse cx="${f(cx)}" cy="${f(ey(y))}" rx="28" ry="60" fill="#fff"/><ellipse cx="${f(cx)}" cy="${f(ey(y))}" rx="18" ry="44" ${W(th)}/><circle cx="${f(cx)}" cy="${f(ey(y))}" r="9" fill="#fff"/>`;
    [-1, 1].forEach((m) => {
      const ax = cx + m * sp;
      o += `<path fill="none" d="M ${f(cx + m * 12)} ${f(ey(y - 10))} C ${f(cx + m * 70)} ${f(ey(y - 80))} ${f(ax - m * 10)} ${f(ey(y - 50))} ${f(ax)} ${f(ey(y + 20))}"/>`;
      o += `<path fill="none" ${W(th)} d="M ${f(cx + m * 12)} ${f(ey(y - 20))} C ${f(cx + m * 60)} ${f(ey(y - 72))} ${f(ax - m * 16)} ${f(ey(y - 44))} ${f(ax - m * 4)} ${f(ey(y + 14))}"/>`;
      o += `<path d="M ${f(ax - 26)} ${f(ey(y + 20))} Q ${f(ax)} ${f(ey(y + 2))} ${f(ax + 26)} ${f(ey(y + 20))} L ${f(ax + 18)} ${f(ey(y + 36))} L ${f(ax - 18)} ${f(ey(y + 36))} Z" fill="#fff"/>`;
      o += R(ax - 8, y + 36, ax + 8, y + 90, 'fill="#fff"');
      o += `<path d="M ${f(ax - 60)} ${f(ey(y + 90))} L ${f(ax + 60)} ${f(ey(y + 90))} L ${f(ax + 36)} ${f(ey(y + 190))} L ${f(ax - 36)} ${f(ey(y + 190))} Z" fill="#fff"/>`;
      o += `<g ${W(th)}>${[-40, -20, 0, 20, 40].map((d) => `<line x1="${f(ax + d)}" y1="${f(ey(y + 92))}" x2="${f(ax + d * 0.6)}" y2="${f(ey(y + 188))}"/>`).join("")}</g>`;
    });
    return o;
  }

  function elevation(th) {
    let o = "";
    // skirting and dado rail, stopping at the architrave
    [[K.study.w, aL], [aR, L]].forEach(([a, b]) => {
      o += R(a, 0, b, K.skirt.h) + Ln(a, K.skirt.h - 25, b, K.skirt.h - 25, W(th));
    });
    // end of the study cupboards, then the counter band running on unbroken as the rail
    o += R(0, 0, K.study.w, K.study.h) + `<g ${W(th)}>${R(40, 40, K.study.w - 40, K.study.h - 40)}</g>`;
    [[0, aL], [aR, L]].forEach(([a, b]) => {
      o += R(a, K.dado.y, b, yDado);
      K.dado.lines.forEach((h) => (o += Ln(a, K.dado.y + h, b, K.dado.y + h, W(th))));
    });
    // panels
    [...bays, narrow].forEach(([a, b]) => { o += panel(a, K.short.y0, b, K.short.y1, th) + panel(a, K.tall.y0, b, yTall, th); });
    K.lamps.forEach((n) => { const [a, b] = bays[n - 1]; o += sconce((a + b) / 2, th); });
    o += sconce((narrow[0] + narrow[1]) / 2, th);        // and one on the wall past the door
    // dressing door: the casing drawn by its own sheet, dropped into place
    o += `<g transform="translate(${f(aL)},${f(ey(window.CASING.TOPY))})">${window.CASING.draw(D.w, th, "door-narrow", false)}</g>`;
    o += `<line x1="-150" y1="${ey(0)}" x2="${L + 150}" y2="${ey(0)}" stroke-width="${th * 5}"/><line x1="-150" y1="${ey(K.H)}" x2="${L + 150}" y2="${ey(K.H)}" stroke-width="${th * 3}" stroke-dasharray="40 20"/>`;
    return o;
  }

  // PLAN cut at 1000 (below the lamps). y = distance into the room from the wall face; the wall is above (negative y).
  function plan(th, dash) {
    let o = `<rect x="-${K.wall}" y="-${K.wall}" width="${K.run + K.wall}" height="${K.wall}" fill="url(#hatchRW)" stroke="none"/><rect x="${K.run + D.w}" y="-${K.wall}" width="${K.ret + K.wall}" height="${K.wall}" fill="url(#hatchRW)" stroke="none"/>`;
    o += `<rect x="-${K.wall}" y="-${K.wall}" width="${K.wall}" height="${K.wall + 600}" fill="url(#hatchRW)" stroke="none"/><rect x="${L}" y="-${K.wall}" width="${K.wall}" height="${K.wall + 600}" fill="url(#hatchRW)" stroke="none"/>`;
    o += `<path d="M 0 600 L 0 0 L ${K.run} 0 L ${K.run} -${K.wall} M ${K.run + D.w} -${K.wall} L ${K.run + D.w} 0 L ${L} 0 L ${L} 600" stroke-width="${th * 3}"/>`;
    // door leaf opening into the bathroom, swing dashed
    o += `<g stroke-width="${th}"><rect x="${K.run + D.w - 40}" y="-${K.wall + D.w}" width="40" height="${D.w}"/><path d="M ${K.run + D.w - 40} -${K.wall + D.w} A ${D.w} ${D.w} 0 0 0 ${K.run} -${K.wall}" stroke-dasharray="${dash}"/></g>`;
    // architraves
    [[aL, K.run], [K.run + D.w, aR]].forEach(([a, b]) => { o += `<rect x="${a}" y="0" width="${b - a}" height="${window.CASING.projJ}"/>`; });
    // study cupboards return
    o += `<rect x="0" y="0" width="${K.study.w}" height="600"/><line x1="0" y1="600" x2="${K.study.w}" y2="600" stroke-dasharray="${dash}" stroke-width="${th}"/>`;
    // skirting, rail (below the cut, dashed), mouldings on the wall face
    [[K.study.w, aL], [aR, L]].forEach(([a, b]) => {
      o += `<rect x="${a}" y="0" width="${b - a}" height="${K.skirt.t}" stroke-width="${th}"/>`;
      o += `<line x1="${a}" y1="${K.dado.proj}" x2="${b}" y2="${K.dado.proj}" stroke-dasharray="${dash}" stroke-width="${th}"/>`;
    });
    [...bays, narrow].forEach(([a, b]) => { o += `<rect x="${a}" y="0" width="${M.w}" height="${M.proj}" stroke-width="${th}"/><rect x="${b - M.w}" y="0" width="${M.w}" height="${M.proj}" stroke-width="${th}"/>`; });
    // lamps above the cut
    [[narrow[0], narrow[1]]].forEach(([a, b]) => {
      const cx = (a + b) / 2;
      [-K.lamp.span / 2, K.lamp.span / 2].forEach((d) => (o += `<circle cx="${cx + d}" cy="${K.lamp.proj}" r="60" fill="none" stroke-width="${th}" stroke-dasharray="${dash}"/>`));
    });
    K.lamps.forEach((n) => {
      const [a, b] = bays[n - 1], cx = (a + b) / 2, sp = K.lamp.span;
      o += `<g stroke-dasharray="${dash}" stroke-width="${th}"><path d="M ${cx} 0 L ${cx} 60 Q ${cx} ${K.lamp.proj - 90} ${cx - sp} ${K.lamp.proj - 60} M ${cx} 60 Q ${cx} ${K.lamp.proj - 90} ${cx + sp} ${K.lamp.proj - 60}"/><circle cx="${cx - sp}" cy="${K.lamp.proj - 60}" r="60"/><circle cx="${cx + sp}" cy="${K.lamp.proj - 60}" r="60"/></g>`;
    });
    return o;
  }

  const dadoPath = () => `M ${K.dado.pts.map(([d, h]) => `${d} ${f(ey(K.dado.y + h))}`).join(" L ")} Z`;
  function skirtPath() {
    const h = K.skirt.h, t = K.skirt.t;
    return `M 0 ${ey(0)} L ${t} ${ey(0)} L ${t} ${ey(h - 10)} L ${t - 10} ${ey(h)} L 0 ${ey(h)} Z`;
  }
  // Panel moulding across its width (owner, 8 Oct — his third photo): a deep layered French profile that reads as several
  // parallel lines — a rounded outer roll, a flat, a step down into a cove, a small bead, a last cove into the panel.
  function mouldPath(x0, yBase, s = 1) {
    const P = (x, y) => `${f(x0 + x * s)} ${f(yBase - y * s)}`;
    return `M ${P(0, 0)} L ${P(0, 8)} Q ${P(1, 24)} ${P(10, 26)} L ${P(22, 26)} L ${P(22, 20)} Q ${P(26, 12)} ${P(42, 12)} L ${P(48, 12)}`
      + ` Q ${P(54, 18)} ${P(60, 12)} L ${P(60, 6)} Q ${P(70, 6)} ${P(72, 0)} Z`;
  }

  // SECTION through tall panel 1 and its lamp: wall on the left, room to the right.
  function section(th) {
    let o = `<rect x="-${K.wall}" y="${ey(K.H)}" width="${K.wall}" height="${K.H}" fill="url(#hatchRW)" stroke-width="${th * 2}"/>`;
    o += `<path d="${skirtPath()}" fill="url(#hatchRW2)"/><path d="${dadoPath()}" fill="url(#hatchRW2)"/>`;
    // ceiling cove above (by the ceiling contractor), dashed
    o += `<path d="M 0 ${ey(K.H)} L 0 ${ey(K.H + 120)} L 350 ${ey(K.H + 120)}" stroke-dasharray="40 25" stroke-width="${th}"/>`;
    // moulding rails cut through: short panel top/bottom, tall panel top/bottom (22 proud, 55 high)
    [K.short.y0, K.short.y1 - M.w, K.tall.y0, yTall - M.w].forEach((y) => { o += `<rect x="0" y="${ey(y + M.w)}" width="${M.proj}" height="${M.w}" fill="url(#hatchRW2)"/>`; });
    // sconce in profile: backplate, arm, shade
    const y = K.lamp.y, p = K.lamp.proj;
    o += `<rect x="0" y="${ey(y + 60)}" width="18" height="120" fill="#fff"/>`;
    o += `<path fill="none" d="M 18 ${ey(y - 10)} C 90 ${ey(y - 70)} ${p - 20} ${ey(y - 50)} ${p} ${ey(y + 20)}"/>`;
    o += `<rect x="${p - 8}" y="${ey(y + 90)}" width="16" height="70" fill="#fff"/><path d="M ${p - 60} ${ey(y + 90)} L ${p + 60} ${ey(y + 90)} L ${p + 36} ${ey(y + 190)} L ${p - 36} ${ey(y + 190)} Z" fill="#fff"/>`;
    o += `<line x1="-${K.wall + 80}" y1="${ey(0)}" x2="${p + 250}" y2="${ey(0)}" stroke-width="${th * 5}"/><line x1="-${K.wall + 80}" y1="${ey(K.H)}" x2="${p + 250}" y2="${ey(K.H)}" stroke-width="${th * 3}"/>`;
    return o;
  }

  // ═════════════ SHEET — RIGHT WALL ═════════════
  window.DK.begin("rightwall");
  let s = frame();
  s += `<defs><pattern id="hatchRW" patternUnits="userSpaceOnUse" width="40" height="40" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="40" stroke="#999" stroke-width="4"/></pattern>` +
    `<pattern id="hatchRW2" patternUnits="userSpaceOnUse" width="12" height="12" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="12" stroke="#999" stroke-width="1.5"/></pattern>` +
    `<pattern id="hatchD2" patternUnits="userSpaceOnUse" width="6" height="6" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#999" stroke-width="0.5"/></pattern><pattern id="hatchD5" patternUnits="userSpaceOnUse" width="15" height="15" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="15" stroke="#999" stroke-width="1.2"/></pattern>` +
    `<pattern id="hatchRW3" patternUnits="userSpaceOnUse" width="3" height="3" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="3" stroke="#999" stroke-width="0.25"/></pattern></defs>`;

  // Elevation 1:25
  const sc = 25, ox = 62, vE = view(ox, 32, sc, "Right wall elevation"), tE = vE.w(0.1);
  s += heading(18, 17, "ELEVATION — RIGHT WALL", `SCALE 1:${sc} · SEEN FROM THE ROOM · STUDY WALL ON THE LEFT · OPTION C`, 110);
  s += vE.g(elevation(tE), 0.28);
  const yb = vE.Y(ey(0));
  const xsA = [0, K.study.w, ...bays.flatMap(([a, b]) => [a, b]), aL, K.run];
  s += chainH(xsA.map(vE.X), yb + 5, xsA.slice(1).map((x, i) => Math.round(x - xsA[i])), { from: yb + 1, size: 1.2 });
  const xsB = [K.run + D.w, aR, narrow[0], narrow[1], L];
  s += chainH(xsB.map(vE.X), yb + 5, xsB.slice(1).map((x, i) => Math.round(x - xsB[i])), { from: yb + 1, size: 1.2 });
  s += chainH([0, K.study.w, K.run, K.run + D.w, L].map(vE.X), yb + 11, [`${K.study.w}`, `${K.run - K.study.w} PANELLED`, `${D.w} DOOR`, `${K.ret}`], { from: yb + 1, size: 1.4 });
  s += chainH([vE.X(0), vE.X(L)], yb + 17, [`${L} OVERALL · STUDY WALL CORNER TO THE DRESSING CORNER`], { from: yb + 1, size: 1.5 });
  const ysV = [0, K.skirt.h, K.short.y0, K.short.y1, K.dado.y, yDado, K.tall.y0, yTall, K.H];
  s += chainV(ysV.map((y) => vE.Y(ey(y))), vE.X(L) + 6, ysV.slice(1).map((y, i) => y - ysV[i]), { from: vE.X(L) + 1, size: 1.2 });
  s += chainV([vE.Y(ey(K.H)), vE.Y(ey(0))], vE.X(L) + 13, [`${K.H} (9 FT)`], { from: vE.X(L) + 1, size: 1.4 });
  const lx = (bays[0][0] + bays[0][1]) / 2;
  s += chainV([vE.Y(ey(D.h)), vE.Y(ey(0))], vE.X(K.run) + 4, [`${D.h}`], { from: vE.X(K.run) + 1, size: 1.2 });
  s += text(vE.X(K.run + D.w / 2), vE.Y(ey(1225)), "DRESSING", { size: 1.5, anchor: "middle", fill: THIN, ls: 0.3 });
  // labels on the left margin, one line each
  const LE = labels(57, "left", 22, 150);
  LE.add(vE.X(300), vE.Y(ey(K.H)), "CEILING", "COVE LIGHT ABOVE");
  LE.add(vE.X(bays[0][0] + 18), vE.Y(ey(1900)), "TALL PANEL ×6", "WALL COLOUR");
  LE.add(vE.X(lx - K.lamp.span - 60), vE.Y(ey(K.lamp.y + 140)), "WALL LAMP ×4", "PANELS 1, 3, 5 AND THE RETURN");
  LE.add(vE.X(K.study.w + 60), vE.Y(ey(yDado - 10)), "RAIL = STUDY COUNTER", "THE SAME S-CURVE EDGE, 3½ IN");
  LE.add(vE.X(K.study.w - 60), vE.Y(ey(300)), "STUDY CUPBOARDS", "END, 280 DEEP");
  LE.add(vE.X(bays[0][0] + 18), vE.Y(ey(280)), "SHORT PANEL ×6", "");
  LE.add(vE.X(K.study.w + 60), vE.Y(ey(60)), "SKIRTING", "");
  s += LE.draw();

  // Plan 1:25
  const vP = view(ox, 205, sc, "Right wall plan"), tP = vP.w(0.1);
  s += heading(18, 170, "PLAN", `CUT AT 1000 · SCALE 1:${sc} · ROOM BELOW, WALL ABOVE`, 60);
  s += vP.g(plan(tP, `${vP.w(1)} ${vP.w(0.7)}`), 0.28);
  s += note(vP.X(K.run + D.w / 2), vP.Y(-K.wall - D.w * 0.5), vP.X(aL) - 30, vP.Y(-K.wall - D.w * 0.5), "DRESSING DOOR 2′6″ × 7′7″", "INWARD, HINGED RIGHT", "end");
  s += note(vP.X(K.study.w / 2), vP.Y(400), 57, vP.Y(400), "STUDY CUPBOARDS", "", "end");
  s += note(vP.X(bays[2][0] + pw / 2 - K.lamp.span), vP.Y(K.lamp.proj - 60), vP.X(bays[2][0] + pw / 2) + 3, vP.Y(560), "LAMP ABOVE, 230 OFF THE WALL", "");

  // Section A–A 1:20
  const scS = 20, vS = view(352, 30, scS, "Right wall section"), tS = vS.w(0.1);
  s += heading(318, 17, "SECTION A–A", `THROUGH PANEL 1 · 1:${scS}`, 50);
  s += vS.g(section(tS), 0.28);
  const nx = vS.X(K.lamp.proj + 250) + 2;
  const LS = labels(nx, "right", 22, 150);
  LS.add(vS.X(200), vS.Y(ey(K.H + 120)), "CEILING COVE LIGHT", "NOTHING FIXED AT THE TOP");
  LS.add(vS.X(M.proj), vS.Y(ey(yTall - 30)), "PANEL MOULDING", "DET. 1");
  LS.add(vS.X(K.lamp.proj + 30), vS.Y(ey(K.lamp.y + 140)), "WALL LAMP", "DET. 4");
  LS.add(vS.X(K.dado.proj), vS.Y(ey(K.dado.y + 22)), "RAIL", "DET. 2");
  s += chainV([vS.Y(ey(K.lamp.y)), vS.Y(ey(0))], vS.X(-K.wall) - 4, [`${K.lamp.y} TO LAMP CENTRE`], { from: vS.X(-K.wall) - 1, size: 1.2 });
  LS.add(vS.X(K.skirt.t), vS.Y(ey(50)), "MARBLE SKIRTING", "4 IN · LAID");
  s += LS.draw();

  // Notes
  s += heading(318, 180, "NOTES", `REVISION ${K.rev.split(" ")[0]}`, 40);
  ["Option C: 5 equal panels, lamps in 1, 3, 5 and the return.",
   "One narrow panel on the wall past the door.",
   "Moulding, rail and skirting painted the wall colour.",
   "SELECTED after four schemes: the rail is the study counter",
   "   edge carried round the corner, and it dies into the casing.",
   "Skirting is white marble, 4 in, already laid.",
   "Casing 2 in lining + 4 in moulding = 6 in, 1068 overall;",
   "   crown at 8 ft 8 in, and the tall panels stop on that",
   "   line, not the leaf head at 7 ft 7 in.",
   "Dressing door (27 Sept tape): leaf 2 ft 6 in, 2 ft 10 in with frame;",
   "   2 ft 3 in of wall to the corner. OPEN: the frame lands 13 ft 10",
   "   from the study corner, 4 in off the 13 ft 6 taped on 18 Sept."]
    .forEach((n, i) => { s += text(318, 191 + i * 4.3, n, { size: 1.55 }); });

  // Details along the bottom
  s += heading(18, 238, "1 · PANEL MOULDING", "SECTION · 1:2 · THE OWNER'S LAYERED PROFILE", 60);
  {
    const v = view(26, 268, 2, "Panel moulding section");
    s += v.g(`<path d="${mouldPath(0, 0)}" fill="url(#hatchD2)"/><line x1="-8" y1="0" x2="${M.w + 8}" y2="0" stroke-width="1.2"/>`, 0.25);
    s += chainH([v.X(0), v.X(M.w)], 276, [M.w], { from: 269, size: 1.3 });
    s += chainV([v.Y(-M.proj), v.Y(0)], v.X(M.w) + 5, [M.proj], { from: v.X(M.w) + 1, size: 1.3 });
    s += text(22, 283, "WALL FACE BELOW · MITRED CORNERS", { size: 1.3, fill: THIN });
  }
  s += heading(88, 238, "2 · RAIL", "SECTION · 1:3", 32);
  {
    const s2 = 3, v = view(99, 250 - ey(yDado) / s2, s2, "Dado rail section");
    s += v.g(`<rect x="-24" y="${ey(yDado + 8)}" width="24" height="${K.dado.h + 12}" fill="url(#hatchD2)" stroke="none"/><path d="${dadoPath()}" fill="url(#hatchD2)"/><line x1="0" y1="${ey(yDado + 8)}" x2="0" y2="${ey(K.dado.y - 4)}"/>`, 0.25);
    s += chainV([v.Y(ey(yDado)), v.Y(ey(K.dado.y))], v.X(K.dado.proj) + 5, [K.dado.h], { from: v.X(K.dado.proj) + 1, size: 1.3 });
    s += chainH([v.X(0), v.X(K.dado.proj)], v.Y(ey(yDado)) - 2, [K.dado.proj], { from: v.Y(ey(yDado)) - 0.5, size: 1.3 });
    s += text(88, 286, "THE COUNTER'S EDGE, SHEET 043", { size: 1.3, fill: THIN });
  }
  s += heading(145, 238, "3 · SKIRTING", "MARBLE · SECTION · 1:4", 40);
  {
    const s3 = 4, v = view(165, 250 - ey(K.skirt.h + 15) / s3, s3, "Skirting section");
    s += v.g(`<rect x="-40" y="${ey(K.skirt.h + 15)}" width="40" height="${K.skirt.h + 15}" fill="url(#hatchD5)" stroke="none"/><path d="${skirtPath()}" fill="url(#hatchD2)"/><line x1="0" y1="${ey(K.skirt.h + 15)}" x2="0" y2="${ey(0)}"/><line x1="-40" y1="${ey(0)}" x2="60" y2="${ey(0)}" stroke-width="${v.w(0.5)}"/>`, 0.25);
    s += chainV([v.Y(ey(K.skirt.h)), v.Y(ey(0))], v.X(K.skirt.t) + 6, [K.skirt.h], { from: v.X(K.skirt.t) + 1, size: 1.3 });
    s += chainH([v.X(0), v.X(K.skirt.t)], v.Y(ey(0)) + 4, [K.skirt.t], { from: v.Y(ey(0)) + 1, size: 1.3 });
    s += text(145, 286, "WHITE MARBLE, ALREADY LAID · SQUARE WITH A SMALL TOP CHAMFER", { size: 1.3, fill: THIN });
  }
  s += heading(222, 238, "4 · WALL LAMP", "ELEVATION · 1:10 · ×4", 40);
  {
    const s4 = 10, v = view(248 - (lx - K.lamp.span - 60 - lx) / s4 - 6, 250 - ey(K.lamp.y + 200) / s4, s4, "Wall lamp elevation");
    const cx = 0;
    s += v.g(sconce(cx, v.w(0.12)), 0.25);
    s += chainH([v.X(-K.lamp.span - 60), v.X(K.lamp.span + 60)], v.Y(ey(K.lamp.y - 90)) + 3, [2 * (K.lamp.span + 60)], { from: v.Y(ey(K.lamp.y - 60)), size: 1.3 });
    s += text(v.X(0), 286, "BRASS, FABRIC SHADES · CENTRED IN PANEL", { size: 1.3, fill: THIN, anchor: "middle" });
  }

  s += titleBlock({ title: "RIGHT WALL — PANEL MOULDING", sub: "Elevation · Plan · Section · Details", date: K.date, rev: K.rev, dwg: "AST-DR-007" });

  window.DRAWINGS.rightwall = { title: "Right wall — Panel moulding · AST-DR-007", svg: sheet(s), params: RWALL };
})();
