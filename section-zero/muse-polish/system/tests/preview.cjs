const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const {pathToFileURL, fileURLToPath} = require('node:url');
async function check(root) {
  global.window = {};
  const scene = pathToFileURL(path.join(root, 'scenes/section-zero-b001-035.final.json')).href;
  global.location = {href:scene};
  for (const name of ['audio','player']) require(path.resolve(root,'compiler/v2',name+'.js'));
  const read = url => JSON.parse(fs.readFileSync(fileURLToPath(url),'utf8'));
  const spec = await window.MuseScene.resolveIncludes(read(scene),scene,read);
  const {musicSegments} = window.MuseAudio;
  const full = musicSegments(spec.music,spec.duration);
  const cap = spec.integration._playUntil_s;
  const cuts = new Set([cap, spec.duration,...spec.beats.map(b=>b.end),...full.flatMap(s=>[s.t0,s.t1,...(s.fin||[]),...(s.fout||[])])]);
  for (const cut of cuts) {
    const segments = musicSegments(spec.music, cut);
    const starts = s => Math.max(0,s.t0,s.t0-s.f0);
    for (const s of segments) {
      assert(s.t1>starts(s), 'No playable music before '+cut+': '+JSON.stringify(s));
      assert(s.t1<=cut,'Music extends beyond '+cut);
    }
    const expect = full.filter(s=>starts(s)<cut).map(s=>({...s,t1:Math.min(cut,s.t1)}));
    assert.deepEqual(segments,expect, 'Preview changes the score at '+cut);
  }
  console.log('Checked',cuts.size,'score preview endpoints including',cap,'and',spec.duration);
}
check(process.argv[2]||'.').catch(e=>{console.error(e);process.exitCode=1});
