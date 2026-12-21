// node tests/edit-cli.mjs from system/. Only temporary JSON copies are edited.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {edit,replacement} from '../tools/edit.mjs';
import {stringify} from '../tools/canon.mjs';

const base = fs.mkdtempSync(path.resolve('.edit-test-'));
const entry = 'section-zero-b001-035.final.json';
const target = path.join(base,entry);
const originals = new Map();
const src = name => originals.get(name);
const dest = name => fs.readFileSync(path.join(base,name),'utf8');
const unit = n => 'section-zero/unit-0' + n + '.json';
const unitFiles = [1,2,3,4].map(unit);
const scene = id => 'section-zero/scenes/' + id + '.json';
const mounts = (read=dest) => unitFiles.flatMap(f => JSON.parse(read(f)).scenes.map(sc => sc.$include));
const readScene = (id,read=dest) => mounts(read).includes(scene(id)) ? JSON.parse(read(scene(id)))[0] : undefined;
const reset = report => { for (const name of report.files) fs.writeFileSync(path.join(base,name),src(name)); };
const assertUnchanged = () => {
  for (const name of originals.keys())
    assert.equal(dest(name),src(name),name);
  assert.ok(!fs.existsSync(target + '.edit-lock'));
};
const apply = {apply:true};
const hold = {op:'hold',kind:'beat',id:'B042',seconds:0.5};
const move = {op:'move',kind:'beat',id:'B045',to:'U4-S4',before:'B046'};
const still = id => ({id,timing:{hold_s:0.5}});
const example = {source:{unit:{id:'extra'},scenes:[{id:'extra-scene',beats:[still('extra-beat')]}]}};
const denied = async (plan,pattern) => {
  await assert.rejects(edit(target,plan,apply),pattern);
  assertUnchanged();
};

