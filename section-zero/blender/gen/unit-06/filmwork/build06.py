"""A second choice of axes, one close approach, then a copy of the step."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from fleet import *
import titles06 as titles, drums06
load_assets(lambda n:not n.startswith(('Mean • shaft edge','Mean • tip edge','ID houseboat •','ID cutter •','House mean point','Houseboat tip')))
night()
cam=ob('Camera • continuous');cam.data.animation_data_clear()
cam.data.lens=35;cam.data.sensor_width=36
local=FF.hub('local',O);far=FF.hub('common',FAR)
E=B.spec(str(S),'entrance');H=V(spec['house_direction']).normalized();U=V((1,1,2)).normalized()
L=next(iter(E['grids'].values()))[0][0];dist=spec['distance'];step=spec['step']
import camera06 as view
shot_frames=view.install(cam)
titles.sample()
# The local boat map ends before the move into the tiny step. Only its grid spans the incoming cut.
ga,gd=G._kit()
g=G.occurrence(sc,local,L,spec['grid'])
axes=G.axes(sc,local,L,-60,0,942,995)
accent=spec['accents']
for j,a in enumerate(axes):
 axis=j//2
 endpoint=ob('Axis end | '+'XYZ'[axis]+('+' if j%2==0 else '-'))
 sign=1 if j%2==0 else -1
 keys(endpoint,'location',axis,[(1,sign*L*1.5),(434,sign*L*1.5),(495,(.131 if axis<2 else .053) if sign>0 else (-.075 if axis<2 else -.047))])
 a0,b0=spec['drums']['roll'][axis]
 base=tuple(a.color)
 for i,v in enumerate(base[:3]):
  keys(a,'color',i,[(1,v),(195,v*.65),(410,v*.65),(521,v),(560,2*v),(583,v),(a0,v),(a0+11,(1,.64,.12)[i]),(b0,(1,.64,.12)[i]),(b0+15,v)])
 alpha(a,[(1,.9),(108,.55),(204,.26),(405,.29),(511,.85),(560,1),(598,.7),(a0,.7),(a0+11,1),(b0,1),(b0+16,.75),(932,.7),(995,0)])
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
for j,k in enumerate(names):
 start=V(E['tips'][k]);finish=V(spec['chosen_tips'][k]);t=tips[k]=empty('Tip | '+k)
 # Each new property changes one coordinate. Completed values stay fixed as subsequent selectors turn.
 progression=[(1,start)];cur=start.copy()
 for axis,(a,b) in enumerate(spec['drums']['roll']):
  progression.append((a+9,cur.copy()));cur[axis]=finish[axis];progression.append((b+5,cur.copy()))
 if k=='houseboat':progression += [(f,view.resolve(f)) for f in shot_frames if 1317<=f<=1470]
 vec(t,'location',progression)
 rgba=tuple(spec['id_colors'][k]);i=byname[k];colour=spec['group_colors'][i]
 focus=k in ('houseboat','cutter')
 op=[(1,1),(51,1),(85,1 if focus else .29),(381,1 if focus else .29),(423,1),(637,1),(664,1 if focus else .48),(873,1 if focus else .48),(928,1),(960,1)]
 for gidx,cue in enumerate(spec['group_cues']):
  emphasis=1 if i==gidx or (focus and gidx!=3) else .37
  op.extend([(cue-19,op[-1][1]),(cue,emphasis)])
 if k=='houseboat':op.extend([(1347,1),(1443,1),(1469,0)])
 else:op.extend([(1338,.23),(1380,0)])
 last=1470 if k=='houseboat' else 1434
 widths=beam if k!='houseboat' else beam[:5]+[(1380,.00017),(1450,.000095)]
 heads=[(f,r*3.65,r*10) for f,r in widths]
 sh,hd=addshaft('Shaft | '+k,'Head | '+k,local,t,rgba,widths,heads,op,[(1,last)])
 pin=solid(ob('Pin | '+k),rgba);pin.parent=t
 size(pin,[(f,r*1.7)for f,r in widths]);show(pin,op,[(1,last)])
 for o in (sh,hd,pin):
  for idx in range(3):
   v=colour[idx];cue=accent['directions']
   glow=v+(.55,.31,.08)[idx]
   beats=[(cue-10,v),(cue-3,glow),(cue+3,glow),(cue+13,v)] if o!=sh else []
   keys(o,'color',idx,[(1,rgba[idx]),(672,rgba[idx]),(863,v)]+beats)
# Restore the mean as a point on the opening frame. During the side view it reaches the real local hub.
ms,mh=addshaft('Mean • shaft','Mean • head',far,local,dawn,
 [(1,.00035),(1340,.00029),(1450,.00022),(1625,.00022),(1824,.00023),(1900,.00027)],
 [(1,.0009,.003),(1350,.001,.006),(1465,.00051,.024),(1625,.00051,.024),(1824,.00064,.034),(1890,.00077,.045)],
 [(1,1),(25,1),(50,0),(1327,0),(1370,1),(1630,1),(1696,.63),(1895,.8),(2068,.77),(2155,0)],[(1,49),(1328,2154)])
mh.color=(1,.68,.12,1)
hearth=solid(ob('Distant | hearth'),dawn);hearth.parent=local
size(hearth,[(1,.00035),(30,.0007),(680,.00092),(1260,.0009),(1465,.00024),(1824,.00062),(1890,.00073)])
show(hearth,[(1,0),(18,1),(2068,1),(2154,0)],[(2,2153)])
# Compare the original step with a translated, growing copy of the same vector.
start=empty('Tail | copy');endcopy=empty('Tip | copy');endcopy.parent=start
vec(start,'location',[(f,O-d4*x+U*y)for f,x,y,r in spec['copy']])
vec(endcopy,'location',[(f,H*r)for f,x,y,r in spec['copy']])
original=empty('Tip | step');original.parent=local
# Both materials land at one moving tip during the cross-dissolve.
vec(original,'location',[(f,view.resolve(f)-O) for f in shot_frames if 1317<=f<=1470]+[(1472,H*step)])
so,ho=addshaft('Step • original • shaft','Step • original • head',local,original,linen,
 [(1443,.000076),(1625,.000076),(1824,.00019),(1892,.000205)],
 [(1443,.000238,.0024),(1625,.000238,.0024),(1824,.00055,.013),(1892,.00065,.015)],
 [(1443,0),(1467,1),(2048,1),(2110,0)],[(1444,2109)])
hs,hh=addshaft('House mean • shaft','House mean • head',start,endcopy,dawn,
 [(1630,.000132),(1690,.000141),(1750,.00025),(1824,.00028),(1892,.00031),(2066,.00031),(2140,.00032),(2200,.00035),(2346,.00034)],
 [(1630,.000256,.003),(1690,.00047,.012),(1750,.00082,.026),(1824,.00106,.032),(1892,.0011,.036),(2066,.0011,.036),(2140,.0011,.032),(2200,.0012,.015),(2346,.00096,.003)],
 [(1630,0),(1642,1),(2145,1),(2205,.79),(2264,1),(2346,1)],[(1631,2346)])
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
# Three short registration marks cross each arrow near the middle.
rod=ob('Registration 0')
for side,tail,tip,a,b,stretch in [('step',local,original,1485,1850,False),('copy',start,endcopy,1641,1850,True)]:
 for j in range(3):
  o=solid(add(rod.copy(),'06 • Step'),mint);o.name='Matched mark | '+side+' '+str(j)
  o.parent=tail;frac=.43+j*.068
  # Orient across the vector, in the plane containing the two common directions.
  sidevec=view.A.cross(H).normalized();o.rotation_quaternion=sidevec.to_track_quat('Z','Y')
  knots=[(f,d)for f,x,y,d in spec['copy']] if stretch else [(a,step),(b,step)]
  vec(o,'location',[(f,H*frac*d-sidevec*(.0036*d))for f,d in knots])
  vec(o,'scale',[(f,(.00032*d,.00032*d,.0072*d))for f,d in knots])
  show(o,[(a,0),(a+12,1),(b-15,1),(b,0)],[(a+1,b-1)])
bpy.data.objects.remove(rod,do_unlink=True)
mark=solid(add(hearth.copy(),'06 • Step'),dawn);mark.name='Copy | source';mark.parent=start
size(mark,[(1630,.00023),(1700,.00048),(1824,.00093),(1892,.0011)])
show(mark,[(1630,0),(1651,1),(2075,1),(2140,0)],[(1631,2139)])
# The destination stays visible during the return, before either arrow is based there.
destination=solid(add(hearth.copy(),'06 • Step'),linen);destination.name='Destination | common';destination.parent=far
sizes=[]
for f in shot_frames:
 if 1317<=f<=1892:
  n,d,k,offset,aim=view.shot(f)
  sizes.append((f,7*(d-n.dot(FAR-aim))/k))
size(destination,sizes)
show(destination,[(1380,0),(1412,1),(1845,1),(1885,0)],[(1381,1884)])
print('BOATS READY',flush=True)
import homes06
homes06.install(far,H,dist,endcopy)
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
