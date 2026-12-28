'use strict';
// Generate Blender's frame table. Node, no packages. Run from filmwork/r2.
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
 [112,4.27],[120,1.03],[122.6,.21],[124,0]];
// t, boat x/y (px), optical depth, side angle, downward pitch, roll.
// First 6 s are joined to the inherited Unit 9 pose natively in Blender.
const shots=[
 [6,478,492,8.8,78,1,40],[9,639,367,8.55,70,2,35],
 [13,810,270,7.65,63,2,27],[16,865,282,6.32,59,2,18],
 [20,905,357,3.45,38,2,6],[24,883,407,1.76,31,2.4,0],
 [30,814,419,1.45,30,2.7,0],[35,769,383,1.38,31,3,0],
 [40,752,357,1.35,32,3,0],[58,752,357,1.35,32,3,0],[66,911,350,1.35,35,3,0],[74,911,350,1.35,35,3,0],[82,974,350,1.35,35,3,0],[96,974,350,1.35,35,3,0],[108,752,357,1.35,42,3,0],[115,752,357,1.35,42,3,0],
 [121,720,383,1.39,35,3,0],[124,678,461,1.44,39,3,0],
 [129,651,523,2.1,48,3,0],[134,572,519,3.78,61,3,0],
 [139,479,495,6.62,72,3.5,0],[142,438,436,11.5,79,4.5,0],
 [147,356,427,43,86,5,0],[152,326,406,79,92,5,0],
 [158,522,365,132,97,2,0],[163,605,350,138,88,-3,0],
 [171,620,360,138.8,79,-2,0],[176,620,360,139,77,-2,0]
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
  const r=R+(L-R)*ramp(t,3,6)-(L-skin)*ramp(t,6,11)+(L-skin)*ramp(t,144,155);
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
   if(t>=40&&t<=115){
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
  cuts[0][0]>pins[0][2]+2&&cuts[0][0]<60&&cuts[1][0]>140,'Wrong shell crossing');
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
  ['new',11.45,[-.08,-.631,.26],83.15,87.5],
  ['useful',11.45,[.53,-.667,.35],84.15,87.5],
  ['clever',11.45,[1.36,-.749,.36],85.15,87.5]];
result.readings=readings;
for(const [name,z,[x,y,d],a,b] of readings){
  for(let i=Math.ceil(a*fps);i<=b*fps;i++){
    const eye=state(i/fps);
    const [u,v]=eye.project([x,y,z+d]);
    const [p,q]=eye.project([x,y+.178,z+d]);
    requireTrue(u>88&&u<1170&&p>88&&p<1170&&q-28>365&&v+36<658,
                'Clipped or crowded '+name+' at '+i);
  }
}
if(typeof module!=='undefined'&&require.main===module){
  const fs=require('node:fs'),path=require('node:path');
  fs.writeFileSync(path.join(__dirname,'blocking.json'),JSON.stringify(result));
  console.log(JSON.stringify(result.checks,null,2));
}
