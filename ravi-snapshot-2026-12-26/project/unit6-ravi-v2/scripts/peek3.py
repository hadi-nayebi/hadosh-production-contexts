import bpy, collections
for n in ['Follow houseboat', 'Use 0', 'ID houseboat', 'Voyage', 'Use 3']:
    o = bpy.data.objects[n]
    c = collections.Counter((fc.data_path, fc.array_index) for fc in o.animation_data.action.fcurves)
    print('PEEK3', n, {k: v for k, v in c.items() if v > 1}, 'total', len(o.animation_data.action.fcurves))
    for fc in o.animation_data.action.fcurves:
        if fc.data_path == 'scale':
            print('PEEK3', n, 'scale', fc.array_index, 'keys', len(fc.keyframe_points),
                  'range', fc.keyframe_points[0].co[0], fc.keyframe_points[-1].co[0], 'eval1100/1310', round(fc.evaluate(1100), 6), round(fc.evaluate(1310), 6))
