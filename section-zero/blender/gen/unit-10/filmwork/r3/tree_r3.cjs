'use strict';
// Direction • Word sphere R3 — portable drawing specification and checks.
// node tree_r3.cjs --check                   (no dependencies)
// node tree_r3.cjs --write                   regenerate tree_data.json
// A fictional coordinate atlas for teaching. Each spelling has one selected
// use. Family labels are a different namespace from surface word entries.
const R=32.42840701566277, radii=[0,4.68,11.45,20.93,28.66,R];
const roles={
  nouns:[65,10,'#ffbd69'],verbs:[-54,16,'#64d7ff'],
  adjectives:[148,11,'#69e7c0'],adverbs:[-128,-10,'#b59cf5'],
  pronouns:[112,61,'#f88ca8'],determiners:[42,-59,'#9be6ae'],
  prepositions:[-163,-53,'#71b6ff'],conjunctions:[-98,70,'#f39b76'],
  interjections:[-12,-33,'#ffe184']
};
const chartIds=[
  'grammar:nouns','meaning:nouns/idea','family:nouns/idea/invention',
  'neighborhood:nouns/idea/invention/boat','neighborhood:nouns/idea/invention/house',
  'meaning:nouns/person','meaning:nouns/place','meaning:nouns/thing',
  'grammar:verbs','grammar:adjectives','grammar:adverbs','grammar:pronouns',
  'grammar:determiners','grammar:prepositions','grammar:conjunctions',
  'grammar:interjections','family:nouns/idea/design'
];
// These rows allocate the existing illustration's fixed seats. Four
// replacement samples change parent *after* seating (see linkExamples).
// That keeps every returning word in its original place on the sphere.
const seating=`nouns/idea/invention boat house bridge wheel tool invention engine computer
nouns/idea/invention/boat canoe kayak yacht houseboat cutter galleon speedboat longship coracle ship runabout hovercraft vessel carrack
nouns/idea/invention/house houses cabin cottage hut castle palace apartment villa bungalow mansion trireme chalet
nouns/idea/design design age hull shape blueprint size diagram speed
nouns/idea/plan/outlines plan project schedule route
nouns/idea/plan/objectives patrol sport journey transport
nouns/idea/story/narrative story voyage tale chapter page book sentence
nouns/idea/story/expression paragraph word phrase definition dictionary storybook prompt
nouns/idea/concept idea number thought meaning family direction calculation training language model dimension equation token origin space noun adjective verb suffix grammar
nouns/person/sea sailor captain pilot rower keeper diver passenger explorer
nouns/person/work/craft carpenter builder engineer architect
nouns/person/work/professions artist teacher doctor farmer
nouns/person/kin/immediate mother father sister brother
nouns/person/kin/extended cousin aunt uncle child
nouns/person/community friend neighbor visitor stranger guide musician person poet
nouns/place/coast/maritime harbor dock pier port
nouns/place/coast/shoreline shore bay beach island
nouns/place/water lake sea river ocean stream lagoon pond canal bank
nouns/place/land/wilderness forest desert field meadow
nouns/place/land/terrain summit mountain valley hill
nouns/place/town town city village street school park garden home
nouns/thing/rigging anchor mast rope oar rudder paddle compass flag
nouns/thing/material/elements water air stone timber
nouns/thing/material/substances wood brick glass steel
nouns/thing/container container bottle barrel cup box vase jug basket
nouns/thing/light lantern lamp star candle sun moon dawn torch
nouns/thing/life tree leaf flower root branch seed grass bird
nouns/thing/world thing wave cloud rain wind snow storm sand
verbs/movement/water/passage sail float glide drift
verbs/movement/water/propulsion row steer swim dive
verbs/movement/travel/crossing travel cross crossed walk
verbs/movement/travel/locomotion ride ran run return
verbs/movement/delivery bring carry send pull push pass take move
verbs/action/build/creation build made make draw
verbs/action/build/assembly join combine split spread
verbs/action/handle/handling store hold pick keep
verbs/action/handle/change add put open close
verbs/action/change grow turn bend rise fall change start end
verbs/mind/reason/thought think imagine know guess
verbs/mind/reason/learning remember learn understand calculate
verbs/mind/perception/sensing look see hear feel
verbs/mind/perception/attention find notice watch listen
verbs/mind/language write read say tell describe ask call name
verbs/state/condition is are was were be been have has
verbs/state/time waited wait remain continue stay begin happen become
verbs/state/help will can could should would may do did
adjectives/quality/value useful clever good helpful valuable wise fine excellent
adjectives/quality/age new young old ancient recent modern early fresh
adjectives/quality/character/temperament kind brave gentle calm
adjectives/quality/character/attitude bold curious patient friendly
adjectives/appearance/color white blue green red yellow black purple orange
adjectives/appearance/size/scale big small large tiny
adjectives/appearance/size/length tall short little long
adjectives/appearance/form/shape straight bent round sharp
adjectives/appearance/form/extent flat wide narrow deep
adjectives/relation/distance far near distant local common nearby opposite separate
adjectives/relation/order/sequence first second third final
adjectives/relation/order/relative last next previous middle
adjectives/condition/feel/texture warm cold soft hard
adjectives/condition/feel/weight smooth rough heavy light
adjectives/condition/state/content full empty wet dry
adjectives/condition/state/senses dark bright quiet loud
adverbs/manner/speed slowly quickly carefully softly quietly easily suddenly gently
adverbs/extent/degree very almost really still also even only just
adverbs/location/space here there away inside outside back forward apart
adverbs/sequence/time now then soon later always never again already
pronouns/personal/speaker i me we us you myself ourselves yourself
pronouns/others/third he she it they him her them himself
pronouns/interrogative/reference who what
pronouns/open/people someone anyone everyone nobody
pronouns/open/entities something anything
determiners/quantity/amount a an the some any much many enough
determiners/quantity/selection all both each every
determiners/demonstrative/reference this that these those
determiners/possession/owner my your our his its their
prepositions/location/relation in on at by from to through across
prepositions/location/distance above below under over toward against along beyond
prepositions/link/relation with without for of into around between among
prepositions/sequence/time before after during since until
conjunctions/addition/positive and so
conjunctions/alternative/negative or nor
conjunctions/contrast/qualifier but yet
conjunctions/hypothesis/subordinate if because while although unless whether
interjections/reaction/voice oh wow ah
interjections/greeting/voice hello hey
interjections/reply/voice yes no well`;
const required=`boat house bridge tool wheel computer sail build imagine invention idea story sailor anchor harbor design plan canoe kayak yacht cabin cottage galleon cutter houseboat speedboat houses ship new useful clever
longship coracle runabout hovercraft carrack trireme age patrol size speed sport transport engine brick glass stone wood
a vessel made to travel on water store container the crossed lake before dawn bring keeper home lantern waited far shore bank`.split(/\s+/);
const targets={
  boat:[0,0],house:[-17,14],canoe:[15,10],kayak:[20,17],
  yacht:[24,-6],idea:[44,-13],invention:[11,-12],vessel:[8,-7],
  houses:[-21,7],cabin:[-14,27],cottage:[-25,18],castle:[-24,32],
  hut:[-6,16],new:[133,17],useful:[157,6],clever:[171,19]
};
const boatPath=['origin',...chartIds.slice(0,4),'word:boat'];
const mul=(a,s)=>a.map(x=>s*x);
const add=(a,b,s=1)=>a.map((x,i)=>x+s*b[i]);
const diff=(a,b)=>add(a,b,-1);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const norm=a=>Math.sqrt(dot(a,a));
const unit=a=>mul(a,1/norm(a));
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const mix=(a,b,t)=>add(mul(a,1-t),b,t);
const clamp=(a,b,c)=>Math.max(a,Math.min(b,c));
const origin=[0,0,0],rad=Math.PI/180;
function bearing([az,el]){
  az*=rad;el*=rad;
  return [Math.cos(az)*Math.cos(el),Math.sin(az)*Math.cos(el),Math.sin(el)];
}
function slerp(a,b,t){
  const q=clamp(-1,dot(a,b),1);
  if(q>.99995)return unit(mix(a,b,t));
  const f=Math.acos(q);
  return mul(add(mul(a,Math.sin((1-t)*f)),b,Math.sin(t*f)),1/Math.sin(f));
}
function invariant(v,msg){ if(!v)throw new Error(msg); }
function score(text){
  // A stable, local drawing variation. No external state or seeded runtime.
  let h=1723;
  for(const x of text)h=Math.imul(h^x.charCodeAt(0),16777619)>>>0;
  return Math.sin(h*1.0011)*.5+.5;
}
function frame(d){
  const u=unit(cross(d,Math.abs(d[2])<.86?[0,0,1]:[0,1,0]));
  return [u,cross(d,u),d];
}
function orbit(d,t){
  const [u,v]=frame(d);
  return add(mul(u,Math.cos(t)),v,Math.sin(t));
}
function surface(n){
  const c=1-1/n,s=Math.sqrt(1-c*c);
  return Array.from({length:n},(_,i)=>{
    if(!i)return [1,0,0];
    const x=1-(2*i+1)/n,theta=i*Math.PI*(3-Math.sqrt(5));
    const y=Math.sqrt(1-x*x)*Math.cos(theta),z=Math.sqrt(1-x*x)*Math.sin(theta);
    return [c*x+s*y,c*y-s*x,z];
  });
}
function hierarchy(){
  const nodes={origin:{parent:null,role:null,level:0,count:0}},words=[];
  const formats=['grammar:','meaning:','family:','neighborhood:'];
  for(const line of seating.split('\n')){
    const [route,...entries]=line.split(' '),parts=route.split('/');
    for(const word of entries){
      let parent='origin';
      nodes[parent].count++;
      for(let j=0;j<parts.length;j++){
        const k=formats[j]+parts.slice(0,j+1).join('/');
        const r=nodes[k]??={parent,role:parts[0],level:j+1,count:0};
        r.count++;parent=k;
      }
      const id='word:'+word;
      invariant(!nodes[id],'duplicate spelling '+id);
      nodes[id]={parent,role:parts[0],level:5,count:1};
      words.push({word,path:parts.concat(word)});
    }
  }
  // The drawing shares a physical neighborhood on the route to boat. Its
  // semantic parent is still invention, exactly as on the original asset.
  const isPrimary=w=>required.includes(w)||w in targets;
  const rank=w=>isPrimary(w)?-1:score('ink'+w);
  const order=words.map(t=>t.word).sort((a,b)=>rank(a)-rank(b));
  for(const [j,w] of order.entries()){
    let k='word:'+w;
    while(k){
      const r=nodes[k];
      if(j<313)r.featured=true;
      k=r.parent;
    }
  }
  for(const row of words)row.visual_priority=isPrimary(row.word)?3:nodes['word:'+row.word].featured?2:0;
  chartIds.forEach((k,i)=>{nodes[k].axes=[3*i+1,3*i+2,3*i+3]});
  return {schema:'Hadosh.Atlas.R3',radius:R,words,nodes};
}


