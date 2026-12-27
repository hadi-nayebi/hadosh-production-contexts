"""Inspect the reopened scene, including every photograph frame and both ends of the orbit."""
import bpy,json,sys,hashlib,math
import numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
import light
sc=bpy.context.scene
turn_start=(sc.timeline_markers['B056'].frame-1)/30+.33666666666666667
cam=sc.camera
photos=[p for p in sc.objects if p.get('plate')]
assert len(photos)==2
assert len(sc.objects)==len(set(o.name for o in sc.objects))
assert not any(o.name.startswith(('Guide •','Latitude ','Room |','Measure ','Photograph boundary','Pointer |','Local | orbit','Distant | dial','Reading |')) for o in sc.objects)
def pos(p):
 v=world_to_camera_view(sc,cam,p)
 return (1280*v.x,720*(1-v.y))
r={p.name:[] for p in photos}
turn=[];margins=[];full=[]
cameras={}
tips=[o for o in sc.objects if o.name.startswith('Pin |')]
assert len(tips)==13
shafts=[o for o in sc.objects if o.name.startswith('Shaft |')]
assert len(shafts)==13
anchor=None
gallery=[o for o in sc.objects if o.name.startswith('Wire boat | ')]
assert len(gallery)==52
assert not any(o.name.startswith('Axis head') for o in sc.objects)
assert all(any(o.name.startswith('Axis '+k+' +') for o in sc.objects) for k in ('size','history','speed'))
positions={}
exposed={}
joined_error=[]

pose=None
for f in range(1,sc.frame_end+1):
 sc.frame_set(f)
 t=(f-1)/30
 for p in photos:
  if p.color[3]<.0001:continue
  rail=sc.objects[p.name+' / acetate']
  assert rail.color[3]>.8 or t<1 or t>9
  if rail.color[3]>.0001:
   pts=[pos(rail.matrix_world@Vector(x)) for x in rail.bound_box]
   lx=min(x for x,y in pts)
   rx=max(x for x,y in pts)
   ty=min(y for x,y in pts)
   by=max(y for x,y in pts)
   margins.append([lx,1280-rx,ty,720-by])
   assert min(margins[-1])>=48 and min(lx,1280-rx)>=107,(f,lx,rx,ty,by)
  r[p.name].append(f)
  if p.name.startswith('Memory 02') and p.color[3]>=.98499:full.append(f)
 if 6.94<t<51.65:
  shaft=sc.objects['Shaft | canoe']
  dot=sc.objects['Distant | hearth']
  delta=math.dist(pos(dot.matrix_world.translation),pos(shaft.matrix_world.translation))
  joined_error.append(delta)
  assert delta<.05,(t,delta)
 if 65.5<t<81.5:
  for ob in gallery:
   if ob.color[3]<.005:continue
   px,py=pos(ob.matrix_world.translation)
   if ob.name in positions:
    x0,y0=positions[ob.name]
    assert 1.8<px-x0<3.45 and abs(py-y0)<.05,(ob.name,t,px-x0)
   positions[ob.name]=(px,py)
   exposed.setdefault(ob.name,[]).append(f)
 if t>=33:
  if pose is None:
   pose=[p.matrix_world.translation.copy() for p in tips]
   anchor=shafts[0].matrix_world.translation.copy()
  assert max((p.matrix_world.translation-q).length for p,q in zip(tips,pose))<1e-6
  if t<=51.67 or t>=65.90:
   assert all(p.color[3]>.999 and (p.matrix_world.translation-anchor).length<1e-6 for p in shafts),f
  if 51.67<t<65.90:
   assert 'Local | joint' not in sc.objects
   marker=sc.objects['Distant | hearth']
   assert marker.color[3]>.999
   run=sc.objects['Common run']
   endpoint=run.matrix_world@Vector((0,0,1))
   assert math.dist(pos(endpoint),pos(marker.matrix_world.translation))<.04,f
   assert 75<pos(endpoint)[0]<750
   assert run.color[3]>.99
   for k in tips:
    seg=sc.objects['Arc | '+k.name[6:]+' 0']
    origin=run.matrix_world.translation
    u=(endpoint-origin).normalized()
    delta=endpoint-seg.matrix_world.translation
    assert delta.dot(u)>0 and delta.cross(u).length<.00001,f
   assert all(a.color[3]<.0001 for a in shafts)
  if 54.46<=t<=61.50 or 65.90<=t<=turn_start-.01:
   key='close' if t<65 else 'side'
   pose_c=tuple(x for row in cam.matrix_world for x in row)
   if key not in cameras:cameras[key]=pose_c
   assert cameras[key]==pose_c,(f,key)
  if t>=turn_start:turn.append(pos(anchor)[0])
