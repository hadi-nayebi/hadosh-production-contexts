import bpy, sys, time
from pathlib import Path
P=Path('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project')
sys.path.insert(0,str(P))
import light
s=bpy.context.scene; r=light.Renderer(s); t0=time.time()
for f in (475,1785,2300,2850,3050,3075,3200,3236):
    s.frame_set(f); r.render(str(P/'u5-land'/'proof'/f'land-f{f:04d}.png'))
    print('proof',f,round(time.time()-t0,1),flush=True)
r.close(); print('PROOF DONE',round(time.time()-t0,1))
