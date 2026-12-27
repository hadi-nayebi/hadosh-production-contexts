import bpy,time,os
sc=bpy.context.scene
c=sc.cycles
print("INFO engine",sc.render.engine,"res",sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,"fps",sc.render.fps,"range",sc.frame_start,sc.frame_end)
try: print("INFO samples",c.samples,"adaptive",c.use_adaptive_sampling,"thr",c.adaptive_threshold,"denoise",c.use_denoising,c.denoiser,"seed",c.seed,"animseed",c.use_animated_seed,"device",c.device)
except Exception as e: print("INFO cyc err",e)
print("INFO view",sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.view_settings.gamma,"film_transp",sc.render.film_transparent,"seq",sc.render.use_sequencer,"comp",sc.render.use_compositing, "nodes", sc.use_nodes)
print("INFO fixes", sc.get('fixes_dec24'))
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=15
sc.render.use_persistent_data=True
for f in [int(x) for x in os.environ['FR'].split(',')]:
    t=time.time(); sc.frame_set(f); sc.render.filepath=os.path.abspath('logs/test_%04d.png'%f)
    bpy.ops.render.render(write_still=True); print("FRAME",f,round(time.time()-t,2),flush=True)
