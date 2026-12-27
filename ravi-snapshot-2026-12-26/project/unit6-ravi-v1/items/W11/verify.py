import sys, json, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W11')
sys.argv.append('--no-save')
import apply as A, u6lib as L
sig0 = L.all_curves_signature(skip=A.NAMES)
b = L.dump(A.NAMES, 440, 490)
A.run()
a = L.dump(A.NAMES, 440, 490)
sig1 = L.all_curves_signature(skip=A.NAMES)
out = []
ok = True
for n in A.NAMES:
    for k in b[n]:
        d = [round(x - y, 6) for x, y in zip(a[n][k], b[n][k])]
        ch = [440 + i for i, v in enumerate(d) if abs(v) > 1e-6]
        if k.startswith('color[') and k != 'color[3]':
            pk = max(range(len(d)), key=lambda i: d[i]) + 440
            if ch and (ch[0] < 456 or ch[-1] > 474): ok = False
            if min(d) < -1e-6: ok = False
            if max(a[n][k]) > 1.0: out.append('CLIP %s %s %.3f' % (n, k, max(a[n][k])))
            out.append('%s %s: rest %.3f -> peak %.3f, changed F%s-F%s, first max at F%d' % (n, k, b[n][k][21], a[n][k][21], ch[0] if ch else '-', ch[-1] if ch else '-', [440 + i for i, v in enumerate(d) if abs(v - max(d)) < 1e-6][0]))
        elif ch: ok = False; out.append('UNEXPECTED change %s %s' % (n, k))
out.append('signature other curves: before %s after %s identical=%s' % (sig0[:16], sig1[:16], sig0 == sig1))
out.append('OK=%s' % (ok and sig0 == sig1))
open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W11/verify_code.txt', 'w').write('\n'.join(out) + '\n')
