"""A persistent word map. Local frames belong to the third unit."""
from motifs import *
import plane
from math import radians, hypot, degrees

def radial(angle, projected):
 # Invert the inclined camera's projection at the arrow plane.
 a=radians(angle)
 c=cos(.457);d=5.49-c*.038
 w=projected*d/(5.49-projected*sin(a)*sin(.457)/c)
 return (w*cos(a),w*sin(a)/c)

XY={'galleon':(1.30,.633),'yacht':(1.30,-.595),'runabout':(-1.12,-.595),
    'canoe':radial(149,1.01),'kayak':radial(141,1.01),
    'speedboat':radial(-61,.800),'houseboat':radial(-69,.800)}

DARK='#483521';GREEN='#006656';ORANGE='#BC471F';LIGHT='#BA9870'
def grade(mat,frames):
 for node in ('Body','Bounce'):
  socket=mat.node_tree.nodes[node].inputs[0]
  for fr,col in frames:
   socket.default_value=h.color(col)
   socket.keyframe_insert('default_value',frame=fr)
def tone(k,title,base):
 m0=h.mat('Map | '+k+' | '+title,base)
 return m0
def pointer(p,k,f,mat):
 # Root at the brass origin. A growing shaft carries a constant-size head.
 x,y=XY[k]
 a=empty('Vector | '+k,(0,0,.040),p)
 a.rotation_euler.z=atan2(y,x)
 arm=empty('Length | '+k,(0,0,0),a)
 rod(arm,'Shaft | '+k,(0,0,0),(1,0,0),.009,mat)
 tip=empty('Head | '+k,(0,0,0),a)
 plane.cone(tip,(0,0,0),(1,0,0),.031,.077,mat)
 length=hypot(x,y)-.096
 duration=27 if f<2500 else 16
 scl(arm,(f,(.004,1,1)),(f+duration,(length+.005,1,1)))
 loc(tip,(f,(.004,0,0)),(f+duration,(length,0,0)))
 on(tip,f,6)
 on(a,f,2)
 return a,arm,tip

def origin(p):
 o=empty('B027 | Compass cap',(0,0,.083),p)
 pin(o,(0,0,0),.065,INK,.015)
 pin(o,(0,0,.011),.040,HONEY,.010)
 pin(o,(0,0,.020),.020,PAPER,.008)
 on(o,1354,12)

def build(s,features=None):
 p=group('03.04   /   Direction and comparison')
 origin(p)
 pointers={}
 palette={}
 for k,f in [('galleon',1385),('yacht',1403),('runabout',1421)]:
  mat=palette[k]=tone(k,'line',DARK)
  pointers[k]=pointer(p,k,f,mat)
 if features:
  _prediction(p,features,palette,pointers)
  chips=_fan(p,features,palette,pointers)
  _lighting(features,palette,chips,pointers)
  _memory(p)
  _compare(p)
  _slide(p,pointers,palette)

def drop(p,k,dx,dy,f,end):
 x,y=XY[k]
 a=empty('Projection | '+k,(x,y,.026),p)
 n=max(2,round(hypot(dx,dy)/.09))
 for i in range(n):
  rod(a,'Projection | mark',(dx*i/n,dy*i/n,0),(dx*(i+.5)/n,dy*(i+.5)/n,0),.0055,'#9F512A')
 axis=0 if dx else 1
 sweep(a,f,15,axis);scl(a,(f-1,0));off(a,end-12,12)
def ring(p,k,periods):
 plane.focus(p,k,periods,XY[k],r=.060)

def _prediction(p,features,palette,pointers):
 import placement
 for k,t,side in [('canoe',1700,-1),('kayak',1724,1)]:
  x,y=XY[k]
  dot=placement.pin_root(p,k,x,y)
  label=plane.tag(p,k,(-1.336,1.158,.052) if k=='canoe' else (-.630,1.158,.055),.606)
  model=empty('B028 | Boat '+k,(x,y,0),p)
  dx=.328*side
  rod(model,'Strut | '+k,(0,0,.038),(dx,.006,.120),.006,'#764021')
  pin(model,(dx,.006,.120),.021,HONEY,.013)
  hull=fleet(model,k,(dx,.006,.126),.551,-.25)
  hull.rotation_euler.z=-.34
  on(dot,t,10);on(model,t+2,16);on(label,t+5,15)
  features[k]=(dot,label,model)
  mat=palette[k]=tone(k,'line',GREEN)
  # The question ends before either shaft appears.
  pointers[k]=pointer(p,k,1909 if k=='canoe' else 1918,mat)
  ring(p,k,[(1937,1989)])
  drop(p,k,0,-y,1751,1820)
  drop(p,k,-x,0,1781,1825)
  drop(p,k,0,-y,2420,2500)
  drop(p,k,-x,0,2454,2503)
 ring(p,'yacht',[(1998,2169)])
 x,y=XY['yacht']
 drop(p,'yacht',0,-y,2020,2106)
 drop(p,'yacht',-x,0,2058,2120)
 for k,t in [('runabout',2258),('yacht',2226)]:
  x,y=XY[k]
  drop(p,k,0,-y,t,2308)
