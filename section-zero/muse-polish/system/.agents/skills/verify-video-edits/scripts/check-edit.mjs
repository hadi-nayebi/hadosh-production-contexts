// Read-only structural check. Run inside a trusted system/ checkout with Node 20+.
import { readFileSync } from 'node:fs';
import { resolve, relative, isAbsolute, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';

const [entry, ...focus] = process.argv.slice(2);
if (!entry) throw Error('Usage: node check-edit.mjs scenes/FILE.json [unit-id ...]');
const root = pathToFileURL(resolve(entry));
const dir = fileURLToPath(new URL('.', root));
function read(url) {
  const path = fileURLToPath(url);
  const rel = relative(dir, path);
  if (rel === '..' || rel.startsWith('..' + sep) || isAbsolute(rel)) throw Error('Unexpected include ' + url);
  return JSON.parse(readFileSync(path, 'utf8'));
}
const sandbox = { window: {}, URL, location: { href: root.href } };
for (const file of ['player.js', 'audio.js']) {
  const source = readFileSync('compiler/v2/' + file, 'utf8');
  runInNewContext(source, sandbox, { filename: file });
}
const { MuseScene, MuseAudio } = sandbox.window;
const film = await MuseScene.resolveIncludes(read(root), root.href, read);
const errors = new Set();
const check = (ok, problem) => { if (!ok) errors.add(problem); };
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
const round = n => Math.round(n * 1e6) / 1e6;
const digest = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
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
const summary = {
  duration: film.duration, totalBeats: beats.size, selectedBeats: selected.length,
  units: film.units.map(u => [u.id, u.start, u.end]),
  beats: film.beats.map(b => [b.id, b.unit, b._scene, b.start, b.end, b.timing.src, digest(b.visual || {})]),
  voices,
  layers: (film._layers || []).map(l => [l.unit || l.scene || l.beat, l.S, l.dur, digest(l.nodes)]),
  rootPicture: digest(film.root || {}), camera: digest(film.cameras || {}),
  assets: Object.fromEntries(Object.entries(film.assets || {}).map(([id, a]) => [id, [a.src, a.sha256]])),
  problems: [...errors]
};
console.log(JSON.stringify(summary, null, 2));
if (errors.size) {
  console.error([...errors].join('\n'));
  process.exitCode = 1;
}
