// Render driver (video-agnostic): films the compiler frame by frame.
//   node render.mjs film.json stills out_dir t1 t2 ...      full-size JPEG stills
//   node render.mjs film.json video out.mp4 start end [fps]  one encoded chunk (temp name, renamed on success)
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn } from 'child_process';
const root = path.dirname(new URL(import.meta.url).pathname);
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.otf': 'font/otf', '.ttf': 'font/ttf', '.webp': 'image/webp' };
const srv = http.createServer((q, res) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { res.writeHead(404); res.end(); } else { res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(b); } }); });
await new Promise(r => srv.listen(0, r)); const port = srv.address().port;
const [film, mode, out, ...rest] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-vsync'] });
const spec = JSON.parse(fs.readFileSync(path.join(root, film))); const SCALE = +(process.env.SCALE || 1); spec.width = Math.round(spec.width * SCALE); spec.height = Math.round(spec.height * SCALE);
const p = await b.newPage({ viewport: { width: spec.width, height: spec.height } });
p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text().slice(0, 300)); });
p.on('pageerror', e => console.log('[pageerror]', e.message));
await p.goto(`http://localhost:${port}/index.html?render=1&scale=${SCALE}&film=${film}`); await p.waitForFunction('window.ready', null, { timeout: 600000 });
const canvas = await p.$('canvas');
// read the frame straight from the WebGL canvas after drawing (no compositor tiles, so no partially painted frames)
// The software GL rasteriser occasionally drops a tile (a black rectangle). Grain means no real area is ever exactly 0
// after an 8x downscale, so any exactly-black cell marks a dropped tile: draw that frame again.
async function shot(t) {
  for (let k = 0; k < 4; k++) {
    const r = await p.evaluate(t => {
      window.seek(t); const cv = document.querySelector('canvas');
      const sc = window.__chk || (window.__chk = Object.assign(document.createElement('canvas'), { width: Math.round(cv.width / 8), height: Math.round(cv.height / 8) }));
      const g = sc.getContext('2d', { willReadFrequently: true }); g.drawImage(cv, 0, 0, sc.width, sc.height);
      const W = sc.width, H = sc.height, px = g.getImageData(0, 0, W, H).data; const I = new Int32Array((W + 1) * (H + 1));
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; const z = px[i] + px[i + 1] + px[i + 2] === 0 ? 1 : 0; I[(y + 1) * (W + 1) + x + 1] = z + I[y * (W + 1) + x + 1] + I[(y + 1) * (W + 1) + x] - I[y * (W + 1) + x]; }
      let block = 0; const B = 6; // any fully black 6x6 cell window (48x48 px) is a dropped tile
      for (let y = 0; y + B <= H && !block; y++) for (let x = 0; x + B <= W; x++) { const n = I[(y + B) * (W + 1) + x + B] - I[y * (W + 1) + x + B] - I[(y + B) * (W + 1) + x] + I[y * (W + 1) + x]; if (n === B * B) { block = 1; break; } }
      return { zero: block, d: cv.toDataURL('image/jpeg', 0.93) };
    }, t);
    if (!r.zero || k === 3) { if (k) console.log('redrew frame at', t.toFixed(3), 'tries', k + 1, 'still black', r.zero); return Buffer.from(r.d.slice(r.d.indexOf(',') + 1), 'base64'); }
  }
}
if (mode === 'stills') {
  fs.mkdirSync(out, { recursive: true });
  for (const t of rest.map(Number)) { const buf = await shot(t); fs.writeFileSync(path.join(out, `t${t.toFixed(2).padStart(7, '0')}.jpg`), buf); console.log('still', t); }
} else {
  const [s, e, fpsArg] = rest.map(Number); const fps = fpsArg || spec.fps || 30; const tmp = out.replace(/\.mp4$/, '.part.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(fps), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  const f0 = Math.round(s * fps), f1 = Math.round(e * fps); const t0 = Date.now();
  for (let f = f0; f < f1; f++) { const buf = await shot(f / fps); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if ((f - f0) % 60 === 0) console.log(`${out} frame ${f}/${f1} ${((Date.now() - t0) / 1000 / Math.max(1, f - f0)).toFixed(2)} s/f`); }
  ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); if (code === 0) fs.renameSync(tmp, out); else { console.error('ffmpeg failed', code); process.exitCode = 1; }
}
await b.close(); srv.close();
