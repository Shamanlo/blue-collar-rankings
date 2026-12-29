// Render YouTube (1280x720) and Reel/Shorts (1080x1920) thumbnails into {project}/out/.
//   node _engine/thumbs.mjs <project>      (settings come from script.json "thumbs")
// "layout": "passed" is the business spotlight style: a navy panel with the "Vibe check: PASSED" badge, logo, place
// and name beside a full-height photo. "layout": "list" is the same panel for countdowns: a big headline (letters can sit
// on toy blocks), the city on an orange tag and a "Vibe check: passed" stamp on the photo. Without "layout" you get the
// price-guide style. "alts" adds more YouTube options. A "list" project with a "podcast" also gets a square cover (3000x3000).
import { createRequire } from "node:module";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ENGINE = path.dirname(fileURLToPath(import.meta.url));
const PROJECT = path.resolve(process.argv[2]);
const OUT = path.join(PROJECT, "out");
const T = JSON.parse(readFileSync(path.join(PROJECT, "script.json"), "utf8")).thumbs;
const rel = (p) => path.relative(OUT, p).split(path.sep).join("/");
const A = (f) => rel(path.join(ENGINE, "assets", f));
const SPEC = JSON.parse(readFileSync(path.join(PROJECT, "script.json"), "utf8"));
const P = (f) => rel(path.join(path.resolve(PROJECT, SPEC.assetsDir || "assets"), f));
const list = T.layout === "list";
const passed = T.layout === "passed" || list;
const lines = passed ? "" : T.lines.join("<br>");
const stamp = ([big, small], bigPx, smallPx) =>
  `<div style="font:400 ${bigPx}px/1 Anton">${big}</div><div style="font:800 ${smallPx}px/1.1 Poppins;letter-spacing:.06em">${small.join("<br>")}</div>`;

const ptag = (px) => (T.photoTag ? `<span class="ptag" style="font-size:${px}px">${T.photoTag}</span>` : "");

const css = `
@font-face { font-family: "Anton"; src: url("${A("anton.woff2")}"); }
@font-face { font-family: "Poppins"; font-weight: 800; src: url("${A("poppins-800.woff2")}"); }
@font-face { font-family: "Poppins"; font-weight: 700; src: url("${A("poppins-700.woff2")}"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: var(--w); height: var(--h); overflow: hidden; font-family: "Poppins", sans-serif; color: #0b2545;
  background: radial-gradient(90% 80% at 0% 0%, #cdeee8 0%, rgba(205,238,232,0) 55%),
              radial-gradient(90% 80% at 100% 100%, #ffd7a8 0%, rgba(255,215,168,0) 60%),
              linear-gradient(115deg, #f2fbf8, #fbf8ef 50%, #fff0dc); position: relative; }
.wave { position: absolute; left: 0; right: 0; bottom: 0; height: 22%; }
.wave svg { width: 100%; height: 100%; display: block; }
.dots { position: absolute; background-image: radial-gradient(currentColor 3.4px, transparent 3.8px); background-size: 22px 22px; opacity: .6; }
.brand { position: absolute; display: flex; align-items: center; gap: 12px; }
.brand img { height: 64px; }
.brand b { font: 400 36px/1 "Anton"; letter-spacing: .02em; }
.photo { position: absolute; border: 10px solid #fff; border-radius: 34px; overflow: hidden; box-shadow: 0 24px 60px rgba(11,37,69,.3); }
.photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.big { font: 400 1px/0.92 "Anton"; text-transform: uppercase; }
.tag { display: inline-block; font: 400 1px/1 "Anton"; text-transform: uppercase; color: #fff; border-radius: 18px; }
.grad { height: 12px; border-radius: 12px; background: linear-gradient(90deg, #19b3b8, #7fc9b0 45%, #ff8e0a); }
.ptag { position: absolute; right: 18px; bottom: 18px; background: rgba(11,37,69,.85); color: #fff; font: 700 1px/1 "Poppins";
  letter-spacing: .04em; padding: .5em .8em; border-radius: 999px; }
.pin { position: absolute; filter: drop-shadow(0 16px 22px rgba(11,37,69,.35)); }
.stamp { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 50%;
  background: #0b2545; color: #fff; text-align: center; box-shadow: 0 16px 40px rgba(11,37,69,.35); border: 6px solid #fff; }
`;

