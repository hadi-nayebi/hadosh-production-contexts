import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
s = bpy.context.scene
s.frame_set(988)
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type not in ('MESH', 'CURVE', 'FONT'): continue
    a = o.color[3]; sc = max(o.scale)
    if a < 0.02 or sc < 1e-3: continue
    # changes 980..1002?
    ch = []
    for fc in L.fcurves(o):
        v = [fc.evaluate(f) for f in range(975, 1006)]
        if max(v) - min(v) > 1e-6: ch.append('%s[%d]' % (fc.data_path, fc.array_index))
    print('VIS', repr(o.name), 'rgba', tuple(round(c, 3) for c in o.color), 'sc', round(sc, 3),
          'loc', tuple(round(c, 2) for c in o.matrix_world.translation), 'flat', o.get('flat'), 'bloom', o.get('bloom'), 'CHG', ch)
for n in ('Distant | hearth', 'Distant | hearth | heart'):
    o = bpy.data.objects.get(n); print('HEARTH', n, o and (tuple(o.color), tuple(o.scale)))
