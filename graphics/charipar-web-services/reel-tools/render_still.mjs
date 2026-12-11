// Render one HTML page (e.g. a reel cover) to a PNG at its design size.
// Usage: node render_still.mjs <page.html> <out.png> [width=1080] [height=1920]
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node22/lib/node_modules/playwright")); }

const [html, out, w = "1080", h = "1920"] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: Number(w), height: Number(h) }, deviceScaleFactor: 1 });
page.on("pageerror", e => { console.error("page error:", e.message); process.exitCode = 1; });
await page.goto("file://" + path.resolve(html));
await page.evaluate(() => document.fonts.ready);
await page.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
await page.waitForTimeout(100);  // let any post-font layout script settle
await page.screenshot({ path: out });
await browser.close();
console.log("wrote", out);
