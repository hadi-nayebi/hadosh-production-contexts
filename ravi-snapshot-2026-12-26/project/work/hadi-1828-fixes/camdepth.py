import bpy
sc = bpy.context.scene
for f in (1, 37, 97, 300, 600, 900, 1112, 1400, 1700, 1842, 1893, 1950):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    cw = sc.camera.matrix_world; fwd = -(cw.to_3x3().col[2]).normalized(); cp = cw.translation
    d = {}
    for o in bpy.data.objects:
        oe = o.evaluated_get(dg)
        if oe.hide_render: continue
        for key, pat in (('labels', 'Glaze |'), ('tray', 'B008 | Tray'), ('sign', 'B007 | LANGUAGE MODELS'), ('shelf', 'Walnut shelf')):
            if o.name.startswith(pat):
                d.setdefault(key, []).append(round((oe.matrix_world.translation - cp).dot(fwd), 2))
    print('CAMD', f, [round(x, 2) for x in cp], {k: (min(v), max(v)) for k, v in d.items()})
