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
  const alt=u.comparison;
  assert.equal(alt.from,u.beats[0].id);assert.equal(alt.through,u.beats.at(-1).id);
  assert.equal(alt.rejoin,rows[i+1]?.beats[0].id??null);
  box.patchPicture(u,alt.patches);
});
assert.equal(assets.size,Object.keys(v.assetHashes).length,'Unreferenced hashes');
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
for(const b of plan.timeline){
  const alt=box.sequence(rows,v.fps,(u,r)=>r.id===b.id);
  assert.equal(alt.timeline.filter(t=>t.alt).length,1);
  assert.equal(alt.byId.get(b.id).startFrame,b.startFrame);
}
if(process.argv.includes('--files'))console.log([...files].sort().join('\n'));
else console.log(JSON.stringify({files:files.size,assets:assets.size,units:rows.length,beats:plan.timeline.length,
  frames:plan.frameCount,seconds:plan.duration,gaps:checked,minGap,variantsChecked:plan.timeline.length,
  negativeControls:['changed word rejected','delayed voice rejected'],oneSecondShift:'verified'},null,2));
