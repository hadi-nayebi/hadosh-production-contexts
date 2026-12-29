'use strict';
// Generate the R3 camera in the inherited survey. Angles and positions share the R2 clock.
// This computes eye positions, not pictures. Blender owns the actual scene.
const fps=30, F=1280*35/36, L=32.428406, R=1.023, skin=27.55;
const pins=[
  ['boat',28.66,51],['invention',20.93,73],
  ['idea',11.45,96],['noun',4.68,110],['common',0,124]
];
const deg=Math.PI/180;
const dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
const length=a=>Math.sqrt(dot(a,a));
const plus=(a,b,s=1)=>a.map((x,i)=>x+b[i]*s);
const unit=a=>a.map(x=>x/length(a));
const ease=f=>f<0?0:f>1?1:f*f*(3-2*f);
const ramp=(t,a,b)=>ease((t-a)/(b-a));
const requireTrue=(test,msg)=>{if(!test)throw new Error(msg)};
function spline(rows,t){
  if(t<=rows[0][0])return rows[0].slice(1);
  if(t>=rows.at(-1)[0])return rows.at(-1).slice(1);
  let i=rows.findIndex(r=>r[0]>t)-1;
  function slope(i,j) {
    if(!i||i===rows.length-1)return 0;
    let [a,b,c]=rows.slice(i-1,i+2),l=b[0]-a[0],r=c[0]-b[0];
    let s=(b[j]-a[j])/l,w=(c[j]-b[j])/r;
    return s*w<=0 ? 0 : 3*(l+r)/((2*r+l)/s+(2*l+r)/w);
  }
  let a=rows[i],b=rows[i+1],h=b[0]-a[0],f=(t-a[0])/h;
  return b.slice(1).map((x,k)=>{
    let j=k+1;
    return a[j]+(x-a[j])*ease(f)+h*f*(1-f)*((1-f)*slope(i,j)-f*slope(i+1,j));
  });
}
// +Z is outward toward boat, +Y carries the suffix. The last few tenths
// of every leg slow down for the eye to see contact, without a cut.
const journey=[[34,L],[40,31.07],[48.6,29.01],[51,28.66],[53.2,28.28],
 [58,25.65],[66,22.58],[70.5,21.23],[73,20.93],[75.2,20.59],
 [85,14.62],[93,11.88],[96,11.45],[98.4,11.10],[107,5.3],[110,4.68],
 [111,4.25],[113,2.1],[115,1.12],[120,.51],[122.6,.21],[124,0]];
