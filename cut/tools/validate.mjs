#!/usr/bin/env node
// Validate a film folder against schema/film.schema.json. Video-agnostic.
//   node tools/validate.mjs [filmFolder | path/to/video.json]
// Checks: required/unknown fields per node type, palette and font tokens, copy keys,
// asset ids and files (or declared fallbacks), audio files, time windows and track order.
import {readFile, access} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const arg = path.resolve(process.argv[2] || path.join(here, '..')), root = arg.endsWith('.json') ? path.dirname(arg) : arg, videoFile = arg.endsWith('.json') ? path.basename(arg) : 'video.json';
const schema = JSON.parse(await readFile(path.join(here, '..', 'schema', 'film.schema.json'), 'utf8'));
const errors = [], warnings = [];
const err = (where, msg) => errors.push(`${where}: ${msg}`);
const warn = (where, msg) => warnings.push(`${where}: ${msg}`);
const exists = async p => access(p).then(() => true, () => false);
const isHex = v => typeof v === 'string' && /^#([0-9a-f]{6}|[0-9a-f]{8})$/i.test(v);

const video = JSON.parse(await readFile(path.join(root, videoFile), 'utf8'));
function fields(obj, spec, where) {
  for (const k of spec.required) if (!(k in obj)) err(where, `missing required field "${k}"`);
  const allowed = new Set([...spec.required, ...spec.optional]);
  for (const k of Object.keys(obj)) if (!allowed.has(k) && !k.startsWith('_')) err(where, `unknown field "${k}"`);
}
fields(video, schema.video, 'video.json');
for (const [tok, file] of Object.entries(video.fonts)) if (!await exists(path.join(root, file))) err('video.json', `font "${tok}" file missing: ${file}`);
const palette = video.palette;
const color = (v, where) => { if (v == null || v === 'none' || isHex(v)) return; if (typeof v === 'string' && !(v in palette)) err(where, `unknown color token "${v}"`); };

function checkTrack(tr, where) {
  if (tr == null || typeof tr === 'number') return;
  if (Array.isArray(tr)) { let last = -Infinity;
    for (const key of tr) { if (!Array.isArray(key)) continue; const t = key[0]; if (typeof t === 'number') { if (t < last) err(where, `track keys out of order at t=${t}`); last = t; }
      const e = key[2]; if (e && !(e in (video.easings||{})) && !schema.easings.some(n => e === n || (n === "steps(n)" && /^steps\(\d+\)$/.test(e)))) err(where, `unknown easing "${e}"`); } }
  else if (tr.loop) { if (!tr.loop.period || !tr.loop.keys) err(where, 'loop track needs period and keys'); }
}