// Within each family, assign a distinct surface address to each word. Greedy
// spherical assignment, followed by capacity-preserving exchanges between
// pairs of groups. Pinned addresses survive every pass down the hierarchy.
function distribute({nodes}){
  const tips=surface(500),kids={},fixed=new Map();
  for(const [k,r] of Object.entries(nodes)){
    if(r.parent)(kids[r.parent]??=[]).push(k);
  }
  const axes={
    [chartIds[1]]:[44,-13],[chartIds[2]]:[11,-12],
    [chartIds[3]]:[17,5],[chartIds[4]]:[-8,8],
    [chartIds[16]]:[44,-13]
  };
  for(const role in roles)axes['grammar:'+role]=roles[role];
  for(const [word,angles] of Object.entries(targets)){
    const d=bearing(angles);
    let best=-Infinity,address;
    for(const [i,v] of tips.entries()){
      const q=dot(v,d);
      if(!fixed.has(i)&&q>best){address=i;best=q}
    }
    const path=[];
    for(let k='word:'+word;k;k=nodes[k].parent)path.unshift(k);
    fixed.set(address,path);
  }
  const mean=ids=>unit(ids.reduce((v,i)=>add(v,tips[i]),origin));
  const affinity=(a,b)=>dot(tips[a],b);
  function lay(k,ids){
    const node=nodes[k];
    invariant(node.count===ids.length,'wrong capacity at '+k);
    const d=node.level===0?origin:axes[k]?bearing(axes[k]):mean(ids);
    node.xyz=mul(d,radii[node.level]);
    if(node.level===5){node.address=ids[0];return}
    const reserved=new Map();
    for(const i of ids){
      const path=fixed.get(i);
      if(path)reserved.set(i,path[path.indexOf(k)+1]);
    }
    const order=kids[k].slice().sort((x,y)=>nodes[y].count-nodes[x].count);
    const free=ids.filter(i=>!reserved.has(i));
    const centers={};
    for(const c of order){
      const locked=ids.filter(i=>reserved.get(i)===c);
      if(axes[c])centers[c]=bearing(axes[c]);
      else if(locked.length)centers[c]=mean(locked);
    }
    const seats=free.slice();
    for(const c of order){
      if(centers[c])continue;
      const present=Object.values(centers);
      const gain=i=>present.length?-Math.max(...present.map(p=>affinity(i,p))):affinity(i,d);
      let seat=0;
      for(let j=1;j<seats.length;j++)if(gain(seats[j])>gain(seats[seat]))seat=j;
      centers[c]=tips[seats.splice(seat,1)[0]];
    }
    let bins;
    for(let pass=0;pass<3;pass++){
      bins=Object.fromEntries(order.map(c=>[c,[]]));
      for(const [i,c] of reserved)bins[c].push(i);
      const available=new Set(free),pairs=[];
      for(const i of free)for(const c of order)pairs.push([i,c,affinity(i,centers[c])]);
      pairs.sort((a,b)=>b[2]-a[2]);
      for(const [i,c] of pairs){
        if(available.has(i)&&bins[c].length<nodes[c].count){
          bins[c].push(i);available.delete(i);
        }
      }
      invariant(!available.size,'unplaced words');
      function swap(a,b){
        let best=-Infinity,index;
        for(let j=0;j<bins[a].length;j++){
          const i=bins[a][j];if(reserved.has(i))continue;
          const cost=affinity(i,centers[b])-affinity(i,centers[a]);
          if(cost>best){best=cost;index=j}
        }
        return [best,index];
      }
      for(let step=0;step<18;step++){
        let improved=false;
        for(const [j,a] of order.entries())for(const b of order.slice(j+1)){
          const [delta,i]=swap(a,b),[other,h]=swap(b,a);
          if(delta+other>1e-7){
            [bins[a][i],bins[b][h]]=[bins[b][h],bins[a][i]];
            improved=true;
          }
        }
        if(!improved)break;
      }
      for(const c of order){
        const target=mean(bins[c]);
        centers[c]=axes[c]?slerp(bearing(axes[c]),target,.39):target;
      }
    }
    for(const c of order)lay(c,bins[c]);
  }
  lay('origin',tips.map((_,i)=>i));
  return kids;
}


