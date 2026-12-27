import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene
names=[n for n in ('B001 | Words | enamel','B003 | First numbers | enamel','B002 | English | enamel','B001 | Numbers | enamel') if bpy.data.objects.get(n)]
runs={n:[] for n in names}; inrun={n:None for n in names}
for f in range(sc.frame_start, sc.frame_end+1, 2):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for n in names:
        o=bpy.data.objects[n]; eo=o.evaluated_get(dg)
        vis=False
        if not eo.hide_render:
            cs=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
            pr=[w2c(sc, sc.camera, c) for c in cs]
            xs=[p.x for p in pr]; ys=[p.y for p in pr]; zs=[p.z for p in pr]
            w=(max(xs)-min(xs))*1280; h=(max(ys)-min(ys))*720
            vis = min(zs)>0 and max(xs)>0 and min(xs)<1 and max(ys)>0 and min(ys)<1 and w>4 and h>2
        if vis and inrun[n] is None: inrun[n]=f
        if not vis and inrun[n] is not None: runs[n].append([inrun[n],f-2]); inrun[n]=None
for n in names:
    if inrun[n] is not None: runs[n].append([inrun[n],sc.frame_end])
print('VIS'+json.dumps({'file':bpy.data.filepath,'runs_w>40px':runs}))