assert all(j>=i-.003 for i,j in zip(turn,turn[1:])) and abs(turn[-1]-640)<.002
summary={}
for p,a in r.items():
 assert a and a==list(range(a[0],a[-1]+1)) and a[-1]<707
 summary[p]=[a[0],a[-1],len(a)]
renderer=light.Renderer(sc)
images={}
for f in [1057,sc.frame_end-100,sc.frame_end-67,sc.frame_end]:
 sc.frame_set(f)
 images[str(f)]=hashlib.sha256(renderer.render()).hexdigest()
renderer.close()
assert len(exposed)==52
for frames in exposed.values():
 assert frames==list(range(frames[0],frames[-1]+1))
assert min(len(x) for x in exposed.values())>=109
assert len(full)>=120 and full==list(range(full[0],full[-1]+1))
assert full[0]<=557 and full[-1]>=676
# End-on, the opaque gold shaft projects into the common center.
# The front view must be pixel-identical before and after the orbit.
assert len(set(images.values()))==1

# The glow identifies the middle arrow before the invented name is shown.
# Check exactly what was saved at the spoken cues, independently of the builder.
spoken=json.loads(Path(__file__).with_name('clock.json').read_text())[-2]
def at_word(word,occurrence=0,delay=0):
 when=[w['t0'] for w in spoken['words'] if w['w'].lower().strip('.,“”"!?')==word][occurrence]
 sc.frame_set(1+round(30*(when+delay)))
def alpha(name):
 return sc.objects[name].color[3]
at_word('makes')
assert alpha('Mean • shaft')>.99 and alpha('Name • boatness')<.01
assert max(o.color[3] for o in sc.objects if o.name.startswith('Light on mean '))>.45
at_word('boatness')
assert alpha('Name • boatness')>.99
at_word('ness',delay=.3)
assert alpha('Ending | ness')>.98
for root in ['kind','dark']:
 at_word(root,delay=.08)
 assert alpha('Root | '+root)>.40 and alpha('Suffix | '+root)<.05
 at_word(root+'ness',delay=.41)
 assert alpha('Root | '+root)>.97 and alpha('Suffix | '+root)>.97
at_word('noun',delay=.08)
assert alpha('Root | boat')>.98 and alpha('Ending | ness')<.02
at_word('understood')
assert alpha('Name • boatness')>.99
assert all(alpha(k)<.01 for k in ('Root | boat','Ending | ness','Root | kind','Root | dark'))
sc.frame_set(sc.timeline_markers['B056'].frame+11)
assert alpha('Name • boatness')<.01

data=dict(verified_word_cues=10,all_frames=sc.frame_end,plates=summary,minimum_rail_margins_px=[round(min(x),3) for x in zip(*margins)],world_fixed_pins=len(tips),front_rgb=images,changed_pixels_at_center=0,max_shaft_contact_error_px=max(joined_error),full_second_print_frames=len(full),moving_boat_parts=len(positions),steady_shots=list(cameras),front_return_frames=len(turn))
print(json.dumps(data,indent=2))
if '--' in sys.argv:Path(sys.argv[-1]).write_text(json.dumps(data,indent=2)+'\n')