XY.update(coracle=(-1.041,.19),longship=(-.389,.779),trireme=(.348,.840),
          carrack=(.830,.748),hovercraft=radial(-31,1.43))
SLOTS={
 'galleon':(1.509,.822,.687),'yacht':(1.519,-.372,.589),
 'runabout':(-1.115,-.844,.759),'canoe':(-1.306,.486,.551),
 'kayak':(-1.252,.807,.546),'longship':(-.716,1.086,.734),
 'coracle':(-1.487,.185,.653),'trireme':(.666,1.091,.654),
 'carrack':(1.365,1.111,.656),'hovercraft':(1.485,-.984,.792),
 'houseboat':(-.256,-.805,.785),'speedboat':(.692,-.888,.689)}
NEW=('coracle','longship','trireme','carrack','hovercraft','houseboat','speedboat')
def _letter(p,k,t):
 x,y,w=SLOTS[k]
 a=empty('Word | '+k,(x,y,.059),p)
 a.rotation_euler.x=.457
 edge=tone(k,'edge','#996331')
 face=tone(k,'tablet','#FFEEC5')
 ink=tone(k,'ink','#33271C')
 plate(a,'Rim | '+k,(0,0,.004),w,.186,edge,.043,.011)
 plate(a,'Glaze | '+k,(0,0,.014),w-.018,.168,face,.036,.012)
 typ(a,k.upper(),(0,.003,.022),.105,ink,'label',w-.080)
 on(a,t,14)
 return a,edge,face,ink

def _dot(p,k,mat):
 a=empty("Map pin | "+k,(*XY[k],.035),p)
 pin(a,(0,0,0),.035,mat,.015)
 pin(a,(0,0,.01),.015,PAPER,.008)
 return a

def _fan(p,features,palette,pointers):
 chips={}
 for k,(d,t,b) in features.items():
  # Hand over in two waves so that the five directions are never
  # anonymous at once. Keep the comparison pair in place the longest.
  handover=2508 if k in ('canoe','kayak') else 2490
  off(b,handover-28,23)
  off(t,handover-13,13)
  off(d,2497,13)
  dot=_dot(p,k,palette[k])
  on(dot,2497,13)
  chips[k]=_letter(p,k,handover)
 for i,k in enumerate(NEW):
  f=2519+i*10
  mat=palette[k]=tone(k,'line',DARK)
  pointers[k]=pointer(p,k,f,mat)
  dx,dy=XY[k]
  dot=_dot(p,k,mat)
  on(dot,f+7,10)
  chips[k]=_letter(p,k,f+6)
  if k=='carrack':
   staff=empty('Leader | '+k,(dx,dy,.053),p)
   rod(staff,'Leader thread | '+k,(0,0,0),(.261,.269,0),.005,mat)
   on(staff,f+11,9)
  if k=='houseboat':
   end=(.152,-.804,.051)
   staff=empty('Leader | '+k,(dx,dy,.053),p)
   rod(staff,'Leader thread | '+k,(0,0,0),(end[0]-dx,end[1]-dy,0),.005,mat)
   on(staff,f+11,9)
 return chips
# Compare by changing the glaze. The word positions and the shaft diameters hold.
FOCUS=[(1661,1681,('canoe','kayak')),(1988,2008,('yacht',)),
       (2183,2204,('yacht','runabout')),(2310,2332,('canoe','kayak')),
       (2485,2512,()),(2590,2607,('canoe','kayak')),
       (2752,2780,('canoe','hovercraft')),(2923,2944,()),
       (3257,3279,('houseboat',)),(3292,3311,('houseboat','speedboat'))]
def _lighting(features,palette,chips,pointers):
 for k,mat in palette.items():
  ray=[(1,DARK)]
  edge=[(1,'#996331')]
  face=[(1,'#FFEEC5')]
  ink=[(1,'#33271C')]
  for a,b,active in FOCUS:
   pick=k in active
   hi=ORANGE if k=='speedboat' else GREEN
   colors=([hi,hi,hi,'#FFF8D9'] if pick else
           ['#A48664','#C2A479','#F5E7CA','#776046'] if active else
           [DARK,'#996331','#FFEEC5','#33271C'])
   for curve0,color in zip([ray,edge,face,ink],colors):
    if curve0[-1][1]!=color:curve0.extend([(a,curve0[-1][1]),(b,color)])
  for mat0,curve0 in zip([mat,*chips[k][1:]],[ray,edge,face,ink]):grade(mat0,curve0)
  for o in pointers[k][0].children_recursive:o.visible_shadow=False
 # Only the materials of these five assemblies are varied. Other scene users keep theirs.
 for k,parts in features.items():
  materials={}
  for part in parts:
   for ob in part.children_recursive:
    if ob.type not in ('MESH','FONT','CURVE'):continue
    for slot in ob.material_slots:
     src=slot.material
     if not src or not src.node_tree or not src.node_tree.nodes.get('Body'):continue
     if src not in materials:
      material=src.copy()
      materials[src]=material
      full=tuple(src.node_tree.nodes['Body'].inputs[0].default_value)
      amount=.074 if part==parts[1] else .20
      dim=tuple(c*(1-amount)+r*amount for c,r in zip(full,(.92,.77,.54,1)))
      keys=[(1,full)]
      for a,b,active in FOCUS[:4]:
       new=full if k in active else dim
       if keys[-1][1]!=new:keys.extend([(a,keys[-1][1]),(b,new)])
      grade(material,keys)
     slot.link='OBJECT'
     slot.material=materials[src]

