"""Unit 3 v4 -> v5 (Dec 23 2026): item 19 pulse moved 9 frames earlier onto "both" (2890-2899), peak +15%.
blender -b -t 1 Picture-03-Ravi-v4.blend -P edit_v5.py -- <v3dump.json> <out.blend> <log.json>
Existing key times never move: frames 2898-2911 restored to v3 values; pulse profile re-applied to
keys 2889-2902. No keys existed at 2889-2892 (first dense key is 2893, LINEAR from a distant prior
key), so those 4 rise keys per channel are inserted at the profile values; without them the peak
at 2893 would ramp in from far before "both" (evaluated 1.448 already at 2886)."""
import bpy, sys, json
A = sys.argv[sys.argv.index('--')+1:]
V3 = json.load(open(A[0])); OUT, LOGF = A[1], A[2]
def signature():
    rows = []
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.shape_keys, bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
        for o in coll:
            owners = [(o.name, o.animation_data)]
            nt = getattr(o, 'node_tree', None)
            if nt: owners.append((o.name + ':nt', nt.animation_data))
            for nm, ad in owners:
                if ad and ad.action:
                    for c in ad.action.fcurves:
                        rows.append('%s|%s|%d|%s' % (nm, c.data_path, c.array_index, ','.join('%.3f' % k.co.x for k in c.keyframe_points)))
    return sorted(rows)
SIG0 = signature()
PEAK = tuple(x*1.15 for x in (1.287, 0.286, 0.015))
SH = 9
OLD = {2898: 0.0, 2899: 0.15, 2900: 0.5, 2901: 0.85, 2902: 1.0, 2903: 1.0, 2904: 1.0,
       2905: 0.93, 2906: 0.77, 2907: 0.55, 2908: 0.33, 2909: 0.15, 2910: 0.05, 2911: 0.0}
NEW = {f - SH: t for f, t in OLD.items()}          # 2889..2902, peak 2893-2895
LOG = dict(peak=PEAK, new_profile=NEW, mats={})
for mn in ('Map | canoe | head honey W4b', 'Map | hovercraft | head honey W4b'):
    act = bpy.data.materials[mn].node_tree.animation_data.action
    cs = [None]*3
    for c in act.fcurves:
        if c.data_path == 'nodes["Bounce"].inputs[0].default_value' and c.array_index < 3: cs[c.array_index] = c
    info = dict(restored=0, pulsed=0, missing=[], inserted=[])
    for i, c in enumerate(cs):
        v3 = {int(f): r for f, r in V3['%s|%d' % (mn, i)].items()}
        have = {int(round(k.co.x)): k for k in c.keyframe_points}
        base = v3[2893][0][1]  # v3 baseline; constant before 2893
        # Existing keys first, inserts last: inserting reallocates keyframe_points and
        # invalidates previously obtained point references (2893+ edits were lost that way).
        for f in sorted(set(OLD) | set(NEW), key=lambda f: (f < 2893, f)):
            if f not in have or f not in v3:
                if f in NEW and f < 2893:
                    v = base + NEW[f]*(PEAK[i] - base)
                    k = c.keyframe_points.insert(f, v)
                    k.interpolation = 'LINEAR'
                    k.handle_left.y = v; k.handle_right.y = v
                    info['inserted'].append((i, f)); info['pulsed'] += 1
                else:
                    info['missing'].append((i, f))
                continue
            k = have[f]; co, hl, hr = v3[f]
            k.co.y = co[1]; k.handle_left.y = hl[1]; k.handle_right.y = hr[1]; info['restored'] += 1
            if f in NEW:
                v = co[1] + NEW[f]*(PEAK[i] - co[1]); d = v - co[1]
                k.co.y = v; k.handle_left.y += d; k.handle_right.y += d; info['pulsed'] += 1
        c.update()
    info['curve'] = {f: [round(cs[i].evaluate(f), 3) for i in range(3)] for f in range(2886, 2914)}
    LOG['mats'][mn] = info
SIG1 = signature()
LOG['n_curves'] = len(SIG0); LOG['n_keys'] = sum(r.count(',')+1 for r in SIG0)
LOG['times_identical'] = SIG0 == SIG1
LOG['sig_changed_rows'] = sorted(set(SIG0) ^ set(SIG1))
json.dump(LOG, open(LOGF, 'w'), indent=1)
print('IDENT', SIG0 == SIG1, 'curves', len(SIG0))
for mn, info in LOG['mats'].items(): print(mn, info['restored'], info['pulsed'], info['missing'])
# Only change allowed: the 6 Bounce curves gain rise keys 2889-2892 (24 keys total).
assert not any(i['missing'] for i in LOG['mats'].values())
assert sum(len(i['inserted']) for i in LOG['mats'].values()) == 24
assert len(LOG['sig_changed_rows']) == 12  # 6 old rows + 6 new rows, nothing else
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
print('SAVED', OUT)
