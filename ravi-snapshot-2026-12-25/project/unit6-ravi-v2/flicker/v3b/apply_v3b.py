# blender -b <v3 blend> -P v3b/apply_v3b.py -- <out v3b blend> <log.json>
# v3b: same method as apply_v3.py, factors = kit rule (kitfix/factors-v3-kit.json), applied on the v3 scene.
# Rewrites ONLY head location/scale key VALUES: scale = unshrunk (replay, proven exact) x stable factor,
# location = tip - ray x new length (tip never moves). Key times untouched; signature proved before/after.
import bpy, sys, os, json, hashlib
from mathutils import Quaternion, Vector
D = '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/flicker/'
a = sys.argv[sys.argv.index('--') + 1:]
out, logp = a[0], a[1]
N = json.load(open(D + 'heads-nosep.json'))['heads']
K3 = json.load(open(D + 'kitfix/factors-v3-kit.json'))
K2 = json.load(open(D + 'factors-v3.json'))  # heads shrunk in v3 (all re-valued from unshrunk x kit factor)

def signature():
    rows = []
    for act in bpy.data.actions:
        for fc in act.fcurves:
            rows.append('%s|%s|%d|%s' % (act.name, fc.data_path, fc.array_index,
                                         ','.join('%.3f' % kp.co.x for kp in fc.keyframe_points)))
    for ng in list(bpy.data.node_groups) + [m.node_tree for m in bpy.data.materials if m.node_tree]:
        ad = ng.animation_data
        if ad and ad.action:
            pass  # covered by bpy.data.actions
    rows.sort()
    return hashlib.sha256('\n'.join(rows).encode()).hexdigest(), len(rows), sum(r.count(',') + 1 for r in rows)

sig0 = signature()
targets = sorted(set(K3) | {h for h, d in K2.items() if any(v < 0.999 for v in d.values())})
log = {'sig_before': sig0, 'heads': {}}
for h in targets:
    o = bpy.data.objects[h]
    act = o.animation_data.action
    fcs = {(fc.data_path, fc.array_index): fc for fc in act.fcurves}
    Q = {i: fcs.get(('rotation_quaternion', i)) for i in range(4)}
    rows = N[h]['rows']
    k3 = K3.get(h, {})
    changed = 0
    missing = []
    # current tip per frame from v2 values (before any edit)
    def ev(path, n, default, f):
        return [fcs[(path, i)].evaluate(f) if (path, i) in fcs else default[i] for i in range(n)]
    frames = sorted(int(f) for f in rows)
    new = {}
    for f in frames:
        s = ev('scale', 3, list(o.scale), f)
        L = Vector(ev('location', 3, list(o.location), f))
        q = Quaternion(ev('rotation_quaternion', 4, list(o.rotation_quaternion), f)).normalized()
        ray = q @ Vector((0, 0, 1))
        tip = L + ray * s[2]
        k = k3.get(str(f), 1.0)
        ns = [rows[str(f)]['s'][i] * k for i in range(3)]
        new[f] = (ns, tip - ray * ns[2])
    for path, idx in [('scale', i) for i in range(3)] + [('location', i) for i in range(3)]:
        fc = fcs.get((path, idx))
        if fc is None:
            vals = {round((new[f][0] if path == 'scale' else new[f][1])[idx], 9) for f in frames}
            if len(vals) > 1:
                missing.append('%s[%d]' % (path, idx))
            continue
        for kp in fc.keyframe_points:
            f = kp.co.x
            if abs(f - round(f)) > 1e-6 or int(round(f)) not in new:
                continue
            v = (new[int(round(f))][0] if path == 'scale' else new[int(round(f))][1])[idx]
            d = v - kp.co.y
            kp.co.y = v
            kp.handle_left.y += d
            kp.handle_right.y += d
            changed += 1
        fc.update()
    o['arrow_overlap_rule'] = 'kit stable_overlap_factors (v3b, Dec 23 2026)'
    log['heads'][h] = {'keys_revalued': changed, 'channels_needing_new_keys': missing}
    assert not missing, (h, missing)
sig1 = signature()
log['sig_after'] = sig1
log['key_times_identical'] = sig0 == sig1
assert sig0 == sig1
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
json.dump(log, open(logp, 'w'), indent=1)
print('APPLIED v3b', len(targets), 'heads; key times identical', sig0 == sig1)
