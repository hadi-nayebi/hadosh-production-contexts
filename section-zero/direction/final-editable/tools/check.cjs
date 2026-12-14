// Read-only acceptance checks for an editable project. Uses the player's sequence compiler.
// The review hashes are evidence of approved input. They cannot override the scene.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=fs.realpathSync(path.join(__dirname,'..')),files=new Set(),assets=new Set();
const hash=data=>crypto.createHash('sha256').update(data).digest('hex');
const digest=x=>hash(JSON.stringify(x));
const read=p=>{
  const a=fs.realpathSync(path.resolve(root,p));
  assert(a.startsWith(root+path.sep)&&fs.statSync(a).isFile(),p);
  files.add(p);return fs.readFileSync(a);
};
const json=p=>JSON.parse(read(p));
const html=read('index.html').toString(),box={structuredClone};
vm.runInNewContext(html.split('// BEGIN SEQUENCE')[1].split('// END SEQUENCE')[0],box,{timeout:1500});
const v=json('video.json'), guard=JSON.parse(fs.readFileSync(path.join(__dirname,'review-hashes.json')));
assert.equal(v.story.sha256,guard.transcript,'Unexpected transcript revision');
const rows=v.units.map(e=>({...json(e.src),id:e.id}));
function collect(data,p){
  for(const a of Object.values(data.assets||{})){
    const name=path.posix.join(path.posix.dirname(p),a.src);
    assert(name.startsWith('assets/')&&!/\.(mp4|mov|webm|avi|m4v)$/i.test(name),name);
    if(!assets.has(name))assert.equal(hash(read(name)),v.assetHashes[name],'File changed '+name);
    assets.add(name);
  }
}
collect(v,'video.json');
rows.forEach((u,i)=>{
  assert(!('duration' in u||'sourceFrameRange' in u||'visualTimeline' in u));
  const src=v.units[i].src;collect(u,src);
  for(const f of u.layerFiles||[])json(path.posix.join(path.posix.dirname(src),f));
  if(u.comparison)assert(u.comparison.windows?.length,'Comparison has no range '+u.id);
});
assert.equal(assets.size,Object.keys(v.assetHashes).length,'Unreferenced hashes');
// Geometric invariants are authored with the display that owns the tracks.
function checkDisplay(display) {
  if(!display?.constraints)return;
  const byName=new Map();
  function index(o){ if(o.id)byName.set(o.id,o);for(const a of o.items||[])index(a) }
  index(display);
  const get=id=>{assert(byName.has(id),'Missing reference '+id);return byName.get(id)};
  for(const test of display.constraints){
    if(test.kind==='parallelTravel'){
      const path=get(test.camera).keys.eye.filter(([t])=>t>=test.start&&t<=test.end);
      assert(path.length>1,'Missing camera travel');
      for(let i=1;i<path.length;i++){
        assert.equal(path[i][2],'linear');
        const a=path[i-1][1],b=path[i][1];
        for(let j=0;j<3;j++)if(j!==test.axis)assert.equal(a[j],b[j],'Camera left axis at '+path[i][0]);
        assert((b[test.axis]-a[test.axis])*test.sign>=0,'Camera reversed at '+path[i][0]);
      }
      let last;
      for(const id of test.sections){
        const section=get(id);
        assert(section.sweep&&!section.keys?.sweep);
        const [a,b]=section.sweep;
        assert(b>a&&(last===undefined||a<=last),'Broken extrusion '+id);
        last=b;
      }
      for(const id of test.extensions)for(const item of get(id).items){
        assert(item.trace?.length&&!item.keys?.trace,'Missing fixed segment '+id);
        for(const p of item.trace)for(let j=0;j<3;j++)if(j!==test.axis)
          assert.equal(p[j],test.center[j],'Segment left axis '+id);
      }
    }else if(test.kind==='fixedPath'){
      const p=get(test.path);
      assert(p.points?.length>1&&!p.keys?.points,'Path changes shape '+test.path);
      for(const [i,v] of test.anchors.entries())assert(p.points.some(q=>q.every((x,j)=>x===v[j])),'Missing path anchor '+i);
    }else throw Error('Unknown geometric test '+test.kind);
  }
}
function validatePicture(u){
  for(const n of u.root.children)checkDisplay(n.display);
  const rule=guard.retired?.[u.id];
  if(!rule)return;
  function walk(n){
    if(!n||typeof n!=='object')return;
    assert(!rule.ids.includes(n.id),'Retired object '+n.id);
    if(typeof n.text==='string'){
      const label=n.text.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
      assert(!rule.labels.includes(label),'Retired overlay '+n.text);
    }
    for(const child of Object.values(n))walk(child);
  }
  for(const field of ['root','tracks','cues'])walk(u[field]);
}
for(const u of rows)validatePicture(u);

