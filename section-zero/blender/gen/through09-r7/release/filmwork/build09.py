"""Build one editable picture from the inherited cut and the local cue data."""
import os,sys,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P/'kit'),str(P)]
from arrival09 import *
inherited()
for mod in ('passage09','training09','calculator09'):
 __import__(mod).create()
import traveller09,clock09
traveller09.bind()
clock09.apply(bpy,sc)
import training09
training09.finish()
# Fine optical trims are measured in the recorded shot, after retiming.
# Move the word and its shade together. The real endpoint stays anchored.
for name,marks in spec.get('optical_trims',{}).items():
 px=bpy.data.objects['Tag | '+name]['pixel_size']
 for layer in ('Text','Shade'):
  ob=bpy.data.objects[layer+' | '+name]
  assert not any(f.data_path=='delta_location' for f in ob.animation_data.action.fcurves)
  for picture,dx,dy in marks:
   ob.delta_location=(dx/px,-dy/px,0)
   ob.keyframe_insert(data_path='delta_location',frame=picture)
# An arrow terminates at its cone. Retain the sampling references so the
# calculator, the status rings and the language selection clocks stay editable.
markers=[o for o in sc.objects if o.name.startswith(('Bearing • ','Boat • idea pin','Read 0.','Read 1.','Read 2.','Sum | barco')) or o.name.endswith(' • clasp')]
assert len(markers)==2, 'Review the endpoint roles before rebuilding'
for o in markers:
 assert o.data and 'Origin' in o.data.name
 o.visible_camera=False
 o.hide_set(True)
 o['R6 role']='Endpoint ornament retired'
sc['R6 clean endpoints']=json.dumps(sorted(obj.name for obj in markers))
audio=P/'audio'/'Unit-09.wav'
assert audio.is_file()
if audio.exists():
 snd=sc.sequence_editor_create().sequences.new_sound('09 • '+sc['read_type'],str(audio),1,1)
 snd.show_waveform=True;snd.sound.pack()
 sc.render.ffmpeg.audio_mixrate=48000;sc.render.ffmpeg.audio_channels='STEREO'
 assert abs(snd.frame_duration-sc.frame_end)<=1
 sc.use_audio=True;sc.sync_mode='AUDIO_SYNC'
sc['build']=json.dumps({str(p.relative_to(P)):digest(p) for p in sorted(P.rglob('*')) if p.is_file() and p.suffix in ('.json','.py','.ttf','.wav','.blend') and 'unit9-final' not in p.parts},sort_keys=True)
sc.frame_set(1)
for a in bpy.data.screens:
 for area in a.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
   area.spaces.active.clip_start=.0004;area.spaces.active.clip_end=180
dst=P/'unit9-final'/'Picture-09-GEN.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('BUILT',len(sc.objects),sc.frame_end,sc.camera.name,flush=True)
