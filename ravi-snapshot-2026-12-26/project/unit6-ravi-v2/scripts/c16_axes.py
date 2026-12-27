# Item 16: one warm glow along all three dashed axes peaking on "dimensions" (F560 = 0:18.63, envelope 554-574),
# then the axes' existing fade (orig F622-671) starts on "once." (F578) instead of 1.5 s later. Fade shape kept.
import bpy, sys, json, time
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
t0 = time.time()
P, ONCE, F0, F1 = 560, 578, 622, 671
D = F0 - ONCE
names = sorted(o.name for o in bpy.data.objects if o.name.startswith('Axis '))
assert len(names) == 60, len(names)
for n in names:
    if bpy.data.objects[n].get('c16_applied'): raise SystemExit('C16 already applied')
sig0 = L.all_curves_signature(skip=set(names))
ref = {(f.data_path, f.array_index): f for f in bpy.data.objects['Axis 0 0'].animation_data.action.fcurves}[('color', 3)]
FULL = ref.evaluate(F0 - 2)
ratio = lambda g: 0.0 if g > F1 else max(0.0, min(1.0, ref.evaluate(g) / FULL))
env = L.glow_envelope(P)
for n in names:
    o = bpy.data.objects[n]
    fc = {(f.data_path, f.array_index): f for f in o.animation_data.action.fcurves}
    a = fc[('color', 3)]
    orig = {f: a.evaluate(f) for f in range(P - 6, F1 + 1)}
    # fade moved: unfaded level times the fade ratio taken D frames later
    fr = list(range(ONCE, F1 + 1))
    L.bake(a, fr, [(orig[f] if f < F0 else FULL) * ratio(f + D) for f in fr])
    # glow: alpha lifted toward 0.9 and warm light added on the same envelope
    L.bake(a, list(env), [orig[f] + (0.9 - orig[f]) * env[f] for f in env])
    L.add_glow(o, P, 0.45)
    o['c16_applied'] = 1
sig1 = L.all_curves_signature(skip=set(names))
log = {'P': P, 'fade_start': ONCE, 'fade_end_new': F1 - D, 'objects': len(names), 'others_unchanged': sig0 == sig1,
       'edit_s': round(time.time() - t0, 2)}
json.dump(log, open(bpy.path.abspath('//../../../logs/c16_axes.json'), 'w'))
bpy.ops.wm.save_mainfile()
print('C16', log)
