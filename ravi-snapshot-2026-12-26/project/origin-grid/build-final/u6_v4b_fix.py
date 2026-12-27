"""Unit 6 v4 -> v4b. Review unit6-ravi-v2/review-v4/REVIEW.md, two FAILs:
 F1 axes pop off at f671: bake_u6.py's axis-fade stretch rewrote key values IN PLACE while evaluating the
    same curve, so each key read already-rewritten neighbours and the fade collapsed to full brightness.
    Fix: recompute every stretched alpha key from the ORIGINAL v3b curve (appended from v3b), exactly the
    intended mapping: key k in (565, LEAVE]: alpha(k) = orig(565 + (k-565)*(end-565)/(LEAVE-565)).
 F2 5->6 join: houseboat/cutter heads enter Unit 6 at factor 0.618081 while Unit 5 v5 ends at 0.449263.
    Fix: factor eases (smoothstep) from 0.449263 at f1 to the kit factor at f30; tip never moves.
  blender -b Direction-06-Ravi-v4.blend -P u6_v4b_fix.py -- <out.blend> <log.json>
"""
import bpy, sys, json, hashlib
from mathutils import Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
OUT, LOGP = a[0], a[1]
V3B = '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend'
KF = json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/flicker/kitfix/factors-v3-kit.json'))
BAKE = json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4-bake-log.json'))
LEAVE = BAKE['spec']['leave']; U5_END = 0.449263; E0, E1 = 1, 30
log = {'leave': LEAVE}

def sig(skip=()):
    rows = []
    for act in bpy.data.actions:
        if act.name.startswith('Origin grid') or act.name in skip: continue
        for fc in act.fcurves:
            rows.append('%s|%s|%d|%s' % (act.name, fc.data_path, fc.array_index, ','.join('%.3f' % k.co.x for k in fc.keyframe_points)))
    rows.sort(); return hashlib.sha256('\n'.join(rows).encode()).hexdigest(), len(rows)
sig0 = sig()
HEADACTS = [bpy.data.objects[h].animation_data.action.name for h in ('Head | houseboat', 'Head | cutter')]
sig0s = sig(skip=HEADACTS)

# ---------------- F1 axes
names = [n for n, _ in BAKE['axis_fades_stretched']]
cur_act = {n: bpy.data.objects[n].animation_data.action for n in names}
want = sorted({cur_act[n].name for n in names})
with bpy.data.libraries.load(V3B, link=False) as (src, dst):
    req = [x for x in src.actions if x in want]
    dst.actions = list(req)
assert len(req) == len(want)
orig = dict(zip(req, dst.actions))
log['appended'] = len(dst.actions)
fixed = []
for n in names:
    act = cur_act[n]; o_act = orig[act.name]
    assert o_act is not act
    fc = next(c for c in act.fcurves if c.data_path == 'color' and c.array_index == 3)
    oc = next(c for c in o_act.fcurves if c.data_path == 'color' and c.array_index == 3)
    assert [round(k.co.x, 3) for k in fc.keyframe_points] == [round(k.co.x, 3) for k in oc.keyframe_points], n
    end = next(p.co[0] for p in oc.keyframe_points if p.co[0] > 565 and p.co[1] <= .001)
    for kp in fc.keyframe_points:
        x = kp.co.x
        v = oc.evaluate(565 + (x - 565) * (end - 565) / (LEAVE - 565)) if 565 < x <= LEAVE else oc.evaluate(x)
        d = v - kp.co.y; kp.co.y = v; kp.handle_left.y += d; kp.handle_right.y += d
    fc.update()
    prof = [round(fc.evaluate(f), 3) for f in (560, 570, 580, 590, 594, 600, 671)]
    fixed.append((n, end, prof))
for act in dst.actions: bpy.data.actions.remove(act)
log['axes'] = fixed
bad = [r for r in fixed if r[2][4] > .001 or r[2][6] > .001]
print('AXES fixed', len(fixed), 'sample', fixed[0], 'bad', bad)

# ---------------- F2 heads
heads = {}
for h in ('Head | houseboat', 'Head | cutter'):
    o = bpy.data.objects[h]; act = o.animation_data.action
    fcs = {(c.data_path, c.array_index): c for c in act.fcurves}
    ev = lambda p, n, d, f: [fcs[(p, i)].evaluate(f) if (p, i) in fcs else d[i] for i in range(n)]
    new = {}
    for f in range(E0, E1 + 1):
        s = ev('scale', 3, list(o.scale), f); L = Vector(ev('location', 3, list(o.location), f))
        q = Quaternion(ev('rotation_quaternion', 4, list(o.rotation_quaternion), f)).normalized()
        ray = q @ Vector((0, 0, 1)); tip = L + ray * s[2]
        kf = KF[h][str(f)]
        t = (f - E0) / (E1 - E0); t = t * t * (3 - 2 * t)
        target = U5_END + (kf - U5_END) * t
        r = target / kf
        ns = [s[i] * r for i in range(3)]
        new[f] = (ns, tip - ray * ns[2], target)
    inserted = 0
    for path, idx in [('scale', i) for i in range(3)] + [('location', i) for i in range(3)]:
        fc = fcs.get((path, idx))
        vals = {f: (new[f][0] if path == 'scale' else new[f][1])[idx] for f in new}
        if fc is None:
            if max(vals.values()) - min(vals.values()) < 1e-12: continue
            raise SystemExit('missing channel %s %s[%d]' % (h, path, idx))
        have = {int(round(k.co.x)): k for k in fc.keyframe_points if abs(k.co.x - round(k.co.x)) < 1e-6}
        for f, v in vals.items():
            if f in have:
                k = have[f]; d = v - k.co.y; k.co.y = v; k.handle_left.y += d; k.handle_right.y += d
            else:
                fc.keyframe_points.insert(f, v, options={'FAST'}).interpolation = 'LINEAR'; inserted += 1
        fc.update()
    heads[h] = dict(inserted_keys=inserted, factor=[round(new[f][2], 6) for f in (1, 2, 10, 20, 29, 30)],
                    max_step=round(max(new[f + 1][2] / new[f][2] - 1 for f in range(E0, E1)), 5),
                    f31_kit=KF[h]['31'])
log['heads'] = heads
print('HEADS', json.dumps(heads))
sig1 = sig()
ins = sum(v['inserted_keys'] for v in heads.values())
log['key_times_identical'] = sig0 == sig1; log['sig'] = [sig0, sig1]
sig1s = sig(skip=HEADACTS)
log['key_times_identical_except_two_heads'] = sig0s == sig1s
ok = not bad and sig0s == sig1s and (sig0 == sig1 or ins > 0) and all(v['max_step'] < .06 for v in heads.values())
log['ok'] = ok
if ok:
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, copy=True)
json.dump(log, open(LOGP, 'w'), indent=1, default=str)
print('U6 V4B', 'OK saved' if ok else 'FAIL not saved')
if not ok: sys.exit(3)