function validate(data) {
  const plan=box.sequence(data,v.fps);
  assert.deepEqual(Array.from(plan.timeline,b=>b.id),Object.keys(guard.lines),'Locked order has changed');
  let prev=null,minGap=Infinity,checked=0;
  for(const b of plan.timeline){
    const key=guard.lines[b.id];
    assert(!('startFrame' in data.find(u=>u.id===b.unitId).beats.find(t=>t.id===b.id)));
    assert.equal(digest([b.sourceLine,b.narration]),key.text,'Locked text '+b.id);
    assert.equal(digest(b.clips.map(c=>[c.id,c.asset,c.at,c.source,c.length,c.speech])),key.sync,'Audio cue '+b.id);
    assert(b.picture?.length>=2&&b.picture[0][0]===0,'Picture missing '+b.id);
    assert(b.picture.every(([x,y],i,a)=>Number.isFinite(x)&&Number.isFinite(y)&&(!i||x>a[i-1][0])),'Picture order '+b.id);
    assert(Math.abs(b.picture.at(-1)[0]-b.span)<1/v.fps,'Shot length '+b.id);
    for(const t of [b.start,(b.start+b.end)/2,b.end-.0001])assert(Number.isFinite(box.samplePicture(b,t)));
    const clips=b.clips.filter(c=>c.kind==='voice');
    assert.equal(Boolean(clips.length),!!b.narration,'Speech assignment '+b.id);
    for(const c of clips) {
      const [a,z]=c.speech;
      assert(a>=0&&z>a&&z<=c.length+.0001,'Invalid speech span '+b.id);
      const id=b.beatId||b.id,start=b.start+c.at+a,end=b.start+c.at+z;
      if(prev){
        const gap=start-prev.end;
        assert(gap>=-.00015,'Voice overlap '+b.id);
        if(prev.id!==id){minGap=Math.min(gap,minGap);checked++;assert(gap+.0001>=guard.minGap,'Short pause '+prev.id+' > '+id)}
      }
      prev={id,end};
    }
  }
  for(const bed of v.audio.beds)box.scoreWindows(bed,plan);
  return {plan,minGap,checked};
}
const {plan,minGap,checked}=validate(rows);
// Count continuous on-screen cards, including a cue carried over a cut.
function checkCaptions(clock) {
  const cards=[];
  for(const b of clock.timeline) {
    const cues=b.captionCues??[[0,0,b.narration.length]];
    assert.equal(cues[0]?.[0],0,'Caption opening '+b.id);
    let last=-1;
    for(const [time,a,z,ref] of cues) {
      const line=ref?clock.byId.get(ref):b;
      assert(line&&Number.isInteger(a)&&Number.isInteger(z)&&a>=0&&z>=a&&z<=line.narration.length,'Caption range '+b.id);
      const frame=b.startFrame+Math.ceil(time*v.fps-1e-6);
      assert(frame>=b.startFrame&&frame>last&&frame<b.endFrameExclusive,'Caption timing '+b.id);
      last=frame;
      const text=line.narration.slice(a,z);
      if(cards.at(-1)?.text!==text)cards.push({id:b.id,frame,text});
    }
  }
  assert.equal(cards.map(c=>c.text).filter(Boolean).join(' '),clock.timeline.map(b=>b.narration).filter(Boolean).join(' '),'Caption words');
  for(const [i,c] of cards.entries())if(c.text) {
    const span=((cards[i+1]?.frame??clock.frameCount)-c.frame)/v.fps;
    assert(span<=7&&c.text.length<=84&&c.text.length<=20*span+1e-6,'Caption length or rate '+c.id);
  }
}
checkCaptions(plan);
// Test every published choice with the same beat, caption and sound schedule.
const windows=box.reviewWindows(rows,plan,v.versions);
let visuals=0;
for(const w of windows){
  const u=rows.find(r=>r.id===w.unitId);
  assert(w.before>=0&&w.to<=plan.duration,'Truncated notice '+w.from);
  assert.equal(box.reviewAt(windows,w.start).phase,'live');
  assert.equal(box.reviewAt(windows,w.end-.001).phase,'live');
  for(const [start,phase,length] of [[w.before,'before',v.versions.leadSeconds],[w.end,'after',v.versions.replaySeconds]]){
    for(let i=0;i<length;i++){
      const state=box.reviewAt(windows,start+i+.01);
      assert.equal(state.phase,phase);assert.equal(state.count,length-i);
      assert.equal(state.item.from,w.from);
    }
  }
  assert.equal(box.reviewAt(windows,w.to)?.item===w,false);
  const pictures=new Set();
  for(const code of w.options){
    const view=code===v.versions.default?u:box.patchPicture(u,w.patches[code]);
    const key=digest([view.root,view.tracks,view.cues]);
    assert(!pictures.has(key),'Duplicate picture '+w.from+' '+code);
    pictures.add(key);
    validatePicture(view);
    assert.deepEqual(view.beats,u.beats);
    assert.deepEqual(view.assets,u.assets);
    visuals++;
  }
}
for(const [id,rule] of Object.entries(guard.retired||{})){
  const u=rows.find(r=>r.id===id);
  for(const node of [{id:rule.ids[0]},{text:rule.labels[0]+'?'}]){
    const bad=structuredClone(u);bad.root.children.push(node);
    assert.throws(()=>validatePicture(bad),/Retired/);
  }
}
if(windows.length){
  const bad=structuredClone(rows),w=windows[0];
  const patch=bad.find(r=>r.id===w.unitId).comparison.windows[0].patches;
  Object.values(patch)[0].push({path:['beats',0,'pauseAfter'],value:0});
  assert.throws(()=>box.reviewWindows(bad,plan,v.versions),/picture changes/);
}

