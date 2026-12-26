"""Run on a fresh copy of the pristine blend: records before, applies W20 (no save), records after, checks."""
import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
sys._w20_noexec = True
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W20'); import apply as A
names = A.targets()
before = L.dump(names, 975, 1010); sig0 = L.all_curves_signature(skip=names)
A.run()
after = L.dump(names, 975, 1010); sig1 = L.all_curves_signature(skip=names)
out = []
ok = True
for n in names:
    for k in before[n]:
        b, a = before[n][k], after[n][k]
        if b != a:
            d = [round(x - y, 4) for x, y in zip(a, b)]
            if not k.startswith('color') or k == 'color[3]': ok = False; out.append('UNEXPECTED change %s %s' % (n, k))
            # peak frame = first frame of max delta
            pk = 975 + d.index(max(d))
            out.append('%s %s delta F975-1010 %s  peak F%d' % (n, k, d, pk))
            if pk != A.P: ok = False
    # alpha / scale untouched => no blink
    for k in ('color[3]', 'scale[0]'):
        if k in before[n] and before[n][k] != after[n][k]: ok = False
r = bpy.data.objects[names[0]]
out.append('sig other objects before %s after %s identical=%s' % (sig0[:16], sig1[:16], sig0 == sig1))
ok = ok and sig0 == sig1
out.append('word "directions." F988 (t0 32.91 s), peak F%d, offset %+d' % (A.P, A.P - 988))
out.append('ALL_OK %s' % ok)
print('\n'.join('V ' + l for l in out))
