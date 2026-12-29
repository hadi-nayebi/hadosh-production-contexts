'use strict';
// Regression suite. All timing marks in this file are invented, not recordings.
const {conform}=require('./clock.cjs');
const {result,state,labels}=require('./motion.cjs');
const check=(a,msg)=>{if(!a)throw Error(msg)};
const close=(a,b,eps=1e-6)=>Math.abs(a-b)<eps;
const reject=f=>{let failed=false;try{f()}catch(e){failed=true}check(failed,'bad clock accepted')};
function fixture(i=1) {
  let t=3.7,pars=[];
  for(let n=1;n<=83;n++){
    let h=n<=2?3.5:1+(1+Math.sin(i*3.31*n))*(1+(i%6));
    pars.push({id:'D10.'+String(n).padStart(3,'0'),start:t,end:t+h});
    t+=h+(n===1?1.7:.6);
  }
  return {fps:30,paragraphs:pars,totalFrames:Math.ceil((t+1.6)*30)};
}
let cases=0;
for(let i=0;i<64;i++){
  const input=fixture(i),v=conform(input);
  check(v.map.length===5701 && close(v.map[18],19) && close(v.map.at(-1),v.totalFrames+1),'lost entrance or tail');
  for(const [t,id] of [[51,12],[73,20],[96,26],[110,33],[124,49],[145.2,58],[150,60],[155.7,61],[171.35,79]]){
    const sec=(v.frames[t]-1)/30,line=input.paragraphs[id-1];
    check(line.start-.017<=sec && sec<=line.end+.017,'lost voice cue '+id);
  }
  cases++;
}
for(const mutate of [p=>p.paragraphs.pop(),p=>{p.fps=25},p=>{p.paragraphs[33].id='D10.042'},
  p=>{p.paragraphs[4].start=0},p=>{p.totalFrames-=300},p=>{p.paragraphs[2].start=7}]){
  const input=fixture();mutate(input);reject(()=>conform(input));
}
for(const pause of [0,.05,.1,.35,1.5]){
  const run=fixture(),[a,b]=run.paragraphs;
  a.end=b.start-pause;
  a.start=a.end-2.12;
  b.words=[{word:'kayak',start:b.start+.06},{word:'canoe',start:b.start+1.1},
           {word:'houseboat',start:b.start+2.4}];
  const raw=JSON.stringify(run),edit=conform(run);
  const pose=t=>edit.knots.find(v=>v[0]===t)[1];
  check(pose(7.8)-pose(-2.6)>=2.6-1e-6,'compressed shell approach');
  check(pose(9.55)-pose(7.8)>=.32 && pose(9.55)===b.words[0].start,'fleet ran ahead');
  check(raw===JSON.stringify(run),'altered the guide');
}
const opening=fixture(),part=opening.paragraphs[1],names=['kayak','canoe','houseboat'];
part.words=names.map((word,i)=>({word,start:part.start+[.21,1.1,2.4][i]}));
const preview=conform(opening);
for(let j=0;j<names.length;j++){
  const [first]=result.view.recall[names[j]];
  const cue=preview.knots.find(([t])=>t===first);
  check(close(cue[1],part.words[j].start),'wrong opening word mark');
  const firstNames=labels(Math.round(first*30)).map(a=>a.name);
  check(names.every((w,k)=>firstNames.includes(w)===(k<=j)),'opening names out of order');
}
const back=opening.paragraphs[10], gaze=opening.paragraphs[57];
back.words=['canoe','kayak','houseboat'].map((word,i)=>({word,start:back.start+[.1,.55,.92][i]}));
gaze.words=[{word:'boat?',start:gaze.start+.91}];
const stamped=conform(opening);
for (const [time,index] of [[44.25,0],[46.55,1],[48.8,2]]){
  check(close(stamped.knots.find(([t])=>t===time)[1],back.words[index].start),'boat return word timing');
  check(labels(Math.round(time*30)).some(b=>b.name===back.words[index].word),'lost returning boat');
}
check(names.every(w=>labels(1464).some(q=>q.name===w)),'last word missing from reunion');
check(close(stamped.knots.find(([t])=>t===145.2)[1],gaze.words[0].start),'look outward on the word');
const positions=require('./clock.cjs').wordPoses;
const vari=fixture(4);
for(const p of vari.paragraphs){
  p.words=Array.from({length:24},(_,k)=>({word:'tick',start:p.start+(p.end-p.start)*(k/24)**.85}));
}
const paced=conform(vari);
for(const [t,i,w] of positions){
  const line=vari.paragraphs[i-1];
  check(close(paced.knots.find(k=>k[0]===t)[1],line.words[w-1].start),'missed named pose '+t);
}
check(positions.length===25,'named poses lost');
vari.paragraphs[23].words.pop();
vari.paragraphs[23].words.length=15;
reject(()=>conform(vari));
for(let j=0;j<3;j++){
  const [word,start]=result.view.family[j];
  const [,z,meet]=result.pins[j+1];
  for(let i=Math.round(30*start);i<30*(meet+1);i++){
    const a=state(i/30),tag=labels(i).find(q=>q.name===word);
    const [x,y]=a.project([0,0,a.t<meet?z:a.s]);
    check(close(tag.x,x)&&close(tag.y,y+result.view.familyY[j]),'detached '+word);
  }
}
// Compare the projected label rectangle with the visible part of a
// physical segment. Clip to the camera and the label's own depth before
// perspective division. Only the near part can occlude the type.
function overlaps(label,origin,end,pad){
  let near=Math.max(.02,Math.min(origin[2],end[2]));
  let far=Math.min(label.d+.01,Math.max(origin[2],end[2]));
  if(far<=near)return false;
  function at(z,j){
    const u=(z-origin[2])/(end[2]-origin[2]);
    return ((1-u)*origin[2]*origin[j]+u*end[2]*end[j])/z;
  }
  let first=0,last=1;
  for(let j=0;j<2;j++){
    const mid=j?label.y:label.x,r=(j?label.h:label.w)+pad;
    const x=at(near,j),dx=at(far,j)-x;
    if(Math.abs(dx)<1.e-6){if(Math.abs(x-mid)>r)return false;continue}
    let u=(mid-r-x)/dx,v=(mid+r-x)/dx;
    first=Math.max(first,Math.min(u,v));
    last=Math.min(last,Math.max(u,v));
  }
  return last>=first;
}
let separated=0,clearLabels=0;
for(let i=22*30;i<139*30;i++){
  const a=state(i/30),z=a.s,project=a.project;
  const foot=project([0,0,z]),head=project([0,result.height[i],z]);
  const left=project([0,0,0]),right=project([0,0,result.frames[0][1]]);
  for(const label of labels(i)){
    check(!overlaps(label,foot,head,9),'ending covers '+label.name+' '+i);
    check(!overlaps(label,left,right,12),'shaft covers '+label.name+' '+i);
    clearLabels++;
  }
  if(a.t>=122.6&&a.t<=123.4){
    const xs=['new','useful','clever'].map(w=>
       project(result.contacts[w].find(v=>close(v[0],a.t)).slice(1))[0]);
    check(xs[1]-xs[0]>28&&xs[2]-xs[1]>28,'adjective steps collapsed early');
    separated++;
  }
}
check(separated===25&&clearLabels>9000,'inadequate collision coverage');
// From the outside, a chord between the endpoints misses the actual
// curve. Include every turn, the last straight neck and every word tip.
// The white route and the competing endpoints must clear BOTH words,
// including the frames where the final camera is still moving.
const atlas=require('./tree_r3.cjs'),drawing=require('./tree_data.json');
const cameraPoint=([x,y,z])=>[-z,y,x];
for(const [role,,tip] of result.details.slice(6)){
  const axis=cameraPoint(drawing.nodes['grammar:'+role].xyz);
  const scale=Math.hypot(...tip)/Math.hypot(...axis);
  check(tip.every((x,i)=>close(x,axis[i]*scale)),'grammar branch drift '+role);
}
const highlighted=atlas.lines(drawing)
  .filter(s=>atlas.boatPath.includes(s.key)||s.key==='word:house')
  .flatMap(s=>s.points.map(cameraPoint));
