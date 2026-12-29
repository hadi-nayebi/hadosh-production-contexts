"""Trace one fixed bearing. Positions and construction lengths use map space.
All of the scene's lenses are supplied by the single original 35 mm camera."""
import math, json,numpy as np
from math import pi,cos,sin,sqrt
from pathlib import Path
import gen5 as g
from gen5 import (X,Y,Z,zero,V,heading,hermite,frame,ramp,smooth,color,alpha,fade,series,vec,sized,by,
    white,sea,gold,verb,peach,new,grid,lamp,link,line,label,orient,dot,Matrix,Quaternion)
L=32.428406
# seconds, station, pixel location of the bearing, depth, pan, pitch, roll
stops=[
(36,L,937,485,5,-18,-5,0),
(39,31.51,985,486,5.36,-20,-6,-1.4),
(43,29.92,962,501,5.22,-26,-6.6,-2),
(46.8,28.66,885,466,4.75,-30,-8,0),
(50,26.88,943,446,4.4,-23,-8,1.5),
(54,24.87,989,461,4.7,-20,-7,1),
(57.8,23.02,1010,487,4.95,-28,-5,-1),
(62,20.93,898,482,5.2,-23,-5,-1.7),
(65,19.44,891,469,4.95,-17,-4,0),
(71,16.55,967,452,4.62,-20,-6,2),
(76.5,13.64,1003,454,4.88,-27,-7.8,1),
(80.5,11.45,975,485,5.15,-26,-7,-.3),
(85.5,8.53,1001,483,4.96,-22,-5,0),
(89.5,6.34,956,464,4.55,-27,-5,1.4),
(94,4.68,973,459,4.94,-30,-6.3,.1),
(99,3.41,989,447,4.9,-29,-6,-.9),
(104,2.72,1016,456,5.35,-32,-4,0),
(110,2.41,1022,458,5.46,-35,-3,.8),
(115,2.22,1051,456,5.14,-37,-2,1.2),
(121,2.01,1052,454,4.8,-36,-2,.1),
(128,1.75,1046,460,4.68,-37,-2.6,-.5),
(130,1.59,1024,455,4.59,-38,-3,0),
(133,.98,937,447,4.05,-39,-4,0),
(137,.22,737,425,2.88,-39,-3,0),
(139,0,664,429,2.22,-39,-3,0),
(141,0,658,434,1.78,-40,-3,0),
(143,0,661,443,1.59,-41,-3,0),
(145,0,663,444,1.52,-42,-3,0)]
def pose(t):
 z,x,y,d,yaw,pitch,roll=hermite(t,stops)
 q=heading(yaw,pitch,roll)
 return z, q, g.eye(q,x,y,d)+Z*z
def on_plane(t,x,y,d):
 _,q,p=pose(t)
 return p+q@V(((x-640)*d/g.F,(360-y)*d/g.F,-d))
def plot(t,v):
 _,q,p=pose(t);x,y,z=q.transposed()@(v-p)
 return (round(640-g.F*x/z),round(360+g.F*y/z),round(-z,2))
def blend_basis(t):
 return hermite(t,[(36,1),(112,1),(131,.99),(134,.84),(137,.52),(139,.36),(141,.31),(144,.29)])[0]
