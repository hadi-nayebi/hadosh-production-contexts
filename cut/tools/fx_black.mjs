#!/usr/bin/env node
// STANDARDS A10 (Hadi S9, 2026-11-29 14:48 ET): no sound effect plays over a black screen. Video-agnostic.
// Reads the effects stem written by `python3 tools/mix.py out.wav --stems DIR` and, at every --step seconds where the
// stem is sounding (50 ms RMS above standards.fxBlack.fxFloor dBFS), draws the frame through window.film.frameJPEG(t),
// scales it to 480 × 270 (R1's review scale) and measures its luma (Rec. 709 weights on sRGB code values). A frame is
// black when its `percentile` luma is under `blackLuma` (both in video.json standards.fxBlack): nothing in it is lit
// enough to see, so the effect has no picture. Fails if any such moment exists; prints each run of black-under-effect.
//
//   node tools/fx_black.mjs --stems DIR [--video film.json] [--step 0.1] [--from s] [--to s] [--json report.json]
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
const SR = meta.sr, HOP = Math.round(0.05 * SR), N = Math.floor(data[1] / 4 / HOP), lev = new Float64Array(N);
for (let k = 0; k < N; k++) { let s = 0; for (let i = 0; i < HOP; i++) { const v = buf.readInt32LE(data[0] + 4 * (k * HOP + i)) / 2147483648; s += v * v; } lev[k] = 10 * Math.log10(s / HOP + 1e-14); }
const sounding = t => { const k = Math.floor(t / 0.05); return k >= 0 && k < N && lev[k] > S.fxFloor; };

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
const duration = await page.evaluate(() => window.film.duration);
const from = +opt('--from', 0), to = Math.min(+opt('--to', duration), N * 0.05), step = +opt('--step', 0.1);

// luma percentile of the frame at 480 × 270, measured in the page
const luma = t => page.evaluate(async ([t, q]) => {
  const img = new Image(); img.src = 'data:image/jpeg;base64,' + window.film.frameJPEG(t); await img.decode();
  const c = new OffscreenCanvas(480, 270), g = c.getContext('2d'); g.drawImage(img, 0, 0, 480, 270);
  const d = g.getImageData(0, 0, 480, 270).data, h = new Uint32Array(256);
  for (let i = 0; i < d.length; i += 4) h[Math.round(0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2])]++;
  let acc = 0; const need = q / 100 * (d.length / 4); for (let v = 0; v < 256; v++) { acc += h[v]; if (acc >= need) return v; } return 255;
}, [t, S.percentile]);

const log = [], runs = []; let checked = 0, cur = null;
for (let t = from; t < to - 1e-9; t += step) {
  if (!sounding(t)) { if (cur) { runs.push(cur); cur = null; } continue; }
  const y = await luma(t); checked++; const k = Math.floor(t / 0.05);
  log.push({t: +t.toFixed(3), fx: +lev[k].toFixed(1), luma: y});
  if (y < S.blackLuma) { if (cur && t - cur.t1 <= step * 1.5) { cur.t1 = t; cur.fx = Math.max(cur.fx, lev[k]); cur.luma = Math.max(cur.luma, y); } else { if (cur) runs.push(cur); cur = {t0: t, t1: t, fx: lev[k], luma: y}; } }
  else if (cur) { runs.push(cur); cur = null; }
}
if (cur) runs.push(cur);
await browser.close(); server.close();
if (opt('--json')) await writeFile(opt('--json'), JSON.stringify({rule: S._rule, thresholds: S, checked, runs, log}, null, 1));
console.log(`A10 effects over black: ${checked} sounding moments checked (${from.toFixed(2)}–${to.toFixed(2)} s, step ${step} s; black = ${S.percentile}th-percentile luma < ${S.blackLuma}/255 at 480×270)`);
for (const r of runs) console.log(`  FAIL ${r.t0.toFixed(2)}–${(r.t1 + step).toFixed(2)} s: effect at ${r.fx.toFixed(1)} dBFS over a black frame (luma ${r.luma}/255)`);
console.log(runs.length ? `FAIL: ${runs.length} stretch(es)` : 'PASS');
process.exit(runs.length ? 1 : 0);
