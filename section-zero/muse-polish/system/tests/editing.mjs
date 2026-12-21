// Real-film edits in memory only. Run at system/ with node tests/editing.mjs [reference-system].
import {readFileSync} from 'node:fs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';

const plain = v => JSON.parse(JSON.stringify(v));
const near = (a,b) => assert.ok(Math.abs(a-b) < 0.0000011, a + ' != ' + b);
const find = (rows,id) => { const row = rows.find(r => r.id === id); assert.ok(row,id); return row; };
const beat = (film,id) => find(film.beats,id);
const editBeat = (doc,id,fn) => {
  if (!doc.unit?.id) return;
  for (const s of doc.scenes) {
    const b = s.beats.find(x => x.id === id);
    if (b) fn(b,s);
  }
};
function reader(base) {
  const url = pathToFileURL(base + '/scenes/section-zero-b001-035.final.json').href;
  const g = {window:{}, URL, location:{href:url}};
  for (const f of ['player','audio'])
    runInNewContext(readFileSync(base + '/compiler/v2/' + f + '.js','utf8'),g);
  const read = async change => {
    const file = u => JSON.parse(readFileSync(fileURLToPath(u)));
    const load = u => {
      const doc = file(u);
      // Let the production loader read the untouched film. For disposable edits
      // open each mounted scene in the unit's declared order before mutation.
      if (change && doc.unit?.id) {
        doc.scenes = doc.scenes.flatMap(s=>s.$include ? file(new URL(s.$include,url)) : [s]);
      }
      if (change) change(doc,u);
      return doc;
    };
    const film = await g.window.MuseScene.resolveIncludes(load(url),url,load);
    for (let i=1; i<film.beats.length; ++i) assert.equal(film.beats[i-1].end,film.beats[i].start);
    assert.equal(film.duration,film.beats.at(-1).end);
    const seg = g.window.MuseAudio.musicSegments(film.music,film.duration);
    near(seg[0].t0,0);
    for (let i=1; i<seg.length; ++i) assert.ok(seg[i-1].t1 >= seg[i].t0,'music gap at '+i);
    return film;
  };
  return {read,...g.window};
}

