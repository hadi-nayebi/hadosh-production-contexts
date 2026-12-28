'use strict';
// The picture uses R2 survey coordinates. No speech text or recording URLs here.
// Map survey time (English join = -14) to a strictly increasing guide clock.
const anchors=[
 [-8.1,1,0],[-4.1,1,.75],[-2.6,1,.96],[7.8,2,0],
 [9.55,2,.13],[11.14,2,.47],[12.9,2,.81],
 [14.3,3,.04],[15.6,3,.55],[17.4,3,.89],[20,4,.22],[22,4,.66],
 [24.5,5,.18],[26,6,.18],[27.5,7,.04],[31,7,.99],[33,8,.36],[34,9,.03],
 [40,9,.85],[42,10,.17],[44.25,11,.10],[46.55,11,.57],[48.8,11,.93],[51,12,.26],
 [56.6,12,.8],[60,13,0],[61.5,15,.25],[63.8,16,.23],[66.5,17,.72],
 [69,18,.34],[71.55,19,.38],[73,20,.64],[77,21,.27],[80,22,.13],[84,23,.6],
 [86.4,24,.03],[87.3,24,.37],[88.3,24,.66],[90,25,.08],[93.1,25,.97],[96,26,.94],
 [99,27,.18],[101,28,.17],[103,29,.13],[105.32,30,.0],[105.83,30,.34],[106.36,30,.68],
 [107.7,31,.32],[109.38,32,.34],[110,33,.72],[111.5,34,.46],[112.5,35,.21],
 [113.6,36,.24],[114.78,37,0],[115.1,37,.32],[115.42,37,.64],[116.02,38,.13],
 [116.46,39,.03],[117,40,.12],[117.62,41,.10],[118,42,.38],[118.72,43,.37],
 [119.44,44,.36],[120,45,.24],[120.8,46,.25],[121.21,47,.07],[123,48,.34],
 [124,49,.54],[125,50,.33],[126,51,.12],[127.6,52,.09],[129.5,53,.12],
 [132.3,53,.63],[134,54,.25],[136,55,.32],[138,56,.14],[139.3,57,.22],
 [142.6,58,0],[145.2,58,.90],[147,59,.08],[149,60,.12],[150,60,.71],
 [155.7,61,.04],[156.6,61,.42],[157.2,61,.67],[157.87,61,.97],
 [158.2,62,.23],[159.1,63,.14],[159.95,64,.18],[160.65,65,.35],[161,66,.08],
 [161.45,67,.02],[161.9,68,.12],[162.6,69,.04],[163.3,70,.14],[164,71,.26],
 [164.56,72,.1],[165.35,73,.17],[166.08,74,.06],[166.98,75,.21],[167.7,76,.02],
 [169,77,.08],[170.3,78,.07],[171.35,79,.14],[172.52,80,.12],[173.18,81,.21],
 [174.37,82,.11],[175.24,83,.05]];
