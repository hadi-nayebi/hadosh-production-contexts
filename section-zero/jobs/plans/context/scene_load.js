// Node smoke test: resolveIncludes + resolveSequence + Scene constructor (signal/cue resolution) on a local tree.
const fs = require('fs'), path = require('path'), vm = require('vm');
const [playerJs, sceneFile] = process.argv.slice(2);
let src = fs.readFileSync(playerJs, 'utf8');
src = src.replace('window.MuseScene = {', 'window.__Scene = Scene; window.MuseScene = {');
const base = 'http://local/' ;
const root = path.dirname(path.resolve(sceneFile));
const sysRoot = path.resolve(root, '..');
const ctx = { window: {}, console, URL, location: { href: base + 'compiler/v2/player.html' }, document: { createElement: () => ({ style: {}, append() {} }) },
  setTimeout, Math, JSON, Promise, Error, Map, Set, Object, Array, Number, String, Float32Array, Float64Array, Uint8Array, performance: { now: () => 0 } };
ctx.self = ctx.window; ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(src, ctx);
const W = ctx.window;
const sceneUrl = base + 'scenes/' + path.basename(sceneFile);
const fetchJson = async u => { const rel = new URL(u).pathname.replace(/^\//, ''); return JSON.parse(fs.readFileSync(path.join(sysRoot, rel), 'utf8')); };
(async () => {
  const spec = await W.MuseScene.resolveIncludes(JSON.parse(fs.readFileSync(sceneFile, 'utf8')), sceneUrl, fetchJson);
  const sc = new W.__Scene(spec, new URL(sceneUrl), { style: {} });
  const pulses = Object.entries(sc.signals).filter(([, s]) => s.type === 'pulse');
  console.log('OK duration', spec.duration, 'pulses', pulses.length);
  for (const [k, s] of pulses) console.log(' ', k, JSON.stringify(s.ats));
})().catch(e => { console.log('LOAD ERROR:', e.message); process.exit(2); });
