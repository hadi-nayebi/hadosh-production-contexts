import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
s = bpy.context.scene
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if any(k in o.name for k in ('Drum 1 (-1, 0)', 'Origin', 'origin', 'Tip', 'Dot', 'Mean', 'Head | cutter', 'Shaft | cutter')):
        s.frame_set(988)
        print('O', repr(o.name), o.type, 'parent', o.parent and o.parent.name, 'dim', tuple(round(d, 3) for d in o.dimensions), 'rgba', tuple(round(c, 3) for c in o.color),
              'colkeys', [(fc.array_index, len(fc.keyframe_points)) for fc in L.fcurves(o) if fc.data_path == 'color'])
o = bpy.data.objects['Drum 1 (-1, 0)']
for fc in L.fcurves(o):
    if fc.data_path == 'color' and fc.array_index == 3:
        print('drum a', [round(fc.evaluate(f), 3) for f in range(960, 1040, 4)])
print('names', [o.name for o in bpy.data.objects if o.name.startswith(('Head', 'Pin', 'Arrow', 'Cone', 'Tip'))][:40])
