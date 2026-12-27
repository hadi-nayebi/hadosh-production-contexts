"""U1-SIGN-KEEP  (request H120/H121, redo_of INV-U1:A061)

Hadi's rule (Dec 22, 2026): the LANGUAGE MODELS sign appears in Unit 1 and never
disappears. FIX1 shrinks its root empty 'B007 | On the back bench' to ~0 at
f1123-1136 (second scale burst). This fix deletes only the shrink keys, so the
sign holds the scale it lands with (1.0) from the end of its grow to the last
frame (1356) and into Unit 2, whose plate carries the sign at rest.

Method (cited):
  * Blender 4.3 manual, Graph Editor > Editing > Delete Keyframes; F-Curve
    extrapolation 'Constant' holds the last key's value past it
    (docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/properties.html).
  * kit/WORKSHOP_SET.md: the sign is never hidden or shrunk.
  Python: FCurve.keyframe_points.remove(), FCurve.evaluate()
  (docs.blender.org/api/4.3/bpy.types.FCurveKeyframePoints.html).

Data evidence (unit1-inventory/inv_method/dump-FIX1.json):
  * Only 'B007 | On the back bench' animates the sign subtree (panel, body,
    inset, brass pins, keyline, LANGUAGE MODELS text: no anim, no data anim;
    their 4 'Sign |' materials: no anim).
  * scale X/Y/Z: 5 keys, span 985-1136, value changes only in 985-999 (grow)
    and 1123-1136 (shrink); vmax 1.0.

Interface: apply() runs inside the ONE Unit 1 apply session (bpy available),
on the in-memory FIX2 scene. It asserts before and after and returns a proof
dict. Never saves; the session runner saves Atelier-Ravi-FIX2.blend.
Re-render range after apply: sign box, f1123-1356.
"""

NAME = 'B007 | On the back bench'
GROW_END = 999        # last frame of the grow interval (dump)
SHRINK = (1123, 1136)  # the burst to remove (dump)
LAST = 1356           # Unit 1 last frame
RERENDER = (1123, 1356)


def plan_removals(keys, peak_tol=1e-3):
    """keys: list of (frame, value). Return the indices of shrink keys to delete.

    A shrink key is any key after GROW_END whose value is below the landed
    value (the value of the last key at or before SHRINK[0]). Pure function,
    unit-tested without Blender."""
    landed = None
    for f, v in keys:
        if f <= SHRINK[0] + 1e-6:
            landed = v
    assert landed is not None and abs(landed - 1.0) < peak_tol, ('landed scale not 1', landed)
    out = [i for i, (f, v) in enumerate(keys) if f > GROW_END and v < landed - peak_tol]
    assert out, 'no shrink keys found'
    for i in out:
        f = keys[i][0]
        assert SHRINK[0] - 1e-6 <= f <= SHRINK[1] + 1e-6, ('shrink key outside f1123-1136', f)
    # nothing after the shrink must survive that would change the value again
    assert all(i in out for i, (f, v) in enumerate(keys) if f > SHRINK[0] + 1e-6)
    return out, landed


def apply():
    import bpy
    sc = bpy.context.scene
    assert (sc.frame_start, sc.frame_end) == (1, LAST), (sc.frame_start, sc.frame_end)
    o = bpy.data.objects[NAME]
    act = o.animation_data.action
    fcs = [act.fcurves.find('scale', index=i) for i in range(3)]
    assert all(fcs)
    before = [[fc.evaluate(f) for f in range(1, LAST + 1)] for fc in fcs]
    removed = []
    for fc in fcs:
        assert fc.extrapolation == 'CONSTANT', fc.extrapolation
        assert not fc.modifiers, 'scale curve has modifiers'
        keys = [(k.co.x, k.co.y) for k in fc.keyframe_points]
        idx, landed = plan_removals(keys)
        for i in sorted(idx, reverse=True):
            fc.keyframe_points.remove(fc.keyframe_points[i])
        fc.update()
        removed.append([keys[i] for i in idx])
    worst_pre = worst_hold = 0.0
    for fc, b in zip(fcs, before):
        for f in range(1, LAST + 1):
            v = fc.evaluate(f)
            if f < SHRINK[0]:
                worst_pre = max(worst_pre, abs(v - b[f - 1]))
            else:
                worst_hold = max(worst_hold, abs(v - 1.0))
    assert worst_pre < 1e-9, ('frames before 1123 changed', worst_pre)
    assert worst_hold < 1e-6, ('sign not held at scale 1', worst_hold)
    # evaluated check: world scale of the lettering on the last frame
    sc.frame_set(LAST)
    txt = bpy.data.objects['B007 | LANGUAGE MODELS']
    ws = txt.matrix_world.to_scale()
    sc.frame_set(SHRINK[0] - 1)
    ws_ref = txt.matrix_world.to_scale()
    assert (ws - ws_ref).length < 1e-6, ('lettering world scale differs from f1122', ws, ws_ref)
    return dict(job='U1-SIGN-KEEP', removed=removed, worst_change_before_1123=worst_pre,
                worst_hold_error=worst_hold, rerender=RERENDER)