const wave = `<div class="wave"><svg viewBox="0 0 1200 300" preserveAspectRatio="none">
  <path d="M0 120 C 200 60, 380 200, 640 170 S 1000 90, 1200 150 L1200 300 L0 300Z" fill="#ffd3a1" opacity=".6"/>
  <path d="M0 170 C 160 120, 330 250, 560 240 S 760 260, 820 300 L0 300Z" fill="#7fd6cc" opacity=".6"/>
  <path d="M520 300 C 760 230, 960 160, 1200 120 L1200 300Z" fill="#ffb562" opacity=".55"/>
  <path d="M0 230 C 150 200, 300 270, 470 300 L0 300Z" fill="#2cb6bd" opacity=".5"/></svg></div>`;

const landscape = passed ? "" : `
<div class="dots" style="color:#ff8e0a;right:24px;top:24px;width:130px;height:90px"></div>
${wave}
<div class="photo" style="right:44px;top:70px;width:560px;height:590px;transform:rotate(2.5deg)"><img src="${P(T.landscapeImage || T.image)}" style="object-position:${T.landscapePos || "50% 50%"}">${ptag(22)}</div>
<div class="stamp" style="right:470px;top:40px;width:190px;height:190px;transform:rotate(-8deg)">
  ${stamp(T.stamp, 64, 21)}</div>
<img class="pin" src="${A("pin.svg")}" style="right:540px;bottom:40px;height:150px">
<div class="brand" style="left:44px;top:34px"><img src="${A("pin.svg")}"><b>LOCAL VIBE CHECK</b></div>
<div style="position:absolute;left:44px;top:120px;width:680px">
  <div class="big" style="font-size:${T.bigPx || 156}px">${lines}</div>
  <div class="big" style="font-size:${T.subPx || 66}px;color:#19b3b8;margin-top:10px">${T.sub}</div>
  <div class="grad" style="width:600px;margin:20px 0 22px"></div>
  <span class="tag" style="font-size:${T.tagPx || 66}px;background:#ff8e0a;padding:12px 24px 16px;box-shadow:0 12px 30px rgba(247,123,0,.4)">${T.tag}</span>
  <span class="tag" style="font-size:${T.tagPx || 66}px;background:#0b2545;padding:12px 22px 16px;margin-left:10px">${T.tag2 ?? T.year}</span>
</div>`;

const reel = passed ? "" : `
<div class="dots" style="color:#19b3b8;left:40px;top:200px;width:160px;height:110px"></div>
<div class="dots" style="color:#ff8e0a;right:40px;top:200px;width:160px;height:110px"></div>
${wave}
<div class="brand" style="left:0;right:0;top:110px;justify-content:center"><img src="${A("pin.svg")}" style="height:86px"><b style="font-size:52px">LOCAL VIBE CHECK</b></div>
<div style="position:absolute;left:0;right:0;top:300px;text-align:center">
  <div class="big" style="font-size:${T.reelBigPx || 250}px">${lines}</div>
  <div class="big" style="font-size:${T.reelSubPx || 86}px;color:#19b3b8;margin-top:18px">${T.sub}</div>
  <div class="grad" style="width:760px;margin:30px auto"></div>
  <span class="tag" style="font-size:${T.reelTagPx || 104}px;background:#ff8e0a;padding:16px 36px 22px;box-shadow:0 14px 34px rgba(247,123,0,.4)">${T.tag}</span>
  ${T.reelNote ? `<div style="font:800 ${T.reelNotePx || 46}px/1.25 Poppins;margin:44px 70px 0">${T.reelNote}</div>` : ""}
</div>
<div class="photo" style="left:110px;top:1200px;width:860px;height:560px;transform:rotate(-2deg)"><img src="${P(T.image)}" style="object-position:${T.reelPos || "50% 50%"}">${ptag(30)}</div>
<div class="stamp" style="right:50px;top:1110px;width:230px;height:230px;transform:rotate(8deg)">
  ${stamp(T.reelStamp, 84, 24)}</div>
<img class="pin" src="${A("pin.svg")}" style="left:50px;top:1640px;height:200px">`;

