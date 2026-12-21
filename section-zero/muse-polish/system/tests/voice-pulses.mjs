// Run from system/ with node tests/voice-pulses.mjs. All edits stay in memory.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {runInNewContext} from 'node:vm';

const entry = pathToFileURL('scenes/section-zero-b001-035.final.json').href;
const g = {window:{}, URL, location:{href:entry}};
for (const file of ['player','audio'])
  runInNewContext(readFileSync('compiler/v2/'+file+'.js','utf8'),g);
const {MuseScene, MuseAudio} = g.window;
const read = url => JSON.parse(readFileSync(fileURLToPath(url),'utf8'));
const compile = spec => MuseScene.resolveIncludes(spec,entry,read);
let authored;
const film = await MuseScene.resolveIncludes(read(entry),entry,url=>{
  const data = read(url);
  const scenes = data.unit ? data.scenes : Array.isArray(data) ? data : [];
  for (const sc of scenes) {
    const b = sc?.beats?.find(b=>b.id==='B009');
    if (b) authored = structuredClone(b);
  }
  return data;
});
assert.ok(authored,'B009 must be mounted in the authored cut');
for (const mode of ['mixed','ravi']) assert.deepEqual(MuseScene.voiceSignals(film,mode),film.signals);
const beat = film.beats.find(b=>b.id==='B009');
const {voice_modes, assets} = film;
const first = {beat:'B009',word_id:'B009.w06'};
const pair = [first,{beat:'B009',word_id:'B009.w07',offset_s:0.03}];
// Keep the inherited stage origin. The test signal is never added to the authored film.
function example(delay=0) {
  const clip = structuredClone(authored.clips.find(c=>c.id==='voice-09'));
  clip.at += delay;
  const signals = {one:{type:'pulse',at:first}, both:{type:'pulse',at:pair,attack:0.1}};
  const b = {id:'B009',timing:{src:beat.timing.src},clips:[clip],signals};
  const source = {unit:{id:'unit'},scenes:[{id:'scene',beats:[b]}]};
  return {
    sequence:{model:'beat-compartments/1'}, voice_modes:structuredClone(voice_modes),
    assets:{'voice-09':assets['voice-09'],'ravi-b009':assets['ravi-b009']},
    composition:{version:1,units:[{source}]}
  };
}
const near = (a,b)=>assert.ok(Math.abs(a-b)<1.1e-6, a+' != '+b);
const stages = {mixed:[2.68,2.8],ravi:[2.1,2.28]};
for (const delay of [0,0.125]) {
  const spec = await compile(example(delay));
  const original = JSON.stringify(spec);
  const sourceStart = beat.timing.src[0];
  for (const mode of ['ravi','mixed','ravi','unknown']) {
    const chosen = MuseAudio.applyVoiceMode(spec,mode);
    const take = chosen.spec.audio[0], [one,number] = stages[chosen.mode];
    const pulse = MuseScene.voiceSignals(spec,mode);
    assert.equal(spec.beats[0].words[5].word,'One');
    near(pulse.one.at + 0.08 - sourceStart, take.time[0] + one - take.sourceStart);
    near(pulse.both.at[0] + 0.1 - sourceStart, (mode==='ravi' ? 1.7237 : 2.3137) + delay);
    near(pulse.both.at[1] + 0.1 - 0.03 - sourceStart, take.time[0] + number - take.sourceStart);
  }
  assert.equal(JSON.stringify(spec),original);
}
const late = example();
// “One” is still visible in the main reading but a 2 s lead puts the alternate before the shot.
late.composition.units[0].source.scenes[0].beats[0].signals.one.at = {...first,offset_s:-2};
await assert.rejects(compile(late),/peak outside shot/);
const fallback = example();
fallback.voice_modes.modes.mixed.order = ['missing','ravi','hadi'];
const alt = await compile(fallback);
near(MuseScene.voiceSignals(alt,'mixed').one.at,MuseScene.voiceSignals(alt,'ravi').one.at);
assert.equal(MuseAudio.applyVoiceMode(alt,'mixed').spec.audio[0].asset,'ravi-b009');
for (const invalid of [{'ravi-b009':-1},{'ravi-b009':9},{'not-a-take':0}]) {
  const spec = example();
  spec.composition.units[0].source.scenes[0].beats[0].clips[0].markers[5].take_offsets_s = invalid;
  await assert.rejects(compile(spec),/B009.w06/);
}
console.log('Current pulses unchanged. B009 follows both takes, edits, fallback and repeated switches.');
