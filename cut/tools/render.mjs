#!/usr/bin/env node
// Render the HTML film (video-agnostic). Frames come from window.film.frameJPEG(t):
// motion-blurred, post-processed output frames at video.json output size and fps.
//
//   node tools/render.mjs video out.mp4 [--from s] [--to s]      picture only (H.264)
//   node tools/render.mjs stills dir t1,t2,...                    JPEG stills
//   node tools/render.mjs sheet out.jpg --from s --to s --every s [--cols n]   contact sheet
//   node tools/render.mjs mux picture.mp4 mix.wav out.mp4         add audio (mastered to A1, see master)
//   node tools/render.mjs master mix.wav out.wav                  A1 master: gain + true-peak limiter, iterated to the target
//   node tools/render.mjs probe "<js expr using t>" t1,t2,...   print values (debugging: window.film.depth(t, id), ...)
//
// Needs Node, the `playwright` package, Chrome/Chromium (CHROME env or /usr/bin/google-chrome), ffmpeg.
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile, mkdir, rm} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [mode, ...rest] = process.argv.slice(2), opt = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : d; }, flag = k => rest.includes(k); // flag(): a switch with no value (s-codex-034: opt() read the next argument, undefined when trailing)
const run = (cmd, args) => new Promise((ok, bad) => { const p = spawn(cmd, args, {stdio: ['ignore', 'inherit', 'inherit']}); p.on('close', c => c ? bad(Error(cmd + ' exited ' + c)) : ok()); });

// A1 master: gain to the loudness target, then a true-peak ceiling (a limiter at 4x oversampling, 0.8 dB under the
// limit for the AAC encode), repeated until the integrated loudness is within 0.2 LU (limiting lowers it). One-pass
// loudnorm can't do this: speech peaks sit near the voice bus ceiling, so the gain to -14 LUFS forces its dynamic mode,
// which measured -15.3 LUFS on Unit 4 (A1 fails).
const measure = f => new Promise((ok, bad) => { const p = spawn('ffmpeg', ['-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-']); let e = '';
  p.stderr.on('data', d => e += d); p.on('close', () => { const I = [...e.matchAll(/^\s+I:\s+(-?[\d.]+) LUFS/gm)].pop(), P = [...e.matchAll(/^\s+Peak:\s+(-?[\d.inf]+) dBFS/gm)].pop();
    I ? ok({I: +I[1], TP: P ? +P[1] : NaN}) : bad(Error('ebur128: no reading for ' + f)); }); });
async function master(mix, out) {
  const video = JSON.parse(await readFile(path.join(root, 'video.json'), 'utf8')), M = video.audioBus.master, ceil = Math.pow(10, (M.limit_dBTP - 0.8) / 20);
  let g = M.target_LUFS - (await measure(mix)).I, m;
  for (let k = 0; k < 4; k++) {
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', mix, '-af', `volume=${g.toFixed(2)}dB,aresample=192000,alimiter=limit=${ceil.toFixed(4)}:attack=1:release=60:level=false,aresample=48000`, '-c:a', 'pcm_s24le', out]);
    m = await measure(out); if (Math.abs(m.I - M.target_LUFS) <= 0.2) break; g += M.target_LUFS - m.I; }
  console.log(`master: gain ${g.toFixed(2)} dB -> ${m.I} LUFS, true peak ${m.TP} dBTP (A1: ${M.target_LUFS} LUFS, <= ${M.limit_dBTP} dBTP)`); return m;
}
if (mode === 'master') { await master(rest[0], rest[1]); process.exit(0); }
// listen: a listening copy of a film span for Hadi. The film's own master (static gain + true-peak limiter), never
// one-pass loudnorm: its dynamic mode lifted the Unit 1 radio fade from -30 dB back to -12 dB in every copy sent on
// 2026-11-28/29 (S6). The copy is then measured against the mix: each named span's level re the reference span must
// match within 1.5 dB, or it isn't written.   node tools/render.mjs listen mix.wav from to out.m4a "A1:1.4-2.9,..." ref:12-14
if (mode === 'listen') {
  const [mix, from, to, out, spans, refArg] = rest, tmp = out + '.cut.wav', mst = out + '.master.wav';
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-ss', from, '-to', to, '-i', mix, '-c:a', 'pcm_s24le', tmp]); await master(tmp, mst);
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', mst, '-c:a', 'aac', '-b:a', '192k', out]);
  const level = (f, a, b) => new Promise(ok => { const p = spawn('ffmpeg', ['-hide_banner', '-nostats', '-ss', String(a), '-to', String(b), '-i', f, '-af', 'volumedetect', '-f', 'null', '-']); let e = '';
    p.stderr.on('data', d => e += d); p.on('close', () => ok(+e.match(/mean_volume: (-?[\d.]+) dB/)[1])); });
  const [r0, r1] = refArg.replace('ref:', '').split('-').map(Number); let bad = 0;
  for (const sp of spans.split(',')) { const [n, ab] = sp.split(':'), [a, b] = ab.split('-').map(Number);
    const dm = (await level(tmp, a, b)) - (await level(tmp, r0, r1)), dc = (await level(out, a, b)) - (await level(out, r0, r1));
    console.log(`${n}: mix ${dm.toFixed(1)} dB, copy ${dc.toFixed(1)} dB re reference`); if (Math.abs(dm - dc) > 1.5) bad++; }
  await rm(tmp, {force: true}); await rm(mst, {force: true});
  if (bad) { await rm(out, {force: true}); console.error('listening copy changes the balance: not written'); process.exit(3); }
  process.exit(0);
}
if (mode === 'mux') {
  const [pic, mix, out] = rest, mastered = out.replace(/\.[^.]+$/, '') + '.master.wav'; await master(mix, mastered);
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', pic, '-i', mastered, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out]);
  const m = await measure(out); console.log(`wrote ${out}: ${m.I} LUFS, true peak ${m.TP} dBTP after AAC`); process.exit(0);
}

