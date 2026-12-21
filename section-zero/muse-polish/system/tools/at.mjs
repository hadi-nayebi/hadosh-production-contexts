// Select one visible occurrence by time. Generate a plan, never write the film.
// node tools/at.mjs MANIFEST 1:09.392 0.8 comparison-galleon-print '{"x":40}'
// The requested instant is the centre of the affected interval in seconds.
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {createLocator} from './locate.mjs';
import {replacement} from './edit.mjs';

const check = (ok,msg) => { if (!ok) throw Error(msg); };
const round = t => Math.round(t*1e6)/1e6;

export async function at(manifest, time, duration, target, values) {
  check(Number.isFinite(duration) && duration >= .001,'Choose a positive interval of at least 1 ms');
  check(typeof target === 'string' && target.length && !Object.hasOwn(Object.prototype,target),'Invalid target');
  check(values && typeof values === 'object' && !Array.isArray(values) && Object.keys(values).length,'Missing changes');
  const neutral = {x:0,y:0,angle:0,scale:1,opacity:1};
  for (const [key,v] of Object.entries(values)) {
    check(Object.hasOwn(neutral,key) && Number.isFinite(v) && v !== neutral[key] &&
      (key !== 'scale' || v>0) && (key !== 'opacity' || (v>=0 && v<=1)), 'Invalid or ineffective change to ' + key);
  }
  const locate = await createLocator(manifest);
  const point = locate(time);
  check(point.kind === 'authored',point.note || 'No authored beat here');
  const {beat} = point;
  const start = round(beat.local_s-duration/2), end = round(beat.local_s+duration/2);
  check(start>=0 && end<=round(beat.end_s-beat.start_s),'Interval crosses a beat boundary. Address each occurrence separately.');
  const options = point.targets.filter(n=>n.id===target);
  check(options.length === 1, target + ' is inactive or ambiguous at ' + point.time_s + ' s');
  const op = replacement(manifest,'beat',beat.id);
  const visual = op.value.visual ??= {};
  const changes = visual.adjust ??= {};
  const primary = options[0];
  const id = target;
  if (primary.kind === 'beat') {
    const node = visual.nodes?.find(n=>n.id===target);
    check(!node?.relative_to,'Move the parent ' + node?.relative_to + ' to preserve attachment');
  }
  const ramp = Math.min(.1, duration/4);
  {
    const tracks = changes[id] ??= {};
    for (const [key,v] of Object.entries(values)) {
      const off = neutral[key];
      const next = [[start,off],[round(start+ramp),v],[round(end-ramp),v],[end,off]];
      if (!Object.hasOwn(tracks,key)) tracks[key]=next;
      else {
        // Compose disjoint windows only when both meet the unchanged value.
        // Never flatten a separately authored animation or overwrite a prior edit.
        const prior=tracks[key];
        check(Array.isArray(prior) && prior.length && prior[0][1]===off && prior.at(-1)[1]===off &&
          (prior[0][0]>end || prior.at(-1)[0]<start),id + ' already has a conflicting ' + key + ' adjustment');
        tracks[key] = prior[0][0]>end ? [...next,...prior] : [...prior,...next];
      }
    }
  }
  return [op];
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const [file,time,length,id,props,...extra]=process.argv.slice(2);
    check(props && !extra.length,'Usage: node tools/at.mjs MANIFEST TIME DURATION ID JSON');
    console.log(JSON.stringify(await at(file,time,Number(length),id,JSON.parse(props)),null,2));
  } catch (e) { console.error(e.message); process.exitCode=1; }
}
