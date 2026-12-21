// Generate a plan from a measured cut in the shared audio file, in seconds.
// Run from system/ with Node 18+. No film files change during generation.
//   film=scenes/section-zero-b001-035.final.json
//   node tools/split.mjs "$film" B047 B047.1 1.49 1.77 > split.json
//   node tools/edit.mjs "$film" split.json > preview.json
// Inspect the joins, then apply with the reviewed revision.
//   node tools/edit.mjs "$film" split.json --apply --expect "$(node -p 'require("./preview.json").revision')"
// The last argument is the pause between pieces (defaults to zero). Preserve
// the original outgoing pause. Choose the file cut by listening. Word onsets
// partition the text. They cannot establish when a sound has finished.
// For multiple recordings, active local effects, or changing poses, supply
// two authored beats using the editor's split operation instead.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {runInNewContext} from 'node:vm';
import {replacement} from './edit.mjs';
import {stringify} from './canon.mjs';

const check = (ok,msg) => { if (!ok) throw Error(msg); };
const round = n => Math.round(n * 1e9) / 1e9;

async function resolveFilm(manifest) {
  const source = fs.realpathSync(manifest), url = pathToFileURL(source).href;
  const globals = {window:{},URL,location:{href:url}};
  runInNewContext(fs.readFileSync(new URL('../compiler/v2/player.js',import.meta.url),'utf8'),globals);
  function read(ref) {
    const file = fs.realpathSync(fileURLToPath(ref));
    const local = path.relative(path.dirname(source),file);
    check(!local.startsWith('..' + path.sep) && !path.isAbsolute(local) && local.endsWith('.json'),
      'unsafe include ' + ref);
    return JSON.parse(fs.readFileSync(file,'utf8'));
  }
  return globals.window.MuseScene.resolveIncludes(read(url),url,read);
}

export async function splitPlan(manifest,id,newId,sourceCut,pause=0) {
  check(typeof newId === 'string' && newId.trim() === newId && newId && newId !== id,'choose a fresh second beat ID');
  check(Number.isFinite(sourceCut) && sourceCut > 0 && Number.isFinite(pause) && pause >= 0,'invalid file cut or pause');
  const a = replacement(manifest,'beat',id).value;
  const shot = a.visual?.shot, track = a.visual?.camera?.track;
  check(shot && shot.from === shot.to && !shot.reverse,'requires a stationary shot');
  check(!a.visual.nodes?.length && !a.signals && !a.hits && !a.visual.stage,'local effects require an authored split');
  if (a.visual.camera) check(track?.length === 1 && track[0].hold === true &&
    track[0].at?.[0] === '@' + id && track[0].at[1] === 0,'camera motion requires an authored split');
  check(a.clips?.length === 1 && a.clips[0].voices,'requires a single narration clip');
  const clip = a.clips[0], words = clip.markers;
  const voices = Object.values(clip.voices).filter(Boolean);
  check(voices.length && voices.every(t => (typeof t === 'string' ? t : t.asset) === clip.asset &&
    t.len == null && !t.sourceStart) && !clip.sourceStart && clip.len == null && Number.isFinite(clip.at),
    'requires one shared untrimmed recording');
  check(a.timing.follow?.clip_id === clip.id &&
    Object.keys(a.timing).every(k => ['follow','pause_after_s'].includes(k)),'requires timing that follows this clip');
  check(words?.length > 1 && words.every((w,i) => w.word && Number.isFinite(w.offset_s) &&
    (!i || words[i-1].offset_s < w.offset_s) && Object.values(w.take_offsets_s || {}).every(t => t === w.offset_s)),
    'requires ordered shared word markers');

  const film = await resolveFilm(manifest);
  const clipId = clip.id + '-' + newId;
  check(!film.beats.some(b => b.id === newId) && !film.audio.some(c => c.id === clipId),'duplicate beat or clip ID');
  const asset = film.assets[clip.asset], [on,off] = asset.speech_s;
  // A clip's "at" locates its speech origin, not the first file sample.
  const cut = round(clip.at + sourceCut - on);
  check(sourceCut > on && sourceCut < off && cut > 0 && cut < shot.duration_s,'cut lies outside speech or picture');
  const i = words.findIndex(w => round(on + w.offset_s) >= sourceCut);
  check(i > 0,'each piece needs at least one whole word marker');

  const b = structuredClone(a);
  b.id = newId;
  b.clips[0].id = clipId;
  b.clips[0].at = round(clip.at - cut);
  b.timing.follow.clip_id = clipId;
  a.timing = {pause_after_s:pause};
  b.visual.shot.at_s = round(shot.at_s + cut);
  b.visual.shot.duration_s = round(shot.duration_s - cut);
  shot.duration_s = cut;
  if (track) b.visual.camera.track[0].at[0] = '@' + newId;

  for (const key of ['narration','caption']) {
    const tokens = a.written?.[key]?.trim().split(/\s+/);
    const normalize = s => s.replace(/[’‘]/g,"'");
    check(tokens?.length === words.length && tokens.every((t,j) => normalize(t) === normalize(words[j].word)),
      'word table does not match ' + key);
    a.written[key] = tokens.slice(0,i).join(' ');
    b.written[key] = tokens.slice(i).join(' ');
  }
  b.clips[0].markers = words.splice(i);
  const mentions = a.visual.pulses?.mentions || [];
  const all = new Set([...words,...b.clips[0].markers].map(w => w.id));
  check(mentions.every(m => all.has(m.word_id)),'unbound visual mention');
  for (const part of [a,b]) {
    const c = part.clips[0];
    c.sourceStart = part === a ? 0 : sourceCut;
    c.len = part === a ? sourceCut : round(asset.dur_s - sourceCut);
    for (const [k,v] of Object.entries(c.voices)) if (v)
      c.voices[k] = {...(typeof v === 'string' ? {asset:v} : v),sourceStart:c.sourceStart,len:c.len};
    if (part.visual.pulses) {
      const ids = new Set(c.markers.map(w => w.id));
      part.visual.pulses.mentions = mentions.filter(m => ids.has(m.word_id));
    }
  }
  return [{op:'split',kind:'beat',id,value:[a,b]}];
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const [manifest,id,newId,cut,pause='0',...rest] = process.argv.slice(2);
    check(cut && !rest.length,'usage: node tools/split.mjs MANIFEST BEAT NEW_ID SOURCE_SECONDS [PAUSE_SECONDS]');
    process.stdout.write(stringify(await splitPlan(manifest,id,newId,Number(cut),Number(pause))));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