const {read,MuseAudio,MuseScene} = reader('.');
const baseline = await read();
if (process.argv[2]) {
  const original = await reader(process.argv[2]).read();
  // Compare all editorial fields, including every pre-existing word marker.
  // The migration adds only the 21 previously absent word tables in this comparison.
  const addedWords = new Set(['B009','B011','B016','B018','B019','B023','B026','B027','B028','B031',
    'B033','B034','B035.1','B036','B040','B043','B044','B045','B046','B047','B048']);
  const rows = plain(baseline.beats);
  let additions = 0;
  for (const b of rows) if (addedWords.has(b.id)) {
    assert.equal(beat(original,b.id).words,undefined);
    assert.deepEqual(b.words.map(w=>w.word),b.written.narration.split(/\s+/));
    additions += b.words.length;
    delete b.words;
  }
  assert.equal(additions,383);
  assert.deepEqual(rows,plain(original.beats));
  for (const k of ['duration','audio','assets','signals','tracks','spaces','_layers','cameras','warps'])
    if (k in original) assert.deepEqual(plain(baseline[k]),plain(original[k]),k);
  // Muse moved four object definitions to objects/_index.json in 42fbe55.
  // Compare every active asset and state against either layout.
  const art = f => plain(Object.fromEntries(Object.entries(f.objects).filter(([id])=>!id.startsWith('_'))
    .map(([id,o])=>[id,[o.asset,o.default_state,o.states,o.baked_into]])));
  assert.deepEqual(art(baseline),art(original));
  if (original.objects['u3-runabout'].level==='film') assert.deepEqual(plain(baseline.objects),plain(original.objects));
  assert.deepEqual(plain(baseline.sequence._beats),plain(original.sequence._beats));
  for (const k of ['units','scenes']) {
    const spans = f => plain(f[k].map(({id,start,end,beats})=>[id,start,end,beats]));
    assert.deepEqual(spans(baseline),spans(original));
  }
  // Two unreachable zeroes followed a later zero on the original fade.
  const dot = root => find(find(root.children,'b036-world').prims,'origin-dot-lifted');
  const old = dot(original.root).tracks.opacity, fixed = dot(baseline.root).tracks.opacity;
  for (let i=0;i<400000;i++) assert.equal(MuseScene.sample(old,i/1000),MuseScene.sample(fixed,i/1000));
  old.splice(4,2);
  assert.deepEqual(plain(original.root),plain(baseline.root));
  assert.deepEqual(plain(original.music.gainKeys),plain(baseline.music.gainKeys));
  const score = f => plain(MuseAudio.musicSegments(f.music,f.duration));
  assert.deepEqual(score(baseline),score(original));
  console.log('Reference timing, picture, audio, assets and score matched.');
}
const travel = f => f.beats.filter(b=>b.bridge).reduce((n,b)=>n + b.end-b.start,0);
const end4 = f => find(f.units,'U05').start;
near(end4(baseline),336.307255);
const hold = await read(d => { if(d.composition)d.composition.units[0].hold_after_s=2; });
for (const b of baseline.beats) near(beat(hold,b.id).start,b.start+(b.unit==='U01'?0:2));
near(hold.music.edits[1].at,baseline.music.edits[1].at);
near(hold.music.edits[2].at,baseline.music.edits[2].at+2);
for (let i=0;i<4;i++) {
  const removed = await read(d => { if(d.composition)d.composition.units.splice(i,1); });
  near(end4(removed)-travel(removed),end4(baseline)-baseline.units[i].end+baseline.units[i].start);
  assert.ok(!removed.units.some(u=>u.id===baseline.units[i].id));
}
const reordered = await read(d=>{ if(d.composition) {
  const list=d.composition.units; [list[1],list[0]]=[list[0],list[1]];
}});
near(end4(reordered)-travel(reordered),end4(baseline));
assert.equal(reordered.units[0].id,'U02');
const extra = await read(d=>{ if(d.composition) d.composition.units.splice(1,0,{source:{
  unit:{id:'new'},scenes:[{id:'still',beats:[{id:'hold',timing:{src:[5,5],dur_s:0.5}}]}]
}}); });
near(end4(extra),end4(baseline)+0.5);
const remove = await read(d=>editBeat(d,'B007',(b,s)=>s.beats.splice(s.beats.indexOf(b),1)));
assert.ok(!JSON.stringify(remove.root).includes('pulse-words-b007'));
assert.ok(!remove.audio.some(c=>c.beat==='B007'));
const swap = await read(d=>editBeat(d,'B043',(_,s)=>{ const a=s.beats; [a[1],a[2]]=[a[2],a[1]]; }));
const layer = swap._layers.find(l=>l.scene==='U4-S3');
const glow = find(layer.nodes,'u4-s3-join-glow');
near(MuseScene.sample(glow.tracks.opacity,beat(swap,'B044').start-layer.S),0.18);
const moving = await read(d=>{
  if (d.unit?.id !== 'U04') return;
  const from = find(d.scenes,'U4-S3').beats, to = find(d.scenes,'U4-S4').beats;
  const b = find(from,'B045');
  from.splice(from.indexOf(b),1);
  to.unshift(b);
});
assert.equal(beat(moving,'B045').scene_id,'U4-S4');
assert.deepEqual(plain(moving.audio),plain(baseline.audio));
const moved = await read(d=>editBeat(d,'B042',b=>find(b.clips,'voice-b042').at+=.2));
for (const id of ['pulse-houseboat-b042','pulse-cutter-b042'])
  near(moved.signals[id].at-baseline.signals[id].at,.2);
