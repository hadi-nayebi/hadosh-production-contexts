"""Build the fleet, the two maps and the word study in one scene."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from fleet import *
load_assets(lambda n:not n.startswith(('Datum ','Arc | ','Light on ','Common run','Arrow base','Mean • shaft edge','Mean • tip edge','Nucleus | ','Print accent','Print example')))
night()
cam=ob('Camera • continuous');sc.camera=cam
ff=ob('FILM_FRAME')
local=FF.hub('local',O);far=FF.hub('distant',FAR)
sc.frame_set(2300)
oldWide=cam.matrix_world.copy()
sc.frame_set(3236)
ends={k:ob('Head | '+k).matrix_world@V((0,0,1)) for k in names}
sc.frame_set(751)
colors={k:tuple(ob('Head | '+k).color[:3])+(1.,) for k in names}
print('PALETTE',colors,flush=True)
# Preserve the tracked opening, including both photographic plates.
points=[];positions={k:[] for k in names}
for f in sorted(set(range(1,762,10))|{186,216,441,501,538,556,689,709,748,760,800}):
 sc.frame_set(f);m=cam.matrix_world.copy()
 if f<=760:
  v=-m.col[2].xyz;points.append((f,m.translation.copy(),m.translation+v*(O-m.translation).dot(v)))
 if f>=181:
  for k in names:
   hd=ob('Head | '+k);tip=hd.matrix_world@V((0,0,1));tail=ob('Shaft | '+k).matrix_world.translation
   if f<401:tip.z=O.z
   positions[k].append((f,tip))
for k in names:positions[k].extend([(880,ends[k]),(end,ends[k])])
# One continuous tracked camera. Elevation and azimuth are measured in the fixed film frame.
for f,a,e,r,along in B.spec(str(S),'camera')['orbit']:
 t=O-d4*along
 points.append((f,t+orbit(a,e,r),t))
aim=camera(cam,points)
sc.frame_set(2520)
stage=empty('Word study | stage')
stage.matrix_world=cam.matrix_world@oldWide.inverted()@ff.matrix_world
bpy.context.view_layer.update()
for o in list(sc.objects):
 if o.name.startswith(('Wire boat','Name •','Keystone','Ending |','Root |','Suffix |')):
  o.parent=stage
  visible(o,[(2090,2588)] if o.name.startswith('Wire boat') else [(2460,2972)])
 if o.name.startswith('Memory 01'):
  alpha(o,[(1,0),(18,1),(186,1),(216,0)]);visible(o,[(2,215)])
 if o.name.startswith('Memory 02'):
  alpha(o,[(536,0),(550,1),(677,1),(710,0)]);visible(o,[(537,709)])
  for i in range(3):
   c=curve(o,'scale',i)
   if c:
    v=c.evaluate(571);keys(o,'scale',i,[(536,.025*v),(561,v),(678,v),(710,.98*v)])
 if o.name.startswith('Amber •'):visible(o,[(1,35)])
 if o.name.startswith(('Tag | ','Lift | ','Foot | ','Projection | ')):visible(o,[(395,548)])
 if o.name.startswith(('Axis pill','Axis word')):
  visible(o,[(186,879)])
  c=curve(o,'color',3)
  if c:
   v=c.evaluate(787)
   for pt in list(c.keyframe_points)[::-1]:
    if pt.co.x>787:c.keyframe_points.remove(pt,fast=True)
   for f,y in [(787,v),(815,0)]:c.keyframe_points.insert(f,y)
   c.update()
# Common tail moves along the physical fourth direction. Local and distant rest positions are constrained.
tail=empty('Tail | fleet');tail.parent=local
co=tail.constraints.new('COPY_LOCATION');co.target=far;co.name='Distant'
keys(tail,'constraints["Distant"].influence',0,[(1,0),(879,0),(880,1),(3220,1),(3236,0)])
rise,land=spec['bend'];out,straight=spec['straighten'];g0,g1=spec['shimmer']
flash=[(186,0),(216,1),(538,1),(557,0),(678,0),(710,1)]
lights=flash+[(1701,1),(rise,0),(out,0),(straight,1)]
beam=[(186,.00042),(760,.00042),(1050,.00035),(1237,.00035),(1350,.00094),(1610,.00094),(1735,.00029),(2010,.00029),(2150,.00091),(2972,.00091),(3100,.00034),(3236,.00034)]
scales=[(f,r*3.65,min(.016,r*10)) for f,r in beam]
tips={}
def make_bend(k,tip,rgba,mat):
 # A cubic rounded corner with analytic incoming and outgoing tangents.
 v=(tip-O).normalized();gap=.0041; p0=O-gap*d4;p1=O+gap*v
 cu=bpy.data.curves.new('Bend | '+k,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=.00029;cu.bevel_resolution=2;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(2)
 for j,(p,u) in enumerate([(p0,d4),(p1,v),(tip-.00275*v,v)]):
  b=sp.bezier_points[j];b.handle_left_type=b.handle_right_type='FREE';b.co=p-O;b.handle_left=p-O-u*(gap*2/3);b.handle_right=p-O+u*(gap*2/3)
 obj=add(bpy.data.objects.new(cu.name,cu),'06 • Local bends');obj.parent=local;obj.data.materials.append(mat);obj.color=rgba
 alpha(obj,[(rise,0),(land,1),(out,1),(straight,0)]);visible(obj,[(rise+1,straight-1)])
 keys(cu,'bevel_factor_end',0,[(rise,0),(land,1)])
for idx,k in enumerate(names):
 rgba=colors[k]
 tip=tips[k]=empty('Tip | '+k);vec(tip,'location',positions[k])
 sh=solid(ob('Shaft | '+k),rgba);hd=solid(ob('Head | '+k),rgba)
 # Head rotation follows the local tangent when the fork is presented.
 neck=cap(hd,tail,tip,scales)
 c=hd.constraints.new('DAMPED_TRACK');c.target=local;c.track_axis='TRACK_NEGATIVE_Z';c.name='Follow bend'
 keys(hd,'constraints["Follow bend"].influence',0,[(rise,0),(land,1),(out,1),(straight,0)])
 shaft(sh,tail,neck,beam);alpha(sh,lights);visible(sh,[(187,556),(679,rise-1),(out+1,end)])
 alpha(hd,flash);visible(hd,[(187,556),(679,end)])
 pin=solid(ob('Pin | '+k),rgba);pin.parent=tip
 vec(pin,'scale',[(f,(r*1.7,)*3) for f,r in beam]);alpha(pin,flash);visible(pin,[(187,556),(679,end)])
 make_bend(k,ends[k],rgba,sh.active_material)
 glow=solid(ob('Glow run | '+k),(1,.85,.49,1))
 glow.parent=far;ray=ends[k]-FAR;glow.rotation_quaternion=ray.to_track_quat('Z','Y')
 a=g0+idx*2;b=g1-24+idx*2;vec(glow,'location',[(a,(0,0,0)),(b,ray*.9)])
 glow.scale=(.00152,.00152,.095);alpha(glow,[(a,0),(a+18,1),(b-18,1),(b,0)]);visible(glow,[(a+1,b-1)])
# The common run and the mean have separate exposures. Both have the same geometric origin.
common=solid(add(ob('Shaft | canoe').copy(),'06 • Local bends'),(1,.49,.095,1));common.name='Common run'
common.parent=far;common.rotation_quaternion=d4.to_track_quat('Z','Y');common.scale=(.00036,.00036,spec['distance']-.0041)
alpha(common,[(rise,0),(land,1),(out,1),(straight,0)]);visible(common,[(rise+1,straight-1)])
a,b=spec['mean'];ms=solid(ob('Mean • shaft'),(1,.61,.09,1));mh=solid(ob('Mean • head'),(1,.68,.12,1))
mt=empty('Tip | mean');mt.parent=far;vec(mt,'location',[(a,d4*.025),(b,d4*spec['distance'])])
mn=cap(mh,far,mt,[(a,.002,.006),(b,.008,.025),(2972,.008,.025),(3100,.0014,.006),(3236,.0009,.003)])
shaft(ms,far,mn,[(a,.0017),(b,.0024),(2972,.0024),(3100,.00040),(3236,.00035)])
for o in (ms,mh):
 alpha(o,[(a,0),(a+10,1)]);visible(o,[(a+1,end)])
for name,size,col in [('Distant | hearth',1,(1,.46,.05,1)),('Distant | hearth | heart',.6,(1,.95,.74,1))]:
 o=solid(ob(name),col);o.parent=tail
 vec(o,'scale',[(f,(r*size,)*3) for f,r in [(186,.0012),(880,.0012),(1050,.003),(1350,.009),(1620,.009),(1740,.002),(2030,.002),(2190,.009),(2972,.009),(3190,.003)]])
 alpha(o,flash+[(2960,1),(3040,0)]);visible(o,[(187,556),(679,3039)])
import focus05
focus05.afterglow()
focus05.bridge(tips)
print('RIG READY',flush=True)
grids=G.install(sc,local,far,tips,spec['grids'])
# Keep hidden artwork out of the render even when it has keys outside the visible shot.
for o in list(sc.objects):
 if o.type not in {'MESH','FONT','CURVE'} or 'world_size' in o or o.modifiers or o.library:continue
 c=curve(o,'color',3)
 if not c or o.name.startswith(('Map axis','Landed axis','Dash | ','Origin grid')):continue
 ch=curve(o,'hide_render')
 state=[(0,1)];last=1
 for f in range(1,end+1):
  off=int(c.evaluate(f)<=.0001 or (ch is not None and ch.evaluate(f)>.5))
  if off!=last:state.append((f,off));last=off
 keys(o,'hide_render',0,state,'CONSTANT')
save()
