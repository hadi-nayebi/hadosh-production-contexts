// Run from any directory. No npm packages or generated playback data required.
import fs from 'node:fs';
import path from 'node:path';
import {runInNewContext} from 'node:vm';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';

const check = (ok, message) => { if (!ok) throw Error(message); };
const text = file => fs.readFileSync(file, 'utf8');
const seconds = n => Math.round(n * 1e6) / 1e6;
const identifier = s => typeof s === 'string' && s && s === s.trim() && !Object.hasOwn(Object.prototype,s);
const compiler = new URL('../compiler/v2/', import.meta.url);

// Retain original JSON tokens (including e.g. 1.0 and 1e-05) outside the
// changed collection. JSON.parse has already checked the grammar.
function remember(raw, data, layout) {
  const tokens = raw.matchAll(/"(?:[^"\\]|\\.)*"|[^\s{}[\],:"]+|[{}[\]]/g);
  const next = () => tokens.next().value;
  function visit(value) {
    const token = next(), start = token.index;
    if (!value || typeof value !== 'object') return {start, end:start + token[0].length, value};
    const fields = new Map(), array = Array.isArray(value);
    for (let i = 0, n = Object.keys(value).length; i < n; ++i) {
      const name = array ? null : next();
      const k = array ? String(i) : JSON.parse(name[0]);
      check(!fields.has(k), 'duplicate field ' + k);
      fields.set(k, visit(value[k]));
    }
    const close = next();
    check(close?.[0] === (array ? ']' : '}'), 'duplicate field or unexpected JSON structure');
    const record = {raw, start, end:close.index + 1, fields, value};
    layout.set(value, record);
    return record;
  }
  visit(data);
}

function render(file, layout) {
  const indent = file.raw.match(/\n([ \t]+)\S/)?.[1] || ' ';
  const newline = file.raw.includes('\r\n') ? '\r\n' : '\n';
  function print(v, depth, prev, raw) {
    if (!v || typeof v !== 'object')
      return prev && Object.is(v, prev.value) ? raw.slice(prev.start, prev.end) : JSON.stringify(v);
    const rec = layout.get(v);
    const keys = Object.keys(v), pad = indent.repeat(depth);
    if (rec && keys.length === rec.fields.size && keys.every(k => rec.fields.has(k))) {
      let output = '', pos = rec.start;
      for (const [key, old] of rec.fields) {
        output += rec.raw.slice(pos, old.start) + print(v[key], depth + 1, old, rec.raw);
        pos = old.end;
      }
      return output + rec.raw.slice(pos, rec.end);
    }
    const [left, right] = Array.isArray(v) ? '[]' : '{}';
    if (!keys.length) return left + right;
    const rows = keys.map(k => pad + indent + (left === '[' ? '' : JSON.stringify(k) + ': ') +
      print(v[k], depth + 1, rec?.fields.get(k), rec?.raw));
    return left + newline + rows.join(',' + newline) + newline + pad + right;
  }
  const root = layout.get(file.data);
  const output = file.raw.slice(0,root.start) + print(file.data,0) + file.raw.slice(root.end);
  check(isDeepStrictEqual(JSON.parse(output),file.data), 'unsafe serialization in ' + file.name);
  return output;
}

// Index the authored prefix only. A scene include moves as a reference.
// Its child beats are read and edited in the file which actually owns them.
function index(root, load) {
  const units = root.composition?.units;
  check(Array.isArray(units), 'expected composition.units in entry file');
  const rows = {unit:new Map(), scene:new Map(), beat:new Map()};
  function source(item, isScene) {
    if (!item || !Object.hasOwn(item,'$include')) return item;
    const ref = item.$include;
    check(typeof ref === 'string' && !ref.includes('#') && Object.keys(item).length === 1,
      'editable mounts need one whole-file include');
    const data = load(ref, true);
    if (!isScene) return data;
    check(Array.isArray(data) && data.length === 1, 'expected one scene in ' + ref);
    return data[0];
  }
  function add(kind,id,item,list,parent,data) {
    check(identifier(id) && !rows[kind].has(id), kind + ' missing or duplicate ID ' + id);
    rows[kind].set(id,{kind,id,item,list,parent,data});
  }
  for (const mount of units) {
    const unit = source(mount.source), uid = unit?.unit?.id;
    add('unit',uid,mount,units,null,unit);
    check(Array.isArray(unit.scenes), uid + ' requires scenes');
    for (const item of unit.scenes) {
      const scene = source(item,true);
      add('scene',scene?.id,item,unit.scenes,uid,scene);
      check(Array.isArray(scene.beats), scene.id + ' requires beats');
      for (const b of scene.beats) add('beat',b.id,b,scene.beats,scene.id,b);
    }
  }
  return rows;
}

