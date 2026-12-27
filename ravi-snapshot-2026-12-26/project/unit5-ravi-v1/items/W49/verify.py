import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
N = 'Root | boat'; F0, F1 = 2636, 2725
o = bpy.data.objects[N]
def ch(o, p, i):
    return [fc for fc in L.fcurves(o) if fc.data_path == p and fc.array_index == i][0]
def stats(o):
    a = ch(o, 'color', 3); sz = ch(o, 'scale', 2)
    av = {f: a.evaluate(f) for f in range(F0, F1 + 1)}; sv = {f: sz.evaluate(f) for f in range(F0, F1 + 1)}
    first_full_a = min(f for f in av if av[f] >= 0.9999 and f < 2690)
    first_full_s = min(f for f in sv if sv[f] >= max(sv.values()) - 1e-7)
    first_vis = min(f for f in av if av[f] > 0)
    # blink: visible, then 0, then visible again inside entrance..exit
    vis = [av[f] > 1e-9 for f in range(F0, F1 + 1)]
    runs = sum(1 for i in range(1, len(vis)) if vis[i] and not vis[i - 1])
    return dict(first_visible=first_vis, alpha_100=first_full_a, scale_full=first_full_s, visible_runs=runs,
                max_alpha=max(av.values()), max_scale_z=max(sv.values()))
before_sig = L.all_curves_signature(skip=(N,)); before = L.dump([N], F0, F1); sb = stats(o)
nb = L.dump(['Ending | ness'], 2640, 2668)
exec(open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W49/apply.py').read())
o = bpy.data.objects[N]
after_sig = L.all_curves_signature(skip=(N,)); after = L.dump([N], F0, F1); sa = stats(o)
nness = L.dump(['Ending | ness'], 2640, 2668)
changed = sorted({F0 + i for k in before[N] for i, (x, y) in enumerate(zip(before[N][k], after[N][k])) if abs(x - y) > 1e-7})
exitsame = all(before[N][k][f - F0] == after[N][k][f - F0] for k in before[N] for f in range(2676, F1 + 1))
lines = ['W49 verify (U5-49 Root | boat), word "boat" t0=88.71 s -> F2661.3, inventory F2662',
         'BEFORE ' + json.dumps(sb), 'AFTER  ' + json.dumps(sa),
         'landing alpha100 %d vs word 2662 -> %+d' % (sa['alpha_100'], sa['alpha_100'] - 2662),
         'changed frames on Root | boat: %s..%s (%d)' % (changed[0], changed[-1], len(changed)),
         'exit F2676-%d identical before/after: %s' % (F1, exitsame),
         'no blink (one visible run before and after): %s' % (sb['visible_runs'] == 1 and sa['visible_runs'] == 1),
         'no overshoot: max alpha %.6f<=%.6f, max scale.z %.7f<=%.7f' % (sa['max_alpha'], sb['max_alpha'], sa['max_scale_z'], sb['max_scale_z']),
         'Ending | ness unchanged: %s' % (nb == nness),
         'all_curves_signature(skip Root|boat) identical: %s (%s)' % (before_sig == after_sig, after_sig[:16]),
         '', 'frame | boat alpha before -> after | boat scale.z before -> after | ness alpha']
ka = 'color[3]'; ks = 'scale[2]'
for f in range(2640, 2678):
    i = f - F0
    lines.append('%d | %.4f -> %.4f | %.6f -> %.6f | %.4f' % (f, before[N][ka][i], after[N][ka][i], before[N][ks][i], after[N][ks][i], nness['Ending | ness'][ka][f - 2640] if f <= 2668 else 0))
lines.append('rotation_quaternion[0] before/after 2640-2677: ' + json.dumps([before[N]['rotation_quaternion[0]'][f - F0] for f in range(2640, 2678)]) + ' / ' + json.dumps([after[N]['rotation_quaternion[0]'][f - F0] for f in range(2640, 2678)]))
open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W49/verify.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines[:11]))