const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(req.method === 'HEAD' ? undefined : body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
page.on('pageerror', e => console.error('page error:', e.message)); page.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
const t0 = Date.now();
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const {duration, fps} = await page.evaluate(() => ({duration: window.film.duration, fps: window.film.fps}));
console.log(`loaded in ${((Date.now() - t0) / 1000).toFixed(1)} s; film ${duration.toFixed(2)} s @ ${fps} fps`);
const frame = async t => Buffer.from(await page.evaluate(t => window.film.frameJPEG(t), t), 'base64');

if (mode === 'stills') { const [dir, list] = rest; await mkdir(dir, {recursive: true});
  for (const t of list.split(',').map(Number)) await writeFile(path.join(dir, `t${t.toFixed(2).padStart(7, '0')}.jpg`), await frame(t)); }
else if (mode === 'sheet') { const out = rest[0], a = +opt('--from', 0), b = +opt('--to', duration), ev = +opt('--every', 1), cols = +opt('--cols', 6), dir = out + '.d'; await mkdir(dir, {recursive: true});
  const files = []; for (let t = a; t <= b + 1e-6; t += ev) { const f = path.join(dir, `${files.length}.jpg`); await writeFile(f, await frame(Math.min(t, duration - 1e-3))); files.push(f); }
  const rows = Math.ceil(files.length / cols); await run('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '1', '-i', path.join(dir, '%d.jpg'), '-vf', `scale=480:-1,tile=${cols}x${rows}`, '-frames:v', '1', out]); }
else if (mode === 'video') { const out = rest[0], a = +opt('--from', 0), b = Math.min(+opt('--to', duration), duration), video = JSON.parse(await readFile(path.join(root, 'video.json'), 'utf8'));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', String(video.output.crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], {stdio: ['pipe', 'inherit', 'inherit']});
  const n = Math.round((b - a) * fps), t1 = Date.now();
  for (let i = 0; i < n; i++) { const buf = await frame(a + i / fps); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t1) / 1000 / (i + 1)).toFixed(2)} s/frame`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('wrote', out, n, 'frames'); }
else if (mode === 'chunks' || mode === 'film' || mode === 'keys') await filmChunks();
else if (mode === 'probe') { // print a JS expression's value at film times: node tools/render.mjs probe "<expr using t>" t1,t2,...
  const [expr, list] = rest; for (const t of list.split(',').map(Number)) console.log(t, JSON.stringify(await page.evaluate(([e, t]) => { window.film.renderAt(t); return eval(e); }, [expr, t]))); }
else { console.error('unknown mode', mode); process.exitCode = 2; }
await browser.close(); server.close();

// Full render in per-unit chunks (motion-graphics-explainer §8.4: scenes rendered as separate files with identical
// settings, joined with the concat demuxer and -c copy, then the audio muxed).
//   node tools/render.mjs chunks dir [--only id,id]      render each unit's frames to dir/<id>.mp4 (skips current ones)
//   node tools/render.mjs film out.mp4 [--chunks dir]    render what's stale, join, check seams, mix, master, mux
//   node tools/render.mjs keys                           print each chunk's frame range and cache key
//   --parts id=n (chunks, film, keys)                     split a unit into n frame-range parts (id.pKofN)
// A chunk covers the film's own frame indices i in [ceil(start*fps), ceil(end*fps)), each drawn at t = i/fps, so the
// joined picture is frame for frame the picture a single pass draws. Each chunk is keyed by a SHA-256 of the
// compiler, video.json, the unit's JSON and every file they reference (followed through referenced JSON), its frame
// range and start; a boundary frame whose motion-blur samples reach a neighbouring unit takes that unit's hash too.
async function filmChunks() {
  const {createHash} = await import('node:crypto'), {existsSync, statSync} = await import('node:fs');
  const vfile = path.join(root, opt('--video', 'video.json')), vdir = path.dirname(vfile), video = JSON.parse(await readFile(vfile, 'utf8')), O = video.output, mb = O.motionBlur || {subframes: 1, shutter: 0};
  const dir = mode === 'chunks' ? rest[0] : opt('--chunks', mode === 'keys' ? 'build/chunks' : path.join(path.dirname(path.resolve(rest[0])), 'chunks')); if (mode !== 'keys') await mkdir(dir, {recursive: true});
  const ext = /\.(png|jpe?g|webp|svg|json|wav|ttf|otf|woff2?|mp3|m4a)$/i;
  const refs = async (file, seen, skip) => { if (seen.has(file) || skip?.has(file)) return; seen.add(file); if (!/\.json$/i.test(file)) return;
    const base = path.dirname(file), walk = async v => { if (typeof v === 'string') { if (!ext.test(v)) return;
        for (const b of [base, vdir, root]) { const p = path.resolve(b, v); if (p.startsWith(root) && existsSync(p) && statSync(p).isFile()) { await refs(p, seen, skip); break; } } }
      else if (v && typeof v === 'object') for (const x of Object.values(v)) await walk(x); };
    await walk(JSON.parse(await readFile(file, 'utf8'))); };
  const hashOf = async files => { const h = createHash('sha256'); for (const f of [...files].sort()) h.update(path.relative(root, f) + '\0').update(await readFile(f)); return h.digest('hex'); };
  // The shared hash covers the compiler, video.json and what video.json references, but not the unit JSON trees: a
  // unit's own key adds its tree, so editing one unit leaves every other chunk current (s-codex-033). drawFrame draws
  // one unit per instant, node RNGs are seeded per node and grain is keyed on film time, so a chunk's pixels depend
  // only on the shared inputs, its own tree, its frame range and start, and a neighbour sampled at a blurred boundary.
  const unitSrcs = new Set(video.units.map(r => path.resolve(vdir, r.src)));
  const gSeen = new Set([path.join(root, 'index.html')]); await refs(vfile, gSeen, unitSrcs);
  const units = await page.evaluate(() => window.film.units), N = Math.round(duration * fps), g = await hashOf(gSeen), half = mb.shutter / 2 / fps;
  const U = []; for (const [k, [id, start, dur]] of units.entries()) { const seen = new Set(); await refs(path.join(vdir, video.units[k].src), seen);
    const i0 = k ? Math.ceil(start * fps - 1e-6) : 0; U.push({id, start, dur, i0, own: await hashOf(seen)}); }
  U.forEach((u, k) => { u.i1 = k + 1 < U.length ? U[k + 1].i0 : N; u.prevOwn = U[k - 1]?.own; u.nextOwn = U[k + 1]?.own; u.name = u.id; });
  // --parts id=n[,id=n]: split a unit's frames into n equal parts, each its own file and key, so one unit can render on
  // several processes (`chunks --only id.p2of3`) and across runs. The same --parts must be given to `film`.
  const parts = Object.fromEntries((opt('--parts') || '').split(',').filter(Boolean).map(x => { const [id, n] = x.split('='); return [id, +n]; }));
  const P = U.flatMap(u => { const n = parts[u.id] || 1; if (n === 1) return [u];
    return Array.from({length: n}, (_, j) => ({...u, name: `${u.id}.p${j + 1}of${n}`, i0: u.i0 + Math.round((u.i1 - u.i0) * j / n), i1: u.i0 + Math.round((u.i1 - u.i0) * (j + 1) / n), first: j === 0, last: j === n - 1})); });
  U.length = 0; U.push(...P);
  U.forEach(u => { const h = createHash('sha256').update([g, u.own, u.i0, u.i1, u.start, fps, JSON.stringify(O)].join('|'));
    if (u.prevOwn && u.first !== false && u.i0 / fps - half < u.start) h.update('prev ' + u.prevOwn); if (u.nextOwn && u.last !== false && (u.i1 - 1) / fps + half >= u.start + u.dur) h.update('next ' + u.nextOwn);
    u.key = h.digest('hex'); u.file = path.join(dir, u.name + '.mp4'); u.keyFile = path.join(dir, u.name + '.key.json'); });
  if (mode === 'keys') { for (const u of U) console.log(`${u.name}\t${u.i0}-${u.i1 - 1}\t${u.key}`); return; }
  const only = opt('--only') ? opt('--only').split(',') : null, current = async u => { try { return JSON.parse(await readFile(u.keyFile, 'utf8')).key === u.key && existsSync(u.file); } catch { return false; } };
  if (mode === 'film' && flag('--no-render')) { const stale = []; for (const u of U) if (!(only && !only.includes(u.id) && !only.includes(u.name)) && !(await current(u))) stale.push(u.name);
    if (stale.length) { console.error(`--no-render: stale or missing: ${stale.join(', ')}`); process.exitCode = 2; throw Error('--no-render and ' + stale.length + ' chunk(s) stale'); } }
  for (const u of U) { if (only && !only.includes(u.id) && !only.includes(u.name)) continue; if (await current(u)) { console.log(`${u.name}: current (${u.key.slice(0, 12)})`); continue; }
    const n = u.i1 - u.i0, t1 = Date.now(), ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
      '-crf', String(O.crf), '-pix_fmt', 'yuv420p', '-video_track_timescale', String(fps * 512), u.file + '.part.mp4'], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let i = u.i0; i < u.i1; i++) { const buf = await frame(i / fps); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((i - u.i0) % 150 === 0) console.log(`${u.name}: frame ${i - u.i0}/${n}  ${((Date.now() - t1) / 1000 / (i - u.i0 + 1)).toFixed(2)} s/frame`); }
    ff.stdin.end(); await new Promise((ok, bad) => ff.on('close', c => c ? bad(Error('ffmpeg ' + c)) : ok()));
    await run('mv', [u.file + '.part.mp4', u.file]); const spf = (Date.now() - t1) / 1000 / n;
    await writeFile(u.keyFile, JSON.stringify({id: u.name, key: u.key, frames: [u.i0, u.i1], start: u.start, secondsPerFrame: +spf.toFixed(3), at: new Date().toISOString()}, null, 1));
    console.log(`${u.name}: wrote ${n} frames (${u.i0}-${u.i1 - 1}), ${spf.toFixed(2)} s/frame`); }
  if (mode !== 'film') return;
  // Join with the concat demuxer (no re-encode), then check the seams: every chunk holds exactly its frame count, and the
  // joined stream has N frames whose timestamps step by exactly one frame across every join.
  const out = path.resolve(rest[0]), stem = out.replace(/\.[^.]+$/, ''), list = stem + '.concat.txt', pic = stem + '.picture.mp4';
  await writeFile(list, U.map(u => `file '${path.resolve(u.file).replace(/'/g, "'\\''")}'`).join('\n') + '\n');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', pic]);
  const probeTs = f => new Promise((ok, bad) => { const p = spawn('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', f]); let s = '';
    p.stdout.on('data', d => s += d); p.on('close', c => c ? bad(Error('ffprobe ' + c)) : ok(s.trim().split('\n').map(Number).sort((a, b) => a - b))); });
  const bad = []; for (const u of U) { const n = (await probeTs(u.file)).length; if (n !== u.i1 - u.i0) bad.push(`${u.name} holds ${n} frames, expected ${u.i1 - u.i0}`); }
  const ts = await probeTs(pic); if (ts.length !== N) bad.push(`joined picture holds ${ts.length} frames, expected ${N}`);
  for (const u of U.slice(1)) { const a = ts[u.i0 - 1], b = ts[u.i0]; if (!(Math.abs(b - a - 1 / fps) < 0.25 / fps)) bad.push(`seam before ${u.name}: ${a} -> ${b} s`);
    if (!(Math.abs(b - u.i0 / fps) < 0.5 / fps)) bad.push(`seam before ${u.name}: frame ${u.i0} at ${b} s, expected ${(u.i0 / fps).toFixed(4)}`); }
  for (let i = 1; i < ts.length; i++) if (Math.abs(ts[i] - ts[i - 1] - 1 / fps) > 0.25 / fps) { bad.push(`timestamp step ${ts[i - 1]} -> ${ts[i]} s at frame ${i}`); break; }
  console.log(`seams: ${U.length} chunks, ${ts.length}/${N} frames; ` + (bad.length ? 'FAIL\n  ' + bad.join('\n  ') : 'PASS (frame counts and one-frame steps at every join)'));
  if (bad.length) { process.exitCode = 1; return; }
  const stems = stem + '.stems', mix = stem + '.mix.wav';
  await run('python3', [path.join(root, 'tools/mix.py'), mix, '--stems', stems, '--video', path.relative(root, vfile)]);
  const mastered = stem + '.master.wav'; await master(mix, mastered);
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', pic, '-i', mastered, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out]);
  const m = await measure(out); console.log(`wrote ${out}: ${m.I} LUFS, true peak ${m.TP} dBTP after AAC; stems in ${stems} (python3 tools/audioqa.py ${stems} ${out})`);
}
