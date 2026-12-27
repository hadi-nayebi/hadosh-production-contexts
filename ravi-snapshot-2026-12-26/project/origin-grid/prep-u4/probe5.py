import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; sc.frame_set(176); cam=sc.camera
r={"tray":[], "size_ends":{}, "hist_ends":{}}
g=bpy.data.objects.get('Grid • size and history')
def walk(o,d):
    for c in o.children:
        s=c.matrix_world.to_scale().length
        r["tray"].append((d,c.name,c.type,round(s,4),c.get('lesson'), (len(c.data.vertices) if c.type=='MESH' else 0)))
        walk(c,d+1)
if g: walk(g,0)
for o in bpy.data.objects:
    if o.name.startswith('B037 | Parallel to size') or o.name.startswith('B037 | Parallel to history'):
        vs=o.data.vertices; ends=[vs[0].co, vs[len(vs)-1].co]
        p=[tuple(round(x,3) for x in w2c(sc,cam,o.matrix_world@e)) for e in ends]
        r["size_ends" if 'size' in o.name else "hist_ends"][o.name]=[(round(p[0][0]*1280),round(720-p[0][1]*720)),(round(p[1][0]*1280),round(720-p[1][1]*720)), round(o.matrix_world.to_scale().length,3)]
json.dump(r,open("/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4/probe5.json","w"),indent=0)
