"""Link labels, house illustrations and wall crops to the one 3D neighborhood."""
from stage6 import *
def fresh(name,d=None,kind='Drawing',p=None):
 o=m._new(s,'R6 '+name,d,kind);o.parent=p
 return o
def fade(o,a,b,alpha=1.,rise=.31,fall=.36):
 visible(o,[(F(a),F(b))])
 m.keys(o,'color',3,[(a,0.),(a+rise,alpha),(b-fall,alpha),(b,0.)])
def shot():
 global P0,Q0,poses
 frames=np.arange(F(168),F(268)+1)
 P0=tab(cam,'location',frames);Q0=tab(cam,'rotation_quaternion',frames,4)
 poses={}
def plane(u,name,xy0,a,b):
 # Reproject labels to their individual world anchors at their actual depth.
 name='base '+name
 empty0=fresh(name);empty0.rotation_mode='QUATERNION';empty0.empty_display_size=.01
 f=np.arange(F(a),F(b)+1)
 q=Q0[f-F(168)];p=P0[f-F(168)]
 unit=36./(35.*1280)
 x,y=xy0
 if u is None:
  x,y=x-640,360-y
  loc=[list(V(v)+Q(r).normalized()@V((x*.115*unit,y*.115*unit,-.115)))for r,v in zip(q,p)]
  empty0.scale=(.115*unit,)*3
 else:
  z=np.array([-(Q(r).normalized().inverted()@(V(u)-V(v))).z for r,v in zip(q,p)])
  loc=[list(V(u)+Q(r).normalized()@V((x*dep*unit,y*dep*unit,dep*unit*4)))for r,dep in zip(q,z)]
  vector(empty0,'scale',f,np.repeat((z*unit)[:,None],3,axis=1))
 vector(empty0,'location',f,loc);vector(empty0,'rotation_quaternion',f,q)
 return empty0
def caption(p,label,col,a,b,size=39,al='CENTER',offset=(0,0,0),alpha=1.,start=.28):
 d=bpy.data.curves.new('House words · '+label,'FONT');d.font=bpy.data.fonts['Lora Bold']
 d.body=label;d.align_x=al;d.align_y='CENTER';d.size=size;d.resolution_u=12
 d.materials.append(O['Type | pair hut'].active_material)
 ob=fresh('word '+label,d,'Lettering',p);ob.location=offset;ob.color=(*col,1)
 fade(ob,a,b,alpha,start)
 return ob
def label(pt,xy,name,col,a,b,size=39,al='CENTER'):
 return caption(plane(pt,name,xy,a,b),name,col,a,b,size,al)
def orbitring(pt,start,stop,key,shade=cream,r=15,alpha=.96):
 parent=plane(pt,key,(0,0),start,stop)
 o=fresh('circle '+key,O['Compare cabin'].data,p=parent);o.color=(*shade,1)
 fade(o,start,stop,alpha,.19)
 for i in range(3):m.keys(o,'scale',i,[(start,.21*r),(start+.24,1.13*r),(start+.43,r),(stop-.33,r),(stop,.58*r)])
 return o
def home(p,n,a,b,col,scale,al=.99,lab=36):
 idx=D.HOMES.index(n)
 node=fresh('building '+n,p=p)
 node.scale=(scale,scale,scale*.22)
 node.location=(0,-12,0)
 for k in ('rim','line','detail','gold'):
  ref=O[f'Home {idx:02} | '+k]
  o=fresh(n+' '+k,ref.data,p=node)
  color=gold if k=='gold' else tuple(np.array(col)*(.26 if k=='rim' else 1.))
  o.color=(*color,1);fade(o,a,b,al)
 caption(p,n,col,a,b,lab,offset=(0,-38,2),alpha=al)
def foot(n):return A.pos[D.HOMES.index(n)]
def entry():
 xy=[('castle','fortress','villa','cave','hut','cottage'),('palace','mansion','high-rise','townhouse','bungalow','cabin')]
 for i,row in enumerate(xy):
  for j,n in enumerate(row):
   start=169.65+.22*j+.09*i;end=195.54+.09*j
   col=tuple(vals(O['arrow/home.'+n+'/head'],'color',F(177)))
   home(plane(None,'family '+n,(119 if i==0 else 1161,85+j*109),start,end),n,start,end,col,.92,1.,35)
 for n,a,b,xy,al in [('cabin',174,177.94,(-25,23),'RIGHT'),('cottage',174.88,177.94,(21,22),'LEFT'),('mansion',175.87,177.94,(30,-14),'LEFT'),('cave',177.92,184.31,(-28,-4),'RIGHT')]:
  pt=foot(n)
  orbitring(pt,a,b,n,r=15)
  label(pt,xy,n,cream,a,b,41,al)
