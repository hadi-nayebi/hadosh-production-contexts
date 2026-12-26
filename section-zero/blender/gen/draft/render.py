import bpy,sys,time,os,json
from pathlib import Path
p=Path(__file__).resolve().parent
def note(s):
 with (p/'times.log').open('a') as f:print('%0.6f'%time.time(),s,file=f)
for u,filename,n in [(1,'unit1-final/Atelier-Ravi-GEN.blend',1356),(2,'unit2-build/Picture-02-GEN.blend',2748)]:
 note(f'loading {u}')
 bpy.ops.wm.open_mainfile(filepath=str(p/'opening'/filename),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;r=sc.render;c=sc.cycles
 assert (sc.frame_start,sc.frame_end)==(1,n)
 assert not [l for l in bpy.data.libraries if l.is_missing]
 r.engine='CYCLES'; r.resolution_x=1280;r.resolution_y=720;r.resolution_percentage=40
 r.use_persistent_data=True; r.threads_mode='FIXED';r.threads=8
 r.use_sequencer=False; r.use_motion_blur=False; r.fps=30;r.fps_base=1
 c.samples=1;c.use_denoising=False;c.use_adaptive_sampling=False;c.device='CPU';c.max_bounces=0;c.transparent_max_bounces=5
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=4
 r.filepath=str(p/'frames'/str(u)/'######');r.use_file_extension=True;r.use_overwrite=False
 sc.frame_step=3
 @bpy.app.handlers.persistent
 def post(s,*args):note(f'picture {u} {s.frame_current}')
 bpy.app.handlers.render_write.append(post)
 note(f'start {u} {n} {r.engine} {r.resolution_percentage} {c.samples} {sc.frame_step}')
 bpy.ops.render.render(animation=True)
 bpy.app.handlers.render_write.remove(post)
 note(f'end {u}')