near(beat(moved,'B043').start-beat(baseline,'B043').start,.2);
const label = await read(d=>editBeat(d,'B014',b=>find(b.visual.nodes,'u2-twice-token-b014').box[0]+=40));
assert.deepEqual(plain(label.audio),plain(baseline.audio));
assert.deepEqual(plain(label._layers.filter(x=>x.beat!=='B014')),plain(baseline._layers.filter(x=>x.beat!=='B014')));
const glowX = (f,id) => find(f._layers.find(l=>l.beat==='B014').nodes,id).box[0];
for (const id of ['u2-twice-token-b014','u2-twice-pulse-b014'])
  near(glowX(label,id)-glowX(baseline,id),40);
await assert.rejects(read(d=>editBeat(d,'B014',b=>b.visual.nodes[0].relative_to='missing')),/invalid local box anchor/);
const freeze = await read(d=>editBeat(d,'B043',(b,s)=>s.beats.splice(s.beats.indexOf(b)+1,0,
  {id:'B043.1',timing:{hold_s:1}})));
const still = beat(freeze,'B043.1');
near(still.start,beat(baseline,'B043').end);
near(still.end,still.start+1);
const lastFrame = beat(baseline,'B043').timing.src[1]-1e-6;
for (const dt of [0,.5,.999999]) {
  const t = MuseScene.contentTime(freeze.sequence._beats,still.start+dt);
  assert.ok(Number.isFinite(t));
  near(t,lastFrame);
}
for (const b of baseline.beats) {
  const dt = b.start>=still.start ? 1 : 0, changed=beat(freeze,b.id);
  near(changed.start,b.start+dt); near(changed.end,b.end+dt);
}
console.log('B043.1 holds the last visible shot. The B014 pulse follows its token by 40 px.');
const split = async pause=>read(d=>editBeat(d,'B047',(b,s)=>{
  // Source PCM at 1.49 s corresponds to 1.92 s on the picture clock.
  const a=b.clips[0], c=structuredClone(a), shot=b.visual.shot;
  b.timing={pause_after_s:pause};
  b.visual.shot={...shot,duration_s:1.92};
  a.len=1.49; a.voices.ravi={asset:a.asset,len:a.len};
  c.id+='-part2'; c.sourceStart=1.49; c.at=-1.41;
  // Both slices keep the same source speech origin. Keep each marker once.
  const moveAt = a.markers.findIndex(m=>a.at+m.offset_s>=1.92);
  assert.equal(moveAt,5);
  c.markers = a.markers.splice(moveAt);
  const written = {};
  for (const k of ['narration','caption']) {
    const words = b.written[k].split(/\s+/);
    written[k] = words.splice(moveAt).join(' ');
    b.written[k] = words.join(' ');
  }
  const movedIds = new Set(c.markers.map(w=>w.id));
  const pulses = b.visual.pulses;
  const visual = {pulses:{...pulses,mentions:pulses.mentions.filter(m=>movedIds.has(m.word_id))}};
  pulses.mentions = pulses.mentions.filter(m=>!movedIds.has(m.word_id));
  visual.shot = {...shot,at_s:shot.at_s+1.92,duration_s:shot.duration_s-1.92};
  s.beats.push({id:'B047.1',timing:{},written,visual,clips:[c]});
}));
const halves=await split(0);
for (const mode of ['mixed','ravi']) {
  const clip=(f,id)=>find(MuseAudio.applyVoiceMode(f,mode).spec.audio,id);
  const a=clip(halves,'voice-b047'), b=clip(halves,'voice-b047-part2'), src=clip(baseline,'voice-b047');
  near(a.time[0],src.time[0]); near(a.time[1],b.time[0]); near(b.time[1],src.time[1]);
  near(a.time[1]-a.time[0],b.sourceStart);
}
near(beat(halves,'B048').start,beat(baseline,'B048').start);
const paused = await split(1.77);
near(beat(paused,'B048').start,beat(baseline,'B048').start+1.77);
for (const [f,delay] of [[halves,0],[paused,1.77]]) {
  const before = beat(baseline,'B047'), parts = ['B047','B047.1'].map(id=>beat(f,id));
  for (const part of parts) {
    assert.equal(part.words.map(w=>w.word).join(' '),part.written.narration);
    for (const m of part.visual.pulses.mentions) assert.ok(part.words.some(w=>w.id===m.word_id));
  }
  const after = parts.flatMap(b=>b.words.map(w=>[w.id,b.start+w.onset_s]));
  assert.equal(after.length,before.words.length);
  before.words.forEach((w,i)=>{
    assert.equal(after[i][0],w.id);
    near(after[i][1],before.start+w.onset_s+(i<5?0:delay));
  });
}
await assert.rejects(read(d=>editBeat(d,'B047',b=>b.clips[0].len=1.49)),/length per take/);
await assert.rejects(read(d=>editBeat(d,'B042',b=>b.signals['pulse-houseboat-b042'].at.word_id='missing')),/invalid word/);
console.log('Continuity, membership, joins, word cues, trims and both modes passed.');
const divided = await read(d=>{
  if (d.unit?.id !== 'U01') return;
  const original = find(d.scenes,'U1-S1');
  d.scenes.splice(d.scenes.indexOf(original)+1,0,{id:'part2',beats:original.beats.splice(2)});
});
assert.equal(beat(divided,'B003').scene_id,'part2');
assert.deepEqual(plain(divided.audio),plain(baseline.audio));
const shiftedScene = await read(d=>{
  if (d.unit?.id==='U03') d.scenes.splice(3,0,d.scenes.splice(1,1)[0]);
});
assert.equal(find(shiftedScene.scenes,'U3-S1').end,find(shiftedScene.scenes,'U3-S4').start);
near(end4(shiftedScene),end4(baseline));
const added = await read(d=>editBeat(d,'B003',(b,s)=>{
  s.beats.splice(2,0,{id:'B002a',visual:{shot:{...b.visual.shot,duration_s:.5}},timing:{}});
}));
near(beat(added,'B003').start,beat(baseline,'B003').start+.5);
near(end4(added),end4(baseline)+.5);
const swapAsset = await read(d=>{
  if(Array.isArray(d) && d[0]?.assets?.['u02-twice-token']) { const a=d[0].assets; a['local-example']=structuredClone(a['u02-twice-token']); }
  editBeat(d,'B014',b=>find(b.visual.nodes,'u2-twice-token-b014').asset='local-example');
});
assert.deepEqual(plain(swapAsset.assets['u02-twice-token']),plain(baseline.assets['u02-twice-token']));
assert.equal(find(beat(swapAsset,'B014').visual.nodes,'u2-twice-token-b014').asset,'local-example');
console.log('Scene split and reorder, beat insertion and isolated asset substitution passed.');

