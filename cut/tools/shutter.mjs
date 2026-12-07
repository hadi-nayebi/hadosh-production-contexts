#!/usr/bin/env node
// STANDARDS I16 (gate 4au): lists how many motion-blur samples the compiler takes per output frame (window.film.shutter,
// video.json output.motionBlur, with `adaptive`), so the frames the adaptive shutter raises, and the render cost, are seen.
// Prints each run of raised frames with its largest count and the estimated on-screen step between samples. Video-agnostic.
//
//   node tools/shutter.mjs [--video film.json] [--from s] [--to s] [--json report.json]
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(req.method === 'HEAD' ? undefined : body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
page.on('pageerror', e => console.error('page error:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const {duration, fps} = await page.evaluate(() => ({duration: window.film.duration, fps: window.film.fps}));
const from = +opt('--from', 0), to = +opt('--to', duration);
const frames = []; for (let f = Math.ceil(from * fps - 1e-9); f / fps < to - 1e-9; f++) frames.push(f);
const counts = []; for (let i = 0; i < frames.length; i += 300) counts.push(...await page.evaluate(([fs, fps]) => fs.map(f => window.film.shutter(f / fps).length), [frames.slice(i, i + 300), fps]));
await browser.close(); server.close();
const base = Math.min(...counts), runs = []; let total = 0;
frames.forEach((f, k) => { const c = counts[k]; total += c; if (c <= base) return; const last = runs[runs.length - 1];
  if (last && f - last.f1 === 1) { last.f1 = f; last.max = Math.max(last.max, c); last.sum += c; } else runs.push({f0: f, f1: f, max: c, sum: c}); });
console.log(`shutter (I16): ${frames.length} frames ${from.toFixed(3)}-${to.toFixed(3)} s; base ${base} samples; ${counts.filter(c => c > base).length} frames raised; samples ${total} (x${(total / (base * frames.length)).toFixed(3)} the fixed shutter's)`);
for (const r of runs) console.log(`  frames ${r.f0}-${r.f1} (${(r.f0 / fps).toFixed(3)}-${((r.f1 + 1) / fps).toFixed(3)} s): up to ${r.max} samples${r.max >= 32 ? ' (capped)' : ''}`);
if (opt('--json')) await writeFile(opt('--json'), JSON.stringify({from, to, fps, frames, counts}, null, 0));
