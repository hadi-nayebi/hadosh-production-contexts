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
# Back-project the measured pin centers of print 02 into a real, noncoplanar fleet.
plate=spec['photograph_layout']
R=V((1,-1,0)).normalized();U=d4.cross(R).normalized()
def photo_tip(k):
 x,y=plate['points'][k];cx,cy=plate['center_px'];d=plate['depth'][k]
 scale=(.18-d)*plate['magnification']/(1280*35/36)
 return O+d*d4+((x-cx)*R+(cy-y)*U)*scale
ends={k:photo_tip(k) for k in names}
plates={}
for num,f in [('01',131),('02',616)]:
 sc.frame_set(f);plates[num]=cam.matrix_world.inverted()@ff.matrix_world
sc.frame_set(751)
colors={k:tuple(ob('Head | '+k).color[:3])+(1.,) for k in names}
print('PALETTE',colors,flush=True)
# Preserve the tracked opening, including both photographic plates.
points=[];positions={k:[] for k in names}
for f in sorted(set(range(1,762,10))|{186,216,441,501,538,556,689,709,748,760,800}):
 sc.frame_set(f);m=cam.matrix_world.copy()
 if f<148:
  v=-m.col[2].xyz;points.append((f,m.translation.copy(),m.translation+v*(O-m.translation).dot(v)))
 if f>=181:
  for k in names:
   hd=ob('Head | '+k);tip=hd.matrix_world@V((0,0,1));tail=ob('Shaft | '+k).matrix_world.translation
   if f<401:tip.z=O.z
   if f<=551:positions[k].append((f,tip))
for k in names:positions[k].extend([(639,ends[k]),(end,ends[k])])
# One continuous tracked camera. Elevation and azimuth are measured in the fixed film frame.
for f,a,e,r,along in B.spec(str(S),'camera')['orbit']:
 t=O-d4*along
 points.append((f,t+orbit(a,e,r),t))
aim=camera(cam,points)
# An off-axis incoming tangent must not bend the aligned segment sideways.
# Use a straight radial move between the last two sightline keys.
for i in range(3):
 for kpt in curve(cam,'location',i).keyframe_points:
  if kpt.co.x==spec['handoff'][2]:kpt.interpolation='LINEAR'

sc.frame_set(2520)
# Preserve the reference photographs through the camera handoff under the opaque plate.
frames={}
for num,m in plates.items():
 root=frames[num]=empty('Photographic plate '+num);root.parent=cam;root.matrix_basis=m
# Keep both banks of line drawings clear of the sloping long vector.
stages={}
for name in ('Words','Upper','Lower'):
 stage=stages[name]=empty('Word study | '+name)
 stage.matrix_world=cam.matrix_world@oldWide.inverted()@ff.matrix_world
bpy.context.view_layer.update()
def place_art(o):
 kind='Words'
 if o.name.startswith('Wire boat'):
  kind='Upper' if o.name.split('|')[1].strip() in ('longship','cutter','yacht','carrack','trireme','galleon') else 'Lower'
 o.parent=stages[kind]
for o in list(sc.objects):
 if o.name.startswith(('Wire boat','Name •','Keystone','Ending |','Root |','Suffix |')):
  place_art(o)
  visible(o,[(2090,2588)] if o.name.startswith('Wire boat') else [(2460,2972)])
 if o.name.startswith("Memory 01"):
  o.parent=frames["01"]
  alpha(o,[(1,0),(18,1),(186,1),(216,0)]);visible(o,[(2,215)])
 if o.name.startswith('Memory 02'):
  o.parent=frames['02']
  alpha(o,[(536,0),(550,1),(677,1),(710,0)]);visible(o,[(537,709)])
  for i in range(3):
   c=curve(o,'scale',i)
   if c:
    v=c.evaluate(571);keys(o,'scale',i,[(536,.025*v),(561,v),(678,v),(710,.98*v)])
 if o.name.startswith('Amber •'):visible(o,[(1,35)])
 if o.name.startswith(('Tag | ','Lift | ','Foot | ','Projection | ')):visible(o,[(395,548)])
 if o.name.startswith(("Axis pill","Axis word")):
  visible(o,[(186,552)])
  c=curve(o,'color',3)
  if c:
   v=c.evaluate(787)
   for pt in list(c.keyframe_points)[::-1]:
    if pt.co.x>787:c.keyframe_points.remove(pt,fast=True)
   for f,y in [(787,v),(815,0)]:c.keyframe_points.insert(f,y)
   c.update()
# Place headings and moving drawings in camera space using their actual depth.
sc.frame_set(2310)
for k,root in stages.items():
 sc.frame_set(2766 if k=='Words' else 2301)
 sample=next(o for o in sc.objects if o.parent==root and o.color[3]>.5)
 depth=-(cam.matrix_world.inverted()@sample.matrix_world).translation.z
 factor,cx,cy,y0={'Upper':(.63,419,144,182),'Lower':(.63,866,553,600),'Words':(.96,640,93,236)}[k]
 adj=Matrix.Translation(V(((cx-640)*depth/1244.44,(360-cy-factor*(360-y0))*depth/1244.44,(factor-1)*depth)))@Matrix.Scale(factor,4)
 root.matrix_world=cam.matrix_world@adj@cam.matrix_world.inverted()@root.matrix_world
