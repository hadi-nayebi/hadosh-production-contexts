import bpy, sys
sys.path[:0]=['/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic']
import bpy_tracks as T, arrow_world_core as AC
import numpy as np
s=bpy.context.scene
fr=T.frames(); C,Q,F=T.cam_track(fr); print('F',F)
for name in ('Mean • head','Mean • tip edge','Mean • shaft','Mean • shaft edge'):
    o=T.ob(name); tr=T.read_all(o,fr)
    d,apex,r,ln=AC.head_geom(tr['location'],tr['rotation_quaternion'],tr['scale'])
    vis=(tr['color'][:,3]>1e-3)&(tr['scale'][:,0]>1e-7)
    bpx=2*tr['scale'][:,0]*F/np.maximum(1e-9,AC.depth(C,Q,tr['location']))
    print(name,'vis spans',T.spans(vis) if hasattr(T,'spans') else '')
    for f in (2375,2404,2500,2600,2700,2850,2972,3000,3050,3075,3100,3150,3200,3236):
        i=f-1; print(f'  f{f} base_px={bpx[i]:.1f} alpha={tr["color"][i,3]:.3f} scale={[round(float(v),6) for v in tr["scale"][i]]} loc={[round(float(v),4) for v in tr["location"][i]]}')
    if vis.any(): print('  max base_px vis',round(float(bpx[vis].max()),1),'at',int(fr[vis][np.argmax(bpx[vis])]))
# tags at f475
s.frame_set(475); bpy.context.view_layer.update()
for o in bpy.data.objects:
    n=o.name.lower()
    if ('speedboat' in n or 'houseboat' in n) and o.type in ('MESH','FONT','CURVE'):
        print('TAG',repr(o.name),o.type,'parent',o.parent.name if o.parent else None,
              'loc',[round(v,4) for v in o.matrix_world.translation],
              'scale',[round(v,6) for v in o.scale],'color',[round(v,3) for v in o.color],
              'dims',[round(v,4) for v in o.dimensions])
