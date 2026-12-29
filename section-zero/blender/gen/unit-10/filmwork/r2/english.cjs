// The actual English vector and local shell are different landmarks.
// Work in the optical basis used by space10.loc(), with distant origin zero.
function englishReturn(E,rail,{F,deg,unit,plus,dot,length,ramp,spline,camera,state,requireTrue}) {
 const sub=(a,b)=>plus(a,b,-1),times=(a,s)=>a.map(v=>v*s);
 const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
 const T=a=>a[0].map((_,i)=>a.map(col=>col[i]));
 const mv=(q,p)=>q[0].map((_,j)=>q.reduce((sum,column,k)=>sum+column[j]*p[k],0));
 const mm=(q,b)=>b.map(col=>mv(q,col));
 const blend=(a,b,u)=>plus(times(a,1-u),b,u);
 const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],O=[0,0,0],I=[X,Y,Z];
 const basis=E.camera.optical_world.slice(0,3).map(row=>row.slice(0,3));
 const loc=p=>mv(basis,sub(p,E.distant_origin)),mean=loc(E.english_mean),C=loc(E.origin);
 const tips=Object.fromEntries(Object.entries(E.active).map(([k,r])=>[k,loc(r.tip)]));
 const boat=tips.boat,N=unit(sub(boat,C)),meanZ=unit(mean),ex=unit(cross(Y,meanZ));
 const aligned=[ex,cross(meanZ,ex),meanZ],hz=unit(boat),hx=unit(cross(Y,hz)),Q=[hx,cross(hz,hx),hz];
 const xyz=(p,q,target)=>mv(T(q),sub(target,p));
 const project=(p,q,target)=>{const [x,y,z]=xyz(p,q,target);return [640-F*x/z,360+F*y/z,-z]};
 const eye=(q,target,x,y,d)=>plus(target,mv(q,[(640-x)*d/F,(y-360)*d/F,d]));
 function between(a,b,u){
   const base=mm(T(a),b);
   const axis=unit([base[1][2]-base[2][1],base[2][0]-base[0][2],base[0][1]-base[1][0]]);
   const theta=Math.acos(Math.min(1,Math.max(-1,(base[0][0]+base[1][1]+base[2][2]-1)/2)));
   if(theta<1e-8)return a;
   return mm(a,rotation(axis,theta*u));
 }
 function rotation(k,t){
   const c=Math.cos(t),s=Math.sin(t);
   return I.map(v=>plus(plus(times(v,c),cross(k,v),s),k,(1-c)*dot(v,k)));
 }
 // Unit 9's survey compensation. The last four shared knots determine this exit.
 const knots=rail.map(r=>r.slice());
 for(const row of knots)if(row[0]>=86.7){
   const [t,,,d,a,b]=row, [u,v,w]=mv(T(camera(-b/deg,-a/deg,0)),mean);
   const [x,y]=({86.7:[812,386],88.9:[776,399],90.8:[758,420],93:[731,438]})[t];
   row[1]=640+((x-640)*(d-w)-F*u)/d;
   row[2]=360+((y-360)*(d-w)+F*v)/d;
 }
 function prior(t){
   const [x,y,d,a,b]=spline(knots,90+t),q=camera(-b/deg,-a/deg,0);
   return [eye(q,O,x,y,d),q];
 }
 const exit=[-.25,-.10,0,.20,.46,.60].map(t=>[t,...project(...prior(t),mean)]);
 const aim=exit.concat([[1.6,736,409,8.25],[3.3,687,378,6.58],[5.25,640,360,5.84],
  [6.6,640,360,5.77],[8.2,640,360,5.65],[10.3,640,360,5.51],[12.1,640,360,5.27]]);
 const next=state(6),side=[next.right,next.up,next.back];
 // Minimal rotation carrying the known pole into the return composition.
 const wanted=mv(T(side),Z),source=mv(T(aligned),N);
 const B=mm(aligned,rotation(unit(cross(wanted,source)),Math.acos(dot(wanted,source))));
 const A=mm(B,T(side));
 const lead=14, fps=30,points=[];
 let previous=null;
 const report={maxMeanResidual:0,alignedFrames:0,minimumTipMargin:1e4,maxBoatStep:0};
 function pose(t){
   let [p9,q9]=prior(t);
   if(t<=.6)return [p9,q9];
   let q=between(q9,aligned,ramp(t,.6,5.25));
   if(t>8.2)q=between(aligned,B,ramp(t,8.2,17));
   let center=blend(mean,C,ramp(t,6.6,8.2));
   if(t<=11.6)return [eye(q,center,...spline(aim,t)),q];
   if(t<17){
     // Keep flying toward the selected point, first on the whole sphere
     // and then over the surface. The pole stays registered throughout.
     const d=spline(aim,t)[2],start=plus(C,q[2],d);
     const target=eye(q,boat,478,492,3.28);
     return [blend(start,target,ramp(t,11.6,17)),q];
   }
   const chart=between(A,Q,ramp(t,17,20));
   q=mm(chart,side);
   const d=3.28+(8.8-3.28)*ramp(t,17,20);
   return [eye(q,boat,478,492,d),q];
 }
 for(let i=0;i<=20*fps;i++){
   const t=i/fps,[p,q]=pose(t),chart=between(A,Q,ramp(t,17,20));
   const r=E.radius+(length(boat)-E.radius)*ramp(t,17,20);
   const origin=sub(boat,times(chart[2],r));
   const tail=blend(times(mean,ramp(t,5.35,6.6)),C,ramp(t,6.6,8.2));
   const name=project(p,q,boat),tip=project(p,q,mean),base=project(p,q,O);
   if(previous)report.maxBoatStep=Math.max(report.maxBoatStep,Math.hypot(name[0]-previous[0],name[1]-previous[1]));
   previous=name;
   if(t>=5.25&&t<=6.6){
     report.maxMeanResidual=Math.max(report.maxMeanResidual,Math.hypot(tip[0]-base[0],tip[1]-base[1]));
     report.alignedFrames++;
   }
   if(t>=5.25&&t<=12.1){
     for(const pt of Object.values(tips)){
       let [x,y,d]=project(p,q,pt);
       requireTrue(d>0,'Concept behind lens');
       report.minimumTipMargin=Math.min(report.minimumTipMargin,x,1280-x,y,720-y);
     }
   }
   requireTrue(length(sub(p,origin))>r,'Crossed the surface on approach at '+t);
   requireTrue(name[0]>0&&name[0]<1280&&name[1]>0&&name[1]<720,'Lost boat during alignment '+t);
   points.push({t,p,q:T(q),chart:T(chart),origin,r,tail,name,tip,base});
 }
 const last=points.at(-1);
 report.positionSeam=length(sub(last.p,mv(Q,next.eye)));
 report.rotationSeam=Math.max(...T(last.q).map((col,i)=>length(sub(col,mm(Q,side)[i]))));
 requireTrue(Object.keys(tips).length===13,'Expected all concepts');
 const average=times(Object.values(tips).reduce((p,v)=>plus(p,v),O),1/13);
 report.meanError=length(sub(average,mean));
 requireTrue(report.meanError<1e-5,'Incorrect English average');
 requireTrue(report.maxBoatStep<6,'Boat lost between frames');
 requireTrue(report.maxMeanResidual<.01&&report.alignedFrames>=39,'English was never seen end-on');
 requireTrue(report.minimumTipMargin>25,'Local map clipped');
 requireTrue(report.positionSeam<.0001&&report.rotationSeam<.0001,'Jump before lift');
 requireTrue(Object.values(tips).every(pt=>Math.abs(length(sub(pt,C))-E.radius)<.0001),'Unregistered chart');
 return {lead,points,report,mean,C,grid:T(mm(aligned,camera(0,61,0)))};
}

module.exports=englishReturn;