for (const ref of video.units) {
  const unitPath = path.join(root, ref.src), base = path.dirname(unitPath);
  if (!await exists(unitPath)) { err(ref.src, 'unit file missing'); continue; }
  const u = JSON.parse(await readFile(unitPath, 'utf8')), W = ref.src;
  fields(u, schema.unit, W);
  const copy = JSON.parse(await readFile(path.join(base, u.copy), 'utf8'));
  // assets
  for (const [id, a] of Object.entries(u.assets)) {
    fields(a, schema.asset, `${W} asset ${id}`);
    if (!schema.asset.kinds.includes(a.kind)) err(`${W} asset ${id}`, `unknown kind ${a.kind}`);
    const ok = await exists(path.join(base, a.src));
    if (!ok) { if (a.fallback && await exists(path.join(base, a.fallback))) warn(`${W} asset ${id}`, `pending ${a.requestedFrom || ''}: ${a.src}; fallback in place`);
               else err(`${W} asset ${id}`, `file missing: ${a.src}${a.fallback ? ' and fallback missing: ' + a.fallback : ''}`); }
  }
  for (const a of u.audioSynth || []) { fields(a, schema.audioSynth, `${W} audioSynth ${a.id}`); if (!schema.audioSynth.kinds.includes(a.kind)) err(`${W} audioSynth ${a.id}`, `unknown kind ${a.kind}`);
    if (a.dial) checkTrack(a.dial, `${W} audioSynth ${a.id} dial`); if (Array.isArray(a.gain)) checkTrack(a.gain, `${W} audioSynth ${a.id} gain`);
    for (const st of a.stations || []) if (!await exists(path.join(base, st.asset))) err(`${W} audioSynth ${a.id}`, `station audio missing: ${st.asset}`);
    if (!(u.audio || []).some(c => c.asset === a.out)) err(`${W} audioSynth ${a.id}`, `rendered file ${a.out} is not placed in the unit audio`); }
  for (const c of u.audio) { fields(c, schema.audioClip, `${W} audio ${c.id}`); if (!schema.audioClip.buses.includes(c.bus)) err(`${W} audio ${c.id}`, `unknown bus ${c.bus}`);
    if (!await exists(path.join(base, c.asset))) err(`${W} audio ${c.id}`, `audio file missing: ${c.asset} (generate with tools/make_audio.py if synthesized)`); }
  for (const d of u.duck || []) fields(d, schema.duck, `${W} duck`);
  // qa: designed exceptions for tools/qa.py, in unit time (number | cue | [cue, offset]), inside the unit
  const ut = v => typeof v === 'number' ? v : typeof v === 'string' ? (v in u.cues ? ut(u.cues[v]) : NaN) : Array.isArray(v) && v.length === 2 ? ut(v[0]) + v[1] : NaN;
  for (const [k, ws] of Object.entries(u.qa || {})) { if (k.startsWith('_')) continue;
    if (!['allowStill', 'allowPops', 'allowBare'].includes(k)) { err(`${W} qa`, `unknown field "${k}"`); continue; }
    if (k === 'allowBare') for (const w of ws) if (typeof w?.[2] !== 'string' || !w[2].trim()) err(`${W} qa.allowBare`, `window ${JSON.stringify(w)} needs its reason as a third element (STANDARDS I15)`);
    for (const w of ws) { const [a, b] = (w || []).map(ut); if (!(a >= 0 && b > a && b <= u.duration + 1e-6)) err(`${W} qa.${k}`, `bad window ${JSON.stringify(w)} -> [${a}, ${b}] (unit 0-${u.duration})`); } }
  for (const k of ['x', 'y', 'zoom', 'rot', 'focus']) checkTrack(u.camera[k], `${W} camera.${k}`);
  for (const P of u.camera.paths || []) { if (!Array.isArray(P.time) || P.time.length !== 2) err(`${W} camera.paths`, 'time must be [t0, t1]'); if (P.ease && !(P.ease in (video.easings || {})) && !schema.easings.includes(P.ease)) err(`${W} camera.paths`, `unknown easing "${P.ease}"`);
    for (const k of Object.keys(P)) if (!['time', 'rho', 'ease'].includes(k) && !k.startsWith('_')) err(`${W} camera.paths`, `unknown field "${k}"`); }
  if (u.camera.zoomSpace != null && !['linear', 'log'].includes(u.camera.zoomSpace)) err(`${W} camera`, `zoomSpace must be linear or log`);
  if (u.camera.zoomSpace === 'log') for (const k of u.camera.zoom || []) if (!(k[1] > 0)) err(`${W} camera.zoom`, 'log zoom needs zoom > 0');
  for (const D of [video.depth, u.depth]) if (D) { for (const k of Object.keys(D)) if (!schema.depth.fields.includes(k) && !k.startsWith('_')) err(`${W} depth`, `unknown field "${k}"`); color(D.hazeColor, `${W} depth`); }
  // nodes
  const ids = new Set();
  const copyRef = (c, where) => { const key = Array.isArray(c) ? c[0] : c; if (!(key in copy)) err(where, `copy key "${key}" not in ${u.copy}`);
    else if (Array.isArray(c) && !Array.isArray(copy[key])) err(where, `copy "${key}" is not a list`); else if (Array.isArray(c) && c[1] >= copy[key].length) err(where, `copy "${key}"[${c[1]}] out of range`); };
  const assetRef = (a, where) => { if (a && !(a in u.assets)) err(where, `asset "${a}" not in unit assets`); };
  function node(n, where, inherited) {
    const w = `${where}/${n.id}`;
    if (!n.id || !n.type) { err(where, 'node without id or type'); return; }
    if (ids.has(n.id)) err(w, 'duplicate id'); ids.add(n.id);
    const spec = schema.types[n.type]; if (!spec) { err(w, `unknown type ${n.type}`); return; }
    fields(n, {required: [...schema.common.required, ...spec.required], optional: [...schema.common.optional, ...spec.optional]}, w);
    const time = n.time || inherited.time, space = n.space || inherited.space;
    if (n.grade != null) { if (n.type !== 'image') err(w, 'grade is for image nodes'); for (const k of Object.keys(n.grade)) if (!['exposure', 'saturation', 'balance', '_why'].includes(k)) err(w, `unknown grade field ${k}`); if (n.grade.balance != null && !(Array.isArray(n.grade.balance) && n.grade.balance.length === 3 && n.grade.balance.every(v => typeof v === 'number' && v >= 0))) err(w, 'grade.balance is [r, g, b] gains >= 0'); }
    if (n.symbol != null) { if (n.type !== 'image') err(w, 'symbol is for image nodes (I9 measures the image\'s alpha box)'); if (typeof n.symbol !== 'object') err(w, 'symbol must be an object');
      else { for (const k of Object.keys(n.symbol)) if (k !== 'during' && !k.startsWith('_')) err(w, `unknown symbol field "${k}"`);
        if (n.symbol.during != null && !(Array.isArray(n.symbol.during) && n.symbol.during.length === 2)) err(w, 'symbol.during must be [start, end] (unit seconds or cues)'); } }
    if (n.edgeFade != null) { if (n.type !== 'image') err(w, 'edgeFade is for image nodes'); for (const [k, v] of Object.entries(n.edgeFade)) if (!['top', 'bottom', 'left', 'right'].includes(k) || !(v > 0 && v <= 1)) err(w, `edgeFade.${k} must be a fraction in (0, 1]`); }
    if (n.through != null) { const th = n.through; if (!inherited.top) err(w, 'through is only allowed on top-level scene nodes'); if (space === 'frame') err(w, 'through on a frame-space node');
      if (!Array.isArray(th.rect) || th.rect.length !== 4 || th.rect.some(v => typeof v !== 'number') || th.rect[2] <= 0 || th.rect[3] <= 0) err(w, 'through.rect must be [x, y, w, h] with w, h > 0');
      if (th.d != null && !(th.d > 0)) err(w, 'through.d must be > 0'); for (const k of Object.keys(th)) if (!['rect', 'd', 'radius', 'arch'].includes(k) && !k.startsWith('_')) err(w, `unknown through field "${k}"`); }
    if (n.depth != null) { const o = typeof n.depth === 'number' ? {d: n.depth} : n.depth;
      if (!inherited.top) err(w, 'depth is only allowed on top-level scene nodes'); if (space === 'frame') err(w, 'depth on a frame-space node');
      if (!(o.d > 0)) err(w, 'depth.d must be > 0'); for (const k of Object.keys(o)) if (!schema.depth.node.includes(k) && !k.startsWith('_')) err(w, `unknown depth field "${k}"`); color(o.hazeColor, w); }
    if (!time) err(w, 'no time window (own or inherited)'); if (!space) err(w, 'no space (own or inherited)');
    if (time && n.time && inherited.time && (n.time[0] < inherited.time[0] - 1e-6 || n.time[1] > inherited.time[1] + 1e-6)) warn(w, `time ${n.time} extends past parent ${inherited.time}`);
    for (const [k, tr] of Object.entries(n.tracks || {})) { if (!schema.animatable.includes(k)) err(w, `track "${k}" is not animatable`); checkTrack(tr, `${w} track ${k}`); }
    if (n.type === 'text') { copyRef(n.copy, w); if (!(n.font in video.fonts)) err(w, `font token "${n.font}" unknown`); color(n.color, w);
      if (n.reveal && !schema.reveals.includes(n.reveal.mode)) err(w, `unknown reveal ${n.reveal.mode}`); }
    if (n.type === 'image') { if (!!n.asset === !!n.frames) err(w, 'image needs exactly one of asset or frames'); assetRef(n.asset, w); for (const f of n.frames || []) assetRef(f, w);
      if (n.frameMode && n.frameMode !== 'step') err(w, `frameMode must be "step" or omitted`); }
    else if (['svg', 'instance'].includes(n.type)) assetRef(n.asset, w);
    if (n.blend && !['screen', 'add', 'multiply', 'overlay', 'soft-light', 'color-dodge'].includes(n.blend)) err(w, `unknown blend ${n.blend}`);
    if (n.type === 'lights') { if (!n.rects === !n.rectsAsset) err(w, 'lights needs exactly one of rects or rectsAsset'); assetRef(n.rectsAsset, w); if (n.rectsAsset && !n.size) err(w, 'lights with rectsAsset needs at and size'); assetRef(n.litAsset, w); if (!n.litAsset && !n.color) err(w, 'lights needs color or litAsset');
      if (n.sources) { if (!n.litAsset) err(w, 'lights sources needs litAsset'); if (!n.rects) err(w, 'lights sources needs rects (one entry per rect)');
        else if (n.sources.length !== n.rects.length) err(w, `lights sources: ${n.sources.length} entries for ${n.rects.length} rects`);
        n.sources.forEach((S, i) => { if (S !== null && !(Array.isArray(S) && Number.isInteger(S[0]) && S[0] >= 0 && S[0] < (n.rects?.length ?? 0) && [0, 1].includes(S[1]))) err(w, `lights sources[${i}] must be null or [index, 0|1]`); }); } }
    if (n.classStyle) for (const [cls, st] of Object.entries(n.classStyle)) for (const k of ['fill', 'stroke']) color(st[k], `${w} .${cls}.${k}`);
    if (n.type === 'shape') { if (!schema.types.shape.shapes.includes(n.shape)) err(w, `unknown shape ${n.shape}`); for (const k of ['stroke']) color(n[k], w);
      if (typeof n.fill === 'string') color(n.fill, w);
      if (n.fill?.radial?.fit != null && (n.fill.radial.fit !== 'ellipse' || n.shape !== 'ellipse')) err(w, `radial fit '${n.fill.radial.fit}': only 'ellipse', on an ellipse`);
      // dot and rect are placed by `at`; the compiler ignores `center` on them and draws at the origin (s-codex-037)
      if (['dot', 'rect'].includes(n.shape) && n.center) err(w, `${n.shape} takes at, not center (center is ignored; it would draw at the parent's origin)`); }
    if (n.type === 'path') { if (n.source) assetRef(n.source.asset, w); else if (!n.points) err(w, 'path needs source or points'); color(n.brush.color, w); }
    if (n.type === 'follow' && n.path.asset) assetRef(n.path.asset, w);
    if (n.type === 'sphere') assetRef(n.mask, w);
    if (n.type === 'flow') assetRef(n.paths.asset, w);
    if (n.type === 'swarm') {
      for (const p of n.populations) { fields(p, schema.swarm.population, `${w} population ${p.id}`); p.colors.forEach(c => color(c, `${w} population ${p.id}`));
        if (p.shape === 'sprite') { if (!p.sprite?.asset || !p.sprite.frames || !p.sprite.flapHz) err(`${w} population ${p.id}`, 'sprite needs asset, frames and flapHz'); else assetRef(p.sprite.asset, `${w} population ${p.id}`); } }
      for (const s of n.sources) if (!schema.swarm.sourceKinds.includes(s.kind)) err(`${w} source ${s.id}`, `unknown kind ${s.kind}`);
      for (const ph of n.phases) { for (const f of Object.keys(ph.forces)) if (!f.startsWith('_') && !schema.swarm.forces.includes(f)) err(`${w} phase ${ph.id}`, `unknown force ${f}`);
        if (ph.forces.impulse?.mode && !['radial', 'tangent'].includes(ph.forces.impulse.mode)) err(`${w} phase ${ph.id}`, `unknown impulse mode ${ph.forces.impulse.mode}`);
        const sk = ph.forces.seek; if (sk) { for (const t of Object.keys(sk.targets)) if (!schema.swarm.seekTargets.includes(t)) err(`${w} phase ${ph.id}`, `unknown seek target ${t}`);
          if (sk.targets.text) copyRef(sk.targets.text.copy, `${w} phase ${ph.id}`);
          if (sk.targets.textChar) copyRef(sk.targets.textChar.copy, `${w} phase ${ph.id}`);
          if (sk.assign && !schema.swarm.assign.includes(sk.assign)) err(`${w} phase ${ph.id}`, `unknown assign ${sk.assign}`);
          if (sk.delayBy && !schema.swarm.delayBy.includes(sk.delayBy)) err(`${w} phase ${ph.id}`, `unknown delayBy ${sk.delayBy}`); } }
    }
    for (const c of n.children || []) node(c, w, {time, space});
    if (n.child) node(n.child, w, {time, space});
    for (const l of n.layers || []) if (l.node) node(l.node, w, {time, space});
  }
  for (const s of u.scenes) { fields(s, schema.scene, `${W} scene ${s.id}`); for (const n of s.nodes) node(n, `${W}/${s.id}`, {time: s.time, space: null, top: true}); }
  // references between nodes
  const refsOk = r => ids.has(r);
  for (const s of u.scenes) for (const n of s.nodes) if (n.type === 'zoomstack') { if (!refsOk(n.handoff.node)) err(`${W}/${n.id}`, `handoff node ${n.handoff.node} unknown`);
    for (const l of n.layers) if (l.ref && !refsOk(l.ref)) err(`${W}/${n.id}`, `layer ref ${l.ref} unknown`); }
  const tops = new Map(); for (const s of u.scenes) for (const n of s.nodes) tops.set(n.id, n);
  for (const s of u.scenes) for (const n of s.nodes) if (n.type === 'lights') { const w = `${W}/${n.id}`, I = n.ignite || {};
    if (I.swarm) { const sw = tops.get(I.swarm); if (!sw || sw.type !== 'swarm') err(w, `ignite.swarm ${I.swarm} is not a top-level swarm`);
      else if (JSON.stringify(sw.depth ?? null) !== JSON.stringify(n.depth ?? null) || (sw.space || 'world') !== (n.space || 'world')) err(w, 'ignite.swarm: the swarm and the lights must share space and depth'); }
    if (n.content && n.content.kind !== 'wave-to-lines') err(w, `unknown content kind ${n.content.kind}`); }
}
for (const w of warnings) console.log('warn ', w);
for (const e of errors) console.log('ERROR', e);
console.log(`${errors.length} error(s), ${warnings.length} warning(s)`);
process.exit(errors.length ? 1 : 0);
