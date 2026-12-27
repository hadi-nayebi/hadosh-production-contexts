import bpy, sys
sc = bpy.context.scene; sc.frame_set(int(sys.argv[sys.argv.index('--')+1]))
dg = bpy.context.evaluated_depsgraph_get()
cam = sc.camera; cw = cam.matrix_world; fwd = -(cw.to_3x3().col[2]).normalized(); cp = cw.translation
rows = []
for o in bpy.data.objects:
    oe = o.evaluated_get(dg)
    if oe.hide_render or o.type not in ('MESH', 'FONT', 'CURVE'): continue
    n = o.name
    if not any(k in n for k in ('canoe', 'galleon', 'speedboat', 'houseboat', 'Sign', 'SIGN', 'LANGUAGE', 'Tray', 'tray', 'shelf', 'Shelf', 'jar', 'Jar', 'Window', 'window')): continue
    p = oe.matrix_world.translation
    rows.append((round((p - cp).dot(fwd), 2), n[:60]))
for d, n in sorted(rows)[:80]: print('DEPTH', d, n)
