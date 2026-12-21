// Run from system/. Only the disposable copy is changed.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createLocator,locate} from '../tools/locate.mjs';

const root = fs.mkdtempSync(path.join(os.tmpdir(),'locate-'));
const file = path.join(root,'section-zero-b001-035.final.json');
const read = name => JSON.parse(fs.readFileSync(path.join(root,name),'utf8'));
const write = (name,v) => fs.writeFileSync(path.join(root,name),JSON.stringify(v));
try {
  const originals = new Map();
  fs.cpSync('scenes',root,{recursive:true,filter:(src,dest) => {
    if (fs.statSync(src).isDirectory()) return true;
    if (!src.endsWith('.json')) return false;
    originals.set(dest,fs.readFileSync(src,'utf8'));
    return true;
  }});
  const query = await createLocator(file);
  const a = query('1:13.642');
  assert.deepEqual(a,query(73.642));
  assert.equal(a.beat.local_s,5.5);
  assert.deepEqual(a.selectors,{unit:'U02',scene:'U2-S2',beat:'B014'});
  assert.equal(a.path,'section-zero/scenes/U2-S2.json');
  assert.equal(a.clip.id,'voice-14');
  assert.equal(a.word.word,'discover');
  assert.equal(a.word.onset_s,73.615);
  assert.equal(a.shot.rig,'ratios');
  assert.equal(a.shot.shared_path,'section-zero/stage/plan.json');
  const target = id => a.targets.find(t => t.id === id);
  assert.equal(target('u2-twice-token-b014').owner,'B014');
  assert.equal(target('comparison-galleon-print').kind,'shared');
  assert.equal(target('comparison-galleon-print').path,'section-zero/stage/measure-resources.json');
  assert.equal(target('rank-print-galleon'),undefined);
  const activeFiles = new Set();
  let point = 0;
  for(let i=0;i<49;i++) {
    const start = query(point), center = query((point+start.beat.end_s)/2);
    assert.equal(start.kind,'authored');
    assert.equal(start.beat.id,center.beat.id);
    assert.ok(center.targets.length && center.path);
    activeFiles.add(center.path);
    point = start.beat.end_s;
  }
  assert.equal(activeFiles.size,20);
  assert.equal(point,336.307255);
  for (const [t,id] of [[39.828,'U02'],[133.07415,'U03'],[243.02915,'U04'],[336.307255,'U05']]) {
    assert.notEqual(query(t-0.000001).unit.id,id);
    const q = query(t);
    assert.equal(q.unit.id,id);
    for (const row of [q.unit,q.scene,q.beat]) assert.equal(row.local_s,0);
  }
  assert.equal(query(336.307255).kind,'continuation');
  assert.equal(query(336.307255).beat.id,'B049');
  assert.equal(query(240.0523).music.length,2);
  assert.deepEqual(query(296.06).sounds.map(c => c.id).sort(),['sfx-shutter-b040','voice-b040']);
  assert.equal(query(296.915013).sounds.length,1);
  assert.equal(query(0).word,null);
  assert.equal(query(0.03).word.id,'B001.w01');
  assert.equal(query(2).word.id,'B001.w09');
  const ravi = JSON.parse(execFileSync(process.execPath,['tools/locate.mjs',file,'2','--voice','ravi']));
  assert.equal(ravi.word.id,'B001.w08');
  assert.equal(ravi.clip.asset,'ravi-b001');
  assert.throws(() => query('1:61'),/clock/);
  assert.throws(() => query(-1),/seconds/);
  assert.throws(() => query(1214.28869),/outside film/);
  assert.throws(() => query(1,'invalid'),/voice/);
  for (const [f,raw] of originals) assert.equal(fs.readFileSync(f,'utf8'),raw,f);

  // Change narration timing, and remove the voiced transition to require
  // a generated bridge. The lookup must follow both changes from source.
  const previous = query(302.843838);
  const scene = read(previous.path);
  scene[0].beats[0].clips[0].at += 0.2;
  write(previous.path,scene);
  const name = 'section-zero/unit-04.json';
  const unit = read(name);
  unit.scenes.pop();
  write(name,unit);
  const moved = await createLocator(file);
  assert.equal(moved(302.843838).word,null);
  const current = moved(303.043838);
  assert.equal(current.word.id,previous.word.id);
  assert.ok(Math.abs(current.word.onset_s-previous.word.onset_s-0.2)<1e-6);
  const bridge = moved(334);
  assert.equal(bridge.kind,'bridge');
  assert.equal(bridge.path,null);
  assert.equal(bridge.shot.to,'screen');
  assert.equal(moved(336.507255).beat.id,'B049');
  // A smaller production can keep its scenes in the unit file.
  unit.scenes = unit.scenes.flatMap(s => read(s.$include));
  write(name,unit);
  assert.equal((await locate(file,303.043838)).path,name);
  console.log('Read-only lookup, shared ancestry, local token, joins, overlapping score, both voices, moved word, bridge and inline scene passed.');
} finally { fs.rmSync(root,{recursive:true,force:true}); }