// Neither the speech boundary nor the camera pose can be guessed from a
// text split. Require a lossless partition of each selected media source.
function partition(original, parts, film, audio) {
  const [a,b] = parts;
  for (const key of ['narration','caption']) {
    const source = original.written?.[key];
    const normalize = t => t.trim().replace(/\s+/g,' ');
    if (typeof source === 'string') check(normalize(source) === normalize(
      parts.map(part => part.written?.[key] || '').join(' ')), 'split must partition the original ' + key);
  }
  const shot = original.visual?.shot, x = a.visual?.shot, y = b.visual?.shot;
  const near = (p,q) => Math.abs(p - q) < 0.0000011;
  if (shot) {
    check(x?.rig === shot.rig && y?.rig === shot.rig && x.from === shot.from && y.to === shot.to &&
      x.to === y.from && near(x.at_s,shot.at_s) && near(x.at_s + x.duration_s,y.at_s) &&
      near(y.at_s + y.duration_s,shot.at_s + shot.duration_s),'split must preserve the shot interval and poses');
  } else if (original.timing.src) {
    const [start,end] = original.timing.src, u = a.timing?.src, v = b.timing?.src;
    check(u && v && near(start,u[0]) && near(u[1],v[0]) && near(end,v[1]),'split must preserve picture interval');
  }
  for (const mode of Object.keys(film.voice_modes?.modes || {default:{}})) {
    function ranges(beats) {
      const clips = beats.flatMap(beat => beat.clips || []);
      const selected = audio.applyVoiceMode({...film,audio:clips},mode);
      const byAsset = new Map();
      for (const c of selected.spec.audio) {
        const start = c.sourceStart ?? 0;
        const end = c.len == null ? film.assets[c.asset]?.dur_s : start + c.len;
        const spans = byAsset.get(c.asset) || [];
        if (spans.length && near(spans.at(-1)[1],start)) spans.at(-1)[1] = end;
        else spans.push([start,end]);
        byAsset.set(c.asset,spans);
      }
      return byAsset;
    }
    const old = ranges([original]), next = ranges(parts);
    check(next.size === old.size && [...old].every(([asset,spans]) => {
      const newSpans = next.get(asset);
      return newSpans?.length === spans.length && spans.every(([u,v],i) =>
        near(u,newSpans[i][0]) && near(v,newSpans[i][1]));
    }),mode + ' split must preserve every selected audio interval');
  }
}

const version = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');

// Keep original object identities for included roots and unchanged token
// spelling. This is a full replacement, so absent fields disappear.
function replaceRecord(record,value) {
  for (const k of Object.keys(record)) if (!Object.hasOwn(value,k)) delete record[k];
  for (const [k,v] of Object.entries(value)) {
    const old = Object.hasOwn(record,k) && record[k];
    if (old && v && typeof old === 'object' && typeof v === 'object' && Array.isArray(old) === Array.isArray(v))
      replaceRecord(old,v);
    else Object.defineProperty(record,k,{value:v,enumerable:true,writable:true,configurable:true});
  }
  if (Array.isArray(value)) record.length = value.length;
}

