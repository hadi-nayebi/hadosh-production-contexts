#!/usr/bin/env node
// STANDARDS I15 (gate 4ai/4aj, 2026-12-06): the scene covers the whole frame at every moment the shutter sees. Video-agnostic.
// For every motion-blur sub-frame time of every output frame in the span (video.json output.motionBlur: the times
// renderOutput averages), draws the frame on a transparent canvas through window.film.cover(t) and measures the share of
// pixels no node covers (alpha under standards.cover.alpha). Those pixels show the film's background, black: a plate that
// doesn't reach the frame edge, or a gap between plates, seen inside a whip as a black bar. A sub-frame fails when its bare
// share exceeds standards.cover.maxBare. Spans a unit declares on purpose (unit qa.allowBare: [[t0, t1, why], ...] in unit
// time, number | cue | [cue, offset] as in qa.allowStill; e.g. a beat that is about darkness) are skipped and listed. Prints each failing run with its worst sub-frame,
// its bare share and the bare band from each edge in reference units (x 1920/W for output pixels).
//
//   node tools/cover.mjs [--video film.json] [--from s] [--to s] [--frames] [--width px] [--json report.json]
// --frames samples output frame times only (no sub-frames). Exit code 1 on any failure.
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(req.method === 'HEAD' ? undefined : body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const vfile = path.resolve(root, opt('--video', 'video.json')), video = JSON.parse(await readFile(vfile, 'utf8'));
const S = video.standards?.cover; if (!S) { console.error('video.json standards has no "cover" block'); process.exit(1); }
// declared bare spans, in film seconds
const allow = []; let t0u = 0;
for (const e of video.units) { const u = JSON.parse(await readFile(path.resolve(path.dirname(vfile), e.src), 'utf8'));
  const ut = v => typeof v === 'number' ? v : typeof v === 'string' ? (v in (u.cues || {}) ? ut(u.cues[v]) : NaN) : Array.isArray(v) && v.length === 2 ? ut(v[0]) + v[1] : NaN; // as validate.mjs: number | cue | [cue, offset]
  for (const [a, b, why] of u.qa?.allowBare || []) allow.push([t0u + ut(a), t0u + ut(b), e.id, why]); t0u += u.duration; }
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
page.on('pageerror', e => console.error('page error:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const {duration, fps} = await page.evaluate(() => ({duration: window.film.duration, fps: window.film.fps}));
const mb = video.output.motionBlur || {subframes: 1, shutter: 0}, n = args.includes('--frames') ? 1 : mb.subframes;
const from = +opt('--from', 0), to = +opt('--to', duration), width = +opt('--width', 480);
const times = [];
// The compiler's own shutter samples (window.film.shutter: clamped to the frame's unit, gate 4al), so this checks what is drawn.
const frames = []; for (let f = Math.ceil(from * fps - 1e-9); f / fps < to - 1e-9; f++) frames.push(f);
const shut = n === 1 ? frames.map(f => [f / fps]) : await page.evaluate(([fs, fps]) => fs.map(f => window.film.shutter(f / fps)), [frames, fps]);
frames.forEach((f, k) => { for (const t of shut[k]) times.push([f, n === 1 ? Math.max(0, Math.min(duration - 1e-6, t)) : t]); });
const fails = [], skipped = new Map(); let worst = 0;
for (let i = 0; i < times.length; i += 200) {
  const batch = times.slice(i, i + 200);
  const res = await page.evaluate(([ts, o]) => ts.map(([, t]) => window.film.cover(t, o)), [batch, {width, alpha: S.alpha}]);
  res.forEach((r, k) => { const [f, t] = batch[k], a = allow.find(x => t >= x[0] && t < x[1]);
    if (a) { skipped.set(a, (skipped.get(a) || 0) + 1); return; } worst = Math.max(worst, r.bare);
    if (r.bare > S.maxBare) { const last = fails[fails.length - 1];
      if (last && f - last.f1 <= 1) { last.f1 = f; last.t1 = t; if (r.bare > last.worst.bare) last.worst = {...r, t}; }
      else fails.push({f0: f, f1: f, t0: t, t1: t, worst: {...r, t}}); } });
}
await browser.close(); server.close();
const fmt = v => v.toFixed(3), E = e => Object.entries(e).filter(([, v]) => v > 0).map(([k, v]) => `${k} ${v.toFixed(0)} u`).join(', ') || 'no full edge band';
console.log(`cover (I15): ${times.length} sub-frame times, ${fmt(from)}-${fmt(to)} s, ${n} per frame, at ${width} px; limit bare <= ${(S.maxBare * 100).toFixed(2)}% (alpha < ${S.alpha})`);
for (const [a, c] of skipped) console.log(`  allowBare ${a[2]} ${fmt(a[0])}-${fmt(a[1])} s (${c} samples): ${a[3]}`);
for (const x of fails) console.log(`  FAIL frames ${x.f0}-${x.f1} (${fmt(x.f0 / fps)}-${fmt((x.f1 + 1) / fps)} s): worst ${(x.worst.bare * 100).toFixed(2)}% bare at ${fmt(x.worst.t)} s; ${E(x.worst.edges)}`);
console.log(fails.length ? `COVER FAIL: ${fails.length} run(s)` : `COVER PASS (worst bare ${(worst * 100).toFixed(3)}%)`);
if (opt('--json')) await writeFile(opt('--json'), JSON.stringify({from, to, subframes: n, width, limit: S, fails, allow: [...skipped].map(([a, c]) => ({span: a, samples: c}))}, null, 1));
process.exit(fails.length ? 1 : 0);
