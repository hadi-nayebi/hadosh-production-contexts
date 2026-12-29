'use strict';
// Run with node tree_tests.cjs in this directory. No dependencies or Blender.
// Tests use the checked-in atlas, compare a fresh solve and perturb independent
// copies. This does not mutate any scene, input, or output on disk.
const atlas=require('./tree_r3.cjs');
const data=require('./tree_data.json');
const requireTrue=(c,msg)=>{if(!c)throw new Error(msg)};
function path(graph,word){
  const result=[];
  for(let k='word:'+word;k;){
    result.push(k);
    k=k==='word:boat'?atlas.boatPath[4]:graph.nodes[k].parent;
    requireTrue(result.length<=6,'unexpected ancestor depth for '+word);
  }
  return result.reverse();
}
function coordinates(graph){
  // The coordinates of the first outgoing branch at each map are local
  // differences. An unvisited map contributes no coordinates to a word.
  // The three dimensions of the final image are a separate drawing space.
  return graph.words.map(({word})=>{
    const route=path(graph,word), row=Array(51).fill(0);
    for(let j=1;j<route.length;j++){
      const map=graph.nodes[route[j-1]];
      if(!map.axes)continue;
      const delta=map.projection[route[j]];
      map.axes.forEach((id,k)=>row[id-1]=delta[k]);
    }
    return row;
  });
}
function rank(rows){
  const columns=[];
  for(let j=0;j<rows[0].length;j++){
    const v=rows.map(row=>row[j]);
    for(const b of columns){
      const d=b.reduce((s,x,i)=>s+x*v[i],0);
      for(let i=0;i<v.length;i++)v[i]-=d*b[i];
    }
    const length=Math.hypot(...v);
    if(length>1e-7)columns.push(v.map(x=>x/length));
  }
  return columns.length;
}
function inspect(graph){
  const stats=atlas.verify(graph);
  const matrix=coordinates(graph);
  requireTrue(matrix.length===500&&matrix.every(r=>r.length===51),'chart mismatch');
  const independent=rank(matrix);
  requireTrue(independent===51,'redundant channel');
  const house=path(graph,'house');
  requireTrue(house.length===5&&house.slice(0,4).every((k,i)=>k===atlas.boatPath[i]),'fork drift');
  const boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat cutter carrack trireme'.split(' ');
  const english='age boat brick glass house patrol size speed sport stone transport water wood'.split(' ');
  for(const w of english.concat(boats,['engine','wheel','tool','bridge'])){
    const row=graph.words.find(v=>v.word===w),route=path(graph,w);
    requireTrue(row&&graph.nodes['word:'+w].featured,'hidden or lost word '+w);
    requireTrue(route[1]==='grammar:nouns','English role '+w);
    requireTrue(row.path.slice(0,-1).join('/')===graph.nodes['word:'+w].parent.split(':')[1],'two parents '+w);
  }
  for(const w of boats){
    requireTrue(path(graph,w)[4]===atlas.boatPath[4],'fleet membership '+w);
  }
  for(const w of ['new','useful','clever']){
    requireTrue(path(graph,w)[1]==='grammar:adjectives','role drift '+w);
  }
  for(const w of ['design','plan','story']){
    const route=path(graph,w);
    requireTrue(route[2]===atlas.boatPath[2]&&route[3]!==atlas.boatPath[3],'idea role '+w);
  }
  const trios={sailor:'person',harbor:'place',anchor:'thing'};
  for(const [w,family] of Object.entries(trios)){
    requireTrue(path(graph,w)[2]==='meaning:nouns/'+family,'noun meeting '+w);
  }
  const auxiliaries=['ness','boatness','houseness','newness','usefulness','cleverness'];
  requireTrue(!auxiliaries.some(w=>graph.nodes['word:'+w]),'constructed example counted');
  return {...stats,independent};
}
function main(){
  const stats=inspect(data),fresh=atlas.solve();
  const reduced=x=>JSON.stringify(x,(k,v)=>typeof v==='number'?+v.toFixed(7):v);
  requireTrue(reduced(data)===reduced(fresh),'stale drawing data');
  const cases=[
    ['lost foreground word',g=>g.nodes['word:boat'].featured=false],
    ['bad coordinate',g=>g.nodes['grammar:nouns'].projection['meaning:nouns/idea']=[1,1,1]],
    ['repeated channel',g=>g.nodes['grammar:verbs'].axes[0]=1],
    ['duplicate address',g=>g.nodes['word:house'].address=0],
    ['untrimmed fork',g=>g.spurs[2].points[3]=[31,31,31]],
    ['changed fork',g=>g.nodes['word:house'].parent='grammar:nouns'],
    ['trireme under houses',g=>g.nodes['word:trireme'].parent='neighborhood:nouns/idea/invention/house'],
    ['stale age path',g=>g.words.find(v=>v.word==='age').path[2]='design'],
    ['premature adjective',g=>g.nodes['word:new'].parent='grammar:nouns']
  ];
  const rejected=[];
  for(const [name,change] of cases){
    const g=JSON.parse(JSON.stringify(data));
    change(g);
    try{inspect(g)}
    catch(e){rejected.push(name);continue}
    throw new Error('undetected corruption: '+name);
  }
  return {...stats,rejected};
}
module.exports={coordinates,rank,path,inspect,main};
if(require.main===module)console.log(JSON.stringify(main(),null,2));