// The station coordinates and the unbent basis remain untouched. Only the
// displayed local projections turn back, peel away or terminate early.
function parentOf(k,nodes){return k==='word:boat'?boatPath[4]:nodes[k].parent;}
function layout(data){
  const {nodes}=data,kids={};
  for(const k in nodes)if(k!=='origin')(kids[parentOf(k,nodes)]??=[]).push(k);
  data.spurs=[];
  for(const [k,children] of Object.entries(kids)){
    if(k==='origin')continue;
    const r=nodes[k],p=r.xyz,d=unit(p),[u,v]=frame(d);
    const tilt=score('roll '+k)*Math.PI*2;
    const a=orbit(d,tilt),b=cross(d,a);
    if(r.axes){
      // Every advertised map has its own three measured local coordinates.
      // These are a stitched display of local frames, not a 51-D embedding.
      r.frame=[a,b,d];
      r.projection={};
      for(const child of children){
        const delta=diff(nodes[child].xyz,p);
        r.projection[child]=r.frame.map(axis=>dot(axis,delta));
      }
    }
    const sorted=children.slice().sort((x,y)=>score(x)-score(y));
    let index=0;
    for(const c of sorted){
      if(boatPath.includes(c)||c==='word:house')continue;
      const target=nodes[c],q=target.xyz,dir=unit(q),h=norm(diff(q,p));
      const lateral=diff(dir,mul(d,dot(d,dir)));
      const side=norm(lateral)>.001?unit(lateral):a;
      const offset=clamp(1.2,h*.38,r.level===1?3.15:5.85);
      // Distribute the first tangents across the full local sphere. Some
      // start inward and turn around before they reach the outer shell.
      const turn=index%3===1&&children.length>2;
      const bend=turn?-.82-.34*score('bend '+c):.31+score('rise '+c);
      const roll=(score('roll '+c)-.5)*1.45;
      const side0=add(side,cross(d,side),roll);
      const h1=add(p,unit(add(side0,d,bend)),offset*(turn?1.21:1));
      const end=clamp(1.15,.31*h,4.25);
      const h2=add(q,dir,-end);
      target.control=[h1,h2];
      target.returns=turn;
      index++;
    }
    // A fine pruned fork is printed separately from the counted word paths.
    // Its first branch points back into the sphere. Small families also get
    // lateral stems, giving every origin a genuinely three-dimensional fan.
    const size=clamp(1.02,norm(p)*.18,3.85);
    const count=Math.max(1,4-children.length);
    for(let j=0;j<count;j++){
      const az=tilt+2*Math.PI*j/(count+1);
      const side=orbit(d,az),across=cross(d,side);
      const inward=j===0;
      const along=inward?-.54:j===1?.59:.09;
      const len=size*(.66+.48*score('fork '+k+j));
      const axis=unit(add(side,d,along));
      const tip=add(p,axis,len);
      const width=clamp(.027,.007*Math.sqrt(r.count)+.015,.087);
      const base={key:k,points:[p,add(p,unit(add(side,d,inward?-1.28:along)),len*.44),
        add(tip,axis,-.24*len),tip],radius:width,fork:j,order:0};
      data.spurs.push(base);
      for(const sign of [-1,1]){
        const out=unit(add(add(side,across,sign*.94),d,sign*.45));
        const child=add(tip,out,len*(.55+.33*score(k+j+sign)));
        const twig={key:k,points:[tip,add(tip,axis,len*.22),add(child,out,-len*.23),child],
          radius:width*.68,fork:j,order:1};
        data.spurs.push(twig);
        if(sign===1&&j===0&&score(k)>.65){
          for(const s of [-1,1]){
            const budDir=unit(add(out,across,s*.89));
            const bud=add(child,budDir,len*.43);
            data.spurs.push({key:k,points:[child,add(child,out,len*.13),
              add(bud,budDir,-len*.14),bud],radius:width*.39,fork:j,order:2});
          }
        }
      }
    }
  }
}
function cubic([p,a,b,q],t){
  const ab=mix(a,b,t);
  return mix(mix(mix(p,a,t),ab,t),mix(ab,mix(b,q,t),t),t);
}
function segment(p,q,t){
  const r0=norm(p),r1=norm(q);
  return r0===0?mul(q,t):mul(slerp(unit(p),unit(q),t*t*(3-2*t)),r0+(r1-r0)*t);
}
function lines(data){
  const {nodes,spurs}=data,out=[];
  for(const [k,r] of Object.entries(nodes)){
    if(k==='origin')continue;
    const parent=parentOf(k,nodes),p=nodes[parent].xyz,q=r.xyz,role=r.role;
    const level=r.level,featured=!!r.featured;
    const n=r.control?32:48;
    const points=Array.from({length:n+1},(_,i)=>r.control?
      cubic([p,...r.control,q],i/n):segment(p,q,i/n));
    const radius=(.059*Math.sqrt(r.count)+.021*(5-level))*(featured?1:.57);
    out.push({key:k,parent,role,level,featured,pruned:false,radius,points});
  }
  for(const s of spurs){
    const r=nodes[s.key];
    out.push({key:s.key,parent:s.key,role:r.role,level:r.level,featured:false,
      pruned:true,radius:s.radius,order:s.order,
      points:Array.from({length:13},(_,i)=>cubic(s.points,i/12))});
  }
  return out;
}
// These slots used to depict a tent and three drawings. They now
// supply one more boat and three measurable concepts. Only the last
// edge changes. Both sides must share the very same grandparent.
function linkExamples({nodes,words}){
  const move=(word,destination)=>{
    const row=words.find(w=>w.word===word),tip=nodes['word:'+word];
    const first=nodes[tip.parent],second=nodes[destination];
    invariant(first.parent===second.parent&&first.level===second.level,'unexpected slot '+word);
    first.count--;second.count++;
    tip.parent=destination;
    row.path=[...destination.split(':')[1].split('/'),word];
  };
  move('trireme',boatPath[4]);
  for(const key of ['age','size','speed'])move(key,'family:nouns/idea/concept');
}
function solve(){
  const data=hierarchy();distribute(data);linkExamples(data);layout(data);
  return data;
}