def build(road,origin,rotation):
 global root,probe
 root=road
 g.collection('R5 • The navigation instrument')
 probe=new('Boat • context',None,root)
 tsteps=[j/30 for j in range(1080,4351)]
 values=[pose(t) for t in tsteps]
 tracks=[]
 for t,(z,q,p) in zip(tsteps,values):
  h=(rotation@q).to_quaternion();pos=origin+rotation@p
  if t>=139:
   cam=g.scene.camera
   loc=V([g.fc(cam,'location',k).evaluate(frame(t)) for k in range(3)])
   tilt=Quaternion([g.fc(cam,'rotation_quaternion',k).evaluate(frame(t)) for k in range(4)]).normalized()
   f=ramp(t,139,145);h=h.slerp(tilt,f);pos=pos.lerp(loc,f)
  tracks.append((t,pos,h))
 g.camera(tracks)
 vec(probe,'location',[(t,z*Z) for t,(z,q,p) in zip(tsteps,values)])
 sized(probe,[(t,blend_basis(t))for t in range(36,146)])
 typebase=new('Label • boat context',None,root)
 vec(typebase,'location',[(t,z*Z) for t,(z,q,p) in zip(tsteps,values)])
 endbase=new('Label • ness',None,typebase)
 vec(endbase,'location',[(t,.62*blend_basis(t)*Y)for t in range(36,146)])
 import instrument
 instrument.build(probe,36,138.3)
 env=[(36.02,1),(136,1),(139,0)]
 end,shaft,head=link('Step along boat',probe,Y*.62,sea,[(36.02,1),(140,1),(143,0)],34.5,35.5,.0115,Y*.29)
 label('Moving ness',endbase,'ness',46,(78,-10),sea,[(36.02,1),(140,1),(143,0)])
 base=label('Moving boat',typebase,'boat',56,(0,-90),white,env)
 for i,(word,when) in enumerate([('invention',61.25),('idea',79.92),('noun',93.3)]):
  lay=label('Collected '+word,typebase,word,38,(0,-126-34*i),color('ffe1ae'),fade(when-.7,when+.6,130.2+i*.24,134.6+i*.42))
  for kind in ['Text','Shade']:
   ob=by[kind+' | Collected '+word];v=ob.location.copy()
   vec(ob,'location',[(when-.68,v-Y*.035),(when+.36,v+Y*.012),(when+.8,v)],mode='BEZIER')
 # Let the assembled name land before the origin arrives.
 label('Recognition full',endbase,'boatness',50,(0,74),g.color('ffe791',1.38),fade(134.25,135.52,137.14,138.43))
 for key in ('Text','Shade'):
  alpha(by[key+' | Moving ness'],[(36.02,1),(134.31,1),(135.25,0),(137.36,0),(138.44,1),(141.59,1),(141.60,0)])
  ob=by[key+' | Moving ness'];v=ob.location.copy()
  vec(ob,'location',[(139,v),(141.58,v+V((.174,-.7,0)))],mode='BEZIER')
  alpha(by[key+' | Moving boat'],[(36.02,1),(134.36,1),(135.31,0)])
 # Maintaining a constant world spacing gives the near edge real parallax.
 g.collection('R5 • From one meaning to the next')
 axis=line('Single bearing',road,[[Z*.001,Z*(L-.02)]],.0106,white,[(36.02,1),(137.2,1),(142.05,0)])
 body=[]
 for i in range(17):
  paths=[];lights=[]
  for j in range(4):
   z=i*2+j*.5+.24
   if z>32.34:continue
   e=pi*(.13*i+j/4)
   r=(.111 if j%2==0 else .094) if i<=2 else (.078 if j%2==0 else .065) if i<=5 else (.046 if j%2==0 else .033)
   paths.append(g.circle(r,center=z*Z,u=e,v=e+1.73*pi,n=28))
   for u in [0,pi]:lights.append([z*Z+(.084 if i<=2 else .057 if i<=5 else .020)*(X*cos(e+u)+Y*sin(e+u)),z*Z+(r+.012)*(X*cos(e+u)+Y*sin(e+u))])
  if not paths:continue
  e=fade(36.04+.04*(16-i),37.8+.04*(16-i),133,138,.76)
  line('Sight • degree '+str(i),road,paths,.0052 if i<=2 else .0039,gold,e)
  line('Sight • minor '+str(i),road,lights,.0041 if i<=2 else .003,white,e)
 # Narrow fibres entering and leaving each local space. From the same base at zero.
 for i,(s,last,num,t,c) in enumerate([(0,4.68,65,94,gold),(4.68,11.45,33,80,color('ffe1ac')),(11.45,20.93,21,63,peach),(20.93,28.66,13,49,white)]):
  for k in range(3):
   pp=[]
   for m in range(k,num,3):
    theta=m*2.39996;r=(.008+.009*sqrt(num))*sqrt((m+.5)/num)
    q=[]
    for j in range(45):
     f=j/44;ang=theta+.38*sin(pi*f);rr=r*(.045+.955*(1-(2*f-1)**6))
     q.append(Z*(s+(last-s)*f)+rr*(cos(ang)*X+sin(ang)*Y))
    pp.append(q)
   line('Bundle • %s | %s'%(i,k),root,pp,.0025,c,fade(max(36,t-28),max(38,t-20),130,138,(.39,.48,.27)[k]))
 maps()
 grammar()