highlighted.push([0,0,drawing.radius-.76*.89-.2],[0,0,drawing.radius-.76*.89]);
const allTips=drawing.words.map(({word})=>cameraPoint(drawing.nodes['word:'+word].xyz));
let wideTags=0,minWide=Infinity,framedTips=0,tipBorder=Infinity;
for(let i=155.6*30;i<176*30;i++){
  const {project}=state(i/30);
  if(i>=155.7*30){
    for(const point of allTips){
      const [x,y,d]=project(point);
      const gap=Math.min(x,y,1280-x,720-y);
      check(d>0&&gap>=34,'wide crop '+i+' '+gap);
      tipBorder=Math.min(tipBorder,gap);
      framedTips++;
    }
  }
  const names=labels(i).filter(v=>['boat','house'].includes(v.name));
  for(const label of names){
    for(const point of highlighted.concat(allTips)){
      const [x,y]=project(point);
      const gap=Math.max(Math.abs(x-label.x)-label.w,Math.abs(y-label.y)-label.h);
      minWide=Math.min(minWide,gap);
      check(gap>=16,'final route or tip crosses '+label.name+' at '+i);
    }
    wideTags++;
  }
}
check(framedTips===304500,'incomplete envelope');
check(wideTags===1152,'missing wide labels');
let witness=0;
for(let i=0;i<5280;i++){
  const a=state(i/30),names=labels(i).map(b=>b.name);
  if(a.t>=40&&a.t<124){
    const tags=['boat','invention','idea','noun'].filter(x=>names.includes(x));
    check(tags.join(',')===['boat','invention','idea','noun'].slice(0,1+result.view.family.filter(v=>i>=Math.round(v[1]*30)).length).join(','),'lost cumulative tags');
  }
  if(a.t<=110)check(!names.some(w=>['new','useful','clever','adjectives','verbs'].includes(w)),'entered grammar early');
  if(a.t>=145.2&&a.t<149.8)check(names.includes('boat'),'lost the inside name');
  for (let j=0;j<result.readings.length;j++){
    const [word,z]=result.readings[j], at=j?124:73;
    if(i<at*30||i>at*30+24)continue;
    const k=result.contacts[word].find(q=>close(q[0],a.t));
    check(k && close(k[1],0) && close(k[2],0) && close(k[3]+z,a.s),'wrong suffix contact');
    witness++;
  }
}
check(witness===100,'insufficient contact coverage');
console.log({cases,framedTips,tipBorder,wideTags,minWide,separated,clearLabels,rejected:7,wordPoses:positions.length,witness,inside:result.checks.insideSamples,axisIncidence:result.checks.incidence});