function change(root, rows, step, film, audio) {
  const {op,kind,id,to,before,after,value,seconds} = step;
  const allowed = {hold:['id','seconds'], remove:['id','prune'], split:['id','value'],
    move:['id','to','before','after'], reorder:['id','before','after'],
    insert:['value','to','before','after'], replace:['id','value','expected']};
  check(Object.hasOwn(allowed,op) && Object.hasOwn(rows,kind), 'unknown operation or kind');
  for (const key of Object.keys(step))
    check(['kind','op',...allowed[op]].includes(key), 'unexpected field ' + key + ' for ' + op);
  let row = rows[kind].get(id);
  if (op !== 'insert') check(row, 'unknown ' + kind + ' ' + id);
  if (op === 'replace') {
    check((kind === 'unit' ? value?.unit?.id : value?.id) === id && !Object.hasOwn(value,'$include'),
      'replacement must keep ' + kind + ' ID ' + id + ' in its current file');
    check(step.expected === undefined || step.expected === version(row.data),
      'stale replacement for ' + id + ', prepare it again from the current record');
    replaceRecord(row.data,value);
    return;
  }
  if (op === 'hold') {
    check(Number.isFinite(seconds) && seconds >= 0,'hold needs nonnegative seconds');
    if (kind === 'beat') row.data.timing.pause_after_s = seconds;
    else (kind === 'unit' ? row.item : row.data).hold_after_s = seconds;
    return;
  }
  if (op === 'split') {
    check(kind === 'beat' && Array.isArray(value) && value.length === 2 && value[0]?.id === id,
      'split needs two complete beats, with the old ID first');
    const owned = beats => beats.flatMap(b => (b.clips || []).flatMap(c =>
      ['clip ' + c.id,...(c.markers || []).map(w => 'marker ' + w.id)]));
    const ids = owned(value);
    for (const ref of owned([row.data]))
      check(ids.filter(x => x === ref).length === 1, 'split must retain exactly one ' + ref);
    partition(row.data,value,film,audio);
    row.list.splice(row.list.indexOf(row.item),1,...value);
    return;
  }
  if (op === 'remove' && 'prune' in step) {
    check(typeof step.prune === 'boolean','prune must be a boolean');
    // Unmount the highest singleton container. Leave included files intact.
    while (step.prune && row.parent && row.list.length === 1)
      row = (row.kind === 'beat' ? rows.scene : rows.unit).get(row.parent);
  }
  if (row) row.list.splice(row.list.indexOf(row.item),1);
  if (op === 'remove') return;
  check(!(before !== undefined && after !== undefined), 'choose before or after');
  check(kind !== 'unit' || to === undefined, 'unit destination is the film');
  const parent = to === undefined ? row?.parent : to;
  const list = kind === 'unit' ? root.composition.units : kind === 'scene' ?
    rows.unit.get(parent)?.data.scenes : rows.scene.get(parent)?.data.beats;
  check(list, 'unknown destination ' + parent);
  let pos = list.length;
  if (before !== undefined || after !== undefined) {
    const anchor = rows[kind].get(before !== undefined ? before : after);
    check(anchor && anchor !== row && list.includes(anchor.item), 'anchor must be a different sibling at destination');
    pos = list.indexOf(anchor.item) + (after === undefined ? 0 : 1);
  }
  const entry = op === 'insert' ? value : row.item;
  check(entry && typeof entry === 'object' && !Array.isArray(entry), 'insert needs a complete value');
  list.splice(pos,0,entry);
}

function verify(film, audio) {
  let now = 0;
  for (const beat of film.beats) {
    check(beat.start === now && Number.isFinite(beat.end) && beat.end > now, 'broken join at ' + beat.id);
    now = beat.end;
  }
  check(now === film.duration, 'incorrect film duration');
  const modes = {};
  for (const mode of Object.keys(film.voice_modes?.modes || {default:{}})) {
    const result = audio.applyVoiceMode(film,mode);
    check(!result.silent.length, mode + ' silent clips ' + result.silent.join(', '));
    for (const c of result.spec.audio || []) {
      const [start,end] = c.time, trim = c.sourceStart ?? 0;
      const max = film.assets[c.asset]?.dur_s;
      check([start,end,trim,max].every(Number.isFinite) && end > start && trim >= 0 &&
        trim + end - start <= max + 0.0001, mode + ' invalid asset or trim on ' + c.id);
    }
    modes[mode] = {clips:result.spec.audio?.length ?? 0, fallbacks:result.fallback.length};
  }
  if (film.music?.edits?.length) {
    const score = audio.musicSegments(film.music, film.duration);
    let end = 0;
    for (const segment of score) {
      check(segment.t0 <= end + 0.000001, 'music gap at ' + end);
      end = Math.max(end,segment.t1);
    }
    check(end >= film.duration - 0.000001, 'music ends early at ' + end);
  }
  return modes;
}

