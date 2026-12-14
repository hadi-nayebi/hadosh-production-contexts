// Node smoke test / consumer entry point for the compartments/3 loader.
// Usage (compartments mode, one file per unit):
//   node plans/context/scene_load.js plans/context/compartment_player.js \
//        plans/context/compartments/<unit>.json plans/context/standards/TIMING_STANDARDS.json
//   node plans/context/scene_load.js plans/context/compartment_player.js <root.json> [standards.json]
// Root mode: video.units[].include files are read relative to the root file; the standards
// file defaults to video.standards (relative to the root) when argv[4] is omitted.
// Prints one `unit <id> beat <id>: {points}` line per beat (beat-local, rounded 4dp), the
// mapped node kinds / unit-background segments / music anchors, and self-checks: synthetic
// 2-unit video (all five pointer kinds word/take/open/voice_end/ref, unit background + beat
// override, one video-level music track anchored to openings), audio swap (+0.5 s word table
// moves word-anchored points +0.5, no visual edit), planted refusals (cycle / dangling /
// unknown standard / chain with no source / take of a silent beat / split music), space3d
// mapping, and identity (a doc without units passes compartmentsToScene unchanged).
// Legacy mode: playerJs is a full player exposing window.MuseScene.resolveIncludes + Scene;
// then sceneFile is a plain scene doc and the include/sequence path runs as before.
const fs = require('fs'), path = require('path'), vm = require('vm');
const [playerJs, sceneFile, standardsFile] = process.argv.slice(2);
if (!playerJs || !sceneFile) { console.log('usage: node scene_load.js <compartment_player.js|player.js> <unit-or-root.json> [standards.json]'); process.exit(2); }
const doc = JSON.parse(fs.readFileSync(sceneFile, 'utf8'));
const isBeatObj = b => b && typeof b === 'object' && (b.audio || b.visual);
const isCompartments = (doc.unit && Array.isArray(doc.unit.beats) && doc.unit.beats.some(isBeatObj))
  || (doc.video && Array.isArray(doc.video.units) && doc.video.units.length > 0)
  || (Array.isArray(doc.units) && doc.units.some(u => Array.isArray(u.beats) && u.beats.some(isBeatObj)));