const pick=rows.flatMap(u=>u.beats).find(b=>b.id===guard.testBeat);
function reject(fn,pattern){
 const copy=structuredClone(rows),b=copy.flatMap(u=>u.beats).find(b=>b.id===pick.id);
 fn(b);assert.throws(()=>validate(copy),pattern);
}
reject(b=>b.narration+=' wrong',/Locked text/);
reject(b=>b.clips[0].at+=1,/Audio cue/);
const moved=structuredClone(rows);moved.flatMap(u=>u.beats).find(b=>b.id===pick.id).pauseAfter++;
const later=box.sequence(moved,v.fps),pivot=plan.timeline.findIndex(b=>b.id===pick.id);
assert(pivot>=0&&pivot+1<plan.timeline.length);
for(let i=0;i<plan.timeline.length;i++){
  const before=plan.timeline[i],after=later.timeline[i];
  assert.equal(after.startFrame-before.startFrame,i<=pivot?0:v.fps,before.id);
  assert.equal(after.endFrameExclusive-before.endFrameExclusive,i<pivot?0:v.fps,before.id);
  assert.deepEqual(before.clips,after.clips);
  assert.deepEqual(before.picture,after.picture);
}
assert.equal(later.frameCount-plan.frameCount,v.fps);
// Check that the comparison schedule follows upstream edits instead of stale seconds.
const movedWindows=box.reviewWindows(moved,later,v.versions);
windows.forEach((w,i)=>{
  for(const key of ['start','end']){
    const beat=plan.byId.get(key==='start'?w.from:w.through);
    const shift=beat[key]>=plan.timeline[pivot].end?1:0;
    assert(Math.abs(movedWindows[i][key]-w[key]-shift)<.0001,'Stale comparison '+w.from);
  }
});
if(process.argv.includes('--files'))console.log([...files].sort().join('\n'));
else console.log(JSON.stringify({files:files.size,assets:assets.size,units:rows.length,beats:plan.timeline.length,
  frames:plan.frameCount,seconds:plan.duration,gaps:checked,minGap,comparisons:windows.length,picturesChecked:visuals,
  negativeControls:['changed word rejected','delayed voice rejected','retired elements rejected','timing patch rejected'],oneSecondShift:'verified'},null,2));
