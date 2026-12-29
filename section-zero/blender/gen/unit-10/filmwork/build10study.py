"""Build one continuous study on the original Section Zero rig."""
import sys,os,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P/'kit'),str(P)]
from space10 import *
import approach10, ride10, map_study
scope=os.getenv('STUDY','full')
sc.frame_end=3450;sc.frame_start=1
sc.name='Direction 10 • Working ride and word sphere'
for m in list(sc.timeline_markers):
 if m.frame>2910:sc.timeline_markers.remove(m)
for t,txt in [(97,'Study • center'),(100,'Grammar families'),(102,'Nouns to ideas'),(104.6,'Boat and house'),(109.6,'500 words'),(112,'Boat direction')]:
 sc.timeline_markers.new(txt,frame=frame(t))
def pose(t):
 if t>=97:return map_study.pose(t)
 if t>=35:return ride10.pose(t)
 return approach10.pose(t)
for t,m in [(35,approach10),(97,ride10)]:
 a,q=pose(t);b,d=m.pose(t)
 assert (a-b).length<1e-4 and all((q[i]-d[i]).length<1e-4 for i in range(3))
last=None
for f in range(1,sc.frame_end+4,2):
 p,q=pose((f-1)/30);r=(R0@q).to_quaternion()
 if last and r.dot(last)<0:r.negate()
 kf(cam,'location',f,O+R0@p);kf(cam,'rotation_quaternion',f,r)
 last=r
for curve in cam.animation_data.action.fcurves:
 for k in curve.keyframe_points:k.interpolation='LINEAR'
cam['source']='Unit 9 R1 • English return • 35 mm'
if scope=='full':approach10.create()
ride10.create()
tree=map_study.create()
sc.frame_set(2911)
if scope=='full':
 snd=sc.sequence_editor_create().sequences.new_sound('10 • Study mix',str(P/'audio/Study.wav'),1,1)
 snd.sound.pack()
 sc.render.ffmpeg.audio_mixrate=48000
 sc.render.ffmpeg.audio_channels='STEREO'
 assert snd.frame_duration==sc.frame_end
 sc.use_audio=True;sc.sync_mode='AUDIO_SYNC'
 sc.frame_set(1)
else:sc.frame_start=2911
for a in bpy.data.screens:
 for area in a.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.region_3d.view_perspective='CAMERA'
   v.overlay.show_overlays=False;v.clip_start=.0004;v.clip_end=210
dst=pathlib.Path(os.environ.get('OUT',str(P/'unit10-final/Picture-10-GEN.blend')))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('Saved',len(sc.objects),sc.frame_start,sc.frame_end,len(tree.heads),len(tree.edges),flush=True)
