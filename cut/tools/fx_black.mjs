#!/usr/bin/env node
// STANDARDS A10 (Hadi S9, 2026-11-29 14:48 ET): no sound effect plays over a black screen. Video-agnostic.
// Reads the effects stem written by `python3 tools/mix.py out.wav --stems DIR`, finds every 50 ms window where it is
// sounding (RMS above standards.fxBlack.fxFloor dBFS), and draws EVERY output frame that overlaps a sounding window
// (integer sample arithmetic: frame f spans samples [f·SR/fps, (f+1)·SR/fps), window k spans [k·HOP, (k+1)·HOP)), at its
// frame time f/fps, through window.film.frameJPEG(t). Each frame is scaled to 480 × 270 (R1's review scale) and its
// luma measured (Rec. 709 weights on sRGB code values). A frame is black when its `percentile` luma is under
// `blackLuma` (both in video.json standards.fxBlack): nothing in it is lit enough to see, so the effect has no picture.
// Fails if any such frame exists; prints each run of black-under-effect. (Until 2026-11-29 it sampled every --step
// 0.1 s, which skipped every other 50 ms window: s-codex-043 showed a 50 ms effect over black passing. --step is gone.)
//
//   node tools/fx_black.mjs --stems DIR [--video film.json] [--from s] [--to s] [--json report.json]
// Exit code 1 on any failure.
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const stems = opt('--stems'); if (!stems) { console.error('usage: fx_black.mjs --stems DIR'); process.exit(2); }
const meta = JSON.parse(await readFile(path.join(stems, 'stems.json'), 'utf8'));
const vfile = path.resolve(root, opt('--video', 'video.json'));
const S = JSON.parse(await readFile(vfile, 'utf8')).standards?.fxBlack;
if (!S) { console.error('video.json standards has no "fxBlack" block'); process.exit(1); }
const bus = S.bus || 'fx'; if (!meta.buses.includes(bus)) { console.error(`stems have no "${bus}" bus`); process.exit(1); }

// int32 mono WAV (mix.py --stems): find the data chunk, 50 ms RMS in dBFS.
const buf = await readFile(path.join(stems, bus + '.wav')); let off = 12, data = null;
while (off < buf.length - 8) { const id = buf.toString('ascii', off, off + 4), n = buf.readUInt32LE(off + 4); if (id === 'data') { data = [off + 8, n]; break; } off += 8 + n + (n & 1); }
// The last window may be partial (the stem need not be a whole number of 50 ms windows): it is kept, and its RMS is taken
// over the samples it has (s-codex-044: a tone on only the final frame of a stem ending mid-window was dropped and passed).
const SR = meta.sr, HOP = Math.round(0.05 * SR), NS = Math.floor(data[1] / 4), N = Math.ceil(NS / HOP), lev = new Float64Array(N);
for (let k = 0; k < N; k++) { const a = k * HOP, b = Math.min(NS, a + HOP); let s = 0; for (let i = a; i < b; i++) { const v = buf.readInt32LE(data[0] + 4 * i) / 2147483648; s += v * v; } lev[k] = 10 * Math.log10(s / (b - a) + 1e-14); }
const wEnd = k => Math.min(NS, (k + 1) * HOP); // a window's end sample (the partial last window ends at the stem's end)

const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(req.method === 'HEAD' ? undefined : body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
page.on('pageerror', e => console.error('page error:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const {duration, fps} = await page.evaluate(() => ({duration: window.film.duration, fps: window.film.fps ?? window.film.video?.fps}));
if (!Number.isInteger(fps) || fps <= 0) { console.error('film has no integer fps'); process.exit(1); }
if (args.includes('--step')) console.error('note: --step is ignored; every frame overlapping a sounding window is checked');
const from = +opt('--from', 0), to = Math.min(+opt('--to', duration), NS / SR);
// every output frame f (time f/fps) that overlaps a sounding 50 ms window k, in integers: f·SR < end(k)·fps and (f+1)·SR > k·HOP·fps
const frames = new Set();
for (let k = 0; k < N; k++) {
  if (!(lev[k] > S.fxFloor)) continue;
  const f0 = Math.floor(k * HOP * fps / SR), f1 = Math.ceil(wEnd(k) * fps / SR) - 1;
  for (let f = f0; f <= f1; f++) if (f * SR < wEnd(k) * fps && (f + 1) * SR > k * HOP * fps) frames.add(f);
}
const order = [...frames].filter(f => f / fps >= from - 1e-9 && f / fps < to - 1e-9).sort((a, b) => a - b);
// loudest sounding window under frame f
const fxAt = f => { let m = -Infinity; for (let k = Math.floor(f * SR / (HOP * fps)); k * HOP * fps < (f + 1) * SR && k < N; k++) if (k >= 0 && lev[k] > S.fxFloor) m = Math.max(m, lev[k]); return m; };

// luma percentile of the frame at 480 × 270, measured in the page
const luma = t => page.evaluate(async ([t, q]) => {
  const img = new Image(); img.src = 'data:image/jpeg;base64,' + window.film.frameJPEG(t); await img.decode();
  const c = new OffscreenCanvas(480, 270), g = c.getContext('2d'); g.drawImage(img, 0, 0, 480, 270);
  const d = g.getImageData(0, 0, 480, 270).data, h = new Uint32Array(256);
  for (let i = 0; i < d.length; i += 4) h[Math.round(0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2])]++;
  let acc = 0; const need = q / 100 * (d.length / 4); for (let v = 0; v < 256; v++) { acc += h[v]; if (acc >= need) return v; } return 255;
}, [t, S.percentile]);

const log = [], runs = []; let checked = 0, cur = null;
for (const f of order) {
  const t = f / fps, y = await luma(t), fx = fxAt(f); checked++;
  log.push({frame: f, t: +t.toFixed(4), fx: +fx.toFixed(1), luma: y});
  if (y < S.blackLuma) { if (cur && f === cur.f1 + 1) { cur.f1 = f; cur.fx = Math.max(cur.fx, fx); cur.luma = Math.max(cur.luma, y); } else { if (cur) runs.push(cur); cur = {f0: f, f1: f, fx, luma: y}; } }
  else if (cur) { runs.push(cur); cur = null; }
}
if (cur) runs.push(cur);
await browser.close(); server.close();
if (opt('--json')) await writeFile(opt('--json'), JSON.stringify({rule: S._rule, thresholds: S, checked, runs, log}, null, 1));
console.log(`A10 effects over black: ${checked} frames checked, every frame overlapping a sounding 50 ms window (${from.toFixed(2)}–${to.toFixed(2)} s at ${fps} fps; black = ${S.percentile}th-percentile luma < ${S.blackLuma}/255 at 480×270)`);
for (const r of runs) console.log(`  FAIL frames ${r.f0}–${r.f1} (${(r.f0 / fps).toFixed(3)}–${((r.f1 + 1) / fps).toFixed(3)} s): effect at ${r.fx.toFixed(1)} dBFS over a black frame (luma ${r.luma}/255)`);
console.log(runs.length ? `FAIL: ${runs.length} stretch(es)` : 'PASS');
process.exit(runs.length ? 1 : 0);