// t, boat x/y (px), optical depth, side angle, downward pitch, roll.
// First 6 s are joined to the inherited Unit 9 pose natively in Blender.
const shots=[
 [6,478,492,8.8,78,1,40],[9,639,367,8.55,70,2,35],
 [13,810,270,7.65,63,2,27],[16,865,282,6.32,59,2,18],
 [20,905,357,3.45,38,2,6],[24,883,407,1.76,31,2.4,0],
 [30,814,419,1.45,30,2.7,0],[35,769,383,1.38,31,3,0],
 [40,752,357,1.35,32,3,0],[58,752,357,1.35,32,3,0],[66,911,350,1.35,35,3,0],[74,911,350,1.35,35,3,0],[82,974,350,1.35,35,3,0],[96,974,350,1.35,35,3,0],[108,752,357,1.35,42,3,0],[111,778,377,1.43,40,3,0],[114,907,431,2.06,34,3,0],[119,920,430,2.14,34,3,0],
 [121,897,420,2.05,35,3,0],[124,678,429,1.44,39,3,0],
 [129,651,523,2.1,48,3,0],[134,572,519,3.78,61,3,0],
 [139,479,495,6.62,72,3.5,0],[140.7,468,477,6.30,75,3,0],
 [142.6,450,448,2.8,113,0,-4],[145.2,458,444,.94,166,-3,-1],
 [147,471,445,.81,171,-4,0],[149,485,426,1.23,169,-4,0],
 [150,482,424,2.5,167,-4,0],[151.1,460,422,9,157,-5,0],
 [152.6,445,412,33,132,-8,-3],[154,468,385,82,112,-5,-3],
 [155.7,570,362,133,97,0,0],[158,620,353,138,91,2,0],
 [161,647,351,136,87,2,0],[164,649,359,132,82,0,0],
 [166,632,362,131,79,-1,0],[169,627,370,135,77,-2,0],
 [173,586,373,140,81,1,0],[176,549,368,142,84,2,0]
];
const rot=(u,v,a)=>[u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)];
function camera(yaw,pitch,bank){
  function axis(x,y,z){
    [x,y]=rot(x,y,-bank*deg);
    [y,z]=rot(y,z,-pitch*deg);
    [x,z]=rot(x,z,yaw*deg);
    return [x,y,z];
  }
  return [axis(1,0,0),axis(0,1,0),axis(0,0,1)];
}
const n=unit([-.307,.90,.316]);
function state(t) {
  const [x,y,d,side,down,bank]=spline(shots,t);
  const [s]=spline(journey,t);
  const [right,up,back]=camera(side,down,bank);
  const eye=plus(plus(plus([0,0,s],back,d),right,(640-x)*d/F),up,(y-360)*d/F);
  const r=R+(L-R)*ramp(t,3,6)-(L-skin)*ramp(t,6,11)+(L-skin)*ramp(t,150,156);
  const hub=L-(L-pins[0][1])*ramp(t,6,11);
  function project(p){
    const v=plus(p,eye,-1),depth=-dot(v,back);
    return [640+F*dot(v,right)/depth,360-F*dot(v,up)/depth,depth];
  }
  function plane(z){
    const v=plus(eye,[0,0,z],-1);
    return Math.asin(Math.abs(dot(unit(v),n)))/deg;
  }
  return {t,s,r,hub,eye,right,up,back,project,plane,front:length(eye)-r,
          row:[t,s,r,hub,x,y,d,side,down,bank,...eye]};
}
function check() {
 let cuts=[], previous=null, near=0, far=0, expected=0, frames=[];
 for(let f=0;f<176*fps;f++){
   let a=state(f/fps),{s,t,project,front}=a;
   frames.push(a.row);
   if(t<6)continue;
   const [x,y,d]=project([0,0,s]);
   requireTrue(Math.hypot(x-a.row[4],y-a.row[5])<1e-6,'screen registration '+f);
   if(previous){
     if((front<0)!=(previous.front<0))cuts.push([t,front<0?'in':'out']);
     requireTrue(s<=previous.s+1e-7,'ride reversed at '+f);
   }
   if(t>=40&&t<=111){
     const [left,,dl]=project([0,0,0]),[right,,dr]=project([0,0,L]);
     if(dl>0&&left<0)far++;
     if(dr<0||right>1280)near++;
     expected++;
     requireTrue(project([0,.178,s])[1]>80&&y+4*48<650,'step or names outside safe area');
   }
   previous=a;
 }
 let incidence=pins.slice(0,4).map(([name,z,t])=>[name,state(t).plane(z)]);
 return {fps,pins,normal:n,frames,checks:{cuts,near,far,expected,incidence}};
}
const result=check();
let minTipY=720;
result.height=result.frames.map(([t])=>{
  const [h]=spline([[125.9,.178],[128,.46],[130,.685],[132,.847],[134,1.145],[139,1.94]],t);
  if(t>=124&&t<=140)minTipY=Math.min(minTipY,state(t).project([0,h,0])[1]);
  return h;
});
requireTrue(minTipY>85,'The discovery runs out of frame');
result.checks.minTipY=minTipY;

const {cuts,near,far,expected,incidence}=result.checks;
requireTrue(near===expected&&far===expected,'The shaft ends in frame during the ride');
requireTrue(cuts.length===2&&cuts[0][1]==='in'&&cuts[1][1]==='out'&&
  cuts[0][0]>pins[0][2]+2&&cuts[0][0]<60&&cuts[1][0]>152,'Wrong shell crossing');
