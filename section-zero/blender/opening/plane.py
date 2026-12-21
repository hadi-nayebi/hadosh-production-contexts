"""The tabletop plane. Position, reference grid and arrow direction share an origin."""
from motifs import *
import line,move
# 12 arrows on the plane. The patrol cutter is the thirteenth in space.
XY={'galleon':(1.116,.633),'yacht':(1.116,-.484),'runabout':(-1.12,-.626),
    'canoe':(-1.022,.485),'kayak':(-1.456,.789),'hovercraft':(1.477,-.81),
    'speedboat':(.414,-.716),'houseboat':(.208,-.413),'cutter':(.550,-.685),
    'trireme':(.262,.84),'coracle':(-1.536,.156),'longship':(-.495,.843),'carrack':(.68,.744)}
def camera_angle(f):
 # The tilt is animated on the camera. Read its actual key values so
 # the nameplates follow the lens throughout both camera moves.
 cam=bpy.context.scene.camera
 return cam.animation_data.action.fcurves.find('rotation_euler',index=0).evaluate(f)

def follow_lens(obj,until=1385,flat=False):
 for f in [*range(84,170),*range(1314,1386)]:
  if f>until:break
  a=camera_angle(f)
  if flat and f>=1314:
   a*=1.-move.ease((f-1314)/71)
  key(obj,'rotation_euler',f,(a,0,0),'LINEAR')

def grid(p,start=None):
 g=empty('Grid • size and history',(0,0,.002),p)
 lines=empty('Grid • divisions',(0,0,0),g)
 for k in range(-8,9):
  if k:box('Size division',(k*.186,0,.002),(.0036,1.828,.0035),m('#C8B596'),parent=lines)
 for k in range(-5,6):
  if k:box('History division',(0,k*.169,.002),(3.29,.0036,.0035),m('#C8B596'),parent=lines)
 hx=empty('Size axis',(0,0,.004),g);hy=empty('History axis',(0,0,.004),g)
 for ob,dims,c in ((hx,(3.46,.014,.008),TEAL),(hy,(.014,2.06,.008),INK)):
  box('Major axis',(0,0,.004),dims,m(c),parent=ob)
 for k in range(-4,5):
  if k:box('Scale notch',(k*.372,0,.007),(.010,.039,.008),m(TEAL),parent=hx)
 for k in range(-4,5):
  if k:box('Time notch',(0,k*.205,.007),(.035,.010,.008),m(INK),parent=hy)
 sz=pill(hx,'SIZE',(1.682,0,.012),.361,.168,TEAL,PAPER,sz=.097)
 small=typ(hx,'smaller',(-1.538,-.106,.011),.075,TEAL,'book')
 old=pill(hy,'EARLIER',(0,1.088,.012),.536,.172,INK,PAPER,sz=.096)
 new=pill(hy,'RECENT',(0,-1.084,.012),.52,.17,INK,PAPER,sz=.096)
 origin=empty('Origin',(0,0,.046),g)
 pin(origin,(0,0,0),.057,INK,.027);pin(origin,(0,0,.016),.029,HONEY,.01)
 if start:
  # Stand the names on the rim of the plane while it is seen at 30°.
  for obj,xyz in [(sz,(1.858,.167,.104)),(small,(-1.812,-.238,.055)),
                  (old,(0,1.228,.102)),(new,(0,-1.281,.094))]:
   home=tuple(obj.location)
   follow_lens(obj,flat=True)
   # Keep the ship's stern clear of the scale while all three boats
   # share one line. The label comes in after the ship moves up.
   if obj==sz:
    loc(obj,(84,home),(138,(1.949,.082,.100)),(475,(1.949,.082,.100)),
        (552,xyz),(1314,xyz),(1385,home))
   elif obj==small:
    loc(obj,(84,home),(160,xyz),(1332,xyz),(1385,home))
   else:
    loc(obj,(84,home),(160,xyz),(1314,xyz),(1385,home))
  on(sz,113,13)
  scl(small,(113,0),(126,tuple(small.scale)))
  sweep(lines,start,65,1);on(hx,start,17);sweep(hy,start+10,62,1)
  on(origin,start+32,15)
  scl(old,(1,0),(460,0),(481,1));scl(new,(1,0),(574,0),(599,1))
  tap(sz,289,28);tap(old,512,35);tap(new,606,31)
  tap(sz,1143,23);tap(old,1242,34);tap(new,1242,34);tap(origin,1368,28,1.84)
  tap(sz,2224,27);tap(old,2425,24)
 return g