// One-based word positions in the approved cue sheet. Use the marked
// word onset for a junction or a name, even if the sentence is read unevenly.
// Unvoiced staging and calibration signals use the fractions above.
const wordPoses=[
  [51,12,5],[60,13,4],[61.5,15,5],[71.55,19,3],
  [73,20,5],[86.4,24,7],[87.3,24,12],[88.3,24,18],
  [96,26,6],[105.32,30,1],[105.83,30,5],[106.36,30,9],
  [109.38,32,3],[110,33,7],[114.78,37,1],[115.1,37,2],
  [115.42,37,3],[118,42,3],[118.72,43,3],[119.44,44,3],
  [124,49,6],[156.6,61,6],[157.2,61,8],[157.87,61,10],
  [161.45,67,2],
];
const positions=new Map(wordPoses.map(([t,i,w])=>[t,{i,w}]));
const ok=(b,s)=>{if(!b)throw Error(s)};
function conform(cue){
 const {paragraphs:p,fps,totalFrames:n}=cue;
 ok(fps===30&&Number.isInteger(n)&&n>0&&p.length===83,'Wrong speech clock');
 p.forEach(({id,start:a,end:b},i)=>{
   ok(id==='D10.'+String(i+1).padStart(3,'0')&&a>=0&&a<b&&b<=n/30,'Bad paragraph '+id);
   ok(!i||a>=p[i-1].end-1e-6,'Overlapping paragraph '+id);
 });
 ok(p[0].start>=3.5 && p[1].start>=8.5 && p[2].start>=9.5,'Allow the language-space entrance to play first');
 // A connected opening can contain no silence before the fleet.
 // Make room by moving the camera's approach earlier. Do not edit speech.
 const listStart=p[1].start-.32;
 const knots=[[-14,0],[-13.4,.6],...anchors.map(([t,i,u])=>{
    const a=p[i-1];
    if(i===1)return [t,Math.min(a.start+(a.end-a.start)*u,listStart-2.6-(.96-u)*2.0)];
    if(i===2&&u===0)return [t,listStart];
    const at=positions.get(t);
    if(at && a.words && cue.mode!=='synthetic'){
      const word=a.words[at.w-1];
      ok(at.i===i && word && word.start>=a.start && word.start<a.end,'Missing word mark at '+a.id);
      return [t,word.start];
    }
    if((i===2 || i===11 || i===58) && u>0 && a.words){
      const key=i===58?'boat':i===11?(t<45?'canoe':t<47?'kayak':'houseboat'):
                u===.13?'kayak':u===.47?'canoe':'houseboat';
      const word=a.words.find(w=>w.word.toLowerCase().replace(/[^a-z]/g,'')===key);
      if(word && word.start>a.start && word.start<a.end)return [t,word.start];
    }
    return [t,a.start+(a.end-a.start)*u];
 }),[176,n/30]];
 for(let i=1;i<knots.length;i++)ok(knots[i][1]>knots[i-1][1],'Nonmonotone clock near '+knots[i][0]);
 // Shape-preserving Hermite interpolation with exact inherited lead velocity.
 const slopes=knots.slice(1).map(([t,s],i)=>(s-knots[i][1])/(t-knots[i][0]));
 const deriv=knots.map((v,i)=>i<2?1:i===knots.length-1?slopes.at(-1):2/(1/slopes[i-1]+1/slopes[i]));
 function actual(t){
   if(t<=-13.4)return t+14;
   if(t>=176)return n/fps+(t-176);
   const i=knots.findIndex(x=>x[0]>t)-1;
   const [x0,y0]=knots[i],[x1,y1]=knots[i+1],h=x1-x0,r=(t-x0)/h;
   return y0+(y1-y0)*r*r*(3-2*r)+r*(1-r)*h*((1-r)*deriv[i]-r*deriv[i+1]);
 }
 const map=Array.from({length:5701},(_,i)=>actual(i/30-14)*fps+1);
 const minStep=Math.min(...map.slice(1).map((v,i)=>v-map[i]));
 ok(minStep>.01&&Math.abs(map.at(-1)-n-1)<.0001,'Clock folded');
 const frames=Object.fromEntries([51,73,96,110,124,145.2,150,155.7,161.45,169,170.3,171.35].map(t=>[t,1+Math.round(actual(t)*fps)]));
 return {fps,totalFrames:n,knots,map,minStep,frames,paragraphs:p.map(({id,start,end})=>({id,start,end}))};
}
module.exports={conform,anchors,wordPoses};
if(typeof require!=='undefined'&&require.main===module){
 const fs=require('node:fs'),path=require('node:path');
 const src=process.argv[2]; if(!src)throw Error('Provide speech.json');
 const x=conform(JSON.parse(fs.readFileSync(src,'utf8')));
 fs.writeFileSync(path.join(path.dirname(src),'clock.json'),JSON.stringify(x));
 console.log(x.totalFrames,x.frames);
}