def bez_eval(keys, f):
    """Evaluate a BEZIER F-curve from extracted keys [x,y,ipo,hlx,hly,hrx,hry,..]
    (constant extrapolation). Pure Python; ipo 2 = BEZIER only."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f <= b[0]:
            assert a[2] == 2, 'non-bezier segment'
            P = [(a[0], a[1]), (a[5], a[6]), (b[3], b[4]), (b[0], b[1])]
            lo, hi = 0.0, 1.0
            for _ in range(60):
                t = (lo + hi) / 2
                x = sum(c * p[0] for c, p in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), P))
                lo, hi = (t, hi) if x < f else (lo, t)
            t = (lo + hi) / 2
            return sum(c * p[1] for c, p in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), P))


def data_proof(keys_json, out_json):
    """Apply the removal to keys extracted from FIX1 (extract_keys.py, no Blender)
    and evaluate every frame before/after."""
    import json
    d = json.load(open(keys_json))
    curves = [c for c in d['actions'][NAME + 'Action'] if c['path'] == 'scale']
    assert len(curves) == 3
    res = {}
    for c in curves:
        assert c['extend'] == 0, 'extrapolation not constant'
        keys = c['keys']
        idx, landed = plan_removals([(k[0], k[1]) for k in keys])
        after = [k for i, k in enumerate(keys) if i not in idx]
        # after removal the new last key's handles are recomputed flat by Blender
        # (auto-clamped end key); they are already flat here (hly == hry == y).
        assert after[-1][4] == after[-1][1] == after[-1][6]
        pre = max(abs(bez_eval(after, f) - bez_eval(keys, f)) for f in range(1, SHRINK[0]))
        hold = max(abs(bez_eval(after, f) - 1.0) for f in range(GROW_END, LAST + 1))
        old_min = min(bez_eval(keys, f) for f in range(SHRINK[0], LAST + 1))
        res[c['index']] = dict(removed=[keys[i][:2] for i in idx], kept=[k[:2] for k in after],
                               worst_change_before_1123=pre, worst_hold_error_999_1356=hold,
                               old_min_scale_1123_1356=old_min)
        assert pre < 1e-12 and hold < 1e-12
    out = dict(job='U1-SIGN-KEEP', source=d.get('source'), curves=res,
               verdict='PASS: sign held at scale 1.0 f999-1356, frames 1-1122 unchanged',
               rerender=RERENDER)
    json.dump(out, open(out_json, 'w'), indent=1)
    return out


if __name__ == '__main__':
    import os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    kj = os.path.join(here, 'keys-FIX1.json')
    if os.path.exists(kj):
        r = data_proof(kj, os.path.join(here, 'proof', 'u1-sign-keep-proof.json'))
        print('U1-SIGN-KEEP DATA PROOF', r['verdict'], {k: v['old_min_scale_1123_1356'] for k, v in r['curves'].items()})
    # pure-Python self-test of the removal logic (no Blender)
    # FIX1 shape from the dump: grow 985->999, hold, shrink 1123->1136
    k = [(985, 1e-4), (992, 0.97), (999, 1.0), (1123, 1.0), (1136, 1e-4)]
    idx, landed = plan_removals(k)
    assert idx == [4] and landed == 1.0, idx
    k2 = [(985, 1e-4), (999, 1.0), (1123, 1.0), (1130, 0.5), (1136, 1e-4)]
    assert plan_removals(k2)[0] == [3, 4]
    for bad in ([(985, 1e-4), (999, 1.0)],                     # no shrink
                [(985, 1e-4), (999, 1.0), (1200, 1e-4)],       # shrink elsewhere
                [(985, 1e-4), (999, 0.5), (1136, 1e-4)]):      # never landed at 1
        try:
            plan_removals(bad)
        except AssertionError:
            continue
        raise SystemExit('FAIL: accepted ' + repr(bad))
    print('U1-SIGN-KEEP SELFTEST PASS')