for(const [family,z,t] of pins){
  requireTrue(Math.abs(state(t).s-z)<1e-5,family+' contact is displaced');
}
for(const [name,angle] of incidence)
  requireTrue(angle>=27&&angle<30,name+' grid seen too steeply');
let minMargin=Infinity;
for(let f=6*fps;f<51*fps;f++){
  const a=state(f/fps), [x,y,d]=a.project([0,0,a.hub]);
  minMargin=Math.min(minMargin,x,y,1280-x,720-y);
  requireTrue(d>0&&minMargin>95,'Lost the original boat hub before returning');
}
result.checks.minHubMargin=minMargin;
result.checks.numberOfFrames=result.frames.length;
result.checks.carrierDepthAt40=state(40).project([0,0,state(40).s])[2];
result.checks.diameterRatioAt40=(1280-640+F*Math.tan(32*deg)/Math.cos(3*deg))/
 (F*Math.tan(32*deg)/Math.cos(3*deg)-640);
// Coarse projected bounds for the sibling traces at naming time. Blender
// will additionally check the real font, z-order and perceived contrast.
const readings=[['house',20.93,[-.023,-.465,.32],61.45,66.5],
  ['new',0,[-.798,.423,-.8],118.0,121.21],
  ['useful',0,[-.31,.51,-.73],118.72,121.21],
  ['clever',0,[.221,.425,-.57],119.44,121.21]];
