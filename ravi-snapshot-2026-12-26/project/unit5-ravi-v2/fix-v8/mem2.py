import bpy, resource
print('RSS MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
for im in bpy.data.images:
    print('IMG', im.name, im.size[:], 'packed', bool(im.packed_file), im.filepath[:60])
print('meshes', len(bpy.data.meshes), 'actions', len(bpy.data.actions), 'materials', len(bpy.data.materials), 'textures', len(bpy.data.textures))
for n in ('Origin grid | line Px | seg 1','Origin grid | line Px | seg 100','Common grid | line Py | seg 5','Shaft | canoe'):
    o=bpy.data.objects.get(n)
    if o and o.animation_data and o.animation_data.action:
        print('FC',n,[(c.data_path,c.array_index,len(c.keyframe_points)) for c in o.animation_data.action.fcurves], 'color', list(o.color))