def cone(parent,pos,axis,r,l,col):
 a=Vector(axis).normalized()
 v=[(r*cos(2*pi*i/16),r*sin(2*pi*i/16),0) for i in range(16)]+[(0,0,l)]
 faces=[(i,(i+1)%16,16) for i in range(16)]+[tuple(range(15,-1,-1))]
 o=mesh('Arrowhead',v,faces,pos,m(col),parent)
 o.rotation_euler=a.to_track_quat('Z','Y').to_euler()
 return o
def arrow(p,k,tip=None,tint=None,weight=.016):
 if tip is None:tip=(*XY[k],0)
 d=Vector(tip);axis=d.normalized()
 a=empty('Vector | '+k,(0,0,.04),p)
 col=tint or PALETTE[k]
 head=.103 if d.length>.74 else .082
 rod(a,'Shaft | '+k,(0,0,0),d-axis*(head-.006),weight,col)
 cone(a,d-axis*head,axis,weight*2.93,head,col)
 return a
def tag(p,k,pos,w=None,model=None,angle=.457,scale=1,bg=None):
 a=empty('Caption | '+k,pos,p);a.rotation_euler.x=angle
 w=w or .074*len(k)+.12
 pill(a,k.upper(),(0,0,.001),w*scale,.186*scale,bg or PALETTE[k],PAPER,sz=.106*scale)
 if model:
  # Mount the miniature at a comfortable three-quarter view above its enamel label.
  fleet(a,k,(0,.162*scale,.006),model,-.95)
 return a
def point(p,k,pos=None):
 a=empty('Location | '+k,pos or (*XY[k],.011),p)
 pin(a,(0,0,.006),.045,PALETTE[k],.015)
 pin(a,(0,0,.016),.019,PAPER,.009)
 return a
def focus(p,k,spans,xy=None,r=.086):
 for a,b in spans:
  q=empty('Accent | '+k,(*(xy or XY[k]),.035),p)
  rim(q,r,PALETTE[k],weight=.012)
  on(q,a,12);off(q,b-10,10)
  if b-a>55:tap(q,a+16,29,1.21)
def guides(p,xy,when,finish):
 x,y=xy
 q=empty('Projection',(x,y,.015),p)
 for dx,dy in [(-x,0),(0,-y)]:
  n=max(2,int(sqrt(dx*dx+dy*dy)/.086))
  for i in range(n):
   rod(q,'Dotted projection',(dx*i/n,dy*i/n,0),(dx*(i+.49)/n,dy*(i+.49)/n,0),.006,COPPER)
 on(q,when,18);off(q,finish,16)
def snapshot(p,peak,number,local=False):
 # Self-contained viewfinder in camera space, briefly marked when the shutter sounds.
 cam=bpy.context.scene.camera
 a=empty('B033' if number==1 else 'B040',(0,0,-4.9),cam)
 w=1.96 if number==1 else 2.20
 ht=1.167
 for x in (-1,1):
  for y in (-1,1):
   stroke(a,'Viewfinder corner',[(x*w,y*(ht-.175),0),(x*w,y*ht,0),(x*(w-.19),y*ht,0)],.015,TEAL if number==1 else PAPER)
 small=pill(a,'0'+str(number),(-w+.317,ht,.006),.25,.17,INK,PAPER,'mono',sz=.096)
 for c in a.children_recursive:
  c.visible_shadow=False
 on(a,peak-20,15);off(a,peak+46,14)
 flash=empty('Flash',(0,0,-4.6),cam)
 # The cream shutter sweeps in and out in six frames, revealing the same held view.
 light=h.emit('Paper white '+str(number),'#FFF6DC',1.1)
 for k in (-1,1):
  b=box('Shutter blade',(0,1.39*k,0),(4.85,1.43,.01),light,parent=flash)
  b.visible_shadow=False
  loc(b,(peak-4,(0,2.21*k,0)),(peak,(0,.70*k,0)),(peak+5,(0,2.21*k,0)))
 on(flash,peak-6,1);off(flash,peak+6,1)
