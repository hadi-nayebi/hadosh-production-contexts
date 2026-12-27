"""Unit 6 v1 shared edit helpers (run inside Blender). Every fix's apply.py imports this; nothing is copied.
Unit 5 animation is BAKED: one key per frame on location/rotation/scale/color (linear or constant). The CPU review
renderer (light/) reads only object transform, object colour RGBA (linear, alpha = opacity), custom props flat/bloom.
Shader nodes are ignored by it (do NOT add emission nodes - invisible)."""
import bpy

AMBER = (0.922, 0.521, 0.125)     # Unit 2 warm focus #F6BF63 in linear light; Unit 3 v2 W3 glow colour


def fcurves(obj):
    ad = obj.animation_data
    return list(ad.action.fcurves) if ad and ad.action else []


def bake(fc, frames, values, interp='LINEAR'):
    """Write one key per frame (replaces keys at those frames)."""
    for f, v in zip(frames, values):
        k = fc.keyframe_points.insert(f, v, options={'REPLACE', 'FAST'})
        k.interpolation = interp
    fc.update()


def shift_segment(obj, a, b, d):
    """Move the motion between frames a..b (inclusive, an entrance or accent) by d frames, on every channel.
    Frames uncovered by the move hold the value the segment had at its nearer end. Keys outside
    [min(a,a+d), max(b,b+d)] are untouched. Returns the rewritten frame range."""
    lo, hi = min(a, a + d), max(b, b + d)
    for fc in fcurves(obj):
        old = {f: fc.evaluate(f) for f in range(lo - 1, hi + 2)}
        ev = lambda f: old[f] if f in old else fc.evaluate(f)
        # remove keys strictly inside the rewritten range, then re-bake
        for k in sorted([k for k in fc.keyframe_points if lo <= k.co[0] <= hi], key=lambda k: -k.co[0]):
            fc.keyframe_points.remove(k, fast=True)
        vals = []
        for f in range(lo, hi + 1):
            src = f - d
            src = min(max(src, a), b)
            vals.append(old[src])
        interp = 'CONSTANT' if fc.data_path in ('scale',) and all(abs(vals[i] - vals[0]) < 1e-12 for i in range(len(vals))) else 'LINEAR'
        bake(fc, list(range(lo, hi + 1)), vals, 'LINEAR')
    return lo, hi


def glow_envelope(P):
    """Unit 2 warm-focus / Unit 3 v2 glow envelope: 0 at P-6, full at P, hold to P+6, 0 at P+14 (linear)."""
    env = {}
    for f in range(P - 6, P + 15):
        if f <= P: s = (f - (P - 6)) / 6
        elif f <= P + 6: s = 1.0
        else: s = 1 - (f - (P + 6)) / 8
        env[f] = max(0.0, min(1.0, s))
    return env


def add_glow(obj, P, peak):
    """color.rgb += peak * s(f) * AMBER over P-6..P+14, on top of whatever the colour already does there."""
    fcs = {fc.array_index: fc for fc in fcurves(obj) if fc.data_path == 'color'}
    assert set(fcs) >= {0, 1, 2}, obj.name + ' has no keyed colour'
    env = glow_envelope(P)
    for i in range(3):
        fc = fcs[i]
        base = {f: fc.evaluate(f) for f in env}
        bake(fc, list(env), [base[f] + peak * env[f] * AMBER[i] for f in env])


def dump(names, f0, f1):
    """{obj: {path[idx]: [values f0..f1]}} for before/after diffs."""
    out = {}
    for n in names:
        o = bpy.data.objects[n]
        out[n] = {'%s[%d]' % (fc.data_path, fc.array_index): [round(fc.evaluate(f), 7) for f in range(f0, f1 + 1)] for fc in fcurves(o)}
    return out


def all_curves_signature(skip=()):
    """Hash-like signature of every other object's curves (to prove nothing else changed)."""
    import hashlib
    h = hashlib.sha256()
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.name in skip: continue
        for fc in fcurves(o):
            h.update(('%s%s%d' % (o.name, fc.data_path, fc.array_index)).encode())
            for k in fc.keyframe_points:
                h.update(('%.6f,%.9f;' % (k.co[0], k.co[1])).encode())
    return h.hexdigest()
