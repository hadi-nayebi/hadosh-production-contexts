// Run from system/ with node tests/direction-study.mjs. An optional first
// argument points to a separate system tree, a second to its media directory.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { runInNewContext } from 'node:vm';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

const root = fileURLToPath(new URL('../', import.meta.url));
const system = resolve(process.argv[2] || root);
const media = resolve(process.argv[3] || system + '/scenes');
const json = file => JSON.parse(readFileSync(file, 'utf8'));
const study = 'direction-study.json';
const movie = 'section-zero-b001-035.final.json';
const mount = json(root + '/scenes/' + study).composition.units[0];
const sandbox = {window: {}, URL, location: {href: 'file:///'}};
for (const f of ['player', 'audio'])
  runInNewContext(readFileSync(system + '/compiler/v2/' + f + '.js', 'utf8'), sandbox);
const {MuseScene, MuseAudio} = sandbox.window;
const close = (a,b) => assert.ok(Math.abs(a-b) < 0.0000011, a + ' != ' + b);
const plain = x => JSON.parse(JSON.stringify(x));

async function compile(entry, change = () => {}) {
  const read = url => {
    const file = fileURLToPath(url).slice(system.length + '/scenes/'.length);
    const doc = json((file.startsWith('direction-study') ? root : system) + '/scenes/' + file);
    change(file, doc);
    return doc;
  };
  const url = pathToFileURL(system + '/scenes/' + entry).href;
  const film = await MuseScene.resolveIncludes(read(url), url, read);
  for (let i=1; i<film.beats.length; i++) assert.equal(film.beats[i].start,film.beats[i-1].end);
  assert.equal(film.beats.at(-1).end,film.duration);
  return film;
}

const demo = await compile(study);
assert.equal(demo.units.length,1);
assert.equal(demo.scenes.length,2);
assert.equal(demo.beats.length,6);
assert.equal(demo.audio.length,7);
close(demo.duration,16.79);
for (const {src,sha256} of Object.values(demo.assets))
  assert.equal(createHash('sha256').update(readFileSync(resolve(media,src))).digest('hex'),sha256,src);

const original = await compile(movie);
const inserted = await compile(movie,(file,doc) => {
  if (file===movie) doc.composition.units.splice(2,0,structuredClone(mount));
});
const at = inserted.units[2].start;
assert.equal(inserted.units[2].id,'DS');
close(at,original.units[1].end);
close(inserted.duration, original.duration + demo.duration);
for (const b of original.beats) {
  const after = inserted.beats.find(x=>x.id===b.id);
  const shift = b.start>=at ? demo.duration : 0;
  close(after.start,b.start+shift);
  close(after.end,b.end+shift);
}
for (const b of demo.beats) {
  assert.ok(!('src' in b.timing));
  assert.equal(MuseScene.contentTime(inserted.sequence._beats,at+(b.start+b.end)/2),null);
}
for (const l of demo._layers) {
  const copy = inserted._layers.find(o=>(o.scene||o.unit)===(l.scene||l.unit));
  close(copy.S,at+l.S);
  close(copy.dur,l.dur);
  assert.deepEqual(plain(copy.nodes),plain(l.nodes));
}
for (const mode of ['mixed','ravi']) {
  const local = MuseAudio.applyVoiceMode(demo,mode);
  const full = MuseAudio.applyVoiceMode(inserted,mode);
  assert.equal(local.silent.length,0);
  let end = 0;
  for (const clip of local.spec.audio) {
    const copy = full.spec.audio.find(c=>c.id===clip.id);
    const [a,b] = clip.time;
    assert.ok(a>=end && b>a && b<=demo.duration-mount.hold_after_s,clip.id);
    end = b;
    assert.equal(copy.asset,clip.asset);
    close(copy.time[0],a+at);
    close(copy.time[1],b+at);
  }
}
const score = MuseAudio.musicSegments(inserted.music,inserted.duration);
for (let i=1;i<score.length;i++) assert.ok(score[i-1].t1>=score[i].t0,'music gap at '+i);

// Move the opening line without touching any visual keys or downstream times.
const delayed = await compile(study,(file,doc) => {
  if (file==='direction-study/near.json') doc[0].beats[0].clips[0].at+=0.4;
});
const peak = f => f._layers.find(l=>l.scene==='DS-neighbors').nodes[0].children
  .find(n=>n.id==='ds-near-canoe').tracks.scale[1][0];
close(peak(demo),demo.beats[0].words.find(w=>w.word==='canoe').onset_s);
close(peak(delayed),peak(demo)+0.4);
close(delayed.scenes[1].start,demo.scenes[1].start+0.4);
close(delayed.duration,demo.duration+0.4);
console.log('Direction study passed. ' + demo.duration + ' s, ' + Object.keys(demo.assets).length +
  ' verified assets, two voice modes, word cue retiming and JSON-only insertion at ' + at + ' s.');