result.readings=readings;
// Perspective checks for the teaching labels at a 1280 x 720 review size.
// These are padded planning boxes. The Blender pass measures the real glyphs.
const view={
  fleetSize:44, boatWide:[104,0], houseWide:[96,-32], fleet:[
    ['canoe',[-.486,.136,.151],[26,-34],43,51.5],
    ['kayak',[-.417,.243,.052],[0,37],45,51.5],
    ['houseboat',[.238,-.050,.139],[0,-98],47.1,51.5]],
  recall:{kayak:[9.55,16.15,-56,42],canoe:[11.14,16.38,-53,-43],houseboat:[12.9,16.65,94,0]},
  family:[['invention',71.55],['idea',95.1],['noun',109.38]],familyY:[108,157,206], familyExit:[124.25,125.65],
  kinds:[['word pieces',.22,127.7,-143],['endings',.46,129.5,-143],['noun-forming endings',.78,132.3,-209]],
  kindExit:[138.15,139.65],
  peers:[['-ity',[.47,.45,.55]],['-ment',[-.1,.05,1.30]]],
  peerExit:[139.35,140.54], stepExit:[138.5,139.9],
  formExit:[69.0,121.18,121.18,121.18],
};
result.view=view;
// Follow the same equal-area spiral and address constraint as word_sphere.py.
// House is the second constrained word, immediately after boat.
function housePoint(count) {
  const a=-17*deg,b=14*deg,want=[Math.cos(a)*Math.cos(b),Math.sin(a)*Math.cos(b),Math.sin(b)];
  const u=1-1/count,v=Math.sqrt(1-u*u);
  let best=-Infinity,tip;
  for(let i=1;i<count;i++){
    const x=1-(2*i+1)/count,theta=i*Math.PI*(3-Math.sqrt(5));
    const y=Math.sqrt(1-x*x)*Math.cos(theta),z=Math.sqrt(1-x*x)*Math.sin(theta);
    const p=[u*x+v*y,u*y-v*x,z];
    if(dot(p,want)>best){best=dot(p,want);tip=[-p[2]*L,p[1]*L,p[0]*L];}
  }
  return tip;
}
const house=housePoint(500);
result.house=house;
// Match family08.bearing() including its terminal head overlap. The small
// quality step glides from the visible tip to the hub on this exact support.
function support(tip){
  const c=[0,0,length(tip)*.19];
  const stop=plus(tip,unit(plus(tip,c,-1)),.004*(2-10.95));
  const positions=[],dist=[0];
  for(let i=0;i<=240;i++){
    const s=i/240,p=plus(c.map(v=>2*v*s*(1-s)),stop,s*s);
    if(i)dist.push(dist.at(-1)+length(plus(p,positions.at(-1),-1)));
    positions.push(p);
  }
  const poly=Array.from({length:81},(_,i)=>{
    const d=dist.at(-1)*i/80;
    const j=Math.max(1,dist.findIndex(r=>r>=d-1e-9));
    return plus(positions[j-1],plus(positions[j],positions[j-1],-1),(d-dist[j-1])/(dist[j]-dist[j-1]));
  });
  poly[79]=plus(stop,unit(plus(tip,c,-1)),-dist.at(-1)/80);
  poly.push(tip);
  return progress=>{
    const f=(poly.length-1)*(1-progress),k=Math.min(poly.length-2,Math.floor(f));
    return plus(poly[k],plus(poly[k+1],poly[k],-1),f-k);
  };
}
const adj=[-.1250180537707122,.3408240030275149,-.5454324203709236];
result.adj=adj;
const tracks=readings.map((r,i)=>{
 if(!i)return support(r[2]);
 const inside=support(plus(r[2],adj,-1)),outside=support(adj);
 return v=>v<.54?plus(adj,inside(v/.54)):outside((v-.54)/.46);
});
const details=[
 ['design',11.45,[-.36,.26,.31],86.4,92.8,35],
 ['plan',11.45,[-.01,.17,.26],87.3,93.9,35,0,52],
 ['story',11.45,[.49,.222,.084],88.3,94.7,35,0,58],
 ['sailor',4.68,[-.32,.198,.23],105.32,108.14,38],
 ['harbor',4.68,[.034,.238,.06],105.83,108.5,38],
 ['anchor',4.68,[.33,.254,.26],106.36,109.4,38],
 ['adjectives',0,adj,113.6,117.76,34,0,-88],
 ['verbs',0,[-0.10319862601788447,-0.2911622867920853,0.21154178390574352],116.46,118,34,0,-47],
];result.details=details;
function labels(i) {
  const a=state(i/fps),{t,s}=a, boxes=[];
  const put=(name,p,offset,size,start,end)=>{
    if(i<Math.round(start*fps)||i>=Math.round(end*fps))return;
    const [x0,y0,d]=a.project(p);
    const x=x0+offset[0], y=y0-offset[1];
    const w=size*[...name].reduce((sum,c)=>sum+('iltfj'.includes(c)?.39:'mw'.includes(c)?.9:' -'.includes(c)?.38:.61),0)/2+3;
    const h=.45*size+2;
    boxes.push({name,x,y,d,w,h,edge:Math.min(x-w,1280-x-w,y-h,720-y-h)});
  };
  put('boat',[0,0,s],[0,-52-10*ramp(t,125.7,127.4)],56,6.8,133);
  put('boat',[0,0,L],view.boatWide,56,155.6,176);
  put('boat',[0,0,L],[0,45],38,145.2,149.8);
  put('house',house,view.houseWide,36,158,176);
  put('boatness',[0,.178,L],[0,51],51,14,33.6);
  put('ness',[0,result.height[i],s],[86,-33],46,21.4,view.stepExit[1]);
  view.family.forEach(([w,start],j)=>{
    const [name,z,meet]=pins[j+1];
    requireTrue(w===name,'wrong family order');
    put(w,[0,0,t<meet?z:s],[0,-view.familyY[j]],41,start,view.familyExit[1]);
  });
  for(const [word,[x,y,z],off,begin,end] of view.fleet){
    const tip=[x*.95,y*.72,z*.95+result.frames[i][3]];
    const [first,last,dx,dy]=view.recall[word];
    put(word,tip,[dx,dy],view.fleetSize,first,last);
    put(word,tip,off,view.fleetSize,begin,end);
  }
  readings.forEach(([word,z,where,read,move],j)=>{
    const t0=j?113.45+j*.32:read-2.45,meet=j?124:73;
    put(word,plus([0,0,z],where),[0,-36],36,t0+1,move+(j?-.03:.54));
    put(word+'ness',plus([0,.178,z],tracks[j](ramp(t,move,meet))),[0,28],34,read,view.formExit[j]);
  });
  for(const [name,z,v,b,e,h,x=0,y=34] of details)put(name,plus([0,0,z],v),[x,y],h,b,e);

  for(const [name,h,start,dx] of view.kinds)
    put(name,[0,h,0],[dx,0],34,start,view.kindExit[1]);
  view.peers.forEach(([name,off],j)=>put(name,plus([0,.78,0],off),[37,24],36,135.1+1.19*j,view.peerExit[1]));
  return boxes;
}
function audit() {
 const errors={},edge={},seen={};let tested=0;
 const bad=(name,i)=>{let t=i/fps;errors[name]??=[t,t,0];errors[name][1]=t;errors[name][2]++};
 for(let i=6*fps;i<result.frames.length;i++){
   const b=labels(i);
   b.forEach(({name,x,y,d,w,h,edge:e},j)=>{
     tested++;
     seen[name]=(seen[name]||0)+1;
     edge[name]=Math.min(edge[name]??Infinity,e);
     if(d<=0||e<28)bad('border '+name,i);
     for(let k=0;k<j;k++){
       const r=b[k];
       if(Math.abs(x-r.x)<w+r.w+4 && Math.abs(y-r.y)<h+r.h+2)bad(name+' / '+r.name,i);
     }
   });
 }
 return {errors,edge,tested,seen};
}

