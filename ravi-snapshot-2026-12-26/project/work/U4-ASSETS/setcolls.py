import bpy
with bpy.data.libraries.load('/home/hatch/workspace/projects/section-zero-blender/kit/workshop_set.blend', link=True) as (s, d):
    d.collections = list(s.collections)
for c in d.collections:
    print('COLL', c.name, [k.name for k in c.children], len(c.objects), len(c.all_objects))
