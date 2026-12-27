"""Disposable local edit for the registered map ink. Run inside Blender."""
import sys, bpy, pathlib, json, os
P=pathlib.Path(__file__).resolve().parent
folder=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
folder.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
atlas=s.objects['ATLAS • Concept sphere']
s.render.use_sequencer=False
s.render.threads_mode='FIXED'
s.render.threads=5
s.render.use_persistent_data=True
s.render.image_settings.color_depth='8'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=12
assert s.frame_end==3162 and s.cycles.samples==3 and s.render.resolution_percentage==100
assert pathlib.Path(bpy.data.filepath).resolve().is_relative_to(P)
# Lock the two guards to original values. Use the same Cycles settings.
def take(name):
 for f in (1459,1460,1461):
  s.frame_set(f)
  s.render.filepath=str(folder/(name+str(f)+'.png'))
  bpy.ops.render.render(write_still=True)
take('before')
k='Ink density'
for f,d in [(1459,1.),(1460,.0),(1461,1.)]:
 atlas[k]=d
 atlas.keyframe_insert(data_path='["'+k+'"]',frame=f)
take('after')
import numpy as np
def compare(a,b):
 ims=[]
 for path in [a,b]:
  pic=bpy.data.images.load(str(path),check_existing=False)
  arr=np.empty(len(pic.pixels),np.float32);pic.pixels.foreach_get(arr)
  ims.append(arr.reshape(-1,4)[:,:3]);bpy.data.images.remove(pic)
 diff=np.max(np.abs(ims[0]-ims[1]),axis=1)
 return dict(changed_pixels=int((diff>0).sum()),peak_linear=float(diff.max()))
stats={f:compare(folder/('before%d.png'%f),folder/('after%d.png'%f)) for f in (1459,1460,1461)}
assert stats[1459]['changed_pixels']==stats[1461]['changed_pixels']==0 and stats[1460]['changed_pixels']>1000,stats
print('DISPOSABLE',json.dumps(stats),flush=True)
# Intentionally do not save this edited scene.