// Show actual edit points, including changes of ownership without a time
// change. Group downstream shifts so a single pause doesn't print every cut.
function authored(rows) {
  const units = new Map([...rows.unit].map(([id,{data:{scenes,...fields}}]) => [id,version(fields)]));
  const scenes = new Map([...rows.scene].map(([id,{data:{beats,...fields},parent}]) =>
    [id,version([units.get(parent),fields])]));
  return new Map([...rows.beat].map(([id,{data,parent}]) => [id,{
    body:version([scenes.get(parent),data]),
    shot:structuredClone(data.visual?.shot),
    stage:structuredClone(data.visual?.stage)
  }]));
}
function audit(before, after, original, candidate) {
  const cuts = new Map(), changes = [];
  const byId = film => new Map(film.beats.map(b => [b.id,b]));
  const old = byId(before), next = byId(after);
  for (const [film,label] of [[before,'before_s'],[after,'after_s']]) {
    for (let i=0; i<=film.beats.length; ++i) {
      const a = film.beats[i-1], b = film.beats[i];
      const from = a?.id || null, to = b?.id || null;
      const k = JSON.stringify([from,to]);
      if (!cuts.has(k)) cuts.set(k,{from,to});
      cuts.get(k)[label] = a?.end ?? 0;
    }
  }
  const owner = b => b ? [b.unit,b.scene_id] : null;
  const span = b => b && seconds(b.end - b.start);
  const affected = new Set(), joins = [];
  for (const c of cuts.values()) {
    const changed = [c.from,c.to].some(id => {
      const a = old.get(id), b = next.get(id);
      return !isDeepStrictEqual(owner(a),owner(b)) || span(a) !== span(b) ||
        original.get(id)?.body !== candidate.get(id)?.body;
    });
    if (!changed && c.before_s !== undefined && c.after_s !== undefined) continue;
    joins.push(c);
    affected.add(c.from); affected.add(c.to);
  }
  for (const b of after.beats) {
    const a = old.get(b.id);
    if (!a) continue;
    const delta_s = seconds(b.start - a.start);
    if (changes.at(-1)?.delta_s === delta_s) changes.at(-1).last = b.id;
    else changes.push({first:b.id,last:b.id,delta_s});
  }
  function dependencies(film,record) {
    const rows = film.beats.filter(b => affected.has(b.id));
    return rows.map(b => ({
      beat:b.id, unit:b.unit, scene:b.scene_id,
      stage:record.get(b.id)?.stage, shot:record.get(b.id)?.shot, bridge:b.bridge,
      clips:(film.audio || []).filter(c => c.beat === b.id).map(c => c.id),
      words:b.words?.map(w => w.id),
      signals:Object.entries(film.signals || {}).filter(([,s]) =>
        [].concat(s?._at_anchor).some(cue => cue?.beat === b.id)).map(([k]) => k)
    }));
  }
  return {
    duration:{before_s:before.duration,after_s:after.duration,delta_s:seconds(after.duration-before.duration)},
    joins, shifted:changes.filter(r => r.delta_s),
    music:{before_s:before.music?.edits?.map(c => c.at),after_s:after.music?.edits?.map(c => c.at)},
    dependencies:{before:dependencies(before,original),after:dependencies(after,candidate)}
  };
}

// Cooperating writers share a lock. Prestage every replacement and keep
// originals until every rename succeeds. An interrupted process leaves
// the recovery directory in place for manual inspection.
function commit(entry, files, changed) {
  const lock = entry + '.edit-lock';
  fs.mkdirSync(lock);
  const done = [];
  let recover = false;
  try {
    fs.writeFileSync(path.join(lock,'files.json'),JSON.stringify(changed.map(f => f.name)));
    for (const [i,f] of changed.entries()) {
      f.backup = path.join(lock,i + '.original');
      f.stage = path.join(lock,i + '.new');
      fs.linkSync(f.path,f.backup);
      fs.writeFileSync(f.stage,f.output,{flag:'wx',mode:fs.statSync(f.path).mode});
    }
    for (const f of files.values())
      check(fs.realpathSync(f.path) === f.path && text(f.path) === f.raw, 'changed during validation: ' + f.name);
    for (const f of changed) {
      fs.renameSync(f.stage,f.path);
      done.push(f);
    }
  } catch (e) {
    for (const f of done.reverse()) {
      try { fs.renameSync(f.backup,f.path); }
      catch { recover = true; }
    }
    if (recover) throw Error(e.message + ' — rollback incomplete, inspect ' + lock);
    throw e;
  } finally {
    if (!recover) fs.rmSync(lock,{recursive:true});
  }
}

