import bpy, sys
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
for n in ['Axis 0 0', 'Axis 1 3', 'Axis 2 -5']:
    o = bpy.data.objects[n]
    fc = {(f.data_path, f.array_index): f for f in o.animation_data.action.fcurves}
    a = fc[('color', 3)]; r = fc[('color', 0)]; sc = fc[('scale', 0)]
    print(n, [(f, round(a.evaluate(f), 3), round(r.evaluate(f), 3), round(sc.evaluate(f), 4)) for f in range(520, 672, 6)])
for n in ['House mean • shaft', 'Step • original • shaft']:
    o = bpy.data.objects[n]; fc = {(f.data_path, f.array_index): f for f in o.animation_data.action.fcurves}
    print(n, [(f, [round(fc[('color', i)].evaluate(f), 3) for i in range(4)]) for f in (1820, 1830, 1840)])
