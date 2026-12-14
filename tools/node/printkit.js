// Shared drawing helpers for the print generators (wardrobe-prints.js, wardrobe-screen.js): the colours, the type, feet
// and inches in large figures, width chains, the room's key plan, the scale bar and footer, and the PDF writer.
const path = require("path");
const IN = 25.4;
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
function parts(mm, d = 8) {   // to the eighth; d = 16 for the sixteenth
  let q = Math.round(Math.abs(mm) / IN * d);
  const ft = Math.floor(q / (12 * d)); q -= ft * 12 * d;
  const whole = Math.floor(q / d); let e = q % d, den = d;
  while (e && e % 2 === 0) { e /= 2; den /= 2; }
  return { ft, whole, e, den };
}
function dimT(mm, s, d) {   // tspans, inside a <text> of font-size s
  const { ft, whole, e, den } = parts(mm, d), k = s * 0.58;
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
function dimPlain(mm, d) {   // the same, as plain text, for sizing and prose
  const { ft, whole, e, den } = parts(mm, d);
  const fr = e ? ({ "1/2": "½", "1/4": "¼", "3/4": "¾" }[`${e}/${den}`] || `${e}/${den}`) : "";
  return (ft ? `${ft} ft` : "") + (!ft || whole || e ? `${ft ? " " : ""}${whole || !e || ft ? whole : ""}${fr} in` : "");
}
const tw = (str, s, k = 0.56) => String(str).length * s * k;   // rough text width

function chainH(xa, xb, y, mm, word, size) {
  let s = line(xa - 1.5, y, xb + 1.5, y, `stroke="${C.dim}" stroke-width="0.35"`);
  [xa, xb].forEach((x) => (s += line(x, y - 3.2, x, y + 1.6, `stroke="${C.dim}" stroke-width="0.35"`) + line(x - 1.1, y + 1.1, x + 1.1, y - 1.1, `stroke="${C.dim}" stroke-width="0.55"`)));
  return s + T((xa + xb) / 2, y - 1.4, dimT(mm, size) + `<tspan font-size="${f(size * 0.62)}" font-weight="600" dx="${f(size * 0.35)}">${word}</tspan>`, { size, anchor: "middle", fill: C.dim });
}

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
function footer(pw, ph, dwg, what, n, of, y = ph - 18, date = DATE) {
  return line(10, y, pw - 10, y, `stroke="${C.ink}" stroke-width="0.4"`) +
    T(10, y + 5.2, `<tspan font-weight="700">A STUDY IN TEAK</tspan> · ${pw > 300 ? "Dressing room wardrobes — the insides" : "Wardrobe interiors"}`, { size: 3.2 }) +
    T(pw - 10, y + 5.2, `<tspan font-weight="700">${dwg}</tspan> · ${esc(what)} · ${pw > 300 ? date : date.replace(/ember|ecember/, "ec")} · page ${n} of ${of}`, { size: 3.2, anchor: "end" }) +
    T(10, y + 10, "PRINT AT 100% (ACTUAL SIZE) · FEET AND INCHES · HEIGHTS FROM THE FINISHED FLOOR · SIZES MAY MOVE ½ IN ON SITE", { size: 2.55, fill: C.red, weight: 600 });
}

// pages: [svg string] → one PDF, each page w × h mm
async function writePdf(page, pages, w, h, out) {
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>@page { size: ${w}mm ${h}mm; margin: 0 }
    html, body { margin: 0; padding: 0; background: #fff } .pg { width: ${w}mm; height: ${h}mm; overflow: hidden; break-after: page } .pg:last-child { break-after: auto }
    svg { display: block }</style></head><body>${pages.map((p) => `<div class="pg">${p}</div>`).join("")}</body></html>`, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
}
async function writeImage(page, svg, w, h, out) {   // a page as a webp, w × h px
  await page.setViewport({ width: w, height: h });
  await page.setContent(`<!doctype html><html><body style="margin:0">${svg.replace(/width="\d+mm" height="\d+mm"/, `width="${w}" height="${h}"`)}</body></html>`, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out, type: "webp", quality: 88 });
}
async function browser() {
  const pup = require(path.join(__dirname, "node_modules", "puppeteer-core"));
  return pup.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: "new" });
}
module.exports = { IN, C, FONT, COND, f, esc, cap, T, rect, line, fs_, parts, dimT, dimPlain, tw, chainH, keyPlan, scaleBar, footer, writePdf, writeImage, browser };
