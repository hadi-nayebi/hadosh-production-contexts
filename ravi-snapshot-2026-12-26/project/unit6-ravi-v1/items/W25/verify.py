import bpy, sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W25')
import u6lib as L
sys._w25_noexec = True
import apply as A
names = A.targets(); P = A.P
sig0 = L.all_curves_signature(skip=names)
b = L.dump(names, P-10, P+18)
A.run()
a = L.dump(names, P-10, P+18)
sig1 = L.all_curves_signature(skip=names)
out = []
out.append('W25 / U6-25 verify  (word "both" F%d; envelope 0@%d full@%d hold..%d 0@%d; mode %s peak %.2f)' % (P, P-6, P, P+6, P+14, A.MODE, A.PEAK))
ok = True
for n in names:
    for k in b[n]:
        bv, av = b[n][k], a[n][k]
        diff = [round(x-y, 4) for x, y in zip(av, bv)]
        if k.startswith('color[3]') or not k.startswith('color'):
            if any(abs(d) > 1e-6 for d in diff): ok = False; out.append('  CHANGED non-RGB %s %s' % (n, k))
            continue
        fr = list(range(P-10, P+19))
        nz = [f for f, d in zip(fr, diff) if abs(d) > 1e-6]
        mx = max(abs(d) for d in diff); first_full = fr[[abs(d) for d in diff].index(mx)]
        out.append('  %-20s %s added: first>0 F%s, full F%d (word F%d, %+d), last>0 F%s, max +%.3f | before@P %.3f after@P %.3f' % (n, k, nz[0] if nz else '-', first_full, P, first_full-P, nz[-1] if nz else '-', mx, bv[10], av[10]))
        if first_full != P: ok = False
out.append('  alpha/scale/location/rotation untouched on all 8 objects (no blink, no size change): %s' % ok)
out.append('  all_curves_signature(skip=8 targets) before %s after %s identical=%s' % (sig0[:16], sig1[:16], sig0 == sig1))
print('\n'.join(out))
open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W25/verify_code.txt', 'w').write('\n'.join(out) + '\n')
