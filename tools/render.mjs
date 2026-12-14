// Headless capture of the compiler page. Picture frame by frame; sound from the compiler's own mix.
// node tools/render.mjs --out renders/x.mp4 [--from a --to b] [--noaudio] [--video video.json]
//                       --stills 1.0,2.0 [--dir qa/stills]        full-size stills
//                       --qa qa/text.json [--every 0.5]           every drawn text with its effective size and box
//                       --sound renders/mix.wav                   the mix only, with its measurement report beside it
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import {spawn} from 'node:child_process';
import {createRequire} from 'node:module';
const require = createRequire('/home/claude/tools/chrom/');
const chromium = (m => m.default || m)(require('@sparticuz/chromium')); const puppeteer = require('puppeteer-core');
const A = {}; const av = process.argv.slice(2);
for (let i = 0; i < av.length; i++) if (av[i].startsWith('--')) { const nx = av[i + 1]; A[av[i].slice(2)] = nx !== undefined && !nx.startsWith('--') ? (i++, nx) : true; }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MIME = {'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.ttf':'font/ttf','.otf':'font/otf','.woff2':'font/woff2','.wav':'audio/wav','.flac':'audio/flac'};
const srv = http.createServer((req, res) => { const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, {'Content-Type': MIME[path.extname(p)] || 'application/octet-stream'}); res.end(d); }); });
await new Promise(r => srv.listen(0, r)); const port = srv.address().port;
const browser = await puppeteer.launch({executablePath: await chromium.executablePath(), args: [...chromium.args.filter(a => !/^--use-gl|^--use-angle|^--enable-unsafe-swiftshader/.test(a)), '--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  headless: 'shell', defaultViewport: {width: 1920, height: 1080}, protocolTimeout: 3600000});
const page = await browser.newPage();
page.on('console', m => { if (!A.quiet) console.log('[page]', m.text()); }); page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/engine/index.html?capture=1&video=../${A.video || 'video.json'}`);
await page.waitForFunction('window.FILM_ERROR || (window.FILM && window.FILM.ready)', {timeout: 600000});
const err = await page.evaluate(() => window.FILM_ERROR); if (err) { console.log('page failed:', err); await browser.close(); srv.close(); process.exit(1); }
const meta = await page.evaluate(() => ({d: window.FILM.duration, fps: window.FILM.fps}));
console.log('film', meta.d.toFixed(2), 's at', meta.fps, 'fps');
const grab = async t => Buffer.from(await page.evaluate(async t => { await window.FILM.frame(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t), 'base64');
const run = (args, input) => new Promise((ok, no) => { const p = spawn('ffmpeg', args, {stdio: [input ? 'pipe' : 'ignore', 'inherit', 'inherit']}); if (input) p.stdin.end(input); p.on('close', c => c ? no(new Error('ffmpeg ' + c)) : ok()); });
async function writeSound(file) {
  const info = await page.evaluate(() => window.FILM.sound()); const CH = 1 << 20; const parts = [];
  for (let i = 0; i < info.n; i += CH) parts.push(Buffer.from(await page.evaluate((i, n) => window.FILM.soundChunk(i, n), i, CH), 'base64'));
  fs.mkdirSync(path.dirname(file), {recursive: true});
  await run(['-y', '-loglevel', 'error', '-f', 'f32le', '-ar', String(info.SR), '-ac', '1', '-i', '-', '-af', 'pan=stereo|c0=c0|c1=c0', '-c:a', 'pcm_s24le', file], Buffer.concat(parts));
  fs.writeFileSync(file.replace(/\.wav$/, '.report.json'), JSON.stringify(info.report, null, 1));
  console.log('sound', path.relative(ROOT, file), 'LUFS', info.report.lufs, 'TP', info.report.true_peak); return file;
}
if (A.sound) await writeSound(path.resolve(ROOT, A.sound));
else if (A.qa) {
  const every = +(A.every || 0.5), out = [], from = +(A.from || 0), to = +(A.to || meta.d);
  for (let t = from; t < to - 1e-6; t += every) out.push({t: +t.toFixed(3), texts: await page.evaluate(t => window.FILM.frame(t, true), t)});
  fs.mkdirSync(path.dirname(path.resolve(ROOT, A.qa)), {recursive: true}); fs.writeFileSync(path.resolve(ROOT, A.qa), JSON.stringify(out)); console.log('qa', A.qa, out.length, 'samples');
} else if (A.stills) {
  const dir = path.resolve(ROOT, A.dir || 'qa/stills'); fs.mkdirSync(dir, {recursive: true});
  for (const t of String(A.stills).split(',').map(Number)) { fs.writeFileSync(path.join(dir, `t${t.toFixed(2).padStart(7, '0')}.png`), await grab(t)); console.log('still', t); }
} else {
  const from = +(A.from || 0), to = +(A.to || meta.d), fps = meta.fps;
  const out = path.resolve(ROOT, A.out || 'renders/video.mp4'); fs.mkdirSync(path.dirname(out), {recursive: true});
  const pic = out.replace(/\.mp4$/, '.picture.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', A.preset || 'slow', '-crf', String(A.crf || 14), '-pix_fmt', 'yuv420p', '-r', String(fps), pic], {stdio: ['pipe', 'inherit', 'inherit']});
  const n0 = Math.round(from * fps), n1 = Math.round(to * fps); const T = Date.now();
  for (let n = n0; n < n1; n++) { const buf = await grab(n / fps); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (n % 150 === 0) console.log(`frame ${n}/${n1} ${((Date.now() - T) / 1000).toFixed(0)}s`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  if (!A.noaudio && from === 0) {   // the picture stream is copied, never re-encoded
    const wav = await writeSound(out.replace(/\.mp4$/, '.mix.wav'));
    await run(['-y', '-loglevel', 'error', '-i', pic, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', out]);
    fs.unlinkSync(pic);
  } else fs.renameSync(pic, out);
  console.log('wrote', path.relative(ROOT, out));
}
await browser.close(); srv.close();