// One local camera edit must change projected geometry during the move only.
// Exercise the same look-at projection used to draw 3D planes and labels.
let keyTime;
const cameraEdit = await read((d,url) => {
  if (!url.endsWith('/camera/lower-eye.json')) return;
  const key = d[0].keys[8];
  keyTime = d[0].origin_s + key[0];
  key[1][0] += .025;
});
assert.ok(Number.isFinite(keyTime));
for (const k of ['audio','music','sequence','_layers','beats']) assert.deepEqual(plain(cameraEdit[k]),plain(baseline[k]));
const project = f => {
  const space = new MuseScene._space3d.Space3D({track:v=>v},'space',{camera:f.spaces.b036.camera});
  return t => plain(space.project(space.camera(t,f.size), [0,0,0]));
};
const oldProjection = project(baseline), newProjection = project(cameraEdit);
const [inPoint,outPoint] = beat(baseline,'B036').timing.src;
assert.ok(keyTime>inPoint && keyTime<outPoint);
assert.notDeepEqual(oldProjection(keyTime),newProjection(keyTime));
for (const t of [inPoint,outPoint,282.020484,295.487088,320.957463,323.25,324.996588])
  assert.deepEqual(oldProjection(t),newProjection(t));
console.log('A local eye key changed 3D projection only inside the move. Both endpoints and later views matched.');