def samples():
 for k,names,starts,times,end in [
  ('brick',['villa','high-rise','mansion','townhouse'],[196.52,197.26,207.84,208.39],[202.18,202.36,208.42,208.88],252.97),
  ('stone',['castle','fortress','palace','cave'],[253.42,253.88,254.22,254.57],[255.07,255.21,255.36,255.51],259.89),
  ('wood',['cabin','cottage','bungalow','hut'],[259.86,260.77,261.54,262.27],[262.36,262.49,262.62,262.75],266.9)]:
  for j,(n,a,t) in enumerate(zip(names,starts,times)):
   y=122+j*154
   p=plane(None,'study '+n,(105,y),a,end)
   home(p,n,a,end,pale,1.19,.99,35)
   sw=plane(None,'surface '+n,(264,y),t,end)
   walls=wall6.wall(s,sw,'Wall • '+n,n,132,94,F(t),F(end))
   if k=='brick':
    # The street comparison recedes while all the homes establish the origin.
    for ob in walls:
     R.alpha(ob,[(211.56,1.),(213.21,.29),(215.55,.29),(216.83,1.),(221.59,1.),(222.43,.18),(226.83,.18),(228.04,1. if j==0 else .23),(231.84,1. if j==0 else .23),(233.33,1.),(239.24,1.),(240.51,.52),(252.51,.52)])
    delta=[(24,39),(21,-33),(33,-28),(31,25)][j]
    label(foot(n),delta,n,cream,a,221.86,38,'LEFT')
    orbitring(foot(n),a,221.86,n,cream,14,.87)
   elif k=='stone' and j in [0,3]:
    label(foot(n),((21,-27)if j==0 else (-23,20)),n,cream,a,257.54,37,'LEFT'if j==0 else 'RIGHT')
   if k=='wood' and j in [0,3]:
    label(foot(n),((-18,23)if j==0 else (30,12)),n,cream,a,264.14,37,'RIGHT' if j==0 else 'LEFT')
 label(None,(640,74),'brick',ink['brick'],206.83,211.73,60)
 # One extra word. House stays on its baseline as brick comes in.
 p=plane(None,'house phrase',(640,74),212.11,221.97)
 o=caption(p,'house',cream,212.11,221.97,57)
 frames=np.arange(F(215.62),F(216.58)+1)
 channel(o,'location',0,list(zip(frames,64*smooth((frames-1)/30,215.62,216.58))))
 caption(p,'brick',ink['brick'],216.04,221.97,57,offset=(-70,0,1),start=.41)
 for n in ['villa','mansion','townhouse','high-rise']:
  a=228.03 if n=='villa'else 232.55
  orbitring(foot(n),a,240.46,'only '+n,ink['brick'],14,.95)
  if n=='villa':label(foot(n),(23,39),'villa',cream,a,232.99,37,'LEFT')
def dot(tag,a,b,pt,scale=.001):
 d=fresh(tag,O['Mean light | wood'].data);d.scale=(scale,)*3;d.color=(*cream,1)
 d.location=V(pt);fade(d,a,b,1.,.14,.19)
 return d
def average():
 a,b=222.69,267.04
 orbitring(H,a,b,'all',gold,17)
 dot('neighborhood',a,b,H,.00124)
 label(H,(-40,28),'house',cream,a,b,47,'RIGHT')
 for i,n in enumerate(D.HOMES):
  d=dot('all homes '+n,222.08,224.39,foot(n),.00079)
  fs=np.arange(F(222.58),F(224.09)+1)
  vector(d,'location',fs,foot(n)+smooth((fs-1)/30,222.58,224.09)[:,None]*(H-foot(n)))
 for k,a,b,u,v in [('brick',239.66,242.58,246.49,249.12),('stone',255.14,257.15,255.64,257.83),('wood',262.92,264.7,263.72,265.63)]:
  goal=A.dest[k];delta=goal-H
  end=267.0 if k=='wood' else 266.87
  for n in D.GROUPS[k]:
   start=foot(n);d=dot('average '+n,a-.26,b+.46,start,.00106)
   frames=np.arange(F(a),F(b)+1)
   vector(d,'location',frames,start+smooth((frames-1)/30,a,b)[:,None]*(goal-start))
  orbitring(goal,b-.21,end,k,ink[k],17)
  dot('middle '+k,b-.18,end,goal,.00105)
  if k=='brick':label(goal,(88,-56),'brick house',ink[k],b-.06,end,47,'LEFT')
  if k=='stone':label(goal,(-70,-34),'stone',ink[k],258.32,end,44,'RIGHT')
  if k=='wood':label(goal,(36,67),'wood',ink[k],265.32,end,46,'LEFT')
  for part in ('shaft','head'):
   ob=fresh(k+' mean '+part,O['arrow/step.wood/'+part].data)
   ob.rotation_mode='QUATERNION';ob.rotation_quaternion=arrows.orient(delta,None)
   ob.color=(*cream,1)
   visible(ob,[(F(u),F(end))])
   q=[(u,0),(u+.21,1.)]
   if k!='wood':q+=([(252.91,1.),(253.84,.5)]if k=='brick'else [(259.52,1.),(260.11,.52)])
   q+=[(266.45,1. if k=='wood'else .53),(end,0)]
   m.keys(ob,'color',3,q)
   fs=np.arange(F(u),F(v)+1)
   growth=.018+.982*smooth((fs-1)/30,u,v)
   shaft=part=='shaft'
   r=.00044 if shaft else .00159
   scales=(np.linalg.norm(delta)-.0046 if shaft else .0046)*growth
   vector(ob,'scale',fs,[(r*min(1.,z*4),r*min(1.,z*4),l)for z,l in zip(growth,scales)])
   if shaft:ob.location=V(H)
   else:vector(ob,'location',fs,H+delta*growth[:,None])
def install():
 # Retire the cave's old flat highlight and the detached hearth.
 for o in list(O):
  if o.name.startswith(('Farther neighbor','Hearth in cave ')):R.disable(o)
 shot();entry();samples();average()
