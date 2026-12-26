import bpy
for n in ('Arc | canoe 0', 'Arc | canoe 32', 'Common run', 'Shaft | canoe', 'Arrow base | canoe'):
    o = bpy.data.objects.get(n)
    if not o: print('none', n); continue
    for fc in o.animation_data.action.fcurves:
        if fc.data_path in ('scale', 'color'):
            ks = [(round(k.co.x, 3), round(k.co.y, 6), k.interpolation) for k in fc.keyframe_points if 1950 <= k.co.x <= 1975]
            print('KEYS', n, fc.data_path, fc.array_index, len(fc.keyframe_points), ks)
