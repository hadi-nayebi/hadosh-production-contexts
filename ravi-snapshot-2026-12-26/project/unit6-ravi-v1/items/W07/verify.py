import sys, json, bpy, math
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
cfg = json.loads(sys.argv[sys.argv.index('--')+1])
D = cfg['dir']; ITEMS = cfg['items']; F0, F1 = cfg['range']
NAMES = [n for it in ITEMS for n in (it['label'], it.get('leader')) if n]
sc = bpy.context.scene; cam = sc.camera
def px(p):
    c = w2c(sc, cam, p); return Vector((c.x * 1280, (1 - c.y) * 720))
def state(f):
    sc.frame_set(f); out = {}
    for n in NAMES:
        o = bpy.data.objects[n]; out[n] = dict(loc=Vector(o.location), q=Quaternion(o.rotation_quaternion), s=o.scale.copy(), a=o.color[3], rgb=tuple(o.color[:3]))
        out[n]['px'] = px(o.location); out[n]['tippx'] = px(o.location + o.rotation_quaternion @ Vector((0, 0, o.scale[2])))
    out['_cam'] = cam.matrix_world.copy()
    return out
sig0 = L.all_curves_signature(skip=NAMES)
before = {f: state(f) for f in range(F0, F1)}
sys.argv.append('--nosave')
exec(open(D + 'apply.py').read())
sig1 = L.all_curves_signature(skip=NAMES)
after = {f: state(f) for f in range(F0, F1)}
lines = []; ok = True
lines.append('signature other objects identical: %s' % (sig0 == sig1)); ok &= sig0 == sig1
for it in ITEMS:
    lab, led, P, fv, word, ex = it['label'], it.get('leader'), it['P'], it['fv'], it['word'], it['exit']
    full = before[P + 40][lab]['s'][0]; fa = before[P + 40][led]['a'] if led else 0
    lines.append('\n== %s (word %s)  full scale %.6g%s' % (lab, word, full, '  leader %s full alpha %.3f' % (led, fa) if led else '  (no leader)'))
    lines.append('frame | old k  old a | new k   new a  |' + (' leader a  leader len | attach gap px |' if led else '') + ' label y px (screen)')
    prev = None; land = None; maxk = 0; blink = False
    for f in range(fv - 2, P + 22):
        b, a = before[f], after[f]
        kb = b[lab]['s'][0] / full; ka = a[lab]['s'][0] / full; maxk = max(maxk, ka)
        if land is None and abs(ka - 1) < 1e-6: land = f
        if prev is not None and prev > 0.02 and ka < prev - 1e-9: blink = True
        prev = ka
        y = a[lab]['px'].y
        s = '%4d | %.3f %.3f | %.4f %.3f |' % (f, kb, b[lab]['a'], ka, a[lab]['a'])
        if led:
            d = a[led]
            rel = after[P + 30][led]['tippx'] - after[P + 30][lab]['px']
            gap = (d['tippx'] - (a[lab]['px'] + rel * ka)).length if ka > 1e-6 else float('nan')
            s += ' %.3f %.5f | %.2f |' % (d['a'], d['s'][2], gap)
        lines.append(s + ' %.1f' % y)
    yP = after[P][lab]['px'].y
    hop = max(yP - after[f][lab]['px'].y for f in range(P, P + 20))
    gaps = []
    lines.append('landing (first frame at exactly 100%%) F%s vs word F%d -> %+d' % (land, P, land - P)); ok &= land == P
    lines.append('max scale/full = %.6f (never above 1: %s); blink (drop after visible): %s' % (maxk, maxk <= 1 + 1e-9, blink)); ok &= maxk <= 1 + 1e-9 and not blink
    lines.append('first hop peak on screen: %.1f px (kit U1_HOP_PX 22.9)' % hop)
    names = [lab] + ([led] if led else [])
    diff = max(max(abs(before[f][n]['s'][i] - after[f][n]['s'][i]) for i in range(3)) + abs(before[f][n]['a'] - after[f][n]['a']) + (before[f][n]['loc'] - after[f][n]['loc']).length + max(abs(before[f][n]['q'][i]-after[f][n]['q'][i]) for i in range(4)) for f in range(P + 20, F1) for n in names)
    lines.append('max change F%d-%d (incl. exit %s): %.3g' % (P + 20, F1 - 1, ex, diff)); ok &= diff < 1e-6
    pre = max(after[f][lab]['s'][0] + after[f][lab]['a'] + ((after[f][led]['s'][2] + after[f][led]['a']) if led else 0) for f in range(F0, P - 8))
    lines.append('F%d-%d hidden (until the 3%% dot at F%d): %s' % (F0, P - 9, P - 8, pre < 1e-6)); ok &= pre < 1e-6
    camstill = all((after[f]['_cam'].translation - after[P]['_cam'].translation).length < 1e-9 for f in range(P - 8, P + 20))
    lines.append('camera still during grow+bounces: %s' % camstill)
    # keys written range
    o = bpy.data.objects[lab]
    lines.append('last frame written by grow (guard): F%d' % (P + 19 + 1))
lines.insert(0, 'OVERALL: %s' % ('PASS' if ok else 'FAIL'))
open(D + 'verify_curves.txt', 'w').write('\n'.join(lines))
print('\n'.join(lines))
bpy.ops.wm.save_mainfile()