def _memory(p):
 plane.snapshot(p,2976,1)
 # A small print of the direction pattern travels into the left margin.
 cam=bpy.context.scene.camera
 card=empty('B033 | Saved directions',(-1.916,.846,-4.8),cam)
 plate(card,'Photo | paper',(0,0,0),.737,.426,'#FFF9D5',.007,.007)
 plate(card,'Photo | film',(0,.016,.006),.666,.342,'#E4C99A',.003,.003)
 for k,(x,y) in XY.items():
  rod(card,'Photo | '+k,(0,.016,.013),(x*.18,y*.143+.016,.013),.0036,DARK)
  pin(card,(x*.18,y*.143+.016,.015),.011,GREEN,.004)
 pin(card,(0,.016,.017),.019,INK,.003)
 for c in card.children_recursive:c.visible_shadow=False
 loc(card,(2981,(-1.930,.577,-4.8)),(3013,(-2.040,.788,-4.8)),(3029,(-2.040,.799,-4.8)),(3066,(-2.294,1.245,-4.8)))
 scl(card,(2980,0),(2990,1.02),(3013,.89),(3031,.89),(3066,0))
 key(card,'rotation_euler',2980,(0,0,0))
 key(card,'rotation_euler',3013,(0,0,.094))

def _compare(p):
 for k,t,x,y in [('houseboat',3273,-.293,-.652),('speedboat',3301,.664,-.747)]:
  model=fleet(p,k,(x,y,.032),.366,-.617,'B034 | '+k)
  on(model,t,16)
  if k=='speedboat':tap(model,3584,26,1.13)
  off(model,3671,19)
  x,y=XY[k]
  drop(p,k,0,-y,3507,3577)

def _slide(p,pointers,palette):
 # Bake the angle from the moving point. This preserves the head's silhouette
 # even at the shortest length, while the base stays exactly at the origin.
 arrow,arm,head=pointers['speedboat']
 dot=bpy.data.objects['Map pin | speedboat']
 x0,y0=XY['speedboat']
 pins=((3748,x0,y0),(3783,x0+.236,y0),(3790,x0+.236,y0),
       (3822,x0+.236,y0+.220),(3857,x0+.236,y0+.220),(3893,x0,y0))
 # The tether stays attached to its word while only the point changes.
 thread=empty('B035 | Tether',(.417,-.802,.053),p)
 rod(thread,'B035 | Copper line',(0,0,0),(1,0,0),.005,palette['speedboat']).visible_shadow=False
 scl(thread,(2589,0),(2598,(hypot(x0-.417,y0+.802)-.023,1,1)))
 for j,((a,xa,ya),(b,xb,yb)) in enumerate(zip(pins,pins[1:])):
  for f in range(a+(j>0),b+1):
   u=(f-a)/(b-a)
   u=u*u*(3-2*u)
   x,y=xa+(xb-xa)*u,ya+(yb-ya)*u
   dx,dy=x-.417,y+.802
   r=hypot(x,y)-.096
   key(dot,'location',f,(x,y,.035),'LINEAR')
   key(arrow,'rotation_euler',f,(0,0,atan2(y,x)),'LINEAR')
   key(arm,'scale',f,(r+.005,1,1),'LINEAR')
   key(head,'location',f,(r,0,0),'LINEAR')
   key(thread,'scale',f,(hypot(dx,dy)-.023,1,1),'LINEAR')
   key(thread,'rotation_euler',f,(0,0,atan2(dy,dx)),'LINEAR')
 # The plate stays put. Only the affected component of the pair changes.
 q=empty('B035 | Speedboat coordinates',(.692,-1.112,.036),p)
 q.rotation_euler.x=.457
 plate(q,'Coordinates | ink',(0,0,.011),.554,.178,INK,.032,.018)
 for x,glyph in [(-.200,'['),(-.022,','),(.200,']')]:
  typ(q,glyph,(x,.007,.023),.079,PAPER,'mono')
 for x,normal,sub,lo,hi in [(-.111,'6','7',3770,3877),(.101,'2','4',3810,3877)]:
  a=empty('Coordinates | '+normal,(x,.002,.025),q)
  b=empty('Coordinates | '+sub,(x,.002,.025),q)
  typ(a,normal,(0,0,0),.085,PAPER,'mono')
  typ(b,sub,(0,0,0),.085,HONEY,'mono')
  scl(a,(lo-1,1),(lo,0),(hi-1,0),(hi,1))
  scl(b,(lo-1,0),(lo,1),(hi-1,1),(hi,0))
 on(q,3699,15)
