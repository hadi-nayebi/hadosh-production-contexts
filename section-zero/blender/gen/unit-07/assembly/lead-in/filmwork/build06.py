"""A second choice of axes, one close approach, then a copy of the step."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from fleet import *
import titles06 as titles, drums06
load_assets(lambda n:not n.startswith(('Mean • shaft edge','Mean • tip edge','ID houseboat •','ID cutter •','House mean point','Houseboat tip')))
import dwellings05
entries=B.spec(str(S),'house-examples')['rows']
dwellings05.install([row['word'] for row in entries])
night()
cam=ob('Camera • continuous');cam.data.animation_data_clear()
cam.data.lens=35;cam.data.sensor_width=36
import concept_space as stage,properties06
local,far=stage.install()
values=B.spec(str(S),'boat-examples')
spec['chosen_tips']=properties06.derive(values,spec['origin'])
house_offset=V(spec['chosen_tips']['houseboat'])-O
spec['step']=house_offset.length
spec['house_direction']=list(house_offset.normalized())
E=B.spec(str(S),'entrance');H=V(spec['house_direction']).normalized();U=V((1,1,2)).normalized()
L=next(iter(E['grids'].values()))[0][0];dist=spec['distance'];step=spec['step']
import camera06 as view
shot_frames=view.install(cam)
titles.sample()
tail=empty('Tail | fleet',O)
tail.parent=local
tail.location=(0,0,0)
transfer=[(1,0),(1262,0)]+[(f,view.path(f))for f in range(1263,1339)]+[(end,dist)]
vec(tail,'location',[(f,-d4*r) for f,r in transfer],'LINEAR')
# Keep the common reference level during the final approach. Only the diagram
# guide follows the lens. All arrows and both centers remain in world space.
guide=empty('Hub | common guide')
guide.parent=far
guide.rotation_mode='QUATERNION'
guide['stabilized_common_grid']=True
sc.frame_set(1)
sc.view_layers[0].update()
shared=G.occurrence(sc,guide,stage.record['grid_scale']*dist,spec['common_grid'])

# The common guide belongs to the far origin. End its exposure before the
# local grid opens at a different point. Preserve every previous sample,
# including the R8 comparison and its outgoing easing through frame 2085.
hold=view.C['settle_turn'][0]
handoff=spec['house_grid']['window'][0]
assert hold<handoff and shared['full_window'][1]<=hold
channel='["grid_alpha"]'
exposure=curve(shared,channel)
assert exposure, 'The linked grid needs its original opacity track'
first=shared['window'][0]
# The original hold is flat. Resample only the two easing intervals.
levels=[(f,exposure.evaluate(f)) for f in range(first,hold+1)
        if f<=shared['full_window'][0] or f>=shared['full_window'][1]]
v=levels[-1][1]
levels.extend((f,v*(1-smooth((f-hold)/(handoff-hold)))) for f in range(hold+1,handoff+1))
keys(shared,channel,0,levels,'LINEAR')
last=max(f for f,a in levels if a>=spec['common_grid']['min_visible_alpha'])
shared['window']=[first,last]
sc['unit_revision']='R9-candidate'

# Dim the dashed ruler as we leave the comparison, before sighting along house.
rulers=[o for o in sc.objects if o.name.startswith(shared.name+' | ') and 'z_weight' in o]
assert len(rulers)==2
for part in [shared,*rulers]:
 for prop in ("hide_render","hide_viewport"):
  keys(part,prop,0,[(first,1),(first+1,0),(last+1,1)],"CONSTANT")
for ruler in rulers:
 ruler.keyframe_insert(data_path='["z_weight"]',frame=2065)
 ruler['z_weight']=0.
 ruler.keyframe_insert(data_path='["z_weight"]',frame=2135)
reference=view.camera_pose(2065)[1].inverted()
_,d0,k0,_,_=view.shot(2065)
tilt=[];sizes=[]
for f in list(range(1695,1893))+list(range(2065,2253)):
 _,d,k,_,_=view.shot(f)
 q=view.camera_pose(f)[1]@reference
 if tilt and q.dot(tilt[-1][1])<0:q.negate()
 tilt.append((f,q))
 sizes.append((f,(d*k0/(d0*k),)*3))
vec(guide,'rotation_quaternion',tilt,'LINEAR')
vec(guide,'scale',sizes,'LINEAR')

def retain_earlier_alpha(o,through,old_end):
 # Blender can change the handles of earlier keys when a later fade is
 # edited. Preserve the approved incoming values right up to the new cue.
 fc=curve(o,'color',3)
 pts=[tuple(k.co) for k in fc.keyframe_points]
 old=[v for v in pts if v[0]<=through]+old_end
 alpha(o,old)
 prefix={k.co.x:(k.handle_left.copy(),k.handle_right.copy())
         for k in curve(o,'color',3).keyframe_points if k.co.x<=through}
 alpha(o,pts)
 fc=curve(o,'color',3)
 for k in fc.keyframe_points:
  left,right=k.handle_left.copy(),k.handle_right.copy()
  if k.co.x<=through:
   left=prefix[k.co.x][0]
   if k.co.x<through:right=prefix[k.co.x][1]
  k.handle_left_type='FREE'
  k.handle_right_type='FREE'
  k.handle_left=left
  k.handle_right=right
 fc.update()

# The local boat map ends before the move into the tiny step. Only its grid spans the incoming cut.
ga,gd=G._kit()
g=G.occurrence(sc,local,L,spec['grid'])
axes=G.axes(sc,local,L,-60,0,1005,1045)
accent=spec['accents']
for j,a in enumerate(axes):
 axis=j//2
 endpoint=ob('Axis end | '+'XYZ'[axis]+('+' if j%2==0 else '-'))
 sign=1 if j%2==0 else -1
 keys(endpoint,'location',axis,[(1,sign*L*1.5),(434,sign*L*1.5),(495,(.14625 if axis<2 else .06310) if sign>0 else (-.075 if axis<2 else -.047))])
 a0,b0=spec['drums']['roll'][axis]
 base=tuple(a.color)
 for i,v in enumerate(base[:3]):
  keys(a,'color',i,[(1,v),(195,v*.65),(410,v*.65),(521,v),(560,2*v),(583,v),(a0,v),(a0+11,(1,.64,.12)[i]),(b0,(1,.64,.12)[i]),(b0+15,v)])
 alpha(a,[(1,.9),(108,.55),(204,.26),(405,.29),(511,.85),(560,1),(598,.7),(a0,.7),(a0+11,1),(b0,1),(b0+16,.75),(976,.72),(1005,.64),(1045,0)])
 retain_earlier_alpha(a,976,[(1050,.40),(1184,.40),(1250,0)])
tips={};byname={k:i for i,lst in enumerate(spec['groups'].values()) for k in lst}
dawn=(1,.61,.09,1);linen=(1,.92,.64,1);mint=(.23,.95,.74,1)
beam=[(1,.00034),(77,.00039),(660,.00039),(912,.000305),(1317,.000305),(1465,.00021),(1625,.00021),(1824,.00036),(1892,.0012),(2130,.001)]
def show(o,seq,spans):
 alpha(o,seq);visible(o,spans)
def size(o,seq):vec(o,'scale',[(f,(a,)*3) for f,a in seq])
def addshaft(shaftname,headname,origin,tip,palette,widths,heads,op,spans):
 sh=solid(ob(shaftname),palette);hd=solid(ob(headname),palette)
 neck=cap(hd,origin,tip,heads);shaft(sh,origin,neck,widths)
 for o in (sh,hd):show(o,op,spans)
 return sh,hd
# Maintain line weights as the focal length follows the copy.
def stroke(f):
 n,d,k,_,_=view.shot(f)
 return (d-dist*n.dot(d4))/k
def follow_radius(start,a,b):
 return [(f,stroke(f)*(a+(b-a)*view.step(f))) for f in range(start,1892,3)]
def follow_cap(start,w,h,x,y):
 return [(f,stroke(f)*(w+(x-w)*view.step(f)),stroke(f)*(h+(y-h)*view.step(f))) for f in range(start,1892,3)]
for j,k in enumerate(names):
 start=V(E['tips'][k]);finish=V(spec['chosen_tips'][k]);t=tips[k]=empty('Tip | '+k)
 # Each new property changes one coordinate. Completed values stay fixed as subsequent selectors turn.
 progression=[(1,start)];cur=start.copy()
 for axis,(a,b) in enumerate(spec['drums']['roll']):
  progression.append((a+9,cur.copy()));cur[axis]=finish[axis];progression.append((b+5,cur.copy()))
 progression.append((end,finish.copy()))
 vec(t,'location',progression)
 rgba=tuple(spec['id_colors'][k]);i=byname[k];colour=spec['group_colors'][i]
 focus=k in ('houseboat','cutter')
 op=[(1,1),(51,1),(85,1 if focus else .29),(381,1 if focus else .29),(423,1),(637,1),(664,1 if focus else .48),(873,1 if focus else .48),(928,1),(960,1)]
 for gidx,cue in enumerate(spec['group_cues']):
  emphasis=1 if i==gidx or (focus and gidx!=3) else .37
  op.extend([(cue-19,op[-1][1]),(cue,emphasis)])
 # Retain every comparison arrow as the tail moves to the distant origin.
 bright=k=='houseboat'
 op.extend([(1335,1 if bright else .68),(1410,1 if bright else .22),(1480,.63 if bright else .155),(1651,.63 if bright else .155),(1727,1 if bright else .53),(1870,.90 if bright else .46),(2050,.85 if bright else .42),(2106,.64 if bright else .31),(2142,0)])
 last=2141
 # A constant projected neck until the long axial sightline has opened up.
 widths=[(1,.00034),(77,.00039),(660,.00039),(912,.00040),(1270,.00040),(1338,.00039)]
 heads=[(f,r*3.65,r*10) for f,r in widths if f<1262]
 for f in range(1262,1893,3):
  n,d,zoom,screen,target=view.shot(f);eye=target+d*n
  startpt=view.tail(f);u=finish-eye;v=startpt-eye
  zp=-u.dot(n);zq=-v.dot(n)
  distpx=zoom*(u/zp-v/zq).length
  dx=min(.26*distpx,(11.0 if bright else 9.0) if f>=1468 else (14.0 if bright else 11.2))
  fraction=dx*zp/max(.00001,zq*(distpx-dx)+zp*dx)
  neck=zp+(zq-zp)*fraction
  radius=min(.014,(4.6 if bright else 3.4)*neck/zoom)
  length=min(.105,(finish-startpt).length*fraction)
  heads.append((f,radius,length))
  if f>1338:
   weight=(1.37 if bright else .96)
   widths.append((f,(1.8+(weight-1.8)*smooth((f-1338)/140))*zp/zoom))
 sh,hd=addshaft('Shaft | '+k,'Head | '+k,tail,t,rgba,widths,heads,op,[(1,last)])
 pin=solid(ob('Pin | '+k),rgba);pin.parent=t
 size(pin,[(f,r*1.62)for f,r in widths]);show(pin,op,[(1,last)])
 for o in (sh,hd,pin):
  retain_earlier_alpha(o,2050,[(2110,0)])
  for idx in range(3):
   v=colour[idx];cue=accent['directions']
   glow=v+(.55,.31,.08)[idx]
   beats=[(cue-10,v),(cue-3,glow),(cue+3,glow),(cue+13,v)] if o!=sh else []
   keys(o,'color',idx,[(1,rgba[idx]),(672,rgba[idx]),(863,v)]+beats)
# Restore the mean as a point on the opening frame. During the side view it reaches the real local hub.
ms,mh=addshaft('Mean • shaft','Mean • head',far,local,dawn,
 [(1,.00035),(1340,.00042)]+follow_radius(1396,2.8,2.24)+[(1892,.0034),(2065,.0034),(2152,.0022),(2204,.00158)],
 [(1,.0009,.003),(1350,.001,.006)]+follow_cap(1396,7.2,18,6,16)+[(1892,.009,.025),(2065,.009,.025),(2152,.006,.016),(2204,.0045,.013)],
 [(1,1),(25,1),(50,0),(1395,0),(1436,1),(2020,1),(2110,1),(2170,.86),(2216,0)],[(1,49),(1396,2215)])
mh.color=(1,.68,.12,1)
hearth=solid(ob('Distant | hearth'),dawn);hearth.parent=local
size(hearth,[(1,.00035),(30,.0007),(680,.00092),(1260,.0009),(1338,.0009)]+follow_radius(1341,4.4,3.55)+[(1892,.0054)])
show(hearth,[(1,0),(18,1),(2050,1),(2170,1),(2216,0)],[(2,2215)])
# Compare the original step with a translated, growing copy of the same vector.
start=empty('Tail | copy');endcopy=empty('Tip | copy');endcopy.parent=start
vec(start,'location',[(f,O-d4*x+U*y)for f,x,y,r in spec['copy']],'LINEAR')
vec(endcopy,'location',[(f,H*(step+(dist-step)*x/dist))for f,x,y,r in spec['copy']],'LINEAR')
# Tip | houseboat is the only endpoint. The difference starts at the tip of boatness.
original=tips['houseboat']
so,ho=addshaft('Step • original • shaft','Step • original • head',local,original,linen,
 follow_radius(1420,3.0,2.03)+[(1892,.0031)],
 follow_cap(1420,8,21,4.86,7.85)+[(1892,.0074,.012)],
 [(1440,0),(1478,1),(1760,1),(1845,.86),(1995,.85),(2070,0)],[(1441,2069)])
hs,hh=addshaft('House mean • shaft','House mean • head',start,endcopy,dawn,
 follow_radius(1651,3.0,2.56)+[(1892,.0039),(2066,.0039),(2140,.0016),(2200,.00082),(2346,.00034)],
 follow_cap(1651,8,21,9.2,22.35)+[(1892,.014,.034),(2066,.014,.034),(2140,.005,.015),(2200,.0018,.006),(2346,.00096,.003)],
 [(1651,0),(1662,1),(2145,1),(2205,.79),(2264,1),(2346,1)],[(1652,2346)])
# Shells follow the head itself, including a change of angle or scale during the accent.
def breathe(hd,label,peaks,col):
 for i,(r,opacity) in enumerate([(1.23,.12),(1.43,.088),(1.64,.063),(1.91,.044),(2.17,.027),(2.50,.016),(2.9,.009)]):
  glow=solid(add(hd.copy(),'06 • Step'),col)
  glow.name=label+' | halo '+str(i);glow.parent=hd;glow.scale=(r,r,1.16)
  spans=[(peak-17,peak+23)for peak in peaks]
  show(glow,[(peak+shift,opacity*power)for peak in peaks for shift,power in [(-18,0),(-3,1),(4,1),(24,0)]],spans)
breathe(ho,'Original step',[accent['step'],accent['same_way']],linen)
breathe(hh,'Copy',[accent['same_way'],accent['live']],dawn)
# When seen along the house vector, the head projects to a point. Give it a short concentric highlight.
for i in range(3):
 light=solid(add(hearth.copy(),'06 • Step'),linen if i==0 else dawn);light.name='Average | glint '+str(i)
 light.parent=endcopy;light.location=(0,0,0)
 f=accent['average'];r=(.00132,.00216,.0032)[i];peak=(1,.25,.085)[i]
 size(light,[(f-37,r*.2),(f-2,r),(f+29,r*.5)])
 show(light,[(f-37,0),(f-2,peak),(f+4,peak),(f+29,0)],[(f-36,f+28)])
# A single lit point at the global origin, shared by all concept arrows.
destination=solid(add(hearth.copy(),'06 • Step'),dawn);destination.name='Destination | common';destination.parent=far
sizes=[]
for f in shot_frames:
 if 1338<=f<=2065:
  n,d,k,offset,aim=view.shot(f)
  sizes.append((f,7.9*(d-n.dot(FAR-aim))/k))
size(destination,sizes)
show(destination,[(1686,0),(1706,1),(2080,1),(2185,0)],[(1687,2184)])
for name in ['Registration 0']:
 bpy.data.objects.remove(ob(name),do_unlink=True)
print('BOATS READY',flush=True)
import homes06
homes06.install(far,H,dist,endcopy,view.closing(1))
titles.install(tips,local,far,ms,endcopy)
drums06.install(titles.place)

# Cut fully transparent props from the render, including lettering between drum passes.
for obj in sc.objects:
 c=curve(obj,'color',3)
 if not c or obj.name.startswith(('Map axis','Landed axis','Dash | ','Origin grid')):continue
 ch=curve(obj,'hide_render')
 state=[];previous=None
 for frame in range(1,end+1):
  off=int((ch and ch.evaluate(frame)>.5) or c.evaluate(frame)<1.e-5)
  if off!=previous:state.append((frame,off));previous=off
 keys(obj,'hide_render',0,state,'CONSTANT')
ga.setup_layers(sc)
save()