def field(n,host,t,u,col,pts,w,appear=3.8,gr=[]):
 # endpoint positions authored in the plane of each particular relationship
 data={}
 for i,(name,point) in enumerate(pts):
  p=V(point);a=t+i*appear/max(1,len(pts)-1)
  hero=not name.startswith('.')
  c=col[i%len(col)];h=1 if hero else .48
  e=fade(a,a+.96,u-1.82,u,h)
  tip,obj,head=link(n+' • '+name,host,p,c,e,a,a+1.2,w*(1 if hero else .57),bend=V(gr[i%len(gr)]) if gr else Z*.62)
  obj['word']=name.strip('.');data[name]=(tip,obj,head)
 return data
def note(name,table,word,t,u,xy,sz=40,col=white):
 tip=table[word][0]
 label(name+' • '+word,tip,word,sz,xy,col,fade(t,t+.67,u-.68,u))
def arc(st,par,r,c,basis,t,u,vis=.42):
 f=basis@X;k=basis@Y
 line(st+' latitude',par,[g.circle(r,f,k,zero,pi*j/5+.041,pi*(j+1)/5-.048,29)for j in range(10)],.0029,c,fade(t,t+.81,u-1.4,u,vis))
def wire(n,x,y,d,t,keys,scale,events):
 # A wire model at the local map, supported at a moving centroid.
 parent=new('Study • '+n,None,root)
 loc=[(t,on_plane(t,x,y,d))]
 for end,x1,y1,d1 in keys:loc.append((end,on_plane(end,x1,y1,d1)))
 vec(parent,'location',loc,mode='BEZIER')
 sized(parent,[(t,d*scale/g.F)]+[(u,dist*scale/g.F)for u,a,b,dist in keys])
 if Path(__file__).with_name('folding.py').exists():
  import folding
  folding.build(parent,*events,visible_from=t)
 return parent
