"""Check archive completeness, visual timing, a camera frame and the audio export."""
from pathlib import Path
import sys,bpy
work=Path.cwd()
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cues import TAKES,LEAD
s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1290,30,1)
assert len(s.timeline_markers)==9
assert len([f for f in bpy.data.fonts if f.packed_file])==4
assert len(bpy.data.sounds)==10
for snd in bpy.data.sounds:
 print('SOUND',snd.name,snd.packed_file.size if snd.packed_file else None,snd.filepath)
 assert snd.packed_file and snd.packed_file.size>1024
assert len(s.sequence_editor.sequences)==10
for b,lo,hi,w,markers in TAKES:
 strip=next(x for x in s.sequence_editor.sequences if x.name.startswith(b))
 assert (strip.frame_final_start,strip.frame_final_end)==(lo,hi+1)
 assert strip['script']==w
assert not bpy.data.libraries
print('COMPLETE',len(bpy.data.objects),'objects',len(bpy.data.actions),'actions')
bpy.ops.sound.mixdown(filepath=str(work/'editor-mix.wav'),container='WAV',codec='PCM',format='S24',split_channels=False)
s.frame_set(119+LEAD)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.filepath=str(work/'reopened.png')
bpy.ops.render.render(write_still=True)

# Motion regressions in the opening. Keep these checks when regenerating the unit.
from math import pi
from mathutils import Vector
book=bpy.data.objects["Dictionary | lift or move this root"]
hinge=bpy.data.objects["B008 | closing hinge"]
cover=bpy.data.objects["Dictionary | Left board"]
tray=bpy.data.objects["B008 | Tray • fluted stoneware"]
card=bpy.data.objects["B004 | Prompt card"]
pencil=next(o for o in bpy.data.objects if o.name.startswith("B004 | Pencil"))
line=bpy.data.objects["B004 | A single idea"]
junction=bpy.data.objects["B005 | Junction"]
points=line.data.splines[0].points
keyboard=bpy.data.objects["Workshop | CRT terminal and keyboard"]
anchor={};ang=[];z=[];camera=[];err=[];dist=[]
for i in range(1,s.frame_end+1):
 s.frame_set(i)
 f=i-LEAD
 for fixed in (book,cover,keyboard):
  transform=tuple(v for row in fixed.matrix_world for v in row)
  anchor.setdefault(fixed.name,transform)
  assert transform==anchor[fixed.name], (fixed.name,f)
 ang.append(-hinge.rotation_euler.y)
 if f>=1107:z.append(tray.matrix_world.translation.z)
 camera.append(s.camera.matrix_world.translation.copy())
 if 492<=f<=571:
  pos=Vector(points[f-492].co[:3])
  err.append((pencil.location-pos).length)
  assert abs(line.data.bevel_factor_end-(f-492)/79)<1e-5
 if 626<=f<=1006:
  for o in [bpy.data.objects["B005 | Alternative 1.6"],bpy.data.objects["B005 | Alternative 2.6"]]:
   dist.append((pencil.location-Vector(o.data.splines[0].points[-1].co[:3])).length)
 if 1089<=f<=1264:assert abs(ang[-1]-pi)<1e-4
 if 474<=f<=1010:
  paper=bpy.data.objects["Paper"]
  assert min((paper.matrix_world@Vector(v)).z for v in paper.bound_box)>0
assert max(err)<.0011 and min(dist)>.30
assert min(b-a for a,b in zip(ang,ang[1:]))>=-1.e-5
assert max(b-a for a,b in zip(z,z[1:]))<=.00001
assert min(z)>.0005 and max(z[58:])-min(z[58:])<1e-6
assert all(p==camera[0] for p in camera[:1208+LEAD])
steps=[(b-a).length for a,b in zip(camera[1207+LEAD:],camera[1208+LEAD:])]
assert min(steps)>0 and steps[0]<.01 and steps[-1]>.09
print("REGRESSION PASS",len(ang),"frames | max lead error",max(err),"| min parked fork clearance",min(dist),"| first, last step",steps[0],steps[-1])
# A landing carries horizontal velocity only until first contact.
from bpy_extras.object_utils import world_to_camera_view
assert s['lead_frames']==LEAD==26
assert sorted(m.frame for m in s.timeline_markers)==[a for _,a,_,_,_ in TAKES]
assert min(x.frame_final_start for x in s.sequence_editor.sequences if x.channel==2)==27
assert len([w for *_,ws in TAKES for w in ws])==125
for name,cue,nhops in [('B001 | Words',69,3),('B001 | Numbers',88,3),
                      ('B002 | English',238,3),('B003 | First numbers',349,3),
                      ('B007 | On the back bench',927,2)]:
 prop=bpy.data.objects[name]
 hits=list(prop['contact_frames'])
 assert len(hits)==1+nhops and hits[0]==cue+LEAD
 s.frame_set(hits[0])
 home=prop.location.copy()
 heights=[]
 for start,end in zip(hits,hits[1:]):
  for f in range(start,end+1):
   s.frame_set(f)
   assert (prop.location.xy-home.xy).length<.00001
   assert abs(prop.scale.x-1.)<1e-6
   z=prop.location.z-home.z
   expected=.5*prop['gravity_per_frame']*(f-start)*(end-f)
   assert abs(z-expected)<1e-5
  s.frame_set((start+end)//2)
  heights.append(round(prop.location.z-home.z,4))
 assert all(a>b for a,b in zip(heights,heights[1:]))
 for f in range(hits[-1],hits[-1]+12):
  s.frame_set(f)
  assert (prop.location-home).length<.00001
 print('CONTACT',name,hits,heights)
print('MOTION CHECK PASS')