function verify(data){
  const {nodes,words,spurs}=data,L=lines(data);
  const tips=Object.values(nodes).filter(r=>r.level===5);
  const centers=Object.entries(nodes).filter(([k,v])=>v.level>0&&v.level<5);
  invariant(tips.length===500&&words.length===500,'vocabulary size');
  invariant(new Set(words.map(r=>r.word)).size===500,'spelling collision');
  invariant(new Set(tips.map(t=>t.address)).size===500,'address collision');
  invariant(tips.filter(r=>r.featured).length===313,'foreground count');
  invariant(centers.length===147,'family count');
  invariant(new Set(tips.map(r=>r.role)).size===9,'trunks');
  invariant(boatPath.every((k,j)=>!j||parentOf(k,nodes)===boatPath[j-1]),'boat path');
  invariant(nodes['word:house'].parent===boatPath[3]&&nodes['word:house'].address===14,'house split');
  invariant(nodes['word:boat'].address===0,'boat pole');
  for(const w of required)invariant(nodes['word:'+w]?.featured,'missing key word '+w);
  let cosine=-1;
  for(const [i,t] of tips.entries()){
    invariant(Math.abs(norm(t.xyz)-R)<1e-9,'tip off sphere');
    for(const b of tips.slice(0,i))cosine=Math.max(cosine,dot(t.xyz,b.xyz)/(R*R));
  }
  const separation=Math.acos(cosine)/rad;
  invariant(separation>5,'overlapping addresses');
  const rank=vs=>{
    let v=0;
    for(const x of vs)for(const y of vs)for(const z of vs)v=Math.max(v,Math.abs(dot(x,cross(y,z))));
    return v;
  };
  let minVolume=1,axes=new Set();
  for(const [key,r] of centers){
    // Independent of the chosen viewpoint, each origin must have both an
    // inward and an outward departure, and at least one non-planar triple.
    const starts=L.filter(x=>x.parent===key&&(!x.pruned||x.order===0))
       .map(x=>unit(diff(x.points[1],r.xyz)));
    const signs=starts.map(v=>dot(unit(r.xyz),v));
    invariant(Math.min(...signs)<-.05&&Math.max(...signs)>.05,'one-sided fan '+key);
    const v=rank(starts);
    minVolume=Math.min(minVolume,v);
    invariant(v>.035,'flat fan '+key);
    if(!r.axes)continue;
    invariant(r.axes.length===3,'frame cardinality');
    for(const i of r.axes)axes.add(i);
    invariant(rank(Object.values(r.projection).map(unit))>.04,'degenerate map '+key);
    for(const [child,coeff] of Object.entries(r.projection)){
      const pos=coeff.reduce((p,x,i)=>add(p,r.frame[i],x),r.xyz);
      invariant(norm(diff(pos,nodes[child].xyz))<1e-9,'wrong chart registration');
    }
  }
  invariant(axes.size===51&&Math.max(...axes)===51,'chart coverage');
  let reversals=0;
  for(const l of L){
    const p=l.points;
    invariant(p.every(q=>q.every(Number.isFinite)&&norm(q)<=R+1e-9),'envelope violation');
    if(l.pruned){
      invariant(norm(p.at(-1))<R-.1,'untrimmed fork');
      continue;
    }
    invariant(norm(diff(p[0],nodes[l.parent].xyz))<1e-9,'missed junction');
    invariant(norm(diff(p.at(-1),nodes[l.key].xyz))<1e-9,'incorrect endpoint');
    if(p.some((q,i)=>i>0&&norm(q)<norm(p[i-1])-1e-5))reversals++;
  }
  invariant(reversals>=150,'local reversals lost');
  return {words:tips.length,foreground:313,localOrigins:centers.length,fullSegments:L.length-spurs.length,
    prunedSegments:spurs.length,inwardThenOutward:reversals,chartAxes:axes.size,
    minimumFanVolume:+minVolume.toFixed(5),minSurfaceDegrees:+separation.toFixed(4)};
}
module.exports={solve,lines,verify,roles,boatPath,chartIds};
if(typeof require!=='undefined'&&require.main===module){
  const fs=require('node:fs'),path=require('node:path');
  const data=solve(),stats=verify(data);
  const target=path.join(__dirname,'tree_data.json');
  const encoded=JSON.stringify(data,null,0)+'\n';
  if(process.argv.includes('--write'))fs.writeFileSync(target,encoded);
  else if(process.argv.includes('--check')){
    const read=JSON.parse(fs.readFileSync(target,'utf8'));
    verify(read);
    // Different libm implementations can move the final decimals.
    function reduced(x){return JSON.stringify(x,(k,v)=>typeof v==='number'?+v.toFixed(7):v)}
    invariant(reduced(read)===reduced(data),'stale drawing data');
  }
  console.log(JSON.stringify(stats,null,2));
}
