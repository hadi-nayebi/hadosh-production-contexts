// Read-only structural check for one film tree. Adopted from ChatGPT/Codex
// PR #74 (60db5451d3a, check-edit.mjs) and adapted for plans/core/edit_ops:
//   --system DIR folder argument (the dir holding compiler/v2/ + scenes/);
//   summary digests cover spaces and objects/ as well as root picture/camera;
//   a missing object_id / object_state is reported, not a resolver crash;
//   --baseline FILE compares problems against a stored known-findings list
//   (exit 1 only on NEW problems).
// It runs the film's own player.js + audio.js unmodified in a node:vm sandbox
// (no fs access, no media fetched), so there is no twin to drift.
// Usage: node check_edit.mjs --system <system-dir> [--entry scenes/FILE.json]
//        [--baseline problems.json] [unit-id ...]
// Without --entry, the sole scenes/*.final.json is used. Unit ids select the
// strict ownership checks; the reference scan always covers the whole film.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { resolve, join, dirname, relative, isAbsolute, sep } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';

const args = process.argv.slice(2);
let system = null, entry = null, baselineFile = null;
const focus = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--system') system = args[++i];
  else if (args[i] === '--entry') entry = args[++i];
  else if (args[i] === '--baseline') baselineFile = args[++i];
  else if (args[i].endsWith('.json') && !entry) entry = args[i]; // legacy positional entry
  else focus.push(args[i]);
}
if (!system && entry) system = dirname(dirname(resolve(entry))); // <system>/scenes/FILE.json
if (!system) throw Error('Usage: node check_edit.mjs --system <system-dir> [--entry scenes/FILE.json] [--baseline FILE] [unit-id ...]');
system = resolve(system);
if (!entry) {
  const finals = readdirSync(join(system, 'scenes')).filter(f => f.endsWith('.final.json'));
  if (finals.length !== 1) throw Error('Pass --entry: scenes/ holds ' + finals.length + ' *.final.json files');
  entry = join('scenes', finals[0]);
}
const entryPath = isAbsolute(entry) ? entry : join(system, entry);
const scenesDir = dirname(entryPath);
const root = pathToFileURL(entryPath);

const errors = new Set();
const check = (ok, problem) => { if (!ok) errors.add(problem); };

// --- Pre-scan the include chain: declared objects + object_id usages. -------
// The player resolver throws on an undeclared object_id, which would hide
// every other finding behind a crash. Scan first, report, then strip the bad
// reference from the copy handed to the resolver (files are never written).
function includePaths(x, out) {
  if (!x || typeof x !== 'object') return out;
  for (const [k, v] of Object.entries(x)) {
    if (k === '$include') {
      for (const s of Array.isArray(v) ? v : [v]) if (typeof s === 'string') out.push(s.split('#')[0]);
    } else includePaths(v, out);
  }
  return out;
}
const declared = new Map(); // object id -> Set of state names (may be empty)
function noteObject(id, def) {
  if (!id || id === '_readme' || id === '$include' || !def || typeof def !== 'object') return;
  const states = def.states && typeof def.states === 'object' ? Object.keys(def.states) : [];
  declared.set(id, new Set([...(declared.get(id) || []), ...states]));
}
const scanned = new Set();
function scanFile(path) {
  if (scanned.has(path) || !existsSync(path)) return;
  scanned.add(path);
  let doc;
  try { doc = JSON.parse(readFileSync(path, 'utf8')); } catch { return; }
  // objects/<id>.json holds exactly {"<id>": {...}}; root may also carry
  // inline entries under "objects" (pre-OBJ-0 form).
  if (path.includes(sep + 'objects' + sep) && !path.endsWith('_index.json')) {
    for (const [id, def] of Object.entries(doc)) noteObject(id, def);
  }
  if (doc.objects && typeof doc.objects === 'object') {
    for (const [id, def] of Object.entries(doc.objects)) noteObject(id, def);
  }
  for (const inc of includePaths(doc, [])) {
    const p = resolve(scenesDir, inc);
    const rel = relative(scenesDir, p);
    if (rel === '..' || rel.startsWith('..' + sep) || isAbsolute(rel)) continue;
    scanFile(p);
  }
}
scanFile(entryPath);

function stripBadObjects(x) {
  if (!x || typeof x !== 'object') return;
  if (typeof x.object_id === 'string') {
    const where = x.id ? ' at ' + x.id : '';
    if (!declared.has(x.object_id)) {
      errors.add('missing object ' + x.object_id + where);
      delete x.object_id; delete x.object_state;
    } else if (typeof x.object_state === 'string' && declared.get(x.object_id).size
               && !declared.get(x.object_id).has(x.object_state)) {
      errors.add('missing object state ' + x.object_id + '/' + x.object_state + where);
      delete x.object_state;
    }
    if (typeof x.asset === 'string' && typeof x.object_id === 'string') {
      errors.add('object_id and asset on one node' + where);
    }
  }
  for (const child of Object.values(x)) stripBadObjects(child);
}