def maps():
 g.collection('R5 • A definition')
 # Subsurface crossing. Radial sections stay parallel to the shell's tangent.
 for j in range(4):
  t=46.28+j*.33
  r=.83+j*.45
  curve=line('Crossing • '+str(j),root,[g.circle(r,center=Z*(28.3-.014*j),u=a*pi/6+.012,v=(a+1)*pi/6-.012,n=25)for a in range(12)],.006 if not j else .0038,sea,fade(t,t+.6,t+1.14,t+2.56,.56-.063*j))
  vec(curve,'location',[(t,(0,0,28.3*(1-.10))),(t+2.6,(0,0,28.3*(1-1.74)))])
  # Hold the registration of the section as its radius increases.
  vec(curve,'scale',[(t,(.1,)*3),(t+2.6,(1.74,)*3)])
 # Inventions. Forking paths take off from the hull of this bundle.
 inventions=new('Local origin • invention',None,root,20.93*Z)
 basis=heading(25,-64,5)
 lamp(inventions,'Inventions',43,65,gold,.042)
 grid(inventions,'Inventions',basis,44,64,.49,1.26)
 arc('Inventions',inventions,.77,gold,basis,46,64)
 names=[('.wheel',(-2.53,.45,-1.7)),('house',(-1.53,1.42,-.79)),('.cabin',(-1.02,1.65,-1.0)),('.turbine',(.5,-1.08,1.07)),('bridge',(-2.14,-.71,-1.75)),('.engine',(.44,-1.37,-.65)),('boat',(.38,1.03,-.35)),('.tool',(-1.56,-1.58,-1.75)),('.car',(-.9,.62,-2.29)),('.compass',(.46,1.21,1.25)),('.shelter',(-1.91,1.08,-1.48)),('.airplane',(-1.04,-1.24,-1.96)),('.motor',(.97,.14,.63))]
 family=field('Invention',inventions,44.1,60.6,[gold,white,peach,color('bbacfc'),verb,sea],names,.016,6.4,[(0,.05,1.07)])
 note('Invention',family,'house',47.7,55.3,(24,58),42)
 note('Invention',family,'bridge',49.75,57.8,(15,-68),39)
 note('Invention',family,'boat',51.08,56.7,(0,26),40)
 label('Invention',inventions,'invention',44,(-55,-184),gold,fade(54.9,55.9,59.42,60.67))
 # Each unlit artery splits in the distance. The penumbra falls away on approach.
 for j,(host,stem,direction,lo,hi) in enumerate([(inventions,'house',(-.7,.29,-.19),46.8,58.3),(inventions,'bridge',(-.55,-.34,.36),49,58.6)]):
  sub=family[stem][0];d=V(direction);a=d.cross(Y).normalized();b=d.normalized().cross(a)
  for i in range(9):
   v=i*2*pi/9
   e=d*(.88+.23*cos(v*3))+(a*cos(v)+b*sin(v))*(.38+.07*(i%3))
   link('Peripheral '+stem+' '+str(i),sub,e,sea if j else gold,fade(lo+i*.11,lo+1.43+i*.11,hi-2,hi,.38),lo+.098*i,lo+1.4+.11*i,.0063,bend=d*.51)
 # Idea. An invented object unfolding, and related products of imagination.
 g.collection('R5 • A boat you can carry')
 idea=new('Local origin • idea',None,root,11.45*Z)
 lamp(idea,'Ideas',54.9,83,peach,.045)
 basis=heading(-37,-110,-6)
 grid(idea,'Ideas',basis,56.3,82.3,.53,1.29);arc('Idea',idea,.52,verb,basis,57,82)
 wire('Case',309,295,6,61,[(63.2,318,282,5.8),(66.7,314,292,5.31),(70.3,293,256,5.4),(72.5,285,242,5.45)],310,(62.54,65.34,65.48,1e5,71.78))
 pts=[('idea',(-1.44,-1.21,.68)),('.plan',(-1.83,-1.44,.09)),('.draft',(-1.27,-.66,-.18)),('.dream',(.21,-.84,.8)),('.thought',(-1.41,-.42,-1.21)),('design',(-1.07,1.19,-1.47)),('plan',(.35,.83,.29)),('.story',(-.16,1.69,-1.78)),('.tale',(.4,1.29,-.52)),('.scheme',(-1.35,1.31,.32)),('.wish',(-.61,1.69,-.28)),('.concept',(-1.54,.39,-.66)),('.notion',(-1.68,.94,-.39)),('.invention',(.85,.86,.14)),('.motive',(-1.85,.31,1.46))]
 fam=field('Idea',idea,62,79.35,[sea,verb,gold,white,color('9c94e0'),peach],pts,.015,11.62,[(0,-.15,.98),(0,.04,.83)])
 note('Idea',fam,'idea',64,74.45,(0,-28),43,gold)
 note('Idea',fam,'design',73,78.66,(-22,31),41)
 note('Idea',fam,'plan',73.73,78.9,(37,24),39)
 # Here "sail" moves from an action to a thing, without replacing its letters.
 g.collection('R5 • Raise the sail')
 nouns=new('Local origin • noun',None,root,Z*4.68)
 lamp(nouns,'Nouns',74,97,gold,.046)
 basis=heading(-25,-43,13)
 grid(nouns,'Nouns',basis,76,97,.46,.91)
 pts=[('sail',(-.74,1.31,-.6)),('boat',(.57,1.01,.17)),('.captain',(-.08,1.12,.57)),('.harbor',(-.34,-1.08,.39)),('.idea',(-1.28,.78,-.41)),('anchor',(-1.31,-.68,-1.3)),('.sailor',(.52,-1.02,.28)),('.rope',(.69,-.56,.82)),('.mast',(.09,1.35,-1.34)),('.paddle',(-.84,-.78,-.68)),('.deck',(-1.11,-.26,-1.2)),('.wind',(.65,-.92,-.85)),('.buoy',(-.21,.94,1.0))]
 fam=field('Name',nouns,83.86,93.30,[white,gold,peach,color('e6b29a')],pts,.012,4.12,[(.04,.06,.57)])
 note('Noun',fam,'boat',86.65,90.1,(-7,31),39)
 note('Noun',fam,'anchor',87.93,93.6,(0,-31),39)
 wire('Sailing',245,251,4.64,78.71,[(81.12,211,241,4.52),(84.75,210,253,4.42),(88.45,220,252,4.16)],260,(74,77,83.3,1e5,88.5))
 sail=new('Local origin • action',None,root,(-1.37,-.55,5.96))
 lamp(sail,'Actions',77.7,88,verb,.033)
 pt=field('Action',sail,77.7,87.6,[verb,color('86b9ee')],[('sail',(.63,1.01,.04)),('build',(-.52,-.77,-.31)),('.draw',(-1.23,-.29,-.72)),('.raise',(.59,-.45,.46)),('.carry',(.77,-.16,.07)),('.fold',(-1.12,-.52,.2)),('.use',(-1.03,-.65,.81))],.013,2.3,[(0,-.12,-.54)])
 note('Verb',pt,'build',79.55,85.3,(0,-31),39)
 label('Verbs',sail,'verbs',41,(68,-38),verb,fade(81.34,82.38,85.3,86.38))
 label('Nouns',nouns,'nouns',41,(-88,-62),gold,fade(86.1,87.29,92.65,93.64))
 name=new('From sailing to a sail',None,root)
 vec(name,'location',[(79.43,V((.28,.08,0))+sail.location+pt['sail'][0].location),(83.38,sail.location+pt['sail'][0].location),(85.88,nouns.location+fam['sail'][0].location),(92,nouns.location+fam['sail'][0].location)],mode='BEZIER')
 label('Sail',name,'sail',48,(0,33),white,fade(79.29,80.24,92.64,93.7))