def endstate(p,animated=False):
 data=[]
 for k in ('houseboat','speedboat'):
  ar=arrow(p,k)
  x,y=XY[k]
  e=point(p,k)
  if k=='houseboat':
   token=tag(p,k,(-.37,-.383,.07),w=.803,model=None)
   rod(token,'Houseboat leader',(.41,0,-.01),(.514,0,-.01),.005,PALETTE[k])
  else:
   token=tag(p,k,(1.02,-.707,.07),w=.78)
   rod(token,'Speedboat leader',(-.40,0,-.01),(-.526,0,-.01),.005,PALETTE[k])
  data.append((ar,e,token))
 badge=pill(p,'[6, 2]',(1.021,-.965,.018),.634,.205,INK,PAPER,'mono',sz=.118)
 badge.rotation_euler.x=.457
 if animated:
  for j,(ar,e,t) in enumerate(data):
   on(t,3266+j*27)
   tap(t,3313+j*27,23)
   tap(t,3516+j*43,25)
   if j==1:
    loc(t,(3741,(1.02,-.707,.07)),(3782,(1.390,-.707,.07)),(3831,(1.390,-.385,.07)),(3886,(1.02,-.707,.07)))
    # Deform only the vector's length and heading. The origin never moves.
    for f,tx,ty in [(3741,.414,-.716),(3782,.784,-.716),(3831,.784,-.394),(3886,.414,-.716)]:
     loc(e,(f,(tx,ty,.011)))
     scl(ar,(f,(tx/.414,ty/-.716,1)))
    for f,word,x1,y1 in [(3702,'[6, 2]',1.02,-.965),(3762,'[7, 2]',1.39,-.965),(3809,'[7, 4]',1.39,-.64)]:
     q=pill(p,word,(x1,y1,.018),.634,.205,INK,PAPER,'mono',sz=.118);q.rotation_euler.x=.457
     on(q,f,7);off(q,{3702:3754,3762:3801,3809:3853}[f],7)
  on(badge,3879,12);tap(badge,3934,29)
 return data,badge