// ---- "passed" layout: { image, landscapeImage (or a list of two photos to stack), landscapePos, reelPos, photoX,
//      logo, logoBg, place: [line, line], name, namePx, tagline, taglinePx, reelNamePx, reelTaglinePx }
const passedCss = `
@font-face { font-family: "Poppins"; font-weight: 600; src: url("${A("poppins-600.woff2")}"); }
.pbg { position: absolute; inset: 0; background: #0a2444; }
.pphoto { position: absolute; overflow: hidden; }
.pphoto { display: flex; flex-direction: column; gap: 8px; background: #fff; }
.pphoto img { width: 100%; flex: 1; min-height: 0; object-fit: cover; display: block; }
.edge { position: absolute; inset: 0; }
.pt { position: absolute; color: #fff; white-space: nowrap; line-height: 1; font-weight: 800; }
.pbadge { position: absolute; display: flex; align-items: center; justify-content: center; border: solid #31d6c5; color: #31d6c5; transform: rotate(-4deg);
  font-weight: 800; line-height: 1; box-shadow: 0 14px 34px rgba(3, 14, 30, .4); background: rgba(9, 32, 62, .55); }
.pcheck { flex: none; border-radius: 50%; background: linear-gradient(160deg, #ffa534, #ff8208); display: flex; align-items: center; justify-content: center; }
.plogo { position: absolute; overflow: hidden; box-shadow: 0 12px 30px rgba(3, 14, 30, .45); display: flex; align-items: center; justify-content: center; }
.plogo img { width: 100%; height: 100%; object-fit: contain; display: block; }
.pplace { position: absolute; display: flex; align-items: center; color: #fff; font-weight: 600; white-space: nowrap; }
`;
const check = (px) => `<span class="pcheck" style="width:${px}px;height:${px}px"><svg viewBox="0 0 48 48" width="${px * 0.62}" height="${px * 0.62}"><path d="M10 25l10 10 19-21" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></span>`;
const placePin = (h) => `<svg viewBox="0 0 24 32" height="${h}" style="flex:none"><path d="M12 0C5.4 0 0 5.3 0 11.9 0 20.5 12 32 12 32s12-11.5 12-20.1C24 5.3 18.6 0 12 0z" fill="#ff8e0a"/><circle cx="12" cy="11.8" r="4.6" fill="#0d2c54"/></svg>`;
const badge = (x, y, w, h, px) => `<div class="pbadge" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-width:${Math.round(h * 0.066)}px;border-radius:${Math.round(h * 0.2)}px;font-size:${px}px;gap:${Math.round(px * 0.2)}px">${check(Math.round(px * 0.9))}<span style="letter-spacing:-.01em">PASSED</span></div>`;
// The slanted panel edge: teal stripe, then orange, given the panel's two corner points.
const panelGrad = `<linearGradient id="pg" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="#143a69"/><stop offset=".55" stop-color="#0f2f59"/><stop offset="1" stop-color="#0a2444"/></linearGradient>`;

