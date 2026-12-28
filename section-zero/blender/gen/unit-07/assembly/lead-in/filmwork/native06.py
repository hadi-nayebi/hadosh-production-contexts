"""Render full-size Unit 6 revision frames directly from the native Blender scene."""
import bpy, os, pathlib, sys, time

sc=bpy.context.scene
r=sc.render
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0]).resolve()
out.mkdir(exist_ok=True,parents=True)
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=15
r.resolution_percentage=100
sc.cycles.samples=3
sc.cycles.use_denoising=False
r.use_persistent_data=True
r.use_sequencer=False
r.threads_mode='FIXED'
r.threads=int(os.getenv('THREADS','4'))
r.dither_intensity=0
assert r.engine=='CYCLES' and sc.cycles.device=='CPU'
assert (r.resolution_x,r.resolution_y,r.fps)==(1280,720,30)
assert sc.cycles.pixel_filter_type=='BLACKMAN_HARRIS' and abs(sc.cycles.filter_width-1.5)<1.e-5
assert not sc.cycles.use_adaptive_sampling and not sc.camera.data.dof.use_dof
assert not any(z.is_missing for z in bpy.data.libraries)
assert not any(o.is_missing for o in sc.objects)
seq=[int(f) for f in args[1:]]
assert seq and seq==sorted(set(seq)) and min(seq)>=1 and max(seq)<=sc.frame_end
start=time.time()
for n,f in enumerate(seq):
    sc.frame_set(f)
    dst=out/f'{f:05d}.png'
    r.filepath=str(out/f'tmp-{os.getpid()}-{f:05d}.png')
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath,dst)
    print('DONE6',f,n+1,round(time.time()-start,2),flush=True)
