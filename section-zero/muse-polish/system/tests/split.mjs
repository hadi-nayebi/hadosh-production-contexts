// From system/ run node tests/split.mjs. Only a disposable copy is edited.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {execFileSync} from 'node:child_process';
import {runInNewContext} from 'node:vm';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {splitPlan} from '../tools/split.mjs';
import {edit} from '../tools/edit.mjs';
import {stringify} from '../tools/canon.mjs';

const copy = fs.mkdtempSync(path.join(os.tmpdir(),'studio-split-'));
const manifest = path.join(copy,'section-zero-b001-035.final.json');
const sceneFile = 'section-zero/scenes/U4-S4.json';
const owner = path.join(copy,sceneFile);
const url = pathToFileURL(manifest).href, g = {window:{},URL,location:{href:url}};
const read = u => JSON.parse(fs.readFileSync(fileURLToPath(u),'utf8'));
const compile = () => g.window.MuseScene.resolveIncludes(read(url),url,read);
const near = (a,b) => assert.ok(Math.abs(a-b) < .0000011,a+' != '+b);
const find = (list,id) => list.find(row => row.id === id);

try {
  const files = [];
  fs.cpSync('scenes',copy,{recursive:true,filter:(file,dest) => {
    if (fs.statSync(file).isDirectory()) return true;
    if (!file.endsWith('.json')) return false;
    files.push(dest);
    return true;
  }});
  const original = new Map(files.map(file => [file,fs.readFileSync(file,'utf8')]));
  const changed = () => files.filter(file => original.get(file) !== fs.readFileSync(file,'utf8'));
  for (const js of ['player','audio']) runInNewContext(fs.readFileSync('compiler/v2/'+js+'.js','utf8'),g);
  const before = await compile();
  const plan = JSON.parse(execFileSync(process.execPath,[
    'tools/split.mjs',manifest,'B047','B047.1','1.49','1.77'
  ]));
  const [a,b] = plan[0].value;
  assert.equal(a.visual.shot.duration_s,1.92);
  assert.equal(b.visual.camera.track[0].at[0],'@B047.1');
  assert.deepEqual([a,b].map(part => part.clips[0].markers.length),[5,12]);
  assert.deepEqual([a,b].map(part => part.visual.pulses.mentions.length),[1,4]);
  const dry = await edit(manifest,plan);
  assert.deepEqual(changed(),[]);
  assert.equal(dry.duration.delta_s,1.77);
  assert.equal(dry.shifted[0].first,'B048');
  const saved = await edit(manifest,plan,{apply:true,expect:dry.revision});
  assert.deepEqual(saved.files,[sceneFile]);
  assert.deepEqual(changed(),[owner]);
  const expected = JSON.parse(original.get(owner)), [scene] = expected;
  assert.equal(expected.length,1);
  assert.equal(scene.id,'U4-S4');
  const old = scene.beats.pop();
  assert.equal(old.id,'B047');
  assert.deepEqual(a.clips[0].markers.concat(b.clips[0].markers),old.clips[0].markers);
  assert.deepEqual(a.visual.pulses.mentions.concat(b.visual.pulses.mentions),old.visual.pulses.mentions);
  for (const field of ['caption','narration'])
    assert.equal(a.written[field]+' '+b.written[field],old.written[field]);
  scene.beats.push(a,b);
  assert.equal(fs.readFileSync(owner,'utf8'),stringify(expected));

  const after = await compile(), initial = find(before.beats,old.id);
  const left = find(after.beats,a.id), right = find(after.beats,b.id);
  near(left.timing.src[0],initial.timing.src[0]);
  near(left.timing.src[1],right.timing.src[0]);
  near(right.timing.src[1],initial.timing.src[1]);
  for (const part of [left,right]) for (const word of part.words)
    near(part.start+word.onset_s,initial.start+find(initial.words,word.id).onset_s+(part === left ? 0 : 1.77));
  for (const id of ['B048','B049']) near(find(after.beats,id).start-find(before.beats,id).start,1.77);
  for (const mode of ['mixed','ravi']) {
    const audio = film => g.window.MuseAudio.applyVoiceMode(film,mode).spec.audio;
    const originalClip = find(audio(before),old.clips[0].id);
    const first = find(audio(after),a.clips[0].id), second = find(audio(after),b.clips[0].id);
    near(first.time[0],originalClip.time[0]);
    near(first.time[1]+1.77,second.time[0]);
    near(second.time[1],originalClip.time[1]+1.77);
    near(first.len,1.49);
    near(second.sourceStart,1.49);
    assert.equal(first.asset,second.asset);
  }
  // A different recording with an existing outgoing pause. Keeping the
  // default zero between pieces must leave the whole edit unchanged in length.
  const secondPlan = await splitPlan(manifest,'B044','B044.1',2.65);
  assert.deepEqual(secondPlan[0].value.map(part => part.timing.pause_after_s),[0,1.3]);
  assert.equal((await edit(manifest,secondPlan)).duration.delta_s,0);
  await assert.rejects(splitPlan(manifest,'B040','B040.1',1,0),/single narration clip/);
  await assert.rejects(splitPlan(manifest,'B048','B048.1',1,0),/stationary shot/);
  await assert.rejects(splitPlan(manifest,'B047','B047.2',1,0),/untrimmed recording/);
  await assert.rejects(splitPlan(manifest,'B042','B042.1',1,0),/local effects/);
  await assert.rejects(splitPlan(manifest,'B046','B046.1',99,0),/outside speech or picture/);
  assert.deepEqual(changed(),[owner]);
  console.log('B047 split at 1.49 s of audio and 1.92 s of picture. Only scene U4-S4 changed. Both voices, 17 markers, five mentions, 1.77 s pause and Unit 5 join passed.');
} finally { fs.rmSync(copy,{recursive:true,force:true}); }
