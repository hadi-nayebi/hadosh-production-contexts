import bpy, sys
sys.path[:0]=['/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic']
import bpy_tracks as T, arrow_world_core as AC
import numpy as np
fr=T.frames(); C,Q,F=T.cam_track(fr)
rims=[o for o in bpy.data.objects if o.name.startswith('Tag | ') and o.name.endswith('• rim')]
print('rims',len(rims))
for o in rims:
    base=o.name[:-len('rim')]
    p=bpy.data.objects.get(base+'porcelain'); l=bpy.data.objects.get(base+'lettering')
    if not p: print(o.name,'no porcelain'); continue
    ro,po=T.read_all(o,fr),T.read_all(p,fr)
    vis=(po['color'][:,3]>0.05)&(po['scale'][:,0]>1e-7)
    if not vis.any(): print(o.name,'porcelain never vis'); continue
    dr=AC.depth(C,Q,ro['location']); dp=AC.depth(C,Q,po['location'])
    ratio=dr[vis]/dp[vis]
    print(o.name,'vis',T.spans(vis),'depth ratio rim/porc min/med/max',
          round(float(ratio.min()),3),round(float(np.median(ratio)),3),round(float(ratio.max()),3),
          'rim scale med',float(np.median(ro['scale'][vis,0])),'porc scale med',float(np.median(po['scale'][vis,0])))
# Light on mean scale max
for o in bpy.data.objects:
    if o.name.startswith('Light on mean'):
        tr=T.read_all(o,fr); print(o.name,'scale max',float(tr['scale'].max()),'alpha max',float(tr['color'][:,3].max()))
