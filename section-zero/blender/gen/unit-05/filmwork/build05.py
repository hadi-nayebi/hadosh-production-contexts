"""Build the fleet, the two maps and the word study in one scene."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from fleet import *
load_assets(lambda n:n=='Tag | houseboat • lettering' or not n.startswith(('Tag | ','Lift | ','Foot | ','Projection | ','Axis pill','Axis word','Datum ','Arc | ','Light on ','Common run','Arrow base','Mean • shaft edge','Mean • tip edge','Nucleus | ','Print accent','Print example')))
night()
cam=ob('Camera • continuous');sc.camera=cam
ff=ob('FILM_FRAME')
import concept_space as stage
local,far=stage.install()
assert list(stage.record['wide'])==B.spec(str(S),'camera')['orbit'][0][1:]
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
import opening05 as entry
plates={}
for num,f in [('01',131),('02',616)]:
 sc.frame_set(f)
 plates[num]=[(obj,cam.matrix_world.inverted()@obj.matrix_world) for obj in sc.objects if obj.name.startswith('Memory '+num)]
 assert len(plates[num])==6
sc.frame_set(751)
colors={k:tuple(ob('Head | '+k).color[:3])+(1.,) for k in names}
aim=entry.take(cam)
for num,group0 in plates.items():entry.print_mount(cam,num,group0)
sc.frame_set(2520)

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
 if o.name.startswith('Amber •'):visible(o,[(1,35)])
# Place headings and moving drawings in camera space using their actual depth.
sc.frame_set(2310)
for k,root in stages.items():
 sc.frame_set(2766 if k=='Words' else 2301)
 sample=next(o for o in sc.objects if o.parent==root and o.color[3]>.5)
 depth=-(cam.matrix_world.inverted()@sample.matrix_world).translation.z
 factor,cx,cy,y0={'Upper':(.63,419,144,182),'Lower':(.63,866,553,600),'Words':(.96,640,93,236)}[k]
 adj=Matrix.Translation(V(((cx-640)*depth/1244.44,(360-cy-factor*(360-y0))*depth/1244.44,(factor-1)*depth)))@Matrix.Scale(factor,4)
 root.matrix_world=cam.matrix_world@adj@cam.matrix_world.inverted()@root.matrix_world

# Common tail moves along the physical fourth direction. Local and distant rest positions are constrained.
tail=empty('Tail | fleet');tail.parent=local
co=tail.constraints.new('COPY_LOCATION');co.target=far;co.name='Distant'
keys(tail,'constraints["Distant"].influence',0,entry.tail_keys())
rise,land=spec['bend'];out,straight=spec['straighten'];g0,g1=spec['shimmer']
flash=[(119,0),(142,1)]
beam=[(116,.00030),(190,.000375),(395,.00038),(527,.00039),(641,.000396),(951,.000328),(1085,.000325),(1196,.000346),(1261,.00058),(1350,.00102),(1610,.00102),(1735,.00029),(2010,.00029),(2150,.00102),(2972,.00102),(3060,.00094),(3135,.00034),(3236,.00034)]
scales=[(f,r*3.65,min(.016,r*10)) for f,r in beam]
tips={}
from map05 import make_bend,callouts
for idx,k in enumerate(names):
 rgba=colors[k]
 start=408 if k=='cutter' else 118+2*idx
 lights=[(start,0),(start+(29 if k=='cutter' else 15),1)]
 tip=tips[k]=empty('Tip | '+k);vec(tip,'location',entry.positions(k,ends[k]))
 sh=solid(ob('Shaft | '+k),rgba);hd=solid(ob('Head | '+k),rgba)
 # Head rotation follows the local tangent when the fork is presented.
 neck=cap(hd,tail,tip,entry.head_scale(k,ends[k],None,beam,scales))
 c=hd.constraints.new('DAMPED_TRACK');c.target=local;c.track_axis='TRACK_NEGATIVE_Z';c.name='Follow bend'
 keys(hd,'constraints["Follow bend"].influence',0,[(rise,0),(land,1),(out,1),(straight,0)])
 shaft(sh,tail,neck,beam);alpha(sh,lights);visible(sh,[(start+1,rise),(straight,end)])
 alpha(hd,lights);visible(hd,[(start+1,end)])
 pin=solid(ob('Pin | '+k),rgba);pin.parent=tip
 vec(pin,'scale',[(f,(r*1.7,)*3) for f,r in beam]);alpha(pin,lights);visible(pin,[(start+1,end)])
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
 vec(o,'scale',[(f,(r*size,)*3) for f,r in entry.hearth()])
 alpha(o,flash+[(3090,1),(3135,0)]);visible(o,[(120,3134)])
import focus05
focus05.afterglow()

print('RIG READY',flush=True)
callouts(tips,cam)
bpy.data.objects.remove(ob('Tag | houseboat • lettering'),do_unlink=True)
grids=G.install(sc,local,far,tips,spec['grids'])
entry.light_axes()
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
# Prepare the shorter review from the original source key times. The calibrated
# camera follows one continuous ease. Keep the photograph on its own fade clock.
def tighten_opening():
 edit=spec['timing_edit']
 cut=edit['remove']
 a,b=edit['motion_in'];u,v=edit['motion_out']
 assert u==a and b-v==cut and end-cut==spec['frames']
 # Dense camera and free tip positions all follow one timing curve.
 def retime(f,move=False):
  if f<=a:return f
  if f>=b:return f-cut
  if move:
   k=edit['camera_start']
   if f<=247:return a+(f-a)*(k-a)/(247-a)
   return k+(f-247)*(v-k)/(b-247)
  if f<=246:return f
  return 246+(f-246)*(v-246)/(b-246)
 moving={x.animation_data.action for x in [cam,aim,*tips.values()]}
 for action in bpy.data.actions:
  if action.library:continue
  for fc in action.fcurves:
   move=action in moving and fc.data_path=='location'
   for k in fc.keyframe_points:
    old=k.co.x
    if old<=a:continue
    x=retime(old,move)
    dx=x-old
    l=k.handle_left.x;r=k.handle_right.x
    k.co.x=x;k.handle_left.x=l+dx;k.handle_right.x=r+dx
   fc.update()
 for g in grids:
  for prop in ('window','full_window'):
   g[prop]=[int(round(retime(x))) for x in g[prop]]
 sc.frame_end=spec['frames']
 sc['shorter_pause_frames']=cut
 sc.frame_set(1)
tighten_opening()
save()