# Keep the print centered on the amber dot throughout the incoming push.
# The camera-relative coordinates compensate translation. Never scale a remote parent.
plate01=frames['01']
origin=plate01.location.copy()
loc=[]
for f in range(1,52):
 sc.frame_set(f)
 pos=(cam.matrix_world.inverted()@ff.matrix_world).translation
 loc.append((f,pos if f<42 else pos.lerp(origin,smooth((f-42)/9))))
vec(plate01,'location',loc,'LINEAR')
# Common tail moves along the physical fourth direction. Local and distant rest positions are constrained.
tail=empty('Tail | fleet');tail.parent=local
co=tail.constraints.new('COPY_LOCATION');co.target=far;co.name='Distant'
keys(tail,'constraints["Distant"].influence',0,[(1,0),(850,0),(880,1),(3135,1),(3169,0)])
rise,land=spec['bend'];out,straight=spec['straighten'];g0,g1=spec['shimmer']
flash=[(186,0),(216,1),(538,1),(557,0),(678,0),(710,1)]
lights=flash
beam=[(186,.00042),(760,.00042),(1050,.00035),(1237,.00035),(1350,.00102),(1610,.00102),(1735,.00029),(2010,.00029),(2150,.00102),(2972,.00102),(3060,.00094),(3135,.00034),(3236,.00034)]
scales=[(f,r*3.65,min(.016,r*10)) for f,r in beam]
tips={}
from map05 import make_bend,callouts
for idx,k in enumerate(names):
 rgba=colors[k]
 tip=tips[k]=empty('Tip | '+k);vec(tip,'location',positions[k])
 sh=solid(ob('Shaft | '+k),rgba);hd=solid(ob('Head | '+k),rgba)
 # Head rotation follows the local tangent when the fork is presented.
 neck=cap(hd,tail,tip,scales)
 c=hd.constraints.new('DAMPED_TRACK');c.target=local;c.track_axis='TRACK_NEGATIVE_Z';c.name='Follow bend'
 keys(hd,'constraints["Follow bend"].influence',0,[(rise,0),(land,1),(out,1),(straight,0)])
 shaft(sh,tail,neck,beam);alpha(sh,lights);visible(sh,[(187,556),(679,rise),(straight,end)])
 alpha(hd,flash);visible(hd,[(187,556),(679,end)])
 pin=solid(ob('Pin | '+k),rgba);pin.parent=tip
 vec(pin,'scale',[(f,(r*1.7,)*3) for f,r in beam]);alpha(pin,flash);visible(pin,[(187,556),(679,end)])
 make_bend(k,ends[k],rgba,sh.active_material,local)
 glow=solid(ob('Glow run | '+k),(1,.85,.49,1))
 glow.parent=far;ray=ends[k]-FAR;glow.rotation_quaternion=ray.to_track_quat('Z','Y')
 a=g0+idx*2;b=g1-24+idx*2;vec(glow,'location',[(a,(0,0,0)),(b,ray*.9)])
 glow.scale=(.00152,.00152,.095);alpha(glow,[(a,0),(a+18,1),(b-18,1),(b,0)]);visible(glow,[(a+1,b-1)])
# The common run and the mean have separate exposures. Both have the same geometric origin.
common=solid(add(ob('Shaft | canoe').copy(),'06 • Local bends'),(1,.49,.095,1));common.name='Common run'
common.parent=far;common.rotation_quaternion=d4.to_track_quat('Z','Y');common.scale=(.00036,.00036,spec['distance']-.0041)
alpha(common,[(land-6,0),(land,1),(out,1),(out+6,0)]);visible(common,[(land-5,out+5)])
a,b=spec['mean'];ms=solid(ob('Mean • shaft'),(1,.61,.09,1));mh=solid(ob('Mean • head'),(1,.68,.12,1))
mt=empty('Tip | mean');mt.parent=far;vec(mt,'location',[(a,d4*.025),(b,d4*spec['distance'])])
mn=cap(mh,far,mt,[(a,.002,.006),(b,.008,.025),(2972,.008,.025),(3095,.0031,.011),(3135,.0014,.006),(3236,.0009,.003)])
shaft(ms,far,mn,[(a,.0017),(b,.0024),(2972,.0024),(3095,.0011),(3135,.00040),(3236,.00035)])
for o in (ms,mh):
 alpha(o,[(a,0),(a+10,1)]);visible(o,[(a+1,end)])
for name,size,col in [('Distant | hearth',1,(1,.46,.05,1)),('Distant | hearth | heart',.6,(1,.95,.74,1))]:
 o=solid(ob(name),col);o.parent=tail
 vec(o,'scale',[(f,(r*size,)*3) for f,r in [(186,.0012),(880,.0012),(1050,.003),(1350,.012),(1620,.012),(1740,.002),(2030,.002),(2190,.012),(2972,.009),(3190,.003)]])
 alpha(o,flash+[(3090,1),(3135,0)]);visible(o,[(187,556),(679,3134)])
import focus05
focus05.afterglow()
focus05.bridge(tips)
print('RIG READY',flush=True)
callouts(tips,cam)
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
