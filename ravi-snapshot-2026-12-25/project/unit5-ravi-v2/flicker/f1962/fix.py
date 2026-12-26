# f1962 glitch fix (Unit 5 v4). Cause: the arc->shaft hand-off. The curved Arc/Common-run objects switch OFF and the
# straight Shaft objects switch ON between two frames. The C2b straightening time-warp re-sampled every per-frame key
# as old(w(g)) with LINEAR interpolation at a fractional source time, so on f1962 every one of them got an in-between
# value across that switch (arcs at ~61% length/alpha, shafts at ~39% length): the whole star collapses for one frame.
# Fix: snap f1962 to one side of the switch (no blending across a discrete swap): objects switching OFF hold their
# f1961 state, objects switching ON stay at their f1961 value (off). Curves count as switching when one side is <=2% of the other. Only existing
# key VALUES at f1962 change; key times identical (signature proven). Also scans the whole unit for the same pattern.
import bpy, sys, json, hashlib
a = sys.argv[sys.argv.index('--') + 1:]; blend_out, logp = a[0], a[1]
F = 1962
def sig():
    rows = sorted('%s|%s|%d|%s' % (ac.name, fc.data_path, fc.array_index, ','.join('%.3f' % k.co.x for k in fc.keyframe_points))
                  for ac in bpy.data.actions for fc in ac.fcurves)
    return hashlib.sha256('\n'.join(rows).encode()).hexdigest(), len(rows)
users = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action: users.setdefault(ad.action.name, []).append(o.name)
s0 = sig()
# 1) whole-unit scan: one-frame in-between values across an on/off switch (value 0 on one side)
scan = {}
for ac in bpy.data.actions:
    for fc in ac.fcurves:
        if fc.data_path not in ('scale', 'color'): continue
        kp = {int(round(k.co.x)): k.co.y for k in fc.keyframe_points}
        for f, v in kp.items():
            p, n = kp.get(f - 1), kp.get(f + 1)
            if p is None or n is None: continue
            lo, hi = sorted((p, n))
            if (abs(lo) < 1e-9) and hi > 1e-3 and 0.05 * hi < v < 0.95 * hi and abs(kp.get(f - 2, p) - p) < 0.1 * hi and abs(kp.get(f + 2, n) - n) < 0.1 * hi:
                scan[f] = scan.get(f, 0) + 1
scan = {f: c for f, c in sorted(scan.items()) if c >= 10}
# 2) fix f1962
changed = []
for ac in bpy.data.actions:
    objs = users.get(ac.name, [])
    if not objs or not objs[0].startswith(('Arc |', 'Shaft |', 'Common run')): continue
    for fc in ac.fcurves:
        kp = {int(round(k.co.x)): k for k in fc.keyframe_points}
        if F not in kp or F - 1 not in kp or F + 1 not in kp: continue
        v0, v1, v2, v3 = (kp[F - 2].co.y if F - 2 in kp else kp[F - 1].co.y), kp[F - 1].co.y, kp[F].co.y, kp[F + 1].co.y
        if fc.data_path not in ('scale', 'color'): continue
        off, on = abs(v3) <= 0.02 * abs(v1) and abs(v1) > 0, abs(v1) <= 0.02 * abs(v3) and abs(v3) > 0
        if not (off or on): continue                 # only curves that switch across 1962->1963
        if on:
            new = v1                              # switching ON at 1963: stay off on 1962
        else:
            new = v1                              # switching OFF at 1963: hold the f1961 state on 1962
        if abs(new - v2) > 1e-9:
            d = new - v2; k = kp[F]; k.co.y = new; k.handle_left.y += d; k.handle_right.y += d
            changed.append([objs[0], fc.data_path, fc.array_index, round(v2, 6), round(new, 6)])
        fc.update()
s1 = sig(); assert s0 == s1
bpy.ops.wm.save_as_mainfile(filepath=blend_out, compress=False)
by = {}
for c in changed: by[c[1]] = by.get(c[1], 0) + 1
json.dump(dict(sig_before=s0, sig_after=s1, key_times_identical=s0 == s1, changed=len(changed), by_path=by,
               sample=changed[:6] + [c for c in changed if c[0].startswith(('Shaft', 'Common'))][:6],
               scan_frames_with_switch_blend=scan), open(logp, 'w'), indent=1)
print('FIXED', len(changed), by, 'scan', scan)
