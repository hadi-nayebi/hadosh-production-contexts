"""Compare the complete emitted scene against frame samples after relocation."""
import bpy,struct,json,numpy as np,sys,hashlib
from pathlib import Path
s=bpy.context.scene
root=Path(sys.argv[-1])
info=json.loads((root/'names.json').read_text())
poses={}
with open(root/'scene.bin','rb') as f:
 for k,entry in info.items():
  j,kind,a,b,n=struct.unpack('5i',f.read(20))
  assert int(k)==j and [kind,a,b]==entry[1:]
  off=f.tell()+4*n
  for x in [1,158,979,1409,1746,1942,2511,3211,3521,3892,4187,4449,4494,4892,5208,5966,6483,7340,7415,7578]:
   if not a<=x<=b or kind==9:continue
   f.seek(off+72*(x-a))
   m=np.frombuffer(f.read(72),dtype='<f4')
   if m[15]>.001:poses.setdefault(x,[]).append((bpy.data.objects[entry[0]],m))
  f.seek(off+72*(b-a+1))
 assert not f.read(1)
for f in sorted(poses):
 items=poses.pop(f)
 s.frame_set(f);view=s.camera.matrix_world.inverted();res=[]
 for o,d in items:
  q=np.array(view@o.matrix_world)[:3].flatten()
  gap=np.max(np.abs(d[:12]-q))
  diff=np.max(np.abs(d[12:16]-np.array(o.color)))
  if gap>.0002 or diff>.001 or o.hide_render:res.append((o.name,round(float(gap),6),round(float(diff),5),o.hide_render))
 print('CHECK',f,len(items),len(res),res[:3],flush=True)

 assert not res, ('native mismatch',f,res[:3])
out={k:hashlib.file_digest((root/k).open('rb'),'sha256').hexdigest() for k in ('grid.bin','chart.bin','sky.bin','scene.bin')}
if (root/'emission.json').exists():assert json.load(open(root/'emission.json'))==out
else:(root/'emission.json').write_text(json.dumps(out,indent=2))
