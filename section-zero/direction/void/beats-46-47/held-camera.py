"""Render unchanged, fixed-camera regions once, with full-frame checks at range ends."""
from pathlib import Path
import bpy
from PIL import Image
import numpy as np
D=Path(bpy.data.filepath).parent;out=D/'frames';s=bpy.context.scene
s.render.use_persistent_data=True
def capture(f,bounds=None):
 s.render.use_border=bool(bounds);s.render.use_crop_to_border=bool(bounds)
 if bounds:
  x0,y0,x1,y1=bounds
  s.render.border_min_x=x0/1280;s.render.border_max_x=x1/1280
  s.render.border_min_y=(720-y1)/720;s.render.border_max_y=(720-y0)/720
 s.frame_set(f);p=D/'region-temp.png';s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 return Image.open(p).convert('RGBA')
def store(im,f):
 path=out/f'{f:04d}.png'
 if path.exists():return
 temp=D/'region-final.png';im.save(temp,compress_level=2);temp.replace(path)
for start,stop,bounds in [(382,444,(576,144,1216,528)),(235,301,(160,112,576,592))]:
 base=capture(start);store(base,start)
 # Validate the zone against a complete render at maximum motion before caching any pixels.
 test=410 if start==382 else 294
 full=capture(test);patch=capture(test,bounds)
 assert patch.size==(bounds[2]-bounds[0],bounds[3]-bounds[1]),patch.size
 merged=base.copy();merged.paste(patch,bounds[:2])
 a,b=np.asarray(full).astype(float),np.asarray(merged).astype(float)
 diff=np.abs(a[:,:,:3]*a[:,:,3:]/255-b[:,:,:3]*b[:,:,3:]/255)
 print('REGION QA',start,stop,'mean',diff.mean(),'p99',np.quantile(diff,.99),flush=True)
 assert diff.mean()<.5 and np.quantile(diff,.99)<5
 store(full,test)
 for f in range(stop,start,-1):
  if (out/f'{f:04d}.png').exists():continue
  merged=base.copy();merged.paste(capture(f,bounds),bounds[:2]);store(merged,f)
