"""Build from a clean Blender 4.3.2 file. Modules are editable by cue."""
import sys,os,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P/'kit'),str(P)]
from space10 import *
stages=[(0,'approach10'),(35,'ride10'),(97,'widen10')]
only=os.getenv('ONLY')
if only:stages=[r for r in stages if r[1]==only]
assert stages
unit=[(t,__import__(mod)) for t,mod in stages]
def camera(t):
 m=[m for a,m in unit if a<=t] or [unit[0][1]]
 return m[-1].pose(t)
if not only:
 for i in [1,2]:
  t=unit[i][0]
  (a,b),(c,d)=[m.pose(t) for _,m in unit[i-1:i+1]]
  print('POSE DIFFS',t,(a-c).length,b.to_quaternion().rotation_difference(d.to_quaternion()).angle)
  assert (a-c).length<0.0001 and all((b[j]-d[j]).length<0.0001 for j in range(3))
last=None
for f in range(1,sc.frame_end+4,2):
 t=(f-1)/30
 if only:t=min({'approach10':35,'ride10':97,'widen10':154.5}[only],max(stages[0][0],t))
 p,q=camera(t);a=(R0@q).to_quaternion()
 if last and a.dot(last)<0:a.negate()
 kf(cam,'location',f,O+R0@p);kf(cam,'rotation_quaternion',f,a)
 last=a
for curve in cam.animation_data.action.fcurves:
 for k in curve.keyframe_points:k.interpolation='LINEAR'
cam['source']='Unit 9 • English return • working exit frame 2700'
cam['handoff']='Continue into B095, preserving the same whole map.'
for t,m in unit:m.create()
audio=P/'audio'/'Unit-10.wav'
if not only and audio.exists():
 snd=sc.sequence_editor_create().sequences.new_sound('10 • Timing guide',str(audio),1,1)
 snd.show_waveform=True;snd.sound.pack();snd.sound.filepath=str(audio)
 sc.render.ffmpeg.audio_mixrate=48000;sc.render.ffmpeg.audio_channels='STEREO'
 assert abs(snd.frame_duration-sc.frame_end)<=1
 sc.use_audio=True;sc.sync_mode='AUDIO_SYNC'
sc['build']=json.dumps({str(p.relative_to(P)):digest(p) for p in sorted(P.rglob('*')) if p.is_file() and p.suffix in ('.json','.py','.ttf','.wav','.blend') and 'unit10-final' not in p.parts},sort_keys=True)
sc.frame_set(1)
for a in bpy.data.screens:
 for area in a.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
   area.spaces.active.clip_start=.0004;area.spaces.active.clip_end=210
dst=pathlib.Path(os.getenv('OUT',str(P/'unit10-final'/'Picture-10-GEN.blend')))
assert not only or os.getenv('OUT')
dst.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('BUILT',len(sc.objects),sc.frame_end,sc.camera.name,flush=True)