def build(s):
 move.plane(s)
 before=group('03.01   /   Inherited size line')
 line.ruler(before,False)
 old,models,badge,era,sz=line.final_set(before,False)
 off(badge,16,8)
 bracket=pill(models[-1],'[8,  ]',(0,-.714,.021),.683,.237,PALETTE['galleon'],PAPER,'mono',sz=.126)
 on(bracket,22,10)
 two=typ(bracket,'8',(.154,0,.027),.126,PAPER,'mono')
 # This small plate holds the first two coordinate slots.
 t=empty('Second coordinate',(0,0,0),bracket)
 two.parent=t;on(t,39,13);tap(bracket,62,19)
 off(before,85,29)
 p=group('03.02   /   Size × history')
 grid(p,99)
 q=group('03.03   /   Place the words')
 # The galleon initially stays on the inherited X position.
 g=point(q,'galleon',(1.116,0,.011));on(g,115,15)
 gt=tag(q,'galleon',(1.116,.234,.072),.748,.398)
 on(gt,127,20);tap(gt,212,23,1.07)
 pair=pill(q,'[8, 8]',(1.116,-.265,.025),.643,.207,INK,PAPER,'mono')
 pair.rotation_euler.x=.457;on(pair,152)
 date=pill(q,'c. 1600',(1.116,1.026,.039),.694,.17,INK,PAPER,'book')
 date.rotation_euler.x=.457;on(date,347);tap(date,387,25)
 off(date,455);off(pair,453)
 ship=next(c for c in gt.children if c.name.startswith('Model'))
 loc(ship,(465,(0,.162,.006)),(536,(-.60,-.155,.012)))
 loc(g,(465,(1.116,0,.011)),(536,(1.116,.633,.011)))
 loc(gt,(465,(1.116,.234,.072)),(536,(1.116,.91,.072)))
 guides(q,XY['galleon'],513,666)
 focus(q,'galleon',[(539,581),(758,805)])
 features={'galleon':(g,gt)}
 for k,t,x,y in [('yacht',797,1.116,-.772),('runabout',985,-1.12,-.921)]:
  e=point(q,k)
  label=tag(q,k,(x,y,.07),.741 if k=='runabout' else .54,None)
  miniature=fleet(label,k,(0,.243,.018),.464,-.95)
  # Reserve the area between the dot and tag for the number itself.
  miniature.location.x=-.656 if k=='yacht' else .663
  miniature.location.y=-.01
  on(e,t);on(label,t+5,23)
  guides(q,XY[k],t+10,t+110)
  features[k]=(e,label)
 for k,t in [('galleon',1122),('yacht',1140),('runabout',1158)]:
  focus(q,k,[(t,t+85)],r=.102)
  tap(features[k][1],t+32,26,1.075)
 for k in features:guides(q,XY[k],1214,1295)
 dots={k:v[0] for k,v in features.items()}
 arr={}
 for k,f in [('galleon',1387),('yacht',1413),('runabout',1439)]:
  a=arrow(q,k);on(a,f,33);arr[k]=a
  tap(features[k][1],f+37,23,1.08)
  focus(q,k,[(1542+list(features).index(k)*20,1646)])
 for k,(d,t) in features.items():off(t,1664,15)
 for k,f,xy in [('canoe',1699,(-.892,.220)),('kayak',1733,(-1.44,.997))]:
  dots[k]=point(q,k);on(dots[k],f,18)
  t=tag(q,k,(*xy,.053),.59)
  example=fleet(t,k,(.64,.01,.018) if k=='kayak' else (-.641,.025,.018),.515,-.63)
  off(example,1844,15)
  on(t,f,17);off(t,2490,12)
  guides(q,XY[k],1764,1836)
  arr[k]=arrow(q,k);on(arr[k],1905+(k=='kayak')*12,24)
  focus(q,k,[(1933,2003),(2321,2483)])
  tap(t,2340+21*(k=='kayak'),24)
 t=tag(q,'yacht',(1.122,-.746,.053),.56);on(t,1986);off(t,2184)
 fleet(t,'yacht',(-.637,-.018,.015),.533,-.94)
 focus(q,'yacht',[(2012,2162)])
 guides(q,XY['yacht'],2024,2111)
 for k in ['canoe','kayak']:guides(q,XY[k],2398,2482)
 for k,f in [('coracle',2508),('longship',2515),('trireme',2521),('carrack',2528),('hovercraft',2540)]:
  dots[k]=point(q,k);arr[k]=arrow(q,k);on(arr[k],f,24);on(dots[k],f+16,12)
 e=group('03.04   /   Houseboat and speedboat')
 last,badge=endstate(e,True)
 for i,(a,d,t) in enumerate(last):
  on(a,2550+i*9,23);on(d,2565+i*9,12)
 for k,f,xy,w in [('canoe',2591,(-.927,.221),.55),('kayak',2610,(-1.47,.997),.54),('hovercraft',2781,(1.25,-1.026),.829)]:
  t=tag(q,k,(*xy,.061),w);on(t,f);off(t,2741 if k=='kayak' else 2929)
  focus(q,k,[(f+8,2735 if k=='kayak' else 2929)])
 tap(dots['canoe'],2853,36,1.47);tap(dots['hovercraft'],2853,36,1.47)
 # Bring the labels back for the photograph. The rows leave the center open.
 plate_names={
  'longship':(-.694,1.08),'trireme':(.351,1.084),'carrack':(1.187,1.071),
  'coracle':(-1.538,.341),'galleon':(1.485,.508),'runabout':(-1.13,-.865),
  'yacht':(1.455,-.32),'houseboat':(-.296,-.343),'speedboat':(.48,-.920),
  'canoe':(-.902,.221),'kayak':(-1.44,1.015),'hovercraft':(1.393,-1.029)}
 for i,(k,(x,y)) in enumerate(plate_names.items()):
  t=tag(q,k,(x,y,.064),scale=.94)
  on(t,2929+(i%5)*4,13);off(t,3208+(i%5)*4,13)
 for name in ('Tag | EARLIER','Tag | RECENT'):
  o=bpy.data.objects.get(name)
  if o:
   off(o,2916,12);on(o,3238,14)
 snapshot(q,2976,1)
 off(q,3255,26)
 focus(e,'speedboat',[(3332,3445),(3587,3676),(3910,3989)])
 focus(e,'houseboat',[(3332,3445)])
