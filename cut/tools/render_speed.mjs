// Render speed and render equivalence (hourly run 2026-12-06 16:32Z).
//   node tools/render_speed.mjs scan [--every 3] [--page index.html] [--query "&depthreuse=0"]
//       times one output frame (all motion-blur sub-frames, JPEG) every N seconds of the film and estimates the
//       single-process render time. Two processes (render.mjs chunks --only …) take about half.
//   node tools/render_speed.mjs compare OUTDIR t1,t2,… [--page-a index.orig.html] [--page-b index.html] [--query-a …] [--query-b …]
//       renders the same output frames from two compiler pages (or two query strings) as PNG and reports the per-frame
//       difference: interior (8 px in from the frame edge) mean, 99.99th percentile and max on 0–255.
// Both serve cut/ (or --root) on loopback like render.mjs. Use it before and after any compiler change meant to be
// pixel-neutral, and record the numbers in the commit or the gate file.
import {chromium} from 'playwright'; import {createServer} from 'http'; import {readFile, writeFile, mkdir} from 'fs/promises'; import path from 'path'; import {fileURLToPath} from 'url';
const argv = process.argv.slice(2), mode = argv[0], opt = (k, d) => { const i = argv.indexOf(k); return i > 0 ? argv[i + 1] : d; };
const root = path.resolve(opt('--root', path.join(path.dirname(fileURLToPath(import.meta.url)), '..')));
const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => { try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const b = await readFile(p);
  res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(b); } catch { res.writeHead(404); res.end(); } }).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
async function open(page, query, png) { const p = await browser.newPage({viewport: {width: 640, height: 360}});
  await p.goto(`http://127.0.0.1:${server.address().port}/${page}?render${query || ''}`); await p.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
  if (png) await p.evaluate(() => { const o = HTMLCanvasElement.prototype.toDataURL; HTMLCanvasElement.prototype.toDataURL = function () { return 'x' + o.call(this, 'image/png'); }; }); // frameJPEG strips 23 chars
  return p; }
if (mode === 'scan') { const every = +opt('--every', 3), p = await open(opt('--page', 'index.html'), opt('--query', '')), D = await p.evaluate(() => window.film.duration); let est = 0; const row = [];
  for (let t = .5; t < D; t += every) { await p.evaluate(t => window.film.frameJPEG(t), t - 1 / 30); const a = Date.now(); await p.evaluate(t => window.film.frameJPEG(t), t); const ms = Date.now() - a; row.push(`${t.toFixed(1)}:${ms}`); est += ms * every * 30 / 1000; }
  console.log(row.join(' ')); console.log(`estimated single-process render: ${(est / 60).toFixed(1)} min`); }
else if (mode === 'compare') { const out = argv[1], ts = argv[2].split(',').map(Number); await mkdir(out, {recursive: true});
  for (const [k, page, q] of [['a', opt('--page-a', 'index.html'), opt('--query-a', '')], ['b', opt('--page-b', 'index.html'), opt('--query-b', '')]]) { const p = await open(page, q, true);
    for (const t of ts) await writeFile(path.join(out, `${k}_${t.toFixed(3)}.png`), Buffer.from(await p.evaluate(t => window.film.frameJPEG(t), t), 'base64')); await p.close(); }
  const {execFileSync} = await import('child_process');
  console.log(execFileSync('python3', ['-c', `import sys,numpy as np
from PIL import Image
for t in sys.argv[2:]:
  a=np.asarray(Image.open(f'{sys.argv[1]}/a_{t}.png').convert('RGB')).astype(int); b=np.asarray(Image.open(f'{sys.argv[1]}/b_{t}.png').convert('RGB')).astype(int); d=np.abs(a-b); i=d[8:-8,8:-8]
  print(t, 'interior mean %.3f p99.99 %d max %d | whole-frame mean %.3f' % (i.mean(), np.percentile(i, 99.99), i.max(), d.mean()))`, out, ...ts.map(t => t.toFixed(3))], {encoding: 'utf8'})); }
else { console.error('usage: render_speed.mjs scan|compare …'); process.exitCode = 2; }
await browser.close(); server.close();
