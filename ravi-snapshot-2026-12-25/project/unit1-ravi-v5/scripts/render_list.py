import bpy, os, time
sc=bpy.context.scene
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=15
sc.render.use_persistent_data=True
out=os.environ['OUT']; os.makedirs(out,exist_ok=True)
frames=[int(x) for x in open(os.environ['LIST']).read().split()]
t0=time.time()
for i,f in enumerate(frames):
    sc.frame_set(f); sc.render.filepath=os.path.join(out,'%04d.png'%f)
    bpy.ops.render.render(write_still=True)
    print('FRAME',f,i+1,len(frames),round(time.time()-t0,2),flush=True)