function loadCompartmentPlayer() {
  const mod = require(path.resolve(playerJs));
  if (!mod.resolveCompartments || !mod.compartmentsToScene)
    throw Error('player has no compartment resolver: ' + playerJs);
  return mod;
}
function syntheticChecks(P) {
  // Tiny 2-unit video, no film names: u-a (a1 speech, a2 speech+bg override), u-b (b1, silent b2).
  const take = (name, dur, n, pause) => ({ take: 'takes/' + name + '.wav', take_dur_s: dur,
    lead_s: 0.25, tail_s: 0.2, pause_after_s: pause === undefined ? 0.2 : pause,
    words: { items: Array.from({ length: n }, (_, i) =>
      ({ id: name + '.w' + (i + 1), t0: 0.4 * i, t1: 0.4 * i + 0.3 })) } });
  const unitA = { schema: 'compartments/3', unit: { id: 'u-a',
    visual: { background: { asset: 'bg-plain' } },
    sfx: [{ id: 'swoosh', asset: 's1', at: ['@a2', 0.0] }],
    nodes: [{ id: 'title', time: [['@a1', 0.5], ['@a2', 1.0]] }],
    beats: [
      { id: 'a1', audio: take('a1', 3.0, 7), sfx: [{ id: 'tick', asset: 's2', at: { word: 'a1.w3', off: 0 } }],
        visual: { camera: { keys: [{ at: 0.0 }, { at: { word: 'a1.w2', off: 'std:land' } }] },
          layers: [
            { id: 'dot', time: [{ word: 'a1.w1', off: 'std:lead-in' }, { voice_end: true }] },
            { id: 'glow', time: [{ ref: 'camera.key:1', off: 'std:gap' }, { take: 'a1', edge: 'end' }] },
            { id: 'flash', at: { ref: 'glow.start', off: 0.1 }, time: [{ ref: 'glow.start', off: 0 }, 2.5] }] } },
      { id: 'a2', audio: take('a2', 2.0, 4, 0.0),
        visual: { background: { asset: 'bg-dark' }, layers: [{ id: 'bar', time: [{ open: 'a2' }, 2.0] }] } }] } };
  const unitB = { schema: 'compartments/3', unit: { id: 'u-b',
    visual: { background: { asset: 'bg-plain' } },
    beats: [
      { id: 'b1', audio: take('b1', 2.5, 5), visual: { layers: [{ id: 'ring', time: [{ word: 'b1.w2', off: 0 }, 2.0] }] } },
      { id: 'b2', audio: { silent_s: 1.5 }, visual: { layers: [{ id: 'hold', time: [0.0, 1.5] }] } }] } };
  const root = { schema: 'compartments/3', video: {
    units: [{ id: 'u-a', include: 'u-a.json' }, { id: 'u-b', include: 'u-b.json' }],
    music: { asset: 'm1', track: 'continuous', anchors: [{ at: '@u-a', bar: 1 }, { at: '@b1', bar: 9 }] } } };
  const stds = { 'lead-in': -0.25, land: -0.02, gap: 0.3 };
  const docs = { 'u-a': unitA, 'u-b': unitB };
  const res = P.resolveCompartments(root, stds, e => docs[e.id]);
  const pts = res.units[0].points;
  const exp = { 'a1.camera.key:1': 0.63, 'glow.start': 0.93, 'flash.peak': 1.03, 'title.end': 4.65,
                'swoosh.at': 3.65, 'glow.end': 3.25, 'dot.end': 2.95, 'tick.at': 1.05, 'bar.start': 3.65 };
  for (const [k, v] of Object.entries(exp))
    if (pts[k] === undefined || Math.abs(pts[k] - v) > 1e-9)
      throw Error('synthetic resolve ' + k + ' = ' + pts[k] + ', expected ' + v);
  const scene = P.compartmentsToScene(root, stds, e => docs[e.id]);
  const bgs = scene.root.children.filter(n => n.id.endsWith(':background'));
  // u-a: bg-plain for a1, bg-dark override for a2 (2 segments); u-b: one unit segment.
  if (bgs.length !== 3 || bgs[0].asset !== 'bg-plain' || bgs[1].asset !== 'bg-dark')
    throw Error('unit background segments wrong: ' + JSON.stringify(bgs));
  const b1Open = res.units[1].open + res.units[1].beats.b1.open;
  if (!scene.music || scene.music.anchors.length !== 2 ||
      Math.abs(scene.music.anchors[0].at - 0) > 1e-9 || Math.abs(scene.music.anchors[1].at - b1Open) > 1e-9)
    throw Error('music anchors wrong: ' + JSON.stringify(scene.music));
  console.log('SYNTHETIC 2-unit ok: pointers word/take/open/voice_end/ref, duration',
    res.duration.toFixed(4), 'background segments', bgs.length,
    'music anchors', scene.music.anchors.map(a => a.at.toFixed(4)).join(','));
  // planted refusals
  const synth = layers => ({ schema: 'compartments/3', unit: { id: 'u',
    visual: { background: { asset: 'bg' } },
    beats: [{ id: 'b', audio: { silent_s: 4 }, visual: { layers } }] } });
  const plants = [
    ['cycle', () => P.resolveCompartments(synth([{ id: 'a', time: [{ ref: 'b2.end', off: 0 }, 3] },
      { id: 'b2', time: [0, { ref: 'a.start', off: 0 }] }]), stds)],
    ['dangling', () => P.resolveCompartments(synth([{ id: 'a', time: [{ ref: 'nope.start', off: 0 }, 3] }]), stds)],
    ['unknown-std', () => P.resolveCompartments(synth([{ id: 'a', time: [{ open: 'b', off: 'std:nope' }, 3] }]), stds)],
    ['no-source', () => P.resolveCompartments(synth([{ id: 'a', time: [0, 'carry'] },
      { id: 'b2', time: [{ ref: 'a.end', off: 0 }, 3] }]), stds)],
    ['take-of-silent', () => P.resolveCompartments(synth([{ id: 'a', time: [{ take: 'b' }, 3] }]), stds)],
    ['split-music', () => P.compartmentsToScene({ schema: 'compartments/3', video: {
      units: [{ id: 'u-a', include: 'u-a.json' }], music: [{ asset: 'm1' }, { asset: 'm2' }] } },
      stds, e => docs[e.id])]];
  for (const [name, fn] of plants) {
    let refused = false; try { fn(); } catch (e) { refused = true; }
    if (!refused) throw Error('planted ' + name + ' was not refused');
  }
  const s3 = P.compartmentsToScene(synth([{ id: 'wire', space: 's', prims: [], time: [0, 4] }]), stds);
  if (!s3.root.children.some(n => n.type === 'space3d' && n.id === 'wire')) throw Error('space3d mapping missing');
  console.log('PLANTS refused cycle/dangling/unknown-std/no-source/take-of-silent/split-music; space3d mapped');
  const plain = { format: 'muse-scene/2', duration: 1, root: { id: 'root', type: 'group', children: [] } };
  if (P.compartmentsToScene(plain, stds) !== plain) throw Error('identity check failed: non-compartment doc changed');
  console.log('IDENTITY ok (doc without units unchanged)');
}

