// Export .drawio -> standalone SVG (plain <text>, no foreignObject) + a PNG of that SVG as a browser shows it.
//   node render_svg.mjs in.drawio out.svg [preview.png] [displayWidthPx]
// Uses draw.io's own viewer (viewer-static.min.js) in headless Chromium and Graph.getSvg(), the same
// code path draw.io uses for File > Export > SVG. The PNG is rendered from the exported SVG file itself
// inside an <img>, at the width the portfolio page shows it, so what we check is what visitors get.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
// PUPPETEER_FROM: a node_modules dir that has puppeteer (defaults to resolving next to this file).
const require = createRequire(process.env.PUPPETEER_FROM || import.meta.url);
const puppeteer = require("puppeteer");
const [, , inFile, outSvg, outPng, dispW = "740"] = process.argv;
const xml = fs.readFileSync(inFile, "utf8");
const browser = await puppeteer.launch({ args: ["--no-sandbox", "--disable-setuid-sandbox"] });
const page = await browser.newPage();
page.on("pageerror", e => console.error("pageerror", e.message));
const tmp = path.resolve(path.dirname(outSvg), "render-svg.html");
fs.writeFileSync(tmp, `<!doctype html><html><body><div id="c"></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>`);
await page.goto("file://" + tmp, { waitUntil: "networkidle0", timeout: 60000 });
const svg = await page.evaluate((xml) => new Promise((resolve, reject) => {
  const el = document.getElementById("c");
  el.setAttribute("data-mxgraph", JSON.stringify({ xml, nav: false, toolbar: "", resize: true }));
  GraphViewer.createViewerForElement(el, (viewer) => {
    try {
      const g = viewer.graph;
      const bg = g.model.getCell("bg");
      const root = g.getSvg(null, 1, 0, false, null, true, true, null, null, false, null, null, null,
                            bg ? null : null);
      // crop exactly to the background rect so every diagram keeps its designed aspect ratio
      if (bg) {
        const geo = bg.getGeometry();
        root.setAttribute("viewBox", `${geo.x} ${geo.y} ${geo.width} ${geo.height}`);
        root.setAttribute("width", geo.width);
        root.setAttribute("height", geo.height);
        root.removeAttribute("style");
      }
      resolve(mxUtils.getXml(root));
    } catch (e) { reject(e.message); }
  });
}), xml);
fs.unlinkSync(tmp);
const clean = '<?xml version="1.0" encoding="UTF-8"?>\n' + svg;
fs.writeFileSync(outSvg, clean);
const fo = (clean.match(/<foreignObject/g) || []).length;
console.log("svg", outSvg, clean.length, "bytes, foreignObject:", fo, ", text nodes:", (clean.match(/<text/g) || []).length);
if (outPng) {
  const w = parseInt(dispW, 10);
  await page.setViewport({ width: w + 24, height: 1200, deviceScaleFactor: 2 });
  const b64 = Buffer.from(clean).toString("base64");
  await page.setContent(`<body style="margin:0;background:#0a0a0a"><div style="width:${w}px;padding:12px;background:#020617">
<img id="i" style="width:100%;height:auto;display:block" src="data:image/svg+xml;base64,${b64}"></div></body>`);
  await page.waitForFunction(() => document.getElementById("i").complete);
  const box = await page.$("div");
  await box.screenshot({ path: outPng });
  console.log("png", outPng, "at display width", w);
}
await browser.close();
