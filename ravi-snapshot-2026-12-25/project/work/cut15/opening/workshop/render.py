"""Optimized image sequence render for the keyed workshop provided here."""
import bpy, os, sys, shutil, time
from pathlib import Path
root=Path(__file__).resolve().parent
sc=bpy.context.scene
out=Path(os.environ.get("UNIT_FRAMES",str(root/"frames")))
out.mkdir(parents=True,exist_ok=True)
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=15
sc.render.use_persistent_data=True
sc.render.use_file_extension=True
# All movement here uses standard animation curves. Copy exact holds only.
# Set FULL_RENDER=1 if you add simulations, drivers, NLA or other external motion.
curves=[c for act in bpy.data.actions for c in act.fcurves]
def state(f):
 return tuple(c.evaluate(f) for c in curves) if not os.environ.get('FULL_RENDER') else (f,)
a=int(os.environ.get("FIRST",sc.frame_start))
b=int(os.environ.get("LAST",sc.frame_end))
keys=[state(i) for i in range(a,b+1)]
print("UNIQUE",len(set(keys)),"of",len(keys),flush=True)
start=time.time()
cache={}
for i,k in enumerate(keys,a):
 dst=out/('%04d.png'%i)
 if dst.exists():dst.unlink()
 if k in cache:
  try:os.link(cache[k],dst)
  except OSError:shutil.copyfile(cache[k],dst)
 else:
  sc.frame_set(i)
  sc.render.filepath=str(dst)
  bpy.ops.render.render(write_still=True)
  if not dst.is_file():raise RuntimeError(str(dst))
  cache[k]=dst
  print("FRAME",i,len(cache),round(time.time()-start,2),flush=True)