(async () => {
  if (isCompartments) {
    const P = loadCompartmentPlayer();
    const rootDir = path.dirname(path.resolve(sceneFile));
    const stdPath = standardsFile || (doc.video && doc.video.standards &&
      path.resolve(rootDir, doc.video.standards));
    if (!stdPath) throw Error('no standards file: pass argv[4] or video.standards in the root');
    const stds = JSON.parse(fs.readFileSync(stdPath, 'utf8'));
    const loadUnit = e => JSON.parse(fs.readFileSync(path.resolve(rootDir, e.include), 'utf8'));
    const resolved = P.resolveCompartments(doc, stds, loadUnit);
    for (const u of resolved.units) for (const [bid, b] of Object.entries(u.beats))
      console.log('unit', u.id, 'beat', bid + ':', JSON.stringify(
        Object.fromEntries(Object.entries(b.points).map(([k, v]) => [k, Math.round(v * 1e4) / 1e4]))));
    const scene = P.compartmentsToScene(doc, stds, loadUnit);
    const kinds = {}; for (const n of scene.root.children) kinds[n.type] = (kinds[n.type] || 0) + 1;
    const bgs = scene.root.children.filter(n => n.id.endsWith(':background'));
    console.log('MAPPED duration', scene.duration.toFixed(4), 'nodes', JSON.stringify(kinds),
      'signals', Object.keys(scene.signals).length, 'cameras', Object.keys(scene.cameras).length,
      'background segments', bgs.length,
      'music', scene.music ? scene.music.anchors.length + ' anchors' : 'none');
    // audio swap on the first speech beat: +0.5 s word table (and take) moves its
    // word-anchored points +0.5 with no visual edit; beat-open points stay.
    const unitDocs = doc.video ? doc.video.units.map(loadUnit) : [doc];
    const swapped = JSON.parse(JSON.stringify(unitDocs));
    let swapBeat = null;
    for (const ud of swapped) for (const b of (ud.unit || ud).beats)
      if (!swapBeat && b.audio && b.audio.words && b.audio.words.items.length) swapBeat = b;
    if (swapBeat) {
      swapBeat.audio.take_dur_s += 0.5;
      for (const w of swapBeat.audio.words.items) { w.t0 += 0.5; w.t1 += 0.5; }
      const before = resolved.units.flatMap(u => Object.entries(u.beats))
        .find(([bid]) => bid === swapBeat.id)[1].points;
      const afterRes = P.resolveCompartments(
        doc.video ? doc : swapped[0], stds,
        doc.video ? e => swapped[doc.video.units.findIndex(u => u.id === e.id)] : undefined);
      const after = afterRes.units.flatMap(u => Object.entries(u.beats))
        .find(([bid]) => bid === swapBeat.id)[1].points;
      const moved = Object.entries(before).filter(([k, v]) => Math.abs(after[k] - v - 0.5) < 1e-9).map(([k]) => k);
      const stayed = Object.entries(before).filter(([k, v]) => Math.abs(after[k] - v) < 1e-9).map(([k]) => k);
      console.log('SWAP beat', swapBeat.id, 'moved+0.5', JSON.stringify(moved), 'stayed', JSON.stringify(stayed));
      if (!moved.length || !stayed.includes('camera.key:0')) throw Error('audio-swap check failed');
    }
    syntheticChecks(P);
    return;
  }
  // legacy plain-scene mode through a full player build
  let src = fs.readFileSync(playerJs, 'utf8');
  src = src.replace('window.MuseScene = {', 'window.__Scene = Scene; window.MuseScene = {');
  const base = 'http://local/', root = path.dirname(path.resolve(sceneFile));
  const sysRoot = path.resolve(root, '..');
  const ctx = { window: {}, console, URL, location: { href: base + 'compiler/v2/player.html' },
    document: { createElement: () => ({ style: {}, append() {} }) },
    setTimeout, Math, JSON, Promise, Error, Map, Set, Object, Array, Number, String,
    Float32Array, Float64Array, Uint8Array, performance: { now: () => 0 } };
  ctx.self = ctx.window; ctx.globalThis = ctx;
  vm.createContext(ctx); vm.runInContext(src, ctx);
  const W = ctx.window, sceneUrl = base + 'scenes/' + path.basename(sceneFile);
  const fetchJson = async u => JSON.parse(fs.readFileSync(
    path.join(sysRoot, new URL(u).pathname.replace(/^\//, '')), 'utf8'));
  const spec = await W.MuseScene.resolveIncludes(doc, sceneUrl, fetchJson);
  const sc = new W.__Scene(spec, new URL(sceneUrl), { style: {} });
  const pulses = Object.entries(sc.signals).filter(([, s]) => s.type === 'pulse');
  console.log('OK duration', spec.duration, 'pulses', pulses.length);
  for (const [k, s] of pulses) console.log(' ', k, JSON.stringify(s.ats));
})().catch(e => { console.log('LOAD ERROR:', e.message); process.exit(2); });
