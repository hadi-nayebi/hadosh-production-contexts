// Node smoke test: resolveIncludes + resolveSequence + Scene constructor (signal/cue resolution) on a local tree.
// Compartments mode (row 51645): sceneFile is a compartment doc {units:[...]} and argv[4] is the
// timing-standards JSON. Prints one `unit <id> beat <id>: {points}` line per beat (beat-local,
// rounded 4dp, same shape as validate_visual_compartments.py --resolve) and self-checks:
// audio swap (+0.5 s word table moves word-anchored points +0.5, no visual edit), generic
// mapping (background/layers/camera -> image/space3d/track nodes, pulse signal), and identity
// (a doc without units passes compartmentsToScene unchanged).
const fs = require('fs'), path = require('path'), vm = require('vm');
const [playerJs, sceneFile, standardsFile] = process.argv.slice(2);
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
  const doc = JSON.parse(fs.readFileSync(sceneFile, 'utf8'));
  // Compartments mode only when beats are compartment objects (audio/visual);
  // the live root also has a story `units` list whose beats are id strings.
  const isBeatObj = b => b && typeof b === 'object' && (b.audio || b.visual);
  const isCompartments = (Array.isArray(doc.units) && doc.units.some(u => Array.isArray(u.beats) && u.beats.some(isBeatObj)))
    || (doc.unit && Array.isArray(doc.unit.beats) && doc.unit.beats.some(isBeatObj));
  if (isCompartments) {  // compartments mode
    if (!W.MuseScene.resolveCompartments) throw Error('player has no compartment resolver (patch_player_compartments.py)');
    const stds = JSON.parse(fs.readFileSync(standardsFile, 'utf8'));
    const resolved = W.MuseScene.resolveCompartments(doc, stds);
    for (const u of resolved.units) for (const [bid, b] of Object.entries(u.beats))
      console.log('unit', u.id, 'beat', bid + ':', JSON.stringify(Object.fromEntries(Object.entries(b.points).map(([k, v]) => [k, Math.round(v * 1e4) / 1e4]))));
    const scene = W.MuseScene.compartmentsToScene(doc, stds);
    const kinds = {}; for (const n of scene.root.children) kinds[n.type] = (kinds[n.type] || 0) + 1;
    console.log('MAPPED duration', scene.duration.toFixed(4), 'nodes', JSON.stringify(kinds),
      'signals', Object.keys(scene.signals).length, 'cameras', Object.keys(scene.cameras).length);
    // audio swap: +0.5 s on the first beat's word table (and take) moves its word-anchored
    // points +0.5 with no visual edit; beat-open points (camera.key:0) stay.
    const swapped = JSON.parse(JSON.stringify(doc)), b0 = swapped.units[0].beats[0];
    b0.audio.take_dur_s += 0.5; for (const w of b0.audio.words.items) { w.t0 += 0.5; w.t1 += 0.5; }
    const before = resolved.units[0].beats[b0.id].points;
    const after = W.MuseScene.resolveCompartments(swapped, stds).units[0].beats[b0.id].points;
    const moved = Object.entries(before).filter(([k, v]) => Math.abs(after[k] - v - 0.5) < 1e-9).map(([k]) => k);
    const stayed = Object.entries(before).filter(([k, v]) => Math.abs(after[k] - v) < 1e-9).map(([k]) => k);
    console.log('SWAP moved+0.5', JSON.stringify(moved), 'stayed', JSON.stringify(stayed));
    if (!moved.length || !stayed.includes('camera.key:0')) throw Error('audio-swap check failed');
    // planted refusals + space3d mapping, on a synthetic one-beat doc
    const synth = layers => ({ units: [{ id: 'u', visual: { assets: {}, carry: [] }, beats: [{ id: 'b',
      audio: { silent_s: 4 }, visual: { background: { asset: 'bg' }, layers } }] }] });
    for (const [name, layers] of [['cycle', [{ id: 'a', time: [{ ref: 'b.end', off: 0 }, 3] }, { id: 'b', time: [0, { ref: 'a.start', off: 0 }] }]],
        ['dangling', [{ id: 'a', time: [{ ref: 'nope.start', off: 0 }, 3] }]],
        ['unknown-std', [{ id: 'a', time: [{ voice_end: true, off: 'std:nope' }, 3] }]],
        ['carry-end', [{ id: 'a', time: [0, 'carry'] }, { id: 'b', time: [{ ref: 'a.end', off: 0 }, 3] }]]]) {
      let refused = false;
      try { W.MuseScene.resolveCompartments(synth(layers), stds); } catch (e) { refused = true; }
      if (!refused) throw Error('planted ' + name + ' was not refused');
    }
    const s3 = W.MuseScene.compartmentsToScene(synth([{ id: 'wire', space: 's', prims: [], time: [0, 4] }]), stds);
    if (!s3.root.children.some(n => n.type === 'space3d' && n.id === 'wire')) throw Error('space3d mapping missing');
    console.log('PLANTS refused cycle/dangling/unknown-std/carry-end; space3d mapped');
    const plain = { format: 'muse-scene/2', duration: 1, root: { id: 'root', type: 'group', children: [] } };
    if (W.MuseScene.compartmentsToScene(plain, stds) !== plain) throw Error('identity check failed: non-compartment doc changed');
    console.log('IDENTITY ok (doc without units unchanged)');
    return;
  }
  const spec = await W.MuseScene.resolveIncludes(doc, sceneUrl, fetchJson);
  const sc = new W.__Scene(spec, new URL(sceneUrl), { style: {} });
  const pulses = Object.entries(sc.signals).filter(([, s]) => s.type === 'pulse');
  console.log('OK duration', spec.duration, 'pulses', pulses.length);
  for (const [k, s] of pulses) console.log(' ', k, JSON.stringify(s.ats));
})().catch(e => { console.log('LOAD ERROR:', e.message); process.exit(2); });