const passedLandscape = (T) => {
  const px = T.photoX ?? 520; // left edge of the photo box; the panel's slanted edge covers its first pixels
  const photos = [T.landscapeImage || T.image].flat(), pos = [T.landscapePos || "50% 50%"].flat();
  return `<div class="pbg"></div>
<div class="pphoto" style="left:${px}px;top:0;width:${1280 - px}px;height:720px">${photos.map((f, i) => `<img src="${P(f)}" style="object-position:${pos[i] ?? pos[0]}">`).join("")}</div>
<svg class="edge" viewBox="0 0 1280 720">${`<defs>${panelGrad}</defs>`}
  <path d="M0 0H588L549 720H0z" fill="#ff8e0a"/><path d="M0 0H573L534 720H0z" fill="#17b8b8"/><path d="M0 0H558L519 720H0z" fill="url(#pg)"/></svg>
<div class="brand" style="left:40px;top:38px;color:#fff;gap:11px"><img src="${A("pin.svg")}" style="height:46px"><b style="font-size:37px">LOCAL VIBE CHECK</b></div>
<div class="pt" style="left:41px;top:112px;font-size:79px;letter-spacing:-.02em">Vibe check:</div>
${badge(36, 220, 470, 128, 88)}
<div class="plogo" style="left:40px;top:389px;width:166px;height:166px;border-radius:22px;background:${T.logoBg || "#fff"};border:4px solid #fff"><img src="${P(T.logo)}"></div>
<div class="pplace" style="left:226px;top:${T.place.length > 1 ? 437 : 454}px;gap:13px;font-size:30px;line-height:1.22">${placePin(42)}<span>${T.place.join("<br>")}</span></div>
<div class="pt" style="left:40px;top:578px;font-size:${T.namePx || 46}px;letter-spacing:-.015em">${T.name}</div>
<div class="pt" style="left:40px;top:634px;font-size:${T.taglinePx || 33}px;color:#31d6c5;letter-spacing:-.01em">${T.tagline}</div>`;
};

const passedReel = (T) => `<div class="pbg"></div>
<div class="pphoto" style="left:0;top:930px;width:1080px;height:990px"><img src="${P(T.image)}" style="object-position:${T.reelPos || "50% 50%"}"></div>
<svg class="edge" viewBox="0 0 1080 1920">${`<defs>${panelGrad}</defs>`}
  <path d="M0 0H1080V987L0 935z" fill="#ff8e0a"/><path d="M0 0H1080V963L0 911z" fill="#17b8b8"/><path d="M0 0H1080V939L0 887z" fill="url(#pg)"/></svg>
<div class="brand" style="left:62px;top:72px;color:#fff;gap:18px"><img src="${A("pin.svg")}" style="height:78px"><b style="font-size:62px">LOCAL VIBE CHECK</b></div>
<div class="pt" style="left:62px;top:190px;font-size:148px;letter-spacing:-.02em">Vibe check:</div>
${badge(64, 376, 930, 220, 160)}
<div class="plogo" style="left:64px;top:652px;width:212px;height:212px;border-radius:28px;background:${T.logoBg || "#fff"};border:5px solid #fff"><img src="${P(T.logo)}"></div>
<div class="pt" style="left:308px;top:660px;font-size:${T.reelNamePx || 64}px;letter-spacing:-.015em">${T.name}</div>
<div class="pt" style="left:308px;top:740px;font-size:${T.reelTaglinePx || 49}px;color:#31d6c5;letter-spacing:-.01em">${T.tagline}</div>
<div class="pplace" style="left:308px;top:808px;gap:14px;font-size:40px">${placePin(48)}<span>${T.place.join(" ")}</span></div>`;

