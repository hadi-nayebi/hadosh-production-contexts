// node tools/locate.mjs MANIFEST 1:13.642 [--voice ravi]
// Times are viewer seconds on the selected cut. Intervals include the start
// and exclude the end. "word" means the last indexed onset inside the current
// speech window. A marker alone cannot prove speech throughout a gap.
// Use targets[].kind and targets[].owner to edit a local record by ID.
// The shared stage is reference material for that shot. No files are written.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {runInNewContext} from 'node:vm';

const round = n => Math.round(n * 1e6) / 1e6;
const inside = (t,a,b) => t >= a && t < b;
function seconds(value) {
  if (typeof value === 'number' && Number.isFinite(value) && value >= 0) return value;
  if (typeof value !== 'string' || !/^(?:\d+:)?(?:\d+:)?\d+(?:\.\d+)?$/.test(value))
    throw Error('Expected seconds or m:ss.sss');
  const fields = value.split(':').map(Number);
  if (fields.slice(1).some(n => n >= 60)) throw Error('Invalid clock time');
  return fields.reduce((t,n) => t * 60 + n,0);
}

// Reuse one immutable compilation for several queries on the same revision.
export async function createLocator(manifest) {
  const entry = fs.realpathSync(manifest), dir = path.dirname(entry);
  const url = pathToFileURL(entry).href, docs = new Map();
  const g = {window:{},URL,location:{href:url}};
  // Expose the player's own cue, opacity and signal sampler to this private
  // Node VM. Constructing Scene requires no DOM until build() is called.
  for (const js of ['player','audio']) {
    const code = fs.readFileSync(new URL('../compiler/v2/'+js+'.js',import.meta.url),'utf8');
    runInNewContext(code,g);
  }
  const {MuseScene,MuseAudio} = g.window;
  function name(ref) {
    const file = fs.realpathSync(fileURLToPath(new URL(ref,url)));
    const local = path.relative(dir,file);
    if (local.startsWith('..'+path.sep) || path.isAbsolute(local) || !local.endsWith('.json'))
      throw Error('unsafe source ' + ref);
    return local.split(path.sep).join('/');
  }
  function read(ref) {
    const key = name(ref);
    if (!docs.has(key)) docs.set(key,JSON.parse(fs.readFileSync(path.join(dir,key),'utf8')));
    return structuredClone(docs.get(key));
  }
  const film = await MuseScene.resolveIncludes(read(url),url,read);
  const root = docs.get(name(url)), authored = new Map(), units = new Map(), scenes = new Map();
  const deref = (v,file) => v?.$include ? [docs.get(name(v.$include)),name(v.$include)] : [v,file];
  for (const mount of root.composition?.units || []) {
    const [source,file] = deref(mount.source,name(url));
    units.set(source.unit.id,file);
    for (const item of source.scenes) {
      const [data,owner] = deref(item,file);
      for (const s of [].concat(data)) {
        scenes.set(s.id,owner);
        for (const beat of s.beats) authored.set(beat.id,{beat,path:owner});
      }
    }
  }
  const beats = new Map(film.beats.map(b => [b.id,b]));
  const original = new Map(film.audio.map(c => [c.id,c]));
  const sourceOf = id => authored.get(id)?.path || [...docs].find(([,d]) =>
    Array.isArray(d.beats) && d.beats.some(b => b.id === id))?.[0] || null;
  const shared = new Map();
  function catalog(v,file) {
    if (!v || typeof v !== 'object') return;
    if (v.id && (v.type || v.children || v.asset)) shared.set(v.id,file);
    for (const child of Object.values(v)) catalog(child,file);
  }
  for (const [file,data] of docs) catalog(data,file);
  const tracks = new Map();
  function schedule(mode) {
    if (mode && !Object.hasOwn(film.voice_modes?.modes || {},mode)) throw Error('Unknown voice ' + mode);
    if (tracks.has(mode)) return tracks.get(mode);
    const picked = MuseAudio.applyVoiceMode(film,mode);
    const sounds = [], markers = [];
    for (const c of picked.spec.audio) {
      const [start,end] = c.time, trim = c.sourceStart || 0;
      const asset = film.assets[c.asset], beat = beats.get(c.beat);
      const speech = original.get(c.id)?.voices != null && asset?.speech_s;
      const fileStart = start - trim;
      const sound = {id:c.id,beat:c.beat,asset:c.asset,take:c.voiceKey,start_s:start,end_s:end};
      if (speech) {
        sound.speech_s = [Math.max(start,round(fileStart+speech[0])),Math.min(end,round(fileStart+speech[1]))];
        const clip = authored.get(c.beat)?.beat.clips?.find(v => v.id === c.id);
        for (const w of clip?.markers || beat?.words || []) {
          const dt = film._voice_onsets?.[picked.mode]?.[c.beat]?.[w.id] ??
            (clip ? original.get(c.id)._at + w.offset_s : w.onset_s);
          const onset_s = round(beat.start+dt);
          if (inside(onset_s,...sound.speech_s))
            markers.push({id:w.id,word:w.word,beat:c.beat,clip:c.id,onset_s});
        }
      }
      sounds.push(sound);
    }
    markers.sort((a,b) => a.onset_s-b.onset_s);
    const result = {voice:picked.mode,sounds,markers};
    tracks.set(mode,result);
    return result;
  }
  const music = film.music?.edits ? MuseAudio.musicSegments(film.music,film.duration) : [];
  return (time,mode) => {
    const t = seconds(time);
    if (!(t < film.duration)) throw Error('Time outside film [0, ' + film.duration + ')');
    const at = row => inside(t,row.start,row.end);
    const b = film.beats.find(at), u = film.units.find(at), s = film.scenes.find(at);
    const info = row => row ? {id:row.id,local_s:round(t-row.start),start_s:row.start,end_s:row.end} : null;
    const record = authored.get(b.id), kind = b.bridge ? 'bridge' : record ? 'authored' : 'continuation';
    const file = b.bridge ? null : sourceOf(b.id);
    const {voice,sounds,markers} = schedule(mode);
    const playing = sounds.filter(c => inside(t,c.start_s,c.end_s));
    const speaking = playing.find(c => c.speech_s && inside(t,...c.speech_s));
    const clip = speaking || playing.find(c => c.speech_s) || null;
    const word = speaking ? markers.findLast(w => w.clip === speaking.id && w.onset_s <= t) || null : null;
    const nearby = markers.slice().sort((a,b) => Math.abs(t-a.onset_s)-Math.abs(t-b.onset_s)).slice(0,3);
    const source_s = MuseScene.contentTime(film.sequence._beats,t);
    const sampler = MuseScene.createSampler(film,url,voice), targets = [];
    sampler.now = source_s ?? t;
    sampler.silent = !!b.bridge;
    function visit(node,T,G,alpha,kind,owner,source) {
      if (node.time && !inside(T,...node.time.map(v => sampler.time(v)))) return;
      if (node._ab && node._ab.s !== 'A') return;
      const clock = node.clock?.map(([cue,v]) => [sampler.time(cue),v]);
      const local = MuseScene.mapClock(clock,T);
      const track = sampler.track(node.tracks?.opacity);
      let opacity = MuseScene.sample(track?.base ?? track,local,1);
      for (const a of track?.add || [])
        opacity += a.gain*sampler.signal(a.signal,a.out || 'height',a.clock === 'stage' ? sampler.now : G);
      const adjustment = b.visual?.adjust?.[node.id];
      opacity = Number(Math.min(1,opacity).toFixed(4))*alpha*
        MuseScene.sample(adjustment?.opacity,t-b.start,1);
      if (opacity <= 0) return;
      if (node.id && (kind !== 'shared' || node.type !== 'group' || node.box)) targets.push({
        id:node.id,kind,owner,path:kind === 'shared' ? shared.get(node.id) : source,
        field:kind === 'shared' ? 'nodes' : 'visual.nodes',asset:adjustment?.asset || node.asset,box:node.box,opacity:round(opacity)
      });
      for (const child of node.children || []) visit(child,local,G,opacity,kind,owner,source);
    }
    for (const layer of film._layers || []) {
      if (!inside(t,layer.S,round(layer.S+layer.dur))) continue;
      const kind = layer.beat ? 'beat' : layer.scene ? 'scene' : 'unit';
      const owner = layer[kind], local = round(t-layer.S);
      const source = kind === 'unit' ? units.get(owner) : kind === 'scene' ? scenes.get(owner) : file;
      for (const node of layer.nodes) visit(node,local,local,1,kind,owner,source || file);
    }
    if (source_s !== null && film.root) visit(film.root,source_s,source_s,1,'shared',film.root.id || 'root');
    const shot = record?.beat.visual?.shot || b.bridge;
    const stage = shot && [...docs].find(([,d]) => d.rigs?.[shot.rig]);
    const camera = record?.beat.visual?.camera?.track?.[0]?.pose;
    return structuredClone({
      time_s:t,kind,voice,unit:info(u),scene:info(s),beat:info(b),path:file,
      selectors:{unit:u?.id,scene:s?.id,beat:b.id},
      note:b.bridge ? 'Generated camera transition. Edit the neighboring shots.' :
        !record ? 'Continuation outside the editable composition.' : undefined,
      clip:clip && {...clip,path:sourceOf(clip.beat)},word,nearby,sounds:playing,
      music:music.filter(m => inside(t,m.t0,m.t1)).map(m => ({
        asset:film.music.asset,source_s:round(m.f0+t-m.t0),start_s:m.t0,end_s:m.t1})),
      shot:shot ? {...shot,source_s:round(source_s),camera:camera || (shot.from === shot.to ? 'hold' : 'motion'),
        shared_path:stage?.[0]} : null,
      targets
    });
  };
}

export async function locate(manifest,time,voice) {
  return (await createLocator(manifest))(time,voice);
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const [file,time,...flags] = process.argv.slice(2);
    if (!time || (flags.length && (flags.length !== 2 || flags[0] !== '--voice')))
      throw Error('Usage: node tools/locate.mjs MANIFEST 1:13.642 [--voice MODE]');
    console.log(JSON.stringify(await locate(file,time,flags[1])));
  } catch (e) { console.error(e.message); process.exitCode = 1; }
}
