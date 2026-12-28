"""Run from the location of this file with Blender 4.3.2 in background."""
import os, sys, pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'kit'));sys.path.insert(0,str(P))
from sphere08 import *
print('STAGE: fields',flush=True)
density();surface();canoe()
# Build every stage, fail fast if a module is missing.
from lessons08 import *
lesson()
fit_cards()
if (P/'audio'/'Unit-08.wav').exists():
 ed=sc.sequence_editor_create()
 snd=ed.sequences.new_sound('Direction • 08 • Hadi',str(P/'audio'/'Unit-08.wav'),1,1);snd.show_waveform=True
 snd.sound.pack()
 sc.render.ffmpeg.audio_mixrate=48000;sc.render.ffmpeg.audio_channels='STEREO'
 assert abs(snd.frame_duration-sc.frame_end)<=1,(snd.frame_duration,sc.frame_end)
 sc.use_audio=True;sc.sync_mode='AUDIO_SYNC'
sc['build']=json.dumps({str(p.relative_to(P)):digest(p) for p in sorted(P.rglob('*')) if p.is_file() and p.suffix in ('.json','.py','.ttf','.wav','.png','.blend') and 'unit8-final' not in p.parts and 'renders' not in p.parts},sort_keys=True)
timemarks=[b for a,b in clock]+[a for a,b in edits]+[source_time(t) for t,z in timing5[1:-1]]
sc['clock']=json.dumps(sorted(set((at(t),r5_time(projected(t))) for t in timemarks)))
sc['r5_time']=json.dumps(timing5)
sc['delivery_rail']=json.dumps({tag:[r5_time(t) for t in depth_rail[tag]] for tag in ('hold','orbit','side','return')})
sc['edit_map']=json.dumps(edits)
sc['score_start']=delivery['cues'][-1]['start']
sc['mode_reference']=json.dumps({n:frame(t) for n,t in spec['mode_cues'].items()})
sc['entrance_provisional']=E['provisional']
sc.frame_set(1)
for a in bpy.data.screens:
 for area in a.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
   area.spaces.active.clip_start=.0004;area.spaces.active.clip_end=180
dst=P/'unit8-final'/'Picture-08-GEN.blend';dst.parent.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('BUILT',len(sc.objects),sc.frame_end,sc.camera.name,flush=True)

