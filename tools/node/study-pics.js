// Fusion's plain close-ups (tools/fusion/studywall_pics.py) → small, warm, high-contrast pictures for the A4 pages: the page's
// paper behind, light teak on the flat faces, dark in the hollows. `front` is cropped to the wall exactly, to lie on the drawing.
//   node tools/node/study-pics.js
const fs = require("fs"), path = require("path"), PK = require("./printkit"), dir = path.join(__dirname, "../../build/fusion/pics"), out = path.join(dir, "out");
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await PK.browser(), pg = await b.newPage();
  for (const n of fs.readdirSync(dir).filter((q) => q.endsWith(".png"))) {
    const r = await pg.evaluate(async (src, front, crop) => {
      const im = new Image(); im.src = src; await im.decode(); const c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true }); c.width = im.width; c.height = im.height; g.drawImage(im, 0, 0);
      let d = g.getImageData(0, 0, c.width, c.height), a = d.data, w = c.width, h = c.height, x0 = w, x1 = 0, y0 = h, y1 = 0;
      const ramp = front ? [[0, [120, 88, 58]], [0.55, [196, 164, 126]], [0.88, [246, 238, 226]], [1, [255, 255, 255]]] : [[0, [20, 14, 10]], [0.35, [92, 62, 38]], [0.68, [190, 148, 104]], [0.9, [240, 220, 192]], [1, [252, 242, 226]]];
      for (let i = 0; i < a.length; i += 4) { const al = a[i + 3] / 255; if (al > 0.5) { const p = i / 4, x = p % w, y = (p / w) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
        const t = Math.min(1, Math.max(0, (a[i] - 30) / (200 - 30))); let k = 1; while (ramp[k][0] < t) k++; const [p0, q0] = ramp[k - 1], [p1, q1] = ramp[k], u = (t - p0) / (p1 - p0);
        for (let j = 0; j < 3; j++) a[i + j] = 255 * (1 - al) + al * (q0[j] + (q1[j] - q0[j]) * u); a[i + 3] = 255; }
      g.putImageData(d, 0, 0); if (!crop) return { url: c.toDataURL("image/jpeg", 0.9), w, h };
      const e = document.createElement("canvas"); e.width = x1 - x0 + 1; e.height = y1 - y0 + 1; const k2 = e.getContext("2d"); if (front) k2.filter = "blur(3px)"; k2.drawImage(c, -x0, -y0); return { url: e.toDataURL("image/jpeg", 0.92), w: e.width, h: e.height };
    }, "data:image/png;base64," + fs.readFileSync(path.join(dir, n)).toString("base64"), n === "front.png", n === "front.png" || n === "whole.png");
    fs.writeFileSync(path.join(out, n.replace(".png", ".jpg")), Buffer.from(r.url.split(",")[1], "base64")); console.log(n, r.w, r.h, (r.w / r.h).toFixed(4));
  }
  await b.close();
})();
