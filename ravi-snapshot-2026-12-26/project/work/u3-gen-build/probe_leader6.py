import bpy
sc=bpy.context.scene; sc.frame_set(400); dg=bpy.context.evaluated_depsgraph_get()
t=bpy.data.objects['Tether.A | Leader | galleon']; p=bpy.data.objects['B022 | Pin galleon.002']
print('PROBE parent is pin object', t.parent is p, 'parent name', t.parent.name)
print('PROBE same-named objects', [(o.name, bool(o.library), bool(o.override_library)) for o in bpy.data.objects if o.name.startswith('B022 | Pin galleon')])
e=t.evaluated_get(dg)
print('PROBE eval parent', e.parent.name if e.parent else None, 'eval parent mw t',
      tuple(round(e.parent.matrix_world[i][3],4) for i in range(3)) if e.parent else None)
print('PROBE tether mw', [[round(e.matrix_world[r][c],4) for c in range(4)] for r in range(4)])
# force update
t.location=t.location; dg.update()
e2=t.evaluated_get(bpy.context.evaluated_depsgraph_get())
print('PROBE after touch mw t', tuple(round(e2.matrix_world[i][3],4) for i in range(3)))
