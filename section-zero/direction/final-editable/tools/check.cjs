// Read only the runtime dependency graph. Works in both a checkout and a portable package.
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const root=fs.realpathSync(path.join(__dirname,'..'));
const files=new Set(), ids=new Set(), visual=[];
let frame=0, seconds=0;
function local(item){
  const absolute=fs.realpathSync(path.resolve(root,item));
  assert(absolute.startsWith(root+path.sep) && fs.statSync(absolute).isFile(),item);
  files.add(item);
  return absolute;
}
function read(item){return JSON.parse(fs.readFileSync(local(item),'utf8'))}
function assets(data,base){
  for (const {src} of Object.values(data.assets||{})){
    const name=path.posix.join(path.posix.dirname(base),src);
    assert(name.startsWith('assets/') && !/\.(mp4|mov|webm|avi|m4v)$/i.test(name),name);
    local(name);
  }
}
local('index.html');
const movie=read('video.json');
assets(movie,'video.json');
for(const {src} of movie.units){
  const s=read(src), start=frame;
  assets(s,src);
  for (const file of s.layerFiles||[]) read(path.posix.join(path.posix.dirname(src),file));
  for (const b of s.beats) {
    assert(b.id && !ids.has(b.id),b.id);
    ids.add(b.id);
    assert.equal(frame,b.startFrame,b.id);
    assert(Number.isSafeInteger(b.endFrameExclusive) && b.endFrameExclusive>frame,b.id);
    assert(typeof b.narration==='string',b.id);
    frame=b.endFrameExclusive;
    if(b.delivery==='visual')visual.push(b.id);
  }
  assert(Math.abs(s.duration*movie.fps-(frame-start))<1e-6,src);
  seconds+=s.duration;
}
assert.equal(frame,movie.frameCount);
assert.equal(frame,Math.round(seconds*movie.fps));
if(process.argv.includes('--files')) console.log([...files].sort().join('\n'));
else console.log(JSON.stringify({files:files.size,units:movie.units.length,beats:ids.size,frameCount:frame,
  seconds:frame/movie.fps,visual},null,2));
