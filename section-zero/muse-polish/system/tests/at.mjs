// A time request must have a visible target, a local interval and no spill.
import {at} from '../tools/at.mjs';
import {edit} from '../tools/edit.mjs';
import {createLocator} from '../tools/locate.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const root = fs.mkdtempSync(path.join(os.tmpdir(),'moment-'));
const film = path.join(root,'section-zero-b001-035.final.json');
const file = 'section-zero/scenes/U2-S2.json';
const id = 'comparison-galleon-print';
const token = 'u2-twice-token-b014';
try {
  fs.cpSync('scenes',root,{recursive:true,filter:p=>!p.split(path.sep).includes('assets')});
  const before = await createLocator(film);
  const plan = await at(film,'1:09.392',.8,id,{x:40});
  const b = plan[0].value;
  assert.equal(b.id,'B014');
  assert.deepEqual(b.visual.adjust[id].x,[[.85,0],[.95,40],[1.55,40],[1.65,0]]);
  const preview = await edit(film,plan);
  assert.deepEqual(preview.files,[file]);
  assert.equal(preview.duration.delta_s,0);
  await edit(film,plan,{apply:true,expect:preview.revision});
  const after = await createLocator(film);
  for (const t of [0,68.891,69.392,69.893,76.3,336.32]) {
    const a=before(t), r=after(t);
    for (const k of ['beat','scene','unit','clip','word','music','sounds','shot'])
      assert.deepEqual(r[k],a[k]);
  }
  await assert.rejects(at(film,69.392,.8,'rank-print-galleon',{x:20}),/inactive or ambiguous/);
  await assert.rejects(at(film,69.392,.8,id,{x:20}),/conflicting/);
  await assert.rejects(at(film,69.392,4,id,{x:20}),/boundary/);
  await assert.rejects(at(film,336.4,.2,id,{x:20}),/Continuation/);
  const glow = await at(film,71.855,.5,token,{x:40});
  const adj = glow[0].value.visual.adjust;
  assert.ok(adj[token].x);
  assert.equal(adj['u2-twice-pulse-b014'],undefined); // attached at runtime
  const result=await edit(film,glow,{apply:true});
  assert.deepEqual(result.files,[file]);
  assert.equal(result.duration.delta_s,0);
  const again=await at(film,73.642,.5,id,{x:-12});
  assert.equal(again[0].value.visual.adjust[id].x.length,8);
  await edit(film,again);
  const hide = await at(film,73.642,.5,id,{opacity:0});
  await edit(film,hide,{apply:true});
  const hidden=await createLocator(film);
  assert.ok(!hidden(73.642).targets.some(n=>n.id===id));
  assert.ok(hidden(73.142).targets.some(n=>n.id===id));
  await assert.rejects(at(film,73.642,.2,id,{angle:30}),/inactive or ambiguous/);
  console.log('Target, locality, conflicts, safe repeats, linked glow and unchanged sound passed.');
} finally {
  fs.rmSync(root,{recursive:true,force:true});
}
