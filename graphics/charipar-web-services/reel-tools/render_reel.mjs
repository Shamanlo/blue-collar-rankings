// Render <reel_dir>/reel.html frame by frame and mux it with the voiceover + music bed.
// The page must define window.init(timeline, data) and window.setTime(seconds).
// `data` holds every <reel_dir>/assets/*.json file, keyed by file name without ".json".
// Usage:
//   node render_reel.mjs <reel_dir> <audio_dir> <out.mp4>                 full video (30 fps)
//   node render_reel.mjs <reel_dir> <audio_dir> --stills 1.2,5,9 <dir>    PNG stills at those times
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node22/lib/node_modules/playwright")); }

const [reelDir, audioDir, a3, a4, a5] = process.argv.slice(2).map((a, i) => (i < 2 ? path.resolve(a) : a));
const tl = JSON.parse(fs.readFileSync(path.join(reelDir, "timeline.json"), "utf8"));
const data = {};
const assets = path.join(reelDir, "assets");
if (fs.existsSync(assets)) {
  for (const f of fs.readdirSync(assets).filter(f => f.endsWith(".json"))) {
    data[f.slice(0, -5)] = JSON.parse(fs.readFileSync(path.join(assets, f), "utf8"));
  }
}

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on("pageerror", e => { console.error("page error:", e.message); process.exitCode = 1; });
await page.goto("file://" + path.join(reelDir, "reel.html"));
await page.evaluate(() => document.fonts.ready);
await page.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
await page.evaluate(([t, d]) => window.init(t, d), [tl, data]);

if (a3 === "--stills") {
  fs.mkdirSync(a5, { recursive: true });
  for (const s of a4.split(",")) {
    await page.evaluate(t => window.setTime(t), Number(s));
    await page.screenshot({ path: path.join(a5, `t${s}.png`) });
  }
  await browser.close();
  process.exit(process.exitCode || 0);
}

const FPS = 30, N = Math.ceil(tl.duration * FPS);
const ff = spawn("ffmpeg", ["-y", "-hide_banner", "-loglevel", "error",
  "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
  "-i", path.join(audioDir, "voice.wav"), "-i", path.join(audioDir, "music.wav"),
  "-filter_complex",
  // voice: light compression; music: quiet under the voice, louder in the outro; then loudness-normalise
  `[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,apad[v];` +
  `[2:a]volume='if(lt(t,${tl.voiceEnd}),0.07,0.18)':eval=frame[m];` +
  `[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:${tl.duration}[a]`,
  "-map", "0:v", "-map", "[a]",
  "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a3],
  { stdio: ["pipe", "inherit", "inherit"] });

for (let i = 0; i < N; i++) {
  await page.evaluate(t => window.setTime(t), i / FPS);
  const buf = await page.screenshot({ type: "jpeg", quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  if (i % 300 === 0) console.log(`frame ${i}/${N}`);
}
ff.stdin.end();
const code = await new Promise(r => ff.on("close", r));
await browser.close();
if (code !== 0) { console.error("ffmpeg failed"); process.exit(1); }
console.log("wrote", a3);
