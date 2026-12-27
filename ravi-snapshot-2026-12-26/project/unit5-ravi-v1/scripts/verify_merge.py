import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
# object: (search range, expected first-full frame, word)
T = {'Print accent 00': (120, 150, 137, 'size'), 'Print example galleon': (625, 650, 639, 'history,'),
     'Print example cutter': (645, 670, 661, 'speed'), 'Print example speedboat': (645, 670, 661, 'speed'),
     'Name • boatness': (2425, 2460, 2447, 'Boatness.'), 'Keystone | porcelain': (2425, 2460, 2447, 'Boatness.'),
     'Keystone | amber edge': (2425, 2460, 2447, 'Boatness.'), 'Ending | ness': (2470, 2515, 2500, 'ness'),
     'Root | kind': (2525, 2570, 2554, 'Kind'), 'Suffix | kind': (2555, 2595, 2580, 'kindness.'),
     'Root | dark': (2580, 2625, 2608, 'Dark'), 'Suffix | dark': (2605, 2645, 2629, 'darkness.'),
     'Root | boat': (2640, 2680, 2662, 'boat')}
res = {}
for n, (a, b, want, w) in T.items():
    fc = [f for f in L.fcurves(bpy.data.objects[n]) if f.data_path == 'color' and f.array_index == 3][0]
    full = next(f for f in range(a, b) if fc.evaluate(f) >= 0.999)
    res[n] = dict(full=full, word=want, err=full - want, w=w)
o = bpy.data.objects['Distant | hearth']; fc = [f for f in L.fcurves(o) if f.data_path == 'color' and f.array_index == 2][0]
vals = {f: fc.evaluate(f) for f in range(1020, 1050)}
res['Distant | hearth glow'] = dict(peak_frame=max(vals, key=vals.get), word=1031, word_s='is.')
res['signature_untouched'] = L.all_curves_signature(skip=tuple(T) + ('Distant | hearth', 'Distant | hearth | heart'))
json.dump(res, open(sys.argv[-1], 'w'), indent=1)
