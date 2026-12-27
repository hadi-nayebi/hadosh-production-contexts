"""Render a resumable range of draft poses. Timeline and sound stay at 30 fps."""
import bpy,os,sys,pathlib,time,json,struct,hashlib
base=pathlib.Path(__file__).resolve().parent
unit,a,b,step=map(int,sys.argv[sys.argv.index('--')+1:][:4])
dst=base/'frames'/('%02d'%unit)
dst.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene;r=sc.render;c=sc.cycles
# Re-evaluate the linked emission material after each visibility change.
r.use_persistent_data=(int(sc['unit'])!=5);r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'));r.use_sequencer=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=20
r.resolution_percentage=int(os.getenv('SIZE','75'));c.samples=int(os.getenv('SAMPLES','4'))
c.use_denoising=False
assert r.engine=='CYCLES' and r.resolution_x==1280 and r.resolution_y==720
assert not [l.name for l in bpy.data.libraries if l.is_missing]
assert not [o.name for o in sc.objects if o.is_missing]
# In this kit all movement and visibility changes are keyed. Check every curve before holding a pose.
curves=[fc for action in bpy.data.actions for fc in action.fcurves]
pack=struct.Struct('<%df'%len(curves)).pack
reuse=(unit==3 and not any('frame' in fc.driver.expression for ob in sc.objects if ob.animation_data for fc in ob.animation_data.drivers) and not any(n.type=='INPUT_SCENE_TIME' for g in bpy.data.node_groups for n in g.nodes) and not sc.timeline_markers)
prev=None;last=None;nt=0;t=time.monotonic()
print('DRAFT start',a,b,step, r.resolution_percentage,c.samples,reuse,flush=True)
for f in range(a,b+1,step):
    dest=dst/('%05d.png'%f)
    ident=pack(*(fc.evaluate(f) for fc in curves)) if reuse else f
    if dest.exists() and dest.stat().st_size>200 and open(dest,'rb').read()[-8:-4]==b'IEND': pass
    elif prev==ident and last:
        if dest.exists(): dest.unlink()
        os.link(last,dest)
    else:
        sc.frame_set(f)
        r.filepath=str(dst/'writing.png')
        bpy.ops.render.render(write_still=True)
        os.replace(r.filepath,dest)
        nt+=1
    prev=ident;last=dest
    print('POSE',f,nt,round(time.monotonic()-t,2), flush=True)
print('DRAFT done',unit,nt,round(time.monotonic()-t,2))