def grammar():
 g.collection('R5 • What the word does')
 core=new('Local origin • grammar',None,root)
 lamp(core,'Grammar',88.8,144,gold,.037)
 grid(core,'Grammar',heading(-32,-65,13),88,141,.37,1.35)
 arc('Nouns',core,.68,gold,heading(-32,-65,13),90,140,.29)
 # Verb directions leave the axis toward actions below the viewer.
 # The comparison word 'sail' has a different grammatical neighbor here.
 v=V((-1.18,-.74,-.80));a=V((-.865,.288,-1.564))
 acts=new('Grammar • verbal',None,root,v)
 desc=new('Grammar • descriptive',None,root,a)
 grid(acts,'Verbs',heading(32,-52,-13),86,111,.29,.64)
 grid(desc,'Adjectives',heading(5,-58,20),95,133,.31,.82)
 for tag,h,p,c,t,stop in [('verbs',acts,v,verb,86,111),('adjectives',desc,a,sea,94,133)]:
  lamp(h,tag,t+.48,stop,c,.023)
  # A braid rather than a single stem. Tight at the origin, then fans out.
  for k in range(3):
   pp=[]
   for j in range(k,36,3):
    points=[];u=Z.cross(p).normalized();w=p.cross(u).normalized()
    for l in range(25):
     f=l/24;m=j*2.4+f*.57;r=.048*sqrt((j+1)/36)*sin(f*pi)
     points.append(f*p+(1-f)*f*(-.95*Z+.4*X)+r*(u*cos(m)+w*sin(m)))
    pp.append(points)
   o=line('Grammar • '+tag+' filaments '+str(k),root,pp,.0036,c,fade(t,t+1,stop-2,stop,.55-k*.07))
   sized(o,[(t,.02),(t+.91,1)])
 branch=field('Verb',acts,87.4,109.4,[verb,color('b3ecff'),color('779ccd')],[('sail',(-.74,-.31,.26)),('build',(.49,-.43,.12)),('.come',(-.54,.25,-.41)),('.see',(-.67,-.18,-.12)),('.make',(.11,-.37,.77)),('.open',(-.94,.14,-.57)),('.run',(-.58,-.06,.71)),('.travel',(.44,-.31,.52)),('.do',(.18,-.37,-.31)),('.fly',(-.28,-.39,-.09)),('.raise',(-.89,.25,.34)),('.take',(-.72,.19,-.11)),('.put',(.65,-.1,-.16))],.0078,3.47,[(.1,-.15,-.22)])
 note('Action',branch,'sail',94.5,101.65,(-25,-36),38)
 note('Action',branch,'build',95.4,101.68,(4,-42),38)
 label('Action roots',acts,'verbs',42,(-83,49),verb,fade(89.7,91.6,99.1,101))
 label('A description',desc,'adjectives',42,(24,-53),sea,fade(97.2,98.8,102.1,104.28))
 # The sailboat heel gives the adjective a consequence before we generalise.
 wire('Leak',203,453,4.61,101.2,[(105.6,206,453,4.5),(109.4,211,446,4.64),(113.42,191,457,4.74)],271,(95,98,98,107.8,113.05))
 pairs=[('clever',V((-2.002,.797,-1.427)),103.1,111.2),('useful',V((-1.028,.859,-.715)),104.59,113.4),('light',V((-.103,1.026,-.044)),101.42,122.35)]
 others=[('.broad',(-.68,.36,-.32)),('.narrow',(-.79,.11,.11)),('.long',(.78,.11,-.68)),('.short',(.67,-.14,-.94)),('.quick',(.38,.28,-.26)),('.dark',(-.48,.18,-.19)),('.slow',(-.72,.16,.19)),('.small',(.62,-.1,.39)),('.bright',(.32,.12,.25)),('.new',(.22,.38,-.7))]
 field('Qualities',desc,95.2,115.7,[color('82b4cb'),color('a6ecc8'),color('70b8a9')],others,.006,5.5,[(.06,.13,.23)])
 # Hold the words and offsets at source while their individual rays travel.
 for j,(w,d,arrive,t) in enumerate(pairs):
  anchor,shaft,head=link('Attribute '+w,desc,d-a,sea,fade(arrive-2,arrive-.82,128.57,130.1),arrive-2,arrive-.55,.011,bend=V((.037,.215,.24)))
  # The hull has its own stage until the use-test ends.
  if w=='clever':
   stage=new('Word • clever',None,root)
   vec(stage,'location',[(102.04,on_plane(102,263,163,5.6)),(111.65,on_plane(111.65,249,173,5.6)),(114.8,d)],mode='BEZIER')
  else:stage=anchor
  note('Quality',{w:[stage]},w,arrive-.8,128.85,((69,12) if w=='useful' else (18,-32)) if w!='clever' else (-51,-35),40,white)
  start=[115.98,119.63,122.17][j]
  vkey=fade(start,start+.62,126.6+j*.44,128.6+j*.44)
  h,sh,hd=link('Change • '+w,anchor,.62*Y,color('5af9e6',1.15),vkey,start,start+1.08,.0116,bend=.24*Y)
  label('Form • '+w,h,w+'ness',43,(0,33),color('95ffeb'),fade(start+.64,start+1.4,126.47+j*.48,128.39+j*.48))
  # Only copies move. Each rim retains its illuminated source until convergence.
  depart=126.54+j*.48;end=130.81+j*.43
  cp=new('Common difference • '+w,None,root,d)
  _to=on_plane(129,255+242*j,325,6.26)
  key=[];rad=[]
  for k in range(131):
   tt=depart+(138.8-depart)*k/130
   m=ramp(tt,depart,end)
   u=ramp(tt,131.05+j*.49,136.24+j*.44)
   dest=on_plane(tt,245+217*j,421+22*sin(m*pi),5.16)
   q=d.lerp(dest,m)+V((.08*j,.12,.05))*sin(pi*m)
   z=pose(tt)[0];c=V((0,0,z))
   v=q.lerp(c,u)+Y*(.15*sin(pi*u))
   key.append((tt,v));rad.append((tt,(1-u)+u*blend_basis(tt)))
  vec(cp,'location',key);sized(cp,rad)
  e=fade(depart,depart+.77,137.11,138.81,.89)
  link('Translation • '+w,cp,Y*.62,sea,e,depart-.82,depart-.02,.0116,bend=Y*.232)
 # Cylinders of light on the shared occurrence, remaining intelligible at approach.
 # Project a common baseline through the three translated differences.
 # Keep all guides attached as the word origins approach one another.
 bases=[by['Common difference • '+w] for w,*_ in pairs]
 for i in [0,1]:
  for j in [0,1]:
   T=np.linspace(127.5,137.59,147)
   P=[];Q=[];S=[]
   for t in T:
    def pos(base):
     v=V([g.fc(base,'location',k).evaluate(frame(t)) for k in range(3)])
     return v+(Y*.62*g.fc(base,'scale',1).evaluate(frame(t)))*j
    p=pos(bases[i]);delta=pos(bases[i+1])-p
    P.append((t,p))
    q=delta.to_track_quat('Z','Y')
    if Q and q.dot(Q[-1][1])<0:q.negate()
    Q.append((t,q));S.append((t,(1,1,max(.001,delta.length))))
   item=line('Parallel pair %i.%i'%(i,j),root,[[Z*(h/16),Z*((h+.42)/16)] for h in range(16)],.0031,sea,fade(128.42,130,134.08,135.21,.47))
   vec(item,'location',P);vec(item,'rotation_quaternion',Q);vec(item,'scale',S)
 for j,obj in enumerate(bases):
  dot('Starting word '+str(j),obj,zero,.019,white,fade(126.56+.5*j,127.52+.5*j,135.1,136.61,.96))
 for k in range(3):
  a=125.9+k*4.3;v=fade(a,a+.42,a+1.8,a+2.17,.65)
  ob=line('Recognition '+str(k),probe,[g.circle(.059,X,Z,Y*.04,n=42)],.0041,sea,v)
  vec(ob,'location',[(a,zero),(a+2.17,Y*.45)],mode='BEZIER')
  sized(ob,[(a,.3),(a+.68,1.05),(a+2.17,1.9)])
