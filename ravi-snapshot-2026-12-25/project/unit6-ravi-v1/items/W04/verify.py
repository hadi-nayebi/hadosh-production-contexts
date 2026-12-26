import sys, json, bpy, math
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
D = '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04/'
NAMES = ['ID houseboat', 'ID houseboat • leader', 'ID cutter', 'ID cutter • leader']
sc = bpy.context.scene; cam = sc.camera
def px(p):
    c = w2c(sc, cam, p); return Vector((c.x * 1280, (1 - c.y) * 720))
def state(f):
    sc.frame_set(f); out = {}
    for n in NAMES:
        o = bpy.data.objects[n]; out[n] = dict(loc=Vector(o.location), q=Quaternion(o.rotation_quaternion), s=o.scale.copy(), a=o.color[3], rgb=tuple(o.color[:3]))
    return out
sig0 = L.all_curves_signature(skip=NAMES)
before = {f: state(f) for f in range(40, 450)}
sys.argv.append('--nosave')
exec(open(D + 'apply.py').read())
sig1 = L.all_curves_signature(skip=NAMES)
after = {f: state(f) for f in range(40, 450)}
lines = []; ok = True
lines.append('signature other objects identical: %s' % (sig0 == sig1)); ok &= sig0 == sig1
for lab, led, P, fv, word in (('ID houseboat', 'ID houseboat • leader', 62, 50, 'houseboat F62'), ('ID cutter', 'ID cutter • leader', 81, 68, 'cutter F81')):
    full = before[P + 40][lab]['s'][0]; fa = before[P + 40][led]['a']
    lines.append('\n== %s (word %s)  full scale %.6g  leader full alpha %.3f' % (lab, word, full, fa))
    lines.append('frame | old k  old a | new k   new a  | leader a  leader len | label y px (screen) | attach gap px (screen: tip vs label centre + k*rest offset)')
    prev = None; land = None; maxk = 0; blink = False
    for f in range(fv - 2, P + 22):
        b, a = before[f], after[f]
        kb = b[lab]['s'][0] / full; ka = a[lab]['s'][0] / full; maxk = max(maxk, ka)
        if land is None and abs(ka - 1) < 1e-6: land = f
        if prev is not None and prev > 0.02 and ka < prev - 1e-9: blink = True
        prev = ka
        y = px(a[lab]['loc']).y
        # attach check: leader tip vs label attach point (full attach scaled by k)
        d = a[led]; tip = d['loc'] + d['q'] @ Vector((0, 0, d['s'][2]))
        D0 = after[P + 30][led]; tipF = D0['loc'] + D0['q'] @ Vector((0, 0, D0['s'][2]))
        att = after[P + 30][lab]['loc']; rel = px(tipF) - px(att)  # tip vs label centre on screen at full size
        gap = (px(tip) - (px(a[lab]['loc']) + rel * ka)).length if ka > 1e-6 else float('nan')
        lines.append('%4d | %.3f %.3f | %.4f %.3f | %.3f %.5f | %.1f | %.2f' % (f, kb, b[lab]['a'], ka, a[lab]['a'], a[led]['a'], d['s'][2], y, gap))
    yP = px(after[P][lab]['loc']).y
    hop = max(yP - px(after[f][lab]['loc']).y for f in range(P, P + 20))
    lines.append('landing (first frame at exactly 100%%) F%s vs word F%d -> %+d' % (land, P, land - P)); ok &= land == P
    lines.append('max scale/full = %.6f (never above 1: %s); blink (drop after visible): %s' % (maxk, maxk <= 1 + 1e-9, blink)); ok &= maxk <= 1 + 1e-9 and not blink
    lines.append('first hop peak on screen: %.1f px (kit U1_HOP_PX 22.9)' % hop)
    # exit and later untouched
    diff = max(max(abs(before[f][n]['s'][i] - after[f][n]['s'][i]) for i in range(3)) + abs(before[f][n]['a'] - after[f][n]['a']) + (before[f][n]['loc'] - after[f][n]['loc']).length for f in range(P + 20, 450) for n in (lab, led))
    lines.append('max change F%d-449 (incl. exit 388-436): %.3g' % (P + 20, diff)); ok &= diff < 1e-6
    pre = max(after[f][lab]['s'][0] + after[f][led]['s'][2] + after[f][lab]['a'] + after[f][led]['a'] for f in range(40, fv))
    lines.append('before F%d hidden: %s' % (fv, pre < 1e-6))
lines.insert(0, 'OVERALL: %s' % ('PASS' if ok else 'FAIL'))
open(D + 'verify_curves.txt', 'w').write('\n'.join(lines))
print('\n'.join(lines))
bpy.ops.wm.save_mainfile()
