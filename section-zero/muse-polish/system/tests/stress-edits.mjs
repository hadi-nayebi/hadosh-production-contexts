// Run from system/ with node tests/stress-edits.mjs [system-directory] [--details].
// All edits are temporary. Removing a last child also removes its empty scene.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {runInThisContext} from 'node:vm';

const root = resolve(process.argv.slice(2).find(x=>!x.startsWith('--')) || '.');
const uri = pathToFileURL(root+'/scenes/section-zero-b001-035.final.json');
globalThis.window = {};
globalThis.location = {href:uri.href};
for (const script of ['player','audio'])
  runInThisContext(readFileSync(root+'/compiler/v2/'+script+'.js','utf8'));
const {MuseScene, MuseAudio} = window;
const cache = new Map();
const load = u => {
  if (!cache.has(u)) cache.set(u,readFileSync(fileURLToPath(u),'utf8'));
  return JSON.parse(cache.get(u));
};
const entry = load(uri.href);
const mounts = entry.composition.units;
for(const m of mounts) {
  const mounted = ref => load(new URL(ref.$include,uri).href);
  if (m.source.$include) m.source = mounted(m.source);
  m.source.scenes = m.source.scenes.flatMap(s=>s.$include ? mounted(s) : [s]);
  assert.ok(m.source.scenes.every(s=>s.id && Array.isArray(s.beats)), 'missing mounted scene');
}
const units = rows => rows.map(m=>m.source);
const scenes = rows => units(rows).flatMap(u=>u.scenes);
const beats = rows => scenes(rows).flatMap(s=>s.beats);
const swap = (a,i,b,j) => { [a[i],b[j]]=[b[j],a[i]]; };
const add = (o,k) => { o[k]=(o[k]||0)+0.5; };
const compile = doc => MuseScene.resolveIncludes(doc,uri.href,load);
const baseline = await compile(load(uri.href));
const oldIds = baseline.beats.map(b=>b.id);
const rest = oldIds.slice(beats(mounts).length);
const near = (a,b,label) => assert.ok(Math.abs(a-b)<1.1e-6,label+' '+a+' vs '+b);
const plans = [];
const test = (kind,id,edit) => plans.push({kind,id,edit});
function locationOf(item,d) {
  const row = item==='beat' ? scenes(d) : units(d);
  return row.flatMap((x,u)=> (item==='beat'?x.beats:x.scenes).map((o,i)=>({id:o.id,u,i})));
}
function erase(d) {
  for(const u of units(d)) u.scenes=u.scenes.filter(s=>s.beats.length);
}
for (const {id,u,i} of locationOf('beat',mounts))
  test('delete beat',id,d=>{scenes(d)[u].beats.splice(i,1);erase(d);});
for (const {id,u,i} of locationOf('scene',mounts))
  test('delete scene',id,d=>units(d)[u].scenes.splice(i,1));
for (const type of ['beat','scene']) {
  const all = locationOf(type,mounts);
  const list = (d,pos)=>type==='beat'?scenes(d)[pos.u].beats:units(d)[pos.u].scenes;
  all.slice(1).forEach((r,i)=>{
    const l=all[i];
    test('swap '+type,l.id+'/'+r.id,d=>swap(list(d,l),l.i,list(d,r),r.i));
  });
}
mounts.forEach(({source:s},i)=>{
  test('delete unit',s.unit.id,d=>d.splice(i,1));
  for(let j=i+1;j<mounts.length;j++)
    test('swap unit',s.unit.id+'/'+mounts[j].source.unit.id,d=>swap(d,i,d,j));
  // Every scene and every beat crosses a unit boundary once. Move forward
  // to the next unit, or back to the preceding unit at the end of the prefix.
  const target = i===mounts.length-1 ? i-1 : i+1;
  s.scenes.forEach((sc,j)=>{
    test('move scene',sc.id+'->'+mounts[target].source.unit.id,d=>{
      const list=units(d)[target].scenes;
      list.splice(target>i?0:list.length,0,units(d)[i].scenes.splice(j,1)[0]);
    });
    sc.beats.forEach((b,k)=>test('move beat',b.id+'->'+mounts[target].source.unit.id,d=>{
      const list=units(d)[target].scenes.at(target>i?0:-1).beats;
      list.splice(target>i?0:list.length,0,units(d)[i].scenes[j].beats.splice(k,1)[0]);erase(d);
    }));
  });
});
beats(mounts).forEach((b,i)=>test('hold beat',b.id,d=>add(beats(d)[i].timing,'pause_after_s')));
scenes(mounts).forEach((s,i)=>test('hold scene',s.id,d=>add(scenes(d)[i],'hold_after_s')));
mounts.forEach((m,i)=>test('hold unit',m.source.unit.id,d=>add(d[i],'hold_after_s')));