function read(url) {
  const path = resolve(decodeURIComponent(new URL(url).pathname));
  const rel = relative(scenesDir, path);
  if (rel === '..' || rel.startsWith('..' + sep) || isAbsolute(rel)) throw Error('Unexpected include ' + url);
  const doc = JSON.parse(readFileSync(path, 'utf8'));
  stripBadObjects(doc);
  return doc;
}
const sandbox = { window: {}, URL, location: { href: root.href } };
for (const file of ['player.js', 'audio.js']) {
  const source = readFileSync(join(system, 'compiler', 'v2', file), 'utf8');
  runInNewContext(source, sandbox, { filename: file });
}
const { MuseScene, MuseAudio } = sandbox.window;
const film = await MuseScene.resolveIncludes(read(root.href), root.href, read);
const index = rows => {
  const seen = new Map();
  for (const item of rows) {
    check(item.id && !seen.has(item.id), 'Missing or duplicate ID ' + item.id);
    seen.set(item.id, item);
  }
  return seen;
};
const units = index(film.units), beats = index(film.beats), scenes = index(film.scenes || []);
index(film.audio || []);
for (const id of focus) check(units.has(id), 'Unknown unit ' + id);
const selected = film.beats.filter(b => !focus.length || focus.includes(b.unit));
for (const id of focus) {
  const u = units.get(id);
  if (!u) continue;
  const start = film.beats.findIndex(b => b.id === u.beats?.[0]);
  const end = film.beats.findIndex(b => b.id === u.beats?.[1]);
  check(start >= 0 && end >= start, 'Check endpoints ' + id);
  if (start >= 0 && end >= start) {
    for (const b of film.beats.slice(start, end + 1)) {
      check(b.unit === id, 'Check unit ownership ' + b.id + ' in ' + id);
    }
  }
}
for (const b of selected) {
  const unit = units.get(b.unit), scene = scenes.get(b._scene);
  check(b.end > b.start, 'Invalid duration ' + b.id);
  check(unit && unit.start <= b.start && b.end <= unit.end, 'Unit range ' + b.id);
  if (focus.length || b.scene_id) {
    check(scene && b.scene_id === scene.id && scene.unit === b.unit, 'Check scene ownership ' + b.id);
  }
}
function inspect(x, path) {
  if (!x || typeof x !== 'object') return;
  if (x.id) path += '/' + x.id;
  if (typeof x.asset === 'string') check(film.assets[x.asset]?.src, path + ' missing asset ' + x.asset);
  if (typeof x.signal === 'string') check(film.signals?.[x.signal], path + ' missing signal ' + x.signal);
  if (typeof x.object_id === 'string') check(declared.has(x.object_id), path + ' missing object ' + x.object_id);
  for (const [name, track] of Object.entries(x.tracks || {})) {
    const keys = Array.isArray(track) ? track : track?.keys;
    if (!Array.isArray(keys)) continue;
    let last = -Infinity;
    for (const key of keys) {
      const time = Array.isArray(key) ? key[0] : key?.at;
      if (typeof time !== 'number') continue;
      check(time >= last, path + ' descending ' + name + ' at ' + time);
      last = time;
    }
  }
  for (const child of Object.values(x)) inspect(child, path);
}
inspect(film.root, 'root');
inspect(film._layers, 'layers');
inspect(film.audio, 'audio');
inspect(film.spaces, 'spaces');
inspect(film.objects, 'objects');
const round = n => Math.round(n * 1e6) / 1e6;
const digest = value => createHash('sha256').update(JSON.stringify(value ?? null)).digest('hex');
const modes = Object.keys(film.voice_modes?.modes || {});
const voices = {};
for (const mode of modes.length ? modes : ['default']) {
  const result = MuseAudio.applyVoiceMode(film, mode);
  for (const id of result.silent) check(false, mode + ' missing voice ' + id);
  voices[mode] = {};
  for (const c of result.spec.audio || []) {
    const b = beats.get(c.beat);
    if (!b) continue;
    const [start, end] = c.time;
    check(end > start, mode + ' invalid clip ' + c.id);
    if (c.len != null) check(Math.abs(end - start - c.len) < 0.00001,
      mode + ' check inherited len on ' + c.id + ' against selected voice window');
    (voices[mode][b.id] ??= []).push([c.id, c.asset, c.sourceStart || 0, round(start - b.start), round(end - b.start), c.voiceKey, c.gain]);
  }
}
// Baseline compare: known findings are listed but do not fail the run; only
// problems absent from the baseline are new. Baseline file = JSON array of
// problem strings, or a previous summary object with a "problems" array.
let baseline = null;
if (baselineFile) {
  const parsed = JSON.parse(readFileSync(baselineFile, 'utf8'));
  baseline = new Set(Array.isArray(parsed) ? parsed : parsed.problems || []);
}
const problems = [...errors];
const newProblems = baseline ? problems.filter(p => !baseline.has(p)) : problems;
const summary = {
  duration: film.duration, totalBeats: beats.size, selectedBeats: selected.length,
  units: film.units.map(u => [u.id, u.start, u.end]),
  beats: film.beats.map(b => [b.id, b.unit, b._scene, b.start, b.end, b.timing.src, digest(b.visual || {})]),
  voices,
  layers: (film._layers || []).map(l => [l.unit || l.scene || l.beat, l.S, l.dur, digest(l.nodes)]),
  rootPicture: digest(film.root || {}), camera: digest(film.cameras || {}),
  spaces: digest(film.spaces || {}),
  spaceIds: Object.keys(film.spaces || {}).filter(k => k !== '_readme').sort(),
  objects: digest(film.objects || {}),
  objectIds: [...declared.keys()].sort(),
  assets: Object.fromEntries(Object.entries(film.assets || {}).map(([id, a]) => [id, [a.src, a.sha256]])),
  problems,
  newProblems,
  baselineKnown: baseline ? problems.length - newProblems.length : 0
};
console.log(JSON.stringify(summary, null, 2));
if (newProblems.length) {
  console.error(newProblems.join('\n'));
  process.exitCode = 1;
}