try {
  fs.cpSync('scenes',base,{recursive:true,filter:f => {
    if (fs.statSync(f).isDirectory()) return true;
    if (!f.endsWith('.json')) return false;
    originals.set(path.relative('scenes',f),fs.readFileSync(f,'utf8'));
    return true;
  }});
  const onlyChanged = files => assert.deepEqual(
    [...originals.keys()].filter(name => dest(name) !== src(name)).sort(), [...files].sort());
  for (const name of unitFiles) {
    const scenes = JSON.parse(dest(name)).scenes;
    assert.ok(scenes.length,name);
    for (const mount of scenes) {
      assert.deepEqual(Object.keys(mount),['$include']);
      const records = JSON.parse(dest(mount.$include));
      assert.ok(Array.isArray(records) && records.length === 1 && records[0].beats.length,mount.$include);
      assert.equal(mount.$include,scene(records[0].id));
    }
  }
  const plan = path.join(base,'plan.json');
  fs.writeFileSync(plan,JSON.stringify([hold]));
  const preview = JSON.parse(execFileSync(process.execPath,['tools/edit.mjs',target,plan]));
  assertUnchanged();
  assert.equal(preview.applied,false);
  assert.equal(preview.duration.delta_s,0.5);
  assert.deepEqual(preview.files,[scene('U4-S3')]);
  assert.deepEqual(Object.keys(preview.modes).sort(),['mixed','ravi']);
  assert.ok(preview.dependencies.after.find(b => b.beat === 'B042').signals.includes('pulse-cutter-b042'));
  assert.ok(preview.joins.some(c => c.from === 'B042' && Math.abs(c.after_s-c.before_s-0.5)<0.000001));
  assert.equal(preview.shifted.length,1);
  assert.equal(preview.shifted[0].first,'B043');
  assert.equal(preview.shifted[0].delta_s,0.5);
  const saved = await edit(target,[hold],{...apply,expect:preview.revision});
  assert.equal(readScene('U4-S3').beats[0].timing.pause_after_s,0.5);
  assert.deepEqual(saved.files,preview.files);
  onlyChanged(saved.files);
  const raw = dest(scene('U4-S3')), expected = JSON.parse(src(scene('U4-S3')));
  expected[0].beats[0].timing.pause_after_s = 0.5;
  assert.equal(raw,stringify(expected));
  await assert.rejects(edit(target,[hold],{...apply,expect:preview.revision}),/stale preview/);
  assert.equal(dest(scene('U4-S3')),raw);
  onlyChanged(saved.files);
  reset(saved);
  console.log('Dry-run, both modes, cues, exact pause, canonical scene output and stale preview passed.');

  const [line] = JSON.parse(execFileSync(process.execPath,['tools/edit.mjs',target,'--prepare-replace','beat','B042']));
  const shot = replacement(target,'scene','U4-S4');
  const chapter = replacement(target,'unit','U03');
  const oldTitle = chapter.value.unit.name;
  line.value.clips[0].at = 0.26;
  shot.value.hold_after_s = 0.25;
  chapter.value.unit.name = 'Replacement title';
  const revisions = [line,shot,chapter];
  assertUnchanged();
  // Another editor changes a different beat in the very same file.
  const neighbor = src(scene('U4-S3')).replace('B043 line, Ravi','B043 line, checked Ravi');
  assert.notEqual(neighbor,src(scene('U4-S3')));
  fs.writeFileSync(path.join(base,scene('U4-S3')),neighbor);
  const replaced = await edit(target,revisions,apply);
  assert.deepEqual(replaced.files.sort(),[unit(3),scene('U4-S3'),scene('U4-S4')].sort());
  onlyChanged(replaced.files);
  assert.equal(dest(entry),src(entry));
  assert.equal(dest(unit(3)),stringify(JSON.parse(src(unit(3)).replace(oldTitle,'Replacement title'))));
  const wanted = JSON.parse(neighbor);
  wanted[0].beats[0].clips[0].at = 0.26;
  assert.equal(dest(scene('U4-S3')),stringify(wanted));
  const updatedShot = JSON.parse(src(scene('U4-S4')));
  updatedShot[0].hold_after_s = 0.25;
  assert.equal(dest(scene('U4-S4')),stringify(updatedShot));
  assert.equal(readScene('U4-S4').hold_after_s,0.25);
  assert.equal(replaced.duration.delta_s,0.45);
  await assert.rejects(edit(target,revisions,apply),/stale replacement for B042/);
  assert.equal(readScene('U4-S3').beats[0].clips[0].at,0.26);
  reset(replaced);
  for (const step of structuredClone(revisions)) {
    const object = step.kind === 'unit' ? step.value.unit : step.value;
    object.id = 'incorrect';
    await denied([hold,step],/replacement must keep/);
  }
  const invalidEffect = structuredClone(line);
  invalidEffect.value.clips.push({id:'invalid-fx',asset:'voice-01',at:0});
  await denied([invalidEffect],/unlisted sound effect/);
  console.log('Beat, scene and unit replacements preserved mounts and neighboring work. Stale records, renamed IDs and invalid effects rejected.');

  const moved = await edit(target,[move],apply);
  assert.deepEqual(moved.files.sort(),[scene('U4-S3'),scene('U4-S4')]);
  onlyChanged(moved.files);
  assert.equal(moved.duration.delta_s,0);
  assert.deepEqual(readScene('U4-S4').beats[0],readScene('U4-S3',src).beats.at(-1));
  assert.equal(readScene('U4-S3').beats.at(-1).id,'B044');
  reset(moved);
  const cross = {op:'move',kind:'beat',id:'B034',to:'U3-S4',after:'B033'};
  const transferred = await edit(target,[cross],apply);
  assert.deepEqual(transferred.files.sort(),[scene('U3-S4'),scene('U3-S5')]);
  onlyChanged(transferred.files);
  assert.deepEqual(readScene('U3-S4').beats.at(-1),readScene('U3-S5',src).beats[0]);
  assert.ok(!readScene('U3-S5').beats.some(b => b.id === 'B034'));
  assert.equal(transferred.duration.delta_s,0);
  for (const file of transferred.files) assert.equal(dest(file),stringify(JSON.parse(dest(file))));
  reset(transferred);
  const rename = fs.renameSync;
  let attempts = 0;
  fs.renameSync = (...args) => {
    if (++attempts === 2) throw Error('injected second rename failure');
    return rename(...args);
  };
  try { await denied([cross],/injected second rename failure/); }
  finally { fs.renameSync = rename; }
  assert.equal(attempts,3);
  console.log('Cross-file move and recovery from second rename failure passed.');

  const jump = await edit(target,[{op:'move',kind:'beat',id:'B043',to:'U4-S4',after:'B046'}],apply);
  assert.deepEqual(jump.files.sort(),[scene('U4-S3'),scene('U4-S4')]);
  onlyChanged(jump.files);
  assert.deepEqual(jump.joins.filter(c => 'after_s' in c).map(c => [c.from,c.to]),[
    ['B042','B044'], ['B046','B043'], ['B043','B047']
  ]);
  assert.equal(jump.duration.delta_s,0);
  assert.equal(jump.modes.ravi.clips,195);
  const carried = jump.dependencies.after.find(d => d.beat === 'B043');
  assert.equal(carried.scene,'U4-S4');
  assert.equal(carried.shot.rig,'contrast');
  assert.deepEqual(carried.clips,['voice-b043']);
  assert.equal(carried.words.length,19);
  assert.deepEqual(readScene('U4-S4').beats[1],readScene('U4-S3',src).beats[1]);
  reset(jump);

  const exit = await edit(target,[{op:'remove',kind:'beat',id:'B048',prune:true}],apply);
  assert.deepEqual(exit.files,[unit(4)]);
  assert.equal(readScene('U4-S5'),undefined);
  const pruned = JSON.parse(src(unit(4)));
  pruned.scenes = pruned.scenes.filter(sc => sc.$include !== scene('U4-S5'));
  onlyChanged(exit.files);
  assert.equal(dest(unit(4)),stringify(pruned));
  assert.equal(exit.modes.ravi.clips,194);
  assert.equal(exit.modes.mixed.clips,194);
  const bridge = exit.dependencies.after.find(b => b.bridge);
  assert.equal(bridge.bridge.to,'screen');
  assert.deepEqual(bridge.clips,[]);
  assert.ok(exit.joins.some(c => c.from === bridge.beat && c.to === 'B049' && c.after_s === 336.307255));
  reset(exit);
  console.log('B043 carried its shot and 19 markers after B046. B048 removal preserved the silent exit into Unit 5.');

  const batch = await edit(target,[
    {op:'insert',kind:'unit',value:example,before:'U03'},
    {op:'reorder',kind:'unit',id:'extra',after:'U02'},
    {op:'insert',kind:'scene',to:'extra',value:{id:'new-scene',beats:[still('new-beat')]}},
    {op:'insert',kind:'beat',to:'new-scene',value:still('another')},
    {op:'reorder',kind:'beat',id:'another',before:'new-beat'},
    {op:'remove',kind:'beat',id:'new-beat'},
    {op:'reorder',kind:'scene',id:'new-scene',before:'extra-scene'},
    {op:'hold',kind:'scene',id:'new-scene',seconds:0.25},
    {op:'hold',kind:'unit',id:'extra',seconds:0.25}
  ],apply);
  const inserted = JSON.parse(dest(entry)).composition.units[2];
  assert.equal(inserted.source.scenes[0].beats[0].id,'another');
  assert.equal(inserted.source.scenes[0].hold_after_s,0.25);
  assert.equal(inserted.hold_after_s,0.25);
  const removed = await edit(target,[
    {op:'move',kind:'scene',id:'new-scene',to:'U02'},
    {op:'remove',kind:'scene',id:'new-scene'},
    {op:'remove',kind:'unit',id:'extra'}
  ],apply);
  assert.equal(batch.duration.delta_s,-removed.duration.delta_s);
  assert.equal(dest(entry),stringify(JSON.parse(src(entry))));
  reset(removed);
  assertUnchanged();
  console.log('Ordered batch with inserts, holds, moves, reorders and removals at all levels passed.');

  const b = readScene('U4-S4').beats.find(b => b.id === 'B047');
  const a = b.clips[0], c = structuredClone(a);
  const next = {id:'B047.1',timing:{},clips:[c]};
  next.written = {};
  for (const k of ['narration','caption']) {
    const [first,second] = b.written[k].split('? ');
    b.written[k] = first + '?';
    next.written[k] = second;
  }
  if (b.visual.shot) {
    const shot = b.visual.shot;
    next.visual = {shot:{...shot,at_s:shot.at_s+1.92,duration_s:shot.duration_s-1.92,from:shot.from}};
    b.visual.shot = {...shot,duration_s:1.92,to:shot.from};
    b.timing = {};
  } else {
    const [start,end] = b.timing.src;
    b.timing = {src:[start,start+1.92]};
    next.timing = {src:[start+1.92,end]};
  }
  a.len = 1.49; a.voices.ravi = {asset:a.asset,len:a.len};
  c.id += '-part2'; c.sourceStart = 1.49; c.at = -1.41;
  if (a.markers) {
    c.markers = a.markers.filter(w => w.offset_s >= 1.41);
    a.markers = a.markers.filter(w => w.offset_s < 1.41);
  }
  const movedWords = new Set(c.markers.map(w => w.id));
  const pulses = b.visual.pulses;
  next.visual.pulses = {...pulses,mentions:pulses.mentions.filter(m => movedWords.has(m.word_id))};
  pulses.mentions = pulses.mentions.filter(m => !movedWords.has(m.word_id));
  const split = {op:'split',kind:'beat',id:b.id,value:[b,next]};
  const result = await edit(target,[split],apply);
  assert.deepEqual(result.files,[scene('U4-S4')]);
  onlyChanged(result.files);
  assert.equal(result.duration.delta_s,0);
  const parts = result.dependencies.after.filter(d => d.beat.startsWith('B047'));
  assert.deepEqual(parts.map(d => d.words.length),[5,12]);
  assert.equal(result.modes.ravi.clips,196);
  assert.equal(result.modes.mixed.clips,196);
  assert.deepEqual(readScene('U4-S4').beats.slice(-2).map(b => b.id),['B047','B047.1']);
  reset(result);
  const orphan = structuredClone(split);
  orphan.value[0].visual.pulses.mentions.push(orphan.value[1].visual.pulses.mentions[0]);
  await denied([orphan],/missing local mention/);
  const broken = structuredClone(split);
  broken.value[1].clips[0].sourceStart += 0.1;
  await denied([broken],/preserve every selected audio interval/);
  if (next.visual) next.visual.shot.at_s += 0.1;
  else next.timing.src[0] += 0.1;
  await denied([split],/preserve.*interval/);
  console.log('Two physical slices retain the shot and selected audio. Gaps rejected.');

  const voice = readScene('U1-S1').beats[0].clips[0];
  voice.id = 'bad-take';
  // Only test trim bounds here. A take-specific marker could fail earlier.
  delete voice.markers;
  voice.voices.ravi.sourceStart = 999;
  await denied([hold,{op:'insert',kind:'beat',to:'U1-S1',
    value:{id:'test-take',timing:{hold_s:7},clips:[voice]}}],/ravi.*bad-take.*trim/);
  await denied([hold,{...move,before:'B043'}],/different sibling/);
  await denied([hold,{...hold,seconds:-1}],/nonnegative/);
  await denied([hold,{...hold,id:'not-in-film'}],/unknown beat/);
  await denied([hold,{op:'remove',kind:'beat',id:'B048'}],/empty scene/);
  await denied([{op:'insert',kind:'scene',to:'U04',value:{$include:'../outside.json'}}],/unsafe include/);
  await denied([{op:'insert',kind:'beat',to:'U4-S3',value:still('B042')}],/duplicate/);
  console.log('Invalid secondary take, bad destination, negative hold, missing ID, empty scene, escaping path and duplicate ID rejected.');
} finally { fs.rmSync(base,{force:true,recursive:true}); }