const layoutAudit=audit();
requireTrue(!Object.keys(layoutAudit.errors).length,'Projected name bounds: '+JSON.stringify(layoutAudit.errors));
result.checks.nameSamples=layoutAudit.tested;
result.checks.leastNameMargin=Math.min(...Object.values(layoutAudit.edge));
result.checks.namedItems=Object.keys(layoutAudit.seen).length;
result.contacts={};
for(const [index,[word,z,where,read,move]] of readings.entries()){
  const end=index?124:73;
  const points=[];
  for(let i=Math.round(move*fps);i<=Math.round((end+.8)*fps);i++){
    const t=i/fps,s=result.frames[i][1];
    const pos=t>=end?[0,0,s-z]:tracks[index](ramp(t,move,end));
    // The adjective steps ride alongside their common support. Keep three
    // equal vectors distinguishable until their bases reach the shared hub.
    if(index && t<end)pos[0]+=(index-2)*.058*ramp(t,122.17,122.64)*(1-ramp(t,123.38,124));
    if(t>=end)requireTrue(length(plus(pos,[0,0,z-s]))<1e-7,'Released '+word+' early');
    points.push([t,...pos]);
  }
  result.contacts[word]=points;
}
// Same shaft, viewed from inside the sphere in the outward direction.
// Keep the lamp in front of the lens while the tip recedes 32 units.
let interior=0;
for(let i=145.2*fps;i<149*fps;i++) {
 const a=state(i/fps), tip=a.project([0,0,L]), base=a.project([0,0,0]);
 requireTrue(length(a.eye)<1.4 && tip[2]>30 && base[2]>.75
  && tip[0]<1110 && base[0]>350 && tip[0]-base[0]>280,'lost inside view');
 interior++;
}
result.checks.insideSamples=interior;
result.checks.contactSamples=Object.values(result.contacts).reduce((s,a)=>s+a.filter(r=>r[0]>=a.at(-1)[0]-.801).length,0);
if(typeof module!=='undefined')module.exports={result,state,labels,spline,check};
if(typeof module!=='undefined'&&require.main===module){
  const fs=require('node:fs'),path=require('node:path');
  const spec=name=>JSON.parse(fs.readFileSync(path.join(__dirname,'../unit10-build/spec',name+'.json'),'utf8'));
  const first=require('../r2/english.cjs');
  result.first=first(spec('entrance').shared_scene,spec('camera').rail,
    {F,deg,unit,plus,dot,length,ramp,spline,camera,state,requireTrue});
  result.checks.english=result.first.report;
  result.checks.totalFrames=result.checks.numberOfFrames+fps*result.first.lead;
  fs.writeFileSync(path.join(__dirname,'blocking.json'),JSON.stringify(result));
  console.log(JSON.stringify(result.checks,null,2));
}
