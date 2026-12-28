"""Isolation, transfer and simultaneous comparison. All objects are native."""
from space09 import *
PICK='03 • Carry one idea'
PAIR='04 • Correspondence'
FAN='05 • Language families'
def transfer(t):
 depart,cross,arrival=[spec['cue'][k] for k in ('departure','crossing','arrival')]
 start,finish,u=(en,zero,ramp(t,depart,cross)) if t<cross else (zero,sp,ramp(t,cross,arrival))
 # Ease optical progress, compensating the perspective foreshortening
 # on both legs. At the junction the exact base velocity is zero.
 d0=optics(t,start);d1=optics(t,finish)
 return start.lerp(finish,u*d0/(d1*(1-u)+u*d0))
def idea(n,root,env,begin,finish,w=.061):
 parts=beam(n,PICK,root,zero,offset,pale,w,begin,finish,env,3.9)
 return parts
def bead(n,at,g,c,s,e):
 a=dot(n,g,map0,at,c,s);exposed(a,e);return a
def tie_points(u,depth=1.):
 return (en+offset).lerp(sp+offset,u)+V((0,8.1*depth,1.6))*4*u*(1-u)
def create():
 bases={};ends={}
 for k,p in tips.items():
  bases[k]=anchor('Mean | '+k,p,FAN)
  ends[k]=anchor('Word | '+k,offset,FAN,bases[k])
  ends[k]['word']=spec['language'][k][1]
  bases[k]['bearing']=k
 car=anchor('Transfer • base',en,PICK)
 point=anchor('Transfer • tip',offset,PICK,car)
 point['constant_offset_world']=E['transfer']['idea_offset_world']
 for f in range(frame(4.8),frame(10.13)+1):kf(car,'location',f,transfer((f-1)/30))
 travel=idea('Carry',car,fade(2.45,2.98,16.78,17.88),2.46,3.85,.065)
 for o in travel:
  gain(o,[(3.5,1),(6.9,1.95),(8.1,1),(10,1.65),(10.7,1),(11.87,1.58),(13,1)])
 # Keep the *world* step intact. Adjust only its line weight in projection.
 for t,w in [(3,.048),(4.9,.048),(6.96,.106),(9.86,.084),(12.7,.083),(16.8,.09)]:
  for o,j in zip(travel,[1,2.8]):
   for idx in [0,1]:
    o.scale[idx]=w*j;o.keyframe_insert(data_path='scale',index=idx,frame=frame(t) if t!=3 else frame(3.88))
 hull=vessel('traveller',point,117,46,fade(3.72,4.17,16.46,17.48),PICK)
 size(hull,[(3.6,72),(4.27,129),(5.2,124),(7.02,98),(9.7,117),(10.16,138),(10.79,118),(16.5,118)])
 label('Boat • pickup','boat',ends['English'],(-148,48),55,fade(3.59,4.03,4.84,5.19))
 # The labels stay attached to the two means, never to the moving hull.
 label('English • comparison','English',bases['English'],(37,-79),46,fade(5.03,5.76,16.59,17.57),tint(gold))
 label('Spanish','Spanish',bases['Spanish'],(-4,-85),46,fade(9.07,9.8,16.59,17.57),tint(tones['Spanish']))
 label('boat','boat',ends['English'],(62,62),55,fade(5.66,6.23,16.39,17.4))
 label('barco','barco',ends['Spanish'],(-16,113),55,fade(9.98,10.26,16.39,17.4))
 fixed=idea('English • offset',bases['English'],[(4.79,0),(5.34,.79),(10.87,.79),(11.67,1),(16.75,1),(17.9,0)],0,0,.082)
 for o in fixed:gain(o,[(10,.78),(11.15,1.27),(12.04,1.7),(12.88,1)])
 for i in range(11):
  tail=dot('Wake • %02d'%i,PICK,map0,en,(1.24,.81,.37,1),.084-.004*i)
  lag=(i+1)*.059
  for f in range(frame(4.84),frame(10.82)+1,2):
   t=(f-1)/30; q=transfer(t-lag)
   kf(tail,'location',f,q+offset*.95)
  exposed(tail,fade(4.88+lag,5.31+lag,9.48+lag,9.94+lag,.87-.061*i))
 # Grow the receiving shaft from the actual common origin.
 env=[(6.81,0),(7.33,1),(83.11,1),(85.26,0)]
 parts=beam('Spanish • mean',FAN,map0,zero,sp,tones['Spanish'],.082,0,0,env,10)
 for f in range(frame(6.8),frame(10.1)+1):
  t=(f-1)/30;d=max(.00001,ramp(t,6.84,9.98))
  d=d*optics(t,zero)/(optics(t,sp)*(1-d)+d*optics(t,zero))
  w=.083*min(1.,d*7);morph(parts,t,zero,sp*d,max(.00001,w),max(.00001,min(.96,d*sp.length*.72)),max(.00001,3.4*w))
 for o in parts:
  gain(o,[(7.4,1),(11,1),(16,1),(21.6,1.15),(31,1.15),(36,1.45),(57,1.45),(62,1.2),(84,1.18)])
 for k,row in E['active'].items():
  j=list(E['active']).index(k)
  tip=sp+loc(row['tip'])-en
  arr=beam('Spanish | '+k,PAIR,map0,zero,tip,tuple(row['arrow']['shaft']['rgba']),.034,0,0,fade(9.79+j*.027,10.8+j*.031,16.48+j*.017,18.23),10)
  for o in arr:gain(o,[(10,.56 if k=='boat' else .73),(14.7,.76),(16.73,.62),(18.32,.035)])
 # Dotted comparison blooms after arrival. It never defines the trip.
 for i in range(43):
  u=.06+.88*i/42
  tie=bead('Equivalence • %02d'%i,tie_points(u),PAIR,(.72,1.11,1.13,1),.089,
  [(14.94+.84*u,0),(15.28+.81*u,1),(16.49,1),(17.36+.2*u,0),(62.01+u*.9,0),(62.41+u*.9,1),(66.62,.98),(68.15,.65),(74.04,.65),(75.7,0)])
  keys(tie,'location',[(16.99,tie_points(u)),(60,tie_points(u,.65)),(67,tie_points(u,.65)),(69.1,tie_points(u))])
 for i,(k,p) in enumerate(tips.items()):
  c=tones[k];at=17.02+i*.61
  if i>=2:
   a=beam('Bearing | '+k,FAN,map0,zero,p,c,.091,at,at+1.73,[(at,0),(at+.94,1),(32,1),(36,.86),(40.58,.86),(41.81,.39),(48.54,.39),(51.7,1),(56.86,1),(59.33,0),(74.27,0),(76.78,1),(83.7,1),(85,0)],10)
  for j,coords in enumerate(spec['families'][k]):
   q=V(coords);start=at+.23+j*.32
   beam(k+' • Neighbor '+str(j+1),FAN,map0,zero,q,boost(c,.42),.051,start,start+1.61,[(start,0),(start+.68,1),(32,1),(35,.52),(40,.52),(41.64,0),(48.22,0),(52.5,.69),(57,.69),(58.95,0),(74.42,0),(76.8,.77),(82.85,.77),(84.7,0)],8.6)
  name,word,_,t=spec['language'][k]
  if i<2:t=23.83+.27*i
  env=fade(t-.21,t+.18,29.31+i*.045,30.08+i*.061)
  idea('Step | '+k,bases[k],env,t-.31,t+.16,.081)
  vessel(k,ends[k],92,40,env,FAN)
  dx,dy=[(111,33),(-123,35),(-139,38),(117,37),(-116,38),(155,40)][i]
  label('Local | '+k,word,ends[k],(dx,dy),49,env,tint(c,.64))
 # Stop short of the succeeding boatness isolation.
 vessel('English return',ends['English'],128,54,fade(86.45,87.97,93,94),PICK)
 label('Home','boat',ends['English'],(-144,52),56,fade(87.2,88.38,93,94))
 label('Return','English',bases['English'],(108,-34),45,fade(77.22,78.15,86.91,88.1),tint(gold))