function openSource(manifest) {
  const entry = fs.realpathSync(manifest), dir = path.dirname(entry), url = pathToFileURL(entry);
  const layout = new WeakMap(), files = new Map(), live = new Set();
  function load(ref, editable=false) {
    const file = fileURLToPath(new URL(ref,url)), name = path.relative(dir,file);
    check(!name.startsWith('..' + path.sep) && !path.isAbsolute(name) &&
      name.endsWith('.json') && fs.realpathSync(file) === file, 'unsafe include ' + ref);
    if (!files.has(file)) {
      const raw = text(file);
      files.set(file,{name,path:file,raw,data:JSON.parse(raw)});
    }
    const f = files.get(file);
    if (editable && !layout.has(f.data)) remember(f.raw,f.data,layout);
    live.add(file);
    return f.data;
  }
  return {entry,url,layout,files,live,load,root:load(url,true)};
}

export function replacement(manifest,kind,id) {
  const {root,load} = openSource(manifest);
  const rows = index(root,load);
  const row = Object.hasOwn(rows,kind) && rows[kind].get(id);
  check(row,'unknown ' + kind + ' ' + id);
  return {op:'replace',kind,id,expected:version(row.data),value:row.data};
}

export async function edit(manifest, operations, {apply=false,expect}={}) {
  check(Array.isArray(operations) && operations.length,'expected a nonempty array of edits');
  const {entry,url,layout,files,live,load,root} = openSource(manifest);
  const g = {window:{},URL,location:{href:url.href}};
  const digest = createHash('sha256').update(JSON.stringify(operations));
  for (const script of ['player.js','audio.js']) {
    const code = text(new URL(script,compiler));
    digest.update(code);
    runInNewContext(code,g,{filename:script});
  }
  const compile = async () => {
    const read = u => JSON.parse(JSON.stringify(load(u)));
    const film = await g.window.MuseScene.resolveIncludes(read(url),url.href,read);
    const modes = verify(film,g.window.MuseAudio);
    return {film,modes};
  };
  const {film:before} = await compile();
  let rows = index(root,load);
  const original = authored(rows);
  for (const [i,step] of structuredClone(operations).entries()) {
    try { change(root,rows,step,before,g.window.MuseAudio); rows = index(root,load); }
    catch (e) { throw Error('edit ' + (i+1) + ': ' + e.message); }
  }
  check(rows.unit.size,'cannot remove every authored unit');
  for (const {data} of rows.beat.values()) {
    const markers = new Set((data.clips || []).flatMap(c => (c.markers || []).map(w => w.id)));
    for (const cue of data.visual?.pulses?.mentions || [])
      if (cue.word_id) check(markers.has(cue.word_id), data.id + ' missing local mention ' + cue.word_id);
  }
  live.clear();
  const {film:after,modes} = await compile();
  const changed = [];
  for (const f of files.values()) {
    digest.update(f.name).update(f.raw);
    if (!layout.has(f.data) || isDeepStrictEqual(f.data,JSON.parse(f.raw))) continue;
    check(live.has(f.path), 'edit would write a detached file ' + f.name);
    f.output = render(f,layout);
    changed.push(f);
  }
  const revision = digest.digest('hex');
  check(expect === undefined || expect === revision,'stale preview, review your plan and rerun dry-run');
  const report = structuredClone({applied:apply,revision,files:changed.map(f => f.name),modes,
    ...audit(before,after,original,authored(rows))});
  if (apply && changed.length) commit(entry,files,changed);
  return report;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const [manifest,plan,...flags] = process.argv.slice(2);
    if (plan === '--prepare-replace') {
      check(flags.length === 2,'usage: node tools/edit.mjs MANIFEST --prepare-replace KIND ID');
      console.log(JSON.stringify([replacement(manifest,...flags)],null,2));
    } else {
      const apply = flags[0] === '--apply';
      check(manifest && plan && (!flags.length || (apply &&
        (flags.length === 1 || (flags.length === 3 && flags[1] === '--expect')))),
        'usage: node tools/edit.mjs MANIFEST PLAN.json [--apply [--expect REVISION]]');
      console.log(JSON.stringify(await edit(manifest,JSON.parse(text(plan)),{apply,expect:flags[2]}),null,2));
    }
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