// ---- "list" layout: { image, landscapePos, reelImage, reelPos, title: ["5 Best", {"blocks": "TOY"}, "Stores"], tag, reelTag }
const listCss = `
.lh { position: absolute; display: flex; flex-direction: column; align-items: flex-start; color: #fff; font: 400 1px/.98 "Anton"; text-transform: uppercase; letter-spacing: .005em; }
.lh > div { position: relative; z-index: 1; }
.lh > .lblocks { display: flex; gap: .07em; padding: .05em 0 .13em; z-index: 0; }
.lblock { --bc: #19b3b8; --bd: #0d8187; display: grid; place-items: center; width: .98em; height: .98em; border-radius: .17em; background: var(--bc); transform: rotate(-4deg);
  box-shadow: 0 .085em 0 var(--bd), 0 .2em .34em rgba(3, 14, 30, .5); }
.lblock b { display: grid; place-items: center; width: .76em; height: .76em; border-radius: .1em; background: #fffdf6; color: var(--bc); font-weight: 400; line-height: 1; box-shadow: inset 0 .03em .06em rgba(11, 37, 69, .25); }
.lblock b span { font-size: .64em; }
.lblock:nth-child(2) { --bc: #ff8e0a; --bd: #c96a00; transform: rotate(3deg); }
.lblock:nth-child(3) { --bc: #1f74e6; --bd: #1452a8; transform: rotate(-3deg); }
.ltag { position: absolute; font: 400 1px/1 "Anton"; color: #fff; background: #ff8e0a; white-space: nowrap; text-transform: uppercase; letter-spacing: .01em; }
.lstamp { position: absolute; display: flex; align-items: center; background: #fff; border: solid #19b3b8; outline: solid #ff8e0a; transform: rotate(-6deg); box-shadow: 0 16px 40px rgba(3, 14, 30, .5); color: #0b2545; }
.lstamp div { font: 800 1em/1 "Poppins"; text-transform: uppercase; letter-spacing: .02em; }
.lstamp b { display: block; font: 400 2.7em/.95 "Anton"; color: #19b3b8; margin-top: .12em; }`;
const titlePart = (l) => l.blocks ? `<div class="lblocks">${[...l.blocks].map((c) => `<span class="lblock"><b><span>${c}</span></b></span>`).join("")}</div>` : `<div>${l}</div>`;
const listTitle = (x, y, px) => `<div class="lh" style="left:${x}px;top:${y}px;font-size:${px}px">${T.title.map(titlePart).join("")}</div>`;
const listStamp = (style, px) => `<div class="lstamp" style="${style};font-size:${px}px;gap:${px * 0.45}px;padding:${px * 0.5}px ${px * 0.9}px ${px * 0.5}px ${px * 0.65}px;border-radius:${px * 0.62}px;border-width:${px * 0.14}px;outline-width:${px * 0.14}px"><img src="${A("pin.svg")}" style="height:${px * 3.1}px"><div>Vibe check<b>Passed</b></div></div>`;
const listLandscape = (T) => `<div class="pbg"></div>
<div class="pphoto" style="left:560px;top:0;width:720px;height:720px"><img src="${P(T.landscapeImage || T.image)}" style="object-position:${T.landscapePos || "50% 50%"}"></div>
<svg class="edge" viewBox="0 0 1280 720">${`<defs>${panelGrad}</defs>`}
  <path d="M0 0H636L589 720H0z" fill="#ff8e0a"/><path d="M0 0H620L573 720H0z" fill="#17b8b8"/><path d="M0 0H604L557 720H0z" fill="url(#pg)"/></svg>
<div class="brand" style="left:40px;top:30px;color:#fff;gap:11px"><img src="${A("pin.svg")}" style="height:46px"><b style="font-size:37px">LOCAL VIBE CHECK</b></div>
${listTitle(38, 96, T.titlePx || 160)}
<div class="ltag" style="left:40px;top:${T.tagY || 610}px;font-size:${T.tagPx || 62}px;padding:10px 22px 14px;border-radius:14px">${T.tag}</div>
${listStamp("right:34px;bottom:34px", 32)}`;
const listReel = (T) => `<div class="pbg"></div>
<div class="pphoto" style="left:0;top:930px;width:1080px;height:990px"><img src="${P(T.reelImage || T.image)}" style="object-position:${T.reelPos || "50% 50%"}"></div>
<svg class="edge" viewBox="0 0 1080 1920">${`<defs>${panelGrad}</defs>`}
  <path d="M0 0H1080V1027L0 975z" fill="#ff8e0a"/><path d="M0 0H1080V1003L0 951z" fill="#17b8b8"/><path d="M0 0H1080V979L0 927z" fill="url(#pg)"/></svg>
<div class="brand" style="left:62px;top:72px;color:#fff;gap:18px"><img src="${A("pin.svg")}" style="height:78px"><b style="font-size:62px">LOCAL VIBE CHECK</b></div>
${listTitle(60, 178, T.reelTitlePx || 226)}
<div class="ltag" style="right:62px;top:${T.reelTagY || 680}px;font-size:${T.reelTagPx || 82}px;line-height:1.04;text-align:center;padding:10px 24px 16px;border-radius:22px">${T.reelTag || T.tag.replace(" ", "<br>")}</div>
${listStamp("left:44px;bottom:236px", 42)}`;
// Podcast cover: { squareImage, squarePos, squarePx: [first line, second line], squareTag, squareTagPx }
const listSquare = (T) => {
  const [a, b] = T.squarePx || [346, 227];
  return `<div class="pbg"></div>
<div class="pphoto" style="left:0;top:905px;width:1500px;height:595px"><img src="${P(T.squareImage || T.image)}" style="object-position:${T.squarePos || "50% 50%"}"></div>
<svg class="edge" viewBox="0 0 1500 1500">${`<defs>${panelGrad}</defs>`}
  <path d="M0 0H1500V992L0 936z" fill="#ff8e0a"/><path d="M0 0H1500V966L0 910z" fill="#17b8b8"/><path d="M0 0H1500V940L0 884z" fill="url(#pg)"/></svg>
<div class="brand" style="left:70px;top:58px;color:#fff;gap:22px"><img src="${A("pin.svg")}" style="height:108px"><b style="font-size:88px">LOCAL VIBE CHECK</b></div>
<div class="lh" style="left:68px;top:214px;font-size:${a}px">${titlePart(T.title[0])}</div>
<div class="lh" style="left:68px;top:${214 + a + 26}px;font-size:${b}px;flex-direction:row;align-items:center;gap:.2em">${T.title.slice(1).map(titlePart).join("")}</div>
<div class="ltag" style="right:70px;top:262px;font-size:${T.squareTagPx || 122}px;line-height:1.04;text-align:center;padding:14px 32px 22px;border-radius:30px">${T.squareTag || T.tag.replace(" ", "<br>")}</div>
${listStamp("left:492px;bottom:50px", 42)}`;
};

const wideOf = list ? listLandscape : passedLandscape, tallOf = list ? listReel : passedReel;
const jobs = [["thumbnail-youtube", 1280, 720, passed ? wideOf(T) : landscape], ["thumbnail-reel", 1080, 1920, passed ? tallOf(T) : reel],
  ...(passed ? T.alts || [] : []).map((alt) => [`thumbnail-youtube-alt-${alt.id}`, 1280, 720, wideOf({ ...T, ...alt })]),
  ...(list && SPEC.podcast ? [["podcast-cover", 1500, 1500, listSquare(T), 2]] : [])];
const browser = await chromium.launch();
for (const [name, w, h, body, scale = 1] of jobs) {
  const file = path.join(OUT, `${name}.html`);
  writeFileSync(file, `<!doctype html><html><head><meta charset="utf-8"><style>:root{--w:${w}px;--h:${h}px}${css}${passed ? passedCss : ""}${list ? listCss : ""}</style></head><body>${body}</body></html>`);
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await page.goto("file://" + file);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(OUT, `${name}.jpg`), type: "jpeg", quality: 92 });
  await page.screenshot({ path: path.join(OUT, `${name}.png`) });
  await page.close();
}
await browser.close();
console.log("thumbnails done");