function verify(film,order,holdAt) {
  const authored=film.beats.filter(b=>!b.bridge).map(b=>b.id);
  assert.ok(authored.length===order.length && authored.every((x,i)=>x===order[i]),'unexpected beat order');
  let current=0;
  for (const [i,b] of film.beats.entries()) {
    assert.equal(b.start,current,'disconnected beat '+b.id);
    assert.ok(b.end>b.start && Number.isFinite(b.end),'invalid beat '+b.id);
    if (holdAt>=0) near(b.start,baseline.beats[i].start+(i>holdAt?0.5:0),'pause drift at '+b.id);
    current=b.end;
  }
  assert.equal(current,film.duration);
  if(holdAt>=0) near(current,baseline.duration+.5,'pause total');
  const music=MuseAudio.musicSegments(film.music,film.duration);
  near(music[0].t0,0,'score start');
  for(let i=1;i<music.length;i++)
    assert.ok(music[i-1].t1>=music[i].t0 && music[i].t1>music[i].t0,'score gap at '+i);
  for(const mode of ['mixed','ravi']){
    const mix=MuseAudio.applyVoiceMode(film,mode);
    assert.equal(mix.silent.length,0,'missing narration in '+mode);
    for(const c of mix.spec.audio) assert.ok(film.assets[c.asset]&&c.time[1]>c.time[0], 'bad clip '+c.id);
  }
  for (const l of film._layers) assert.ok(Number.isFinite(l.S)&&l.dur>0,'invalid layer duration');
}
verify(baseline,oldIds,-1);
// The known collision is an editorial boundary. A 40 ms local hold after
// B047 repairs only that proposed swap, leaving the approved film unchanged.
const repair = async () => {
  const proposed = structuredClone(entry), list = proposed.composition.units;
  plans.find(t=>t.kind==='swap beat' && t.id==='B046/B047').edit(list);
  const tm = beats(list).find(b=>b.id==='B047').timing;
  tm.pause_after_s = (tm.pause_after_s||0)+.04;
  const order = beats(list).map(b=>b.id).concat(rest);
  const film = await compile(proposed);
  verify(film,order,-1);
  near(film.duration,baseline.duration+.04,'repaired swap');
};
const rows=[];
for(const t of plans){
  const doc=structuredClone(entry),d=doc.composition.units;
  t.edit(d);
  const ids=beats(d).map(b=>b.id).concat(rest);
  const target=t.kind==='hold beat'?t.id:t.kind==='hold scene'?baseline.scenes.find(s=>s.id===t.id).beats[1]:
              t.kind==='hold unit'?baseline.units.find(u=>u.id===t.id).beats[1]:null;
  let film, result='accepted', reason='';
  try {
    film=await compile(doc);
    verify(film,ids,target?oldIds.indexOf(target):-1);
  } catch(e) {
    result=film?'invalid':'rejected';
    reason=e.message.split('\n')[0];
  }
  const row={kind:t.kind,id:t.id,result,reason,bridges:film?.beats.filter(b=>b.bridge).length};
  rows.push(row);
  if(result!=='accepted'||process.argv.includes('--details'))console.log(JSON.stringify(row));
}
const reasons = new Map();
for (const r of rows) if (r.result!=='accepted') reasons.set(r.reason,(reasons.get(r.reason)||0)+1);
for (const [reason,n] of reasons) console.log(n+' × '+reason);
const rollup={};
for(const r of rows) {
  const summary=rollup[r.kind]??={accepted:0,rejected:0,invalid:0,withBridges:0};
  summary[r.result]++;
  if(r.bridges)summary.withBridges++;
}
console.table(rollup);
console.log(rows.length+' edits. '+rows.filter(r=>r.result==='accepted').length+' accepted.');
for (const r of rows) {
  if (r.kind==='swap beat' && r.id==='B046/B047') {
    assert.equal(r.result,'rejected','speech guard missed B047 overlap');
    assert.match(r.reason,/B047.+B046.+overlap/);
    await repair();
    console.log('The same swap passed with a local 40 ms hold after B047.');
  } else assert.equal(r.result,'accepted',r.kind+' '+r.id+' '+r.reason);
}
