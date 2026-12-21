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
  if (Array.isArray(doc)) for (const s of doc) {
    const b = s.beats?.find(x => x.id === id);
    if (b) fn(b,s);
  }
};
function reader(base) {
  const url = pathToFileURL(base + '/scenes/section-zero-b001-035.final.json').href;
  const g = {window:{}, URL, location:{href:url}};
  for (const f of ['player','audio'])
    runInNewContext(readFileSync(base + '/compiler/v2/' + f + '.js','utf8'),g);
  const read = async (change = () => {}) => {
    const load = u => { const doc = JSON.parse(readFileSync(fileURLToPath(u))); change(doc,u); return doc; };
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
  for (const k of ['beats','duration','audio','assets','signals','tracks','objects','spaces','_layers','cameras','warps'])
    if (k in original) assert.deepEqual(plain(baseline[k]),plain(original[k]),k);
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
const end4 = f => find(f.units,'U05').start;
near(end4(baseline),336.307255);
const hold = await read(d => { if(d.composition)d.composition.units[0].hold_after_s=2; });
for (const b of baseline.beats) near(beat(hold,b.id).start,b.start+(b.unit==='U01'?0:2));
near(hold.music.edits[1].at,baseline.music.edits[1].at);
near(hold.music.edits[2].at,baseline.music.edits[2].at+2);
for (let i=0;i<4;i++) {
  const removed = await read(d => { if(d.composition)d.composition.units.splice(i,1); });
  near(end4(removed),end4(baseline)-baseline.units[i].end+baseline.units[i].start);
  assert.ok(!removed.units.some(u=>u.id===baseline.units[i].id));
}
const reordered = await read(d=>{ if(d.composition) {
  const list=d.composition.units; [list[1],list[0]]=[list[0],list[1]];
}});
near(end4(reordered),end4(baseline));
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
  editBeat(d,'B045',(b,s)=>s.beats.pop());
  editBeat(d,'B046',(_,s)=>{
    const block=JSON.parse(readFileSync('scenes/section-zero/scenes/U4-S3.json'))[0];
    s.beats.unshift(find(block.beats,'B045'));
  });
});
assert.equal(beat(moving,'B045').scene_id,'U4-S4');
assert.deepEqual(plain(moving.audio),plain(baseline.audio));
const moved = await read(d=>editBeat(d,'B042',b=>find(b.clips,'voice-b042').at+=.2));
for (const id of ['pulse-houseboat-b042','pulse-cutter-b042'])
  near(moved.signals[id].at-baseline.signals[id].at,.2);
near(beat(moved,'B043').start-beat(baseline,'B043').start,.2);
const label = await read(d=>editBeat(d,'B014',b=>find(b.visual.nodes,'u2-twice-token-b014').box[0]+=60));
assert.deepEqual(plain(label.audio),plain(baseline.audio));
assert.deepEqual(plain(label._layers.filter(x=>x.beat!=='B014')),plain(baseline._layers.filter(x=>x.beat!=='B014')));
const split = async pause=>read(d=>editBeat(d,'B047',(b,s)=>{
  // Source PCM at 1.49 s corresponds to 1.92 s on the picture clock.
  const a=b.clips[0], c=structuredClone(a), [start,end]=b.timing.src;
  b.timing={src:[start,start+1.92],pause_after_s:pause};
  a.len=1.49; a.voices.ravi={asset:a.asset,len:a.len};
  c.id+='-part2'; c.sourceStart=1.49; c.at=-1.41;
  s.beats.push({id:'B047b',timing:{src:[start+1.92,end]},clips:[c]});
}));
const halves=await split(0);
for (const mode of ['mixed','ravi']) {
  const clip=(f,id)=>find(MuseAudio.applyVoiceMode(f,mode).spec.audio,id);
  const a=clip(halves,'voice-b047'), b=clip(halves,'voice-b047-part2'), src=clip(baseline,'voice-b047');
  near(a.time[0],src.time[0]); near(a.time[1],b.time[0]); near(b.time[1],src.time[1]);
  near(a.time[1]-a.time[0],b.sourceStart);
}
near(beat(halves,'B048').start,beat(baseline,'B048').start);
near(beat(await split(1.77),'B048').start,beat(baseline,'B048').start+1.77);
await assert.rejects(read(d=>editBeat(d,'B047',b=>b.clips[0].len=1.49)),/length per take/);
await assert.rejects(read(d=>editBeat(d,'B042',b=>b.signals['pulse-houseboat-b042'].at.word_id='missing')),/invalid word/);
console.log('Continuity, membership, joins, word cues, trims and both modes passed.');
const divided = await read(d=>{
  if (d.unit?.id==='U01') {
    const original = JSON.parse(readFileSync('scenes/section-zero/scenes/U1-S1.json'))[0];
    d.scenes.splice(1,0,{id:'part2',beats:original.beats.slice(2)});
  }
  editBeat(d,'B001',(_,scene)=>scene.beats.splice(2));
});
assert.equal(beat(divided,'B003').scene_id,'part2');
assert.deepEqual(plain(divided.audio),plain(baseline.audio));
const shiftedScene = await read(d=>{
  if (d.unit?.id==='U03') d.scenes.splice(3,0,d.scenes.splice(1,1)[0]);
});
assert.equal(find(shiftedScene.scenes,'U3-S1').end,find(shiftedScene.scenes,'U3-S4').start);
near(end4(shiftedScene),end4(baseline));
const added = await read(d=>editBeat(d,'B003',(b,s)=>{
  s.beats.splice(2,0,{id:'B002a',timing:{src:[b.timing.src[0],b.timing.src[0]],dur_s:0.5}});
}));
near(beat(added,'B003').start,beat(baseline,'B003').start+.5);
near(end4(added),end4(baseline)+.5);
const swapAsset = await read(d=>{
  if(d.unit?.id==='U02')d.assets['local-example']=structuredClone(d.assets['u02-twice-token']);
  editBeat(d,'B014',b=>find(b.visual.nodes,'u2-twice-token-b014').asset='local-example');
});
assert.deepEqual(plain(swapAsset.assets['u02-twice-token']),plain(baseline.assets['u02-twice-token']));
assert.equal(find(beat(swapAsset,'B014').visual.nodes,'u2-twice-token-b014').asset,'local-example');
console.log('Scene split and reorder, beat insertion and isolated asset substitution passed.');
