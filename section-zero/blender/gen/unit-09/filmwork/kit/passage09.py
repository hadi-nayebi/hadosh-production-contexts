"""Isolation, transfer and simultaneous comparison. All objects are native."""
from lectern09 import *
import atlas09
PICK='03 • Carry one idea'
PAIR='04 • Correspondence'
FIELD='05 • Language space'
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
  bases[k]=anchor('Mean | '+k,p,FIELD)
  ends[k]=anchor('Word | '+k,offset,FIELD,bases[k])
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
 env=[(6.81,0),(7.33,1),(83.03,1),(84.65,0)]
 parts=beam('Spanish • mean',FIELD,map0,zero,sp,tones['Spanish'],.082,0,0,env,10)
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
  for o in arr:gain(o,[(10,.56 if k=='boat' else .73),(13.9,.76),(15.35,1.8),(16.42,1.36),(16.93,.62),(18.32,.035)])
 # Echo Unit 8's isolated relationship. The center specimen is an enlarged
 # copy, never a third language or the route of the initial transfer.
 comp=anchor('Common meaning • enlargement',tie_points(.5,.916),PAIR)
 specimen=arrow('Same idea • comparison',PAIR,comp,-offset*1.85,offset*1.85,pale,.125,.81,.34)
 allparts(specimen,fade(11.29,12.56,16.19,17.01))
 size(comp,[(11.33,.16),(12.56,1),(16.35,1),(17.13,.63)])
 label('Same idea','same idea',comp,(0,82),50,fade(11.79,12.68,16.12,16.95),pale)
 for i in range(49):
  u=.036+.928*i/48
  if abs(u-.5)<.103:continue
  lag=min(u,1-u)*2.2
  bead('Comparison • %02d'%i,tie_points(u,.916),PAIR,(.64,.98,1,1),.069,fade(10.79+lag,11.52+lag,16.25,17.15,.82))
 for k in ['English','Spanish']:
  for j in range(3):
   halo=dot('Local space | '+k+str(j),PAIR,bases[k],zero,tones[k],(.55,1.01,1.56)[j])
   exposed(halo,fade(13.95,15.26,16.23,17.4,(.092,.044,.018)[j]))
 field(bases,ends)
 # Return through the same physical tip. Preserve the prior final camera velocity.
 vessel('English return',ends['English'],128,54,fade(86.45,87.97,93,94),PICK)
 label('Home','boat',ends['English'],(-144,52),56,fade(87.2,88.38,93,94))


def field(bases,ends):
 atlas=atlas09.build()
 # Families are a property of the bearings. No anonymous filler rays.
 for i,(k,p) in enumerate(tips.items()):
  c=tones[k];side=-1 if k in ('Spanish','French','Japanese','Portuguese') else 1
  start={'English':16.97,'Spanish':16.97,'French':17.15,'German':17.15,'Dutch':18.28,'Portuguese':18.28,'Japanese':19.43,'Persian':19.52}[k]
  strong=i<6
  center=bases[k]
  center['family']=next(f for f,v in spec['families'].items() if k in v)
  last=83.0 if k in ('Persian','Japanese') else 83.4
  if i>=2:
   opening=[(start,0),(start+1.31,1),(31.4,1)]
   middle=[(34,.6),(40.45,.6),(42,.38),(48.4,.38),(51.65,.96),(56.9,.96),(58.7,0)] if strong else [(33.55,0)]
   out=[(74.45,0),(76.7,.95 if strong else .77),(last,.95 if strong else .77),(last+1.21,0)]
   # Reveal existing bearings at depth together. No rotating curtain of rays.
   arr=beam('Bearing | '+k,FIELD,map0,zero,p,c,.114 if i in (4,5) else .094,0,0,opening+middle+out,10.3)
   for o in arr:gain(o,[(start,.4),(start+1.12,1.15 if strong else .91),(24,1.18 if strong else .91),(30,1.14),(35,1.36),(56.9,1.22),(78,1.16)])
  globe=obj('Concept atlas | '+k,atlas,FIELD,center)
  globe.color=tint(c,.33)
  globe.scale=(2.1 if k=='Japanese' else (1.52 if i in (6,7) else 1.81),)*3
  a=max(start,17.25)
  b=83.25 if k not in ('Japanese','Persian') else 82.99
  exposed(globe,[(a,0),(a+1.21,.65),(23.2,.65),(24,.38),(29.5,.39),(30.34,.65),(32,.65),(33.47,0)]+fade(74.55,76.97,b-1,b,.62))
  # The text is part of its own endpoint, including during training.
  dx,dy={'English':(123,-14),'Spanish':(-127,-14),'French':(-109,12),'German':(121,12),
      'Japanese':(-132,-39),'Persian':(126,-25),'Portuguese':(-146,-10),'Dutch':(105,-11)}[k]
  intro=max(start+.19,20.31 if i in (4,5) else (19.05 if i==6 else 0))
  nameenv=fade(intro,intro+.72,31.69,33.14,1 if strong else .94)
  nameenv+=fade(75.03,76.81,82.05 if k!='English' else 86.91,83.02 if k!='English' else 88.1,.97 if strong else .87)
  name=label('Language | '+k,k,center,(dx,dy),45 if strong else 40,nameenv,tint(c,.33),FIELD)
  if k=='English':
   for objtype in ('Text','Shade'):
    o=bpy.data.objects[objtype+' | Language | English']
    a=o.location.copy()
    keys(o,'location',[(82.44,a),(85.25,a+V((.04,-.58,0)))])
  if not strong:continue
  t=spec['language'][k][3]
  env=fade(t-.33,t+.11,25.64 if i<2 else 29.4,26.12 if i<2 else 30.04)
  if i==2 or i==3:env=fade(t-.34,t+.12,28.26,29.08)
  idea('Step | '+k,center,env,t-.29,t+.13,.088)
  word=spec['language'][k][1]
  xy=[(120,27),(-102,28),(-92,53),(119,56),(-115,-92),(132,-75)][i]
  label('Local | '+k,word,ends[k],xy,54,env,pale,FIELD)
  for j in range(2):
   halo=dot('One idea | '+k+str(j),FIELD,ends[k],zero,c,.58+j*.48)
   exposed(halo,fade(t-.38,t+.11,t+.32,t+.87,.13-j*.068))
 # The landmark belongs to the common coordinate grid.
 titleenv=fade(29.18,29.92,31.96,33.06)+fade(75.57,76.69,82.0,83.38)
 label('Language space','Language space',hub,(0,260),63,titleenv,pale,FIELD)
