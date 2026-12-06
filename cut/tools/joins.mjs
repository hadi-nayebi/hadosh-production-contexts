#!/usr/bin/env node
// Full-size output frames (motion-blurred, as rendered) at every unit join: two frames before the join, the unit's last
// frame, the next unit's first, one after. Gate 4al: the frames on either side of a join are where a shutter that spans
// it would blend two shots. Video-agnostic.
//   node tools/joins.mjs <cut dir> <out dir>
import {chromium} from 'playwright';
import {createServer} from 'node:http'; import {readFile, writeFile, mkdir} from 'node:fs/promises'; import path from 'node:path';
const [root, out] = process.argv.slice(2).map(p => path.resolve(p)); await mkdir(out, {recursive: true});
const server = createServer(async (req, res) => { try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); const body = await readFile(p); res.writeHead(200, {'content-type': p.endsWith('.html') ? 'text/html' : p.endsWith('.json') ? 'application/json' : p.endsWith('.svg') ? 'image/svg+xml' : 'application/octet-stream'}); res.end(body); } catch { res.writeHead(404); res.end(); } }).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const {units, fps} = await page.evaluate(() => ({units: window.film.units, fps: window.film.fps}));
const rows = [];
for (const [id, start] of units.slice(1)) { const i0 = Math.ceil(start * fps - 1e-6);
  for (const i of [i0 - 2, i0 - 1, i0, i0 + 1]) { const b64 = await page.evaluate(t => window.film.frameJPEG(t), i / fps);
    const f = path.join(out, `${id}_f${i}.jpg`); await writeFile(f, Buffer.from(b64, 'base64')); rows.push(f); } }
console.log(JSON.stringify({units, n: rows.length})); await browser.close(); server.close();
