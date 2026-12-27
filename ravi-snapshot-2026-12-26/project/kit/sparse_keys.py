"""Sparse, exact Bezier keys for motion grammar (KIT-ARC-KEYS, Dec 25 2026).

Why: the motion grammar (kit/motion.py) computes ballistic arcs, rebounds and the grow-from-dot ease in Python,
and the unit apply scripts wrote one key per frame. A professional keys a bouncing ball at its contacts with
broken (Free) tangents and lets Bezier interpolation draw each parabola; a per-frame bake is what Blender's
Graph Editor "Decimate (Allowed Change)" exists to remove. Every piece of our grammar is a polynomial of
degree <= 2 in time (lerp = degree 1, arc / hop / quadratic ease = degree 2), and one cubic Bezier segment
whose handles sit at 1/3 and 2/3 of the segment in time reproduces ANY polynomial of degree <= 3 exactly
(cubic Hermite form; x(t) becomes linear in t, y(t) is the polynomial). So:

    keys only at launch, contacts and the grow apex; Free handles at 1/3 of the segment with the exact slope.

Method sources (cited in jobs.json method_source):
  * Blender 4.3 manual, Graph Editor > F-Curves > Properties: Bezier interpolation, Left/Right Handle Type;
    "Free: the handles can be moved completely independently, and thus can result in a sharp change of
    direction" (contact frames of a bounce). Keyframes > Introduction: Free/Aligned handle positions are set
    manually; Vector/Auto/Auto Clamped are recomputed by Blender (so written handles must be Free).
  * Blender 4.3 manual, Graph Editor > Key > Density > Decimate (Allowed Change): converting baked keys back
    to sparse keys within an error budget - here the error budget is checked on every frame.
  * Blender source, blenkernel/intern/fcurve.cc: fcurve_eval_keyframes_interpolate -> findzero (solve_cubic,
    double) -> berekeny (float). eval_fcurve() below mirrors that path (float32 storage, exact-key return,
    constant/linear/bezier, constant extrapolation) so proofs run in plain Python without Blender.

Pure Python + numpy. Blender-only helper write_fcurve() imports nothing from bpy at module level.
"""
import math
import numpy as np

F32 = np.float32
SMALL = -1.0e-10
TOL_LOC = 1e-5      # world units; ~1e-3 px at Unit 1 camera distances
TOL_SCALE = 1e-5


def f32(x):
    return float(F32(x))


# ------------------------------------------------------------------ keys
def key(frame, value, ipo='BEZIER', hl=None, hr=None, h1='FREE', h2='FREE'):
    """One keyframe. hl/hr are absolute (frame, value) handle positions; default = flat at the key."""
    hl = hl if hl is not None else (frame - 1.0 / 3.0, value)
    hr = hr if hr is not None else (frame + 1.0 / 3.0, value)
    return dict(co=[f32(frame), f32(value)], hl=[f32(hl[0]), f32(hl[1])], hr=[f32(hr[0]), f32(hr[1])],
                ipo=ipo, h1=h1, h2=h2)


# ------------------------------------------------------------------ Blender F-curve evaluation (fcurve.cc)
def _sqrt3d(d):
    if d == 0.0:
        return 0.0
    return math.exp(math.log(d) / 3.0) if d > 0 else -math.exp(math.log(-d) / 3.0)


def _ok(v):
    return SMALL <= v <= f32(1.000001)


def _solve_cubic(c0, c1, c2, c3):
    """Blender solve_cubic(): roots in [SMALL, 1.000001], each cast to float."""
    o = []
    if c3 != 0.0:
        a = c2 / c3; b = c1 / c3; c = c0 / c3
        a = a / 3
        p = b / 3 - a * a
        q = (2 * a * a * a - a * b + c) / 2
        d = q * q + p * p * p
        if d > 0.0:
            t = math.sqrt(d)
            r = f32(_sqrt3d(-q + t) + _sqrt3d(-q - t) - a)
            return [r] if _ok(r) else []
        if d == 0.0:
            t = _sqrt3d(-q)
            for r in (f32(2 * t - a), f32(-t - a)):
                if _ok(r): o.append(r)
            return o
        phi = math.acos(max(-1.0, min(1.0, -q / math.sqrt(-(p * p * p)))))
        t = math.sqrt(-p); p = math.cos(phi / 3); q = math.sqrt(max(0.0, 3 - 3 * p * p))
        for r in (f32(2 * t * p - a), f32(-t * (p + q) - a), f32(-t * (p - q) - a)):
            if _ok(r): o.append(r)
        return o
    a, b, c = c2, c1, c0
    if a != 0.0:
        p = b * b - 4 * a * c
        if p > 0:
            p = math.sqrt(p)
            for r in (f32((-b - p) / (2 * a)), f32((-b + p) / (2 * a))):
                if _ok(r): o.append(r)
            return o
        if p == 0:
            r = f32(-b / (2 * a))
            return [r] if _ok(r) else []
        return []
    if b != 0.0:
        r = f32(-c / b)
        return [r] if _ok(r) else []
    return [0.0] if c == 0.0 else []


def _findzero(x, q0, q1, q2, q3):
    q0, q1, q2, q3, x = F32(q0), F32(q1), F32(q2), F32(q3), F32(x)
    c0 = float(q0 - x)
    c1 = float(F32(3.0) * (q1 - q0))
    c2 = float(F32(3.0) * (q0 - F32(2.0) * q1 + q2))
    c3 = float(q3 - q0 + F32(3.0) * (q1 - q2))
    return _solve_cubic(c0, c1, c2, c3)


def _berekeny(f1, f2, f3, f4, t):
    f1, f2, f3, f4, t = F32(f1), F32(f2), F32(f3), F32(f4), F32(t)
    c0 = f1; c1 = F32(3.0) * (f2 - f1); c2 = F32(3.0) * (f1 - F32(2.0) * f2 + f3); c3 = f4 - f1 + F32(3.0) * (f2 - f3)
    return float(c0 + t * c1 + t * t * c2 + t * t * t * c3)


def _correct_bezpart(v1, v2, v3, v4):
    """BKE_fcurve_correct_bezpart: shrink handles only if they overlap in time (never for 1/3 handles)."""
    h1 = [v1[0] - v2[0], v1[1] - v2[1]]; h2 = [v4[0] - v3[0], v4[1] - v3[1]]
    ln = v4[0] - v1[0]; len1 = abs(h1[0]); len2 = abs(h2[0])
    if len1 + len2 == 0.0 or len1 + len2 <= ln:
        return v2, v3
    if len1 > ln:
        fac = ln / len1; v2 = [v1[0] - fac * h1[0], v1[1] - fac * h1[1]]
    if len2 > ln:
        fac = ln / len2; v3 = [v4[0] - fac * h2[0], v4[1] - fac * h2[1]]
    return v2, v3


def _binarysearch_bezt_index_ex(xs, frame, threshold):
    """Blender binarysearch_bezt_index_ex (fcurve.cc): (index, exact).
    IS_EQT(a, b, c) is |a-b| <= c. Exact index is the key frame matches;
    otherwise index is where a key at frame would be inserted."""
    if not xs:
        return 0, False
    if abs(frame - xs[0]) <= threshold:
        return 0, True
    if abs(frame - xs[-1]) <= threshold:
        return len(xs) - 1, True
    start, end = 0, len(xs) - 1
    while start <= end:
        mid = (start + end) // 2
        if abs(frame - xs[mid]) <= threshold:
            return mid, True
        if xs[mid] < frame:
            start = mid + 1
        else:
            end = mid - 1
    return start, False


def eval_fcurve(keys, f, extend='CONSTANT'):
    """Value of a Blender F-curve with these keys at frame f (no modifiers).

    Exact-match and failure paths mirror Blender 4.3 fcurve.cc
    fcurve_eval_keyframes_interpolate: key coords are float32 (BezTriple
    vec), the segment search exact-matches within 0.0001 (not the 0.01
    insert threshold) and returns that key's value, the following key
    within eps=1e-8 also returns its value, and a findzero failure leaves
    cvalue at its initial 0.0f. NaN only where Blender is undefined:
    non-finite f or key coords."""
    if not keys:
        return 0.0
    def _num(v):
        if isinstance(v, bool) or not isinstance(v, (int, float, np.floating, np.integer)):
            raise TypeError('non-numeric coord %r' % (v,))
        return f32(v)
    try:
        f = _num(f)
        ks = [(_num(k['co'][0]), _num(k['co'][1]),
               _num(k.get('hl', k['co'])[0]), _num(k.get('hl', k['co'])[1]),
               _num(k.get('hr', k['co'])[0]), _num(k.get('hr', k['co'])[1]),
               k['ipo']) for k in keys]
    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
        return float('nan')
    if not math.isfinite(f) or not all(math.isfinite(c) for k in ks for c in k[:6]):
        return float('nan')
    first, last = ks[0], ks[-1]
    if f <= first[0]:
        if extend == 'LINEAR' and len(ks) > 1 and f < first[0]:
            k2 = ks[1]; s = (k2[1] - first[1]) / (k2[0] - first[0])
            return f32(first[1] + (f - first[0]) * s)
        return first[1]
    if f >= last[0]:
        if extend == 'LINEAR' and len(ks) > 1 and f > last[0]:
            k0 = ks[-2]; s = (last[1] - k0[1]) / (last[0] - k0[0])
            return f32(last[1] + (f - last[0]) * s)
        return last[1]
    a_idx, exact = _binarysearch_bezt_index_ex([k[0] for k in ks], f, f32(0.0001))
    if exact:
        return ks[a_idx][1]
    if not 1 <= a_idx < len(ks):
        return float('nan')   # unsorted keys: Blender search result undefined
    a, b = ks[a_idx - 1], ks[a_idx]
    if abs(b[0] - f) < 1e-8:
        return b[1]
    if not (a[0] <= f <= b[0]):
        return float('nan')   # unsorted keys: Blender search result undefined
    ipo = a[6]
    if ipo == 'CONSTANT' or b[0] - a[0] == 0.0:
        return a[1]
    if ipo == 'LINEAR':
        fac = F32(f - a[0]) / F32(b[0] - a[0])
        return float(F32(a[1]) + fac * (F32(b[1]) - F32(a[1])))
    v1, v4 = [a[0], a[1]], [b[0], b[1]]
    v2, v3 = [a[4], a[5]], [b[2], b[3]]
    eps = np.finfo(np.float32).eps
    if abs(v1[1] - v4[1]) < eps and abs(v2[1] - v3[1]) < eps and abs(v3[1] - v4[1]) < eps:
        return v1[1]
    v2, v3 = _correct_bezpart(v1, v2, v3, v4)
    roots = _findzero(f, v1[0], v2[0], v3[0], v4[0])
    if not roots:
        return 0.0   # Blender: cvalue stays at its initial 0.0f
    return _berekeny(v1[1], v2[1], v3[1], v4[1], roots[0])


# ------------------------------------------------------------------ exact fitting
def _polyfit(xs, ys, deg):
    x0 = xs[0]
    c = np.polyfit(np.asarray(xs, float) - x0, np.asarray(ys, float), deg)
    p = np.poly1d(c)
    return p, x0


def _fits(xs, ys, tol, max_deg=3):
    """Lowest degree <= max_deg polynomial through the samples within tol (or None)."""
    n = len(xs)
    for deg in range(0, min(max_deg, n - 1) + 1):
        p, x0 = _polyfit(xs, ys, deg)
        err = max(abs(p(x - x0) - y) for x, y in zip(xs, ys))
        if err <= tol:
            return deg, p, x0, err
    return None


def auto_breaks(frames, values, tol, max_deg=2):
    """Split per-frame samples into exact polynomial pieces (degree <= max_deg). Dynamic programming over all
    break sets: fewest segments first, then lowest total degree (so a 2-frame linear lead-in is never absorbed
    into a parabola that merely interpolates it). Returns break frames (first and last included)."""
    n = len(frames)
    INF = (10 ** 9, 10 ** 9)
    best = [INF] * n; prev = [None] * n
    best[0] = (0, 0)
    for j in range(1, n):
        for i in range(j):
            if best[i] == INF:
                continue
            r = _fits(frames[i:j + 1], values[i:j + 1], tol, max_deg)
            if r is None:
                continue
            c = (best[i][0] + 1, best[i][1] + r[0])
            if c < best[j]:
                best[j] = c; prev[j] = i
    assert best[-1] != INF, 'no exact piecewise fit of degree <= %d' % max_deg
    out = [n - 1]
    while out[-1] != 0:
        out.append(prev[out[-1]])
    return [frames[k] for k in out[::-1]]


def fit_keys(frames, values, breaks=None, tol=1e-6, max_deg=2, trim_constant_tail=False):
    """Minimal keys that reproduce the samples: one key per break, one polynomial per segment.
    Degree 0/1 segments get LINEAR interpolation; degree 2/3 get BEZIER with Free handles at 1/3 of the
    segment holding the exact end slopes. Returns (keys, report)."""
    frames = [float(x) for x in frames]; values = [float(v) for v in values]
    if breaks is None:
        breaks = auto_breaks(frames, values, tol, max_deg)
    idx = {f: i for i, f in enumerate(frames)}
    segs = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        ia, ib = idx[float(a)], idx[float(b)]
        r = _fits(frames[ia:ib + 1], values[ia:ib + 1], tol, max_deg)
        if r is None:
            raise ValueError('segment %s-%s is not a polynomial of degree <= %d within %g' % (a, b, max_deg, tol))
        segs.append((float(a), float(b), r))
    keys = []
    for k, (a, b, (deg, p, x0, err)) in enumerate(segs):
        h = b - a
        dp = p.deriv()
        s0, s1 = float(dp(a - x0)), float(dp(b - x0))
        ya = values[idx[a]]
        if k == 0:
            keys.append(key(a, ya, 'LINEAR' if deg <= 1 else 'BEZIER', hl=(a - h / 3, ya - s0 * h / 3), hr=(a + h / 3, ya + s0 * h / 3)))
        else:
            kk = keys[-1]
            kk['ipo'] = 'LINEAR' if deg <= 1 else 'BEZIER'
            kk['hr'] = [f32(a + h / 3), f32(ya + s0 * h / 3)]
        yb = values[idx[b]]
        keys.append(key(b, yb, 'BEZIER', hl=(b - h / 3, yb - s1 * h / 3), hr=(b + h / 3, yb + s1 * h / 3)))
    if trim_constant_tail and len(segs) > 1 and segs[-1][2][0] == 0:
        # constant extrapolation already holds the value after the previous key; only valid when no other
        # keys follow on this curve (caller asserts that before splicing)
        keys.pop(); keys[-1]['hr'] = [f32(keys[-1]['co'][0] + 1.0 / 3), keys[-1]['co'][1]]
        segs = segs[:-1]; breaks = list(breaks[:-1])
    rep = dict(breaks=breaks, degrees=[s[2][0] for s in segs], fit_err=max([s[2][3] for s in segs] or [0.0]))
    return keys, rep


def max_error(keys, frames, values, extend='CONSTANT'):
    """Worst |new curve - reference| over the given frames, and its frame."""
    worst, wf = 0.0, None
    for f, v in zip(frames, values):
        e = abs(eval_fcurve(keys, f, extend) - v)
        if not (e <= worst):
            worst, wf = e, f
    return worst, wf


def splice(old_keys, new_keys, lo, hi):
    """Replace every old key with lo <= frame <= hi by new_keys (which must lie in [lo, hi])."""
    keep_l = [k for k in old_keys if k['co'][0] < lo - 1e-6]
    keep_r = [k for k in old_keys if k['co'][0] > hi + 1e-6]
    return keep_l + new_keys + keep_r


# ------------------------------------------------------------------ analytic grammar -> keys (for new builds)
def arc_keys_1d(L, T, p0, p1, g_up, hops=(), g_bounce=0.0):
    """Keys along ONE axis for kit.motion's flight (+ optional rebounds along `up`).
    p0, p1: launch and landing coordinate on this axis; g_up: up-component of g (0 for a horizontal axis)."""
    s0 = (p1 - p0) / T + 0.5 * g_up * T
    s1 = (p1 - p0) / T - 0.5 * g_up * T
    deg2 = g_up != 0.0
    ks = [key(L, p0, 'BEZIER' if deg2 else 'LINEAR', hl=(L - T / 3, p0 - s0 * T / 3), hr=(L + T / 3, p0 + s0 * T / 3)),
          key(L + T, p1, 'BEZIER', hl=(L + T - T / 3, p1 - s1 * T / 3), hr=(L + T + T / 3, p1))]
    c = L + T
    for n in hops:
        if g_bounce == 0.0 or g_up == 0.0:
            break
        v = 0.5 * g_bounce * n
        ks[-1]['hr'] = [f32(c + n / 3), f32(p1 + v * n / 3)]
        ks.append(key(c + n, p1, 'BEZIER', hl=(c + n - n / 3, p1 + v * n / 3), hr=(c + n + n / 3, p1)))
        c += n
    return ks


def grow_keys(L, apex_i, dot=0.03, hidden=1e-4):
    """Scale keys for kit.motion.grow_profile: hidden the frame before launch, dot at launch, quadratic
    ease-out to exactly 1.0 at the apex (slope 0 there)."""
    s0 = (1 - dot) * 2.0 / apex_i
    A = L + apex_i
    return [key(L - 1, hidden, 'LINEAR'),
            key(L, dot, 'BEZIER', hl=(L - 1.0 / 3, dot), hr=(L + apex_i / 3, dot + s0 * apex_i / 3)),
            key(A, 1.0, 'LINEAR', hl=(A - apex_i / 3, 1.0), hr=(A + 1.0 / 3, 1.0))]


# ------------------------------------------------------------------ key-set validation (every builder writer)
# Blender merges keys closer than BEZT_BINARYSEARCH_THRESH = 0.01 (BKE_fcurve.h) TWICE over:
# keyframe INSERT within 0.01 of an existing key REPLACES that key's y instead of adding a key,
# and since Blender 4.0 fcurve.update() also deduplicates (BKE_fcurve_deduplicate_keys: keys
# within 1/100th of a frame merge, last value wins, first time retained, integer frame
# preferred). Frame keys are >= 1 apart so this never showed; a driver remap curve lives in
# x = 0..1, where Unit 2's aim remap keys at 0.9895 / 0.9973 / 0.9993 / 1.0 collapsed to
# 16 landed keys even when allocated+assigned, because write_fcurve then called fc.update()
# (GEN 09:18 StopIteration on insert, GEN 09:34 readback x=0.9973... paired with landed 1.0).
# Allocate+assign alone therefore does NOT make close keys survive: every written key set must
# have gaps > INSERT_THRESH (validate_key_xs refuses by name) AND survive float32 storage
# distinctly (co is float[2]); a 0..1 remap that needs closer keys is represented on a scaled
# domain instead (kit/rigs camera controller in percent, x100: min aim gap 0.0687).
INSERT_THRESH = 0.01

# Blender 4.3 RNA enum vocabularies for Keyframe fields (bpy.types.Keyframe: interpolation,
# handle_left_type/handle_right_type, easing, type). Validated by VALUE here: an invalid enum
# string passes a presence check and a recording fake, then raises on assignment halfway
# through a Blender session (REV-U2-BUILDER-CAMERA-KEYS, Dec 25 2026).
INTERPOLATIONS = ('CONSTANT', 'LINEAR', 'BEZIER', 'SINE', 'QUAD', 'CUBIC', 'QUART', 'QUINT',
                  'EXPO', 'CIRC', 'BACK', 'BOUNCE', 'ELASTIC')
HANDLE_TYPES = ('FREE', 'ALIGNED', 'VECTOR', 'AUTO', 'AUTO_CLAMPED')
EASINGS = ('AUTO', 'EASE_IN', 'EASE_OUT', 'EASE_IN_OUT')
KEYFRAME_TYPES = ('KEYFRAME', 'BREAKDOWN', 'MOVING_HOLD', 'EXTREME', 'JITTER', 'GENERATED')


def validate_key_xs(xs, what='keys'):
    """Fail by name unless xs is a non-empty, finite, strictly increasing key-x sequence with
    every gap > INSERT_THRESH and every x distinct after float32 rounding. Every kit key
    writer calls this (or validate_keys) before touching the curve, so a duplicate, unsorted,
    empty, non-finite or too-close key set is refused in plain Python / at write time instead
    of landing as a silently merged curve: Blender insert replaces within INSERT_THRESH and
    fcurve.update() deduplicates within it (see note above), so NO writer -- allocate+assign
    included -- can land keys that close. Scale the domain instead (kit/rigs percent)."""
    assert isinstance(xs, (list, tuple)), \
        ('key xs not a sequence', what, type(xs).__name__)
    xs = list(xs)
    assert xs, ('empty key set', what)
    for i, x in enumerate(xs):
        assert isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x), \
            ('key x not a finite number', what, i, x)
        assert i == 0 or x > xs[i - 1], \
            ('key x not strictly increasing (duplicate or unsorted)', what, i, xs[i - 1], x)
        assert i == 0 or x - xs[i - 1] > INSERT_THRESH, \
            ('key x gap <= 0.01: Blender insert/update merges keys this close; '
             'scale the domain', what, i, xs[i - 1], x)
        assert i == 0 or f32(x) > f32(xs[i - 1]), \
            ('key x not distinct in float32 storage', what, i, xs[i - 1], x)
    return xs


def validate_keys(keys, what='keys'):
    """validate_key_xs for kit key dicts, plus every field the writers dereference, by VALUE:
    co/hl/hr finite pairs, ipo in INTERPOLATIONS, h1/h2 in HANDLE_TYPES, and the optional
    easing/type in their Blender enums and back/amplitude/period finite when present (None =
    absent, as write_fcurve's kept-key dicts carry). A malformed key fails by name and index
    in plain Python, never as a KeyError or enum-assignment error halfway through a session."""
    assert isinstance(keys, (list, tuple)), \
        ('key set not a sequence', what, type(keys).__name__)
    keys = list(keys)
    assert keys, ('empty key set', what)
    for i, k in enumerate(keys):
        assert isinstance(k, dict), ('key is not a dict', what, i, type(k).__name__)
        for f in ('co', 'hl', 'hr'):
            v = k.get(f)
            assert isinstance(v, (list, tuple)) and len(v) == 2 and all(
                isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c)
                for c in v), ('key field not a finite pair', what, i, f, v)
        for f, vocab in (('ipo', INTERPOLATIONS), ('h1', HANDLE_TYPES), ('h2', HANDLE_TYPES)):
            assert k.get(f) in vocab, ('key field not a Blender enum value', what, i, f, k.get(f))
        for f, vocab in (('easing', EASINGS), ('type', KEYFRAME_TYPES)):
            assert k.get(f) is None or k[f] in vocab, \
                ('key field not a Blender enum value', what, i, f, k.get(f))
        for f in ('back', 'amplitude', 'period'):
            v = k.get(f)
            assert v is None or (isinstance(v, (int, float)) and not isinstance(v, bool)
                                 and math.isfinite(v)), \
                ('key field not a finite number', what, i, f, v)
    validate_key_xs([k['co'][0] for k in keys], what)
    return keys


# ------------------------------------------------------------------ Blender side
def write_fcurve(fc, new_keys, lo, hi):
    """Blender only: replace fc's keys with lo <= x <= hi by new_keys (exact co/handles), keeping
    keys outside the range untouched. Allocates keyframe_points and assigns (add + co), never
    keyframe_points.insert: insert replaces any key within INSERT_THRESH (0.01) instead of adding
    one, which silently eats close driver-remap keys (see validate_key_xs note). The merged
    kept+new x sequence must be strictly increasing, so a new key colliding with a kept key
    outside [lo, hi] fails by name instead of duplicating."""
    new_keys = validate_keys(new_keys, 'write_fcurve new_keys')
    assert math.isfinite(lo) and math.isfinite(hi) and lo <= hi, ('write_fcurve range', lo, hi)
    kp = fc.keyframe_points
    kept = []
    for k in kp:
        if lo - 1e-6 <= k.co[0] <= hi + 1e-6:
            continue
        kept.append(dict(co=[k.co[0], k.co[1]], hl=[k.handle_left[0], k.handle_left[1]],
                         hr=[k.handle_right[0], k.handle_right[1]], ipo=k.interpolation,
                         h1=k.handle_left_type, h2=k.handle_right_type,
                         easing=getattr(k, 'easing', None), back=getattr(k, 'back', None),
                         amplitude=getattr(k, 'amplitude', None), period=getattr(k, 'period', None),
                         type=getattr(k, 'type', None)))
    merged = sorted(kept + [dict(k) for k in new_keys], key=lambda k: k['co'][0])
    validate_key_xs([k['co'][0] for k in merged], 'write_fcurve merged (kept outside [%r, %r] + new)' % (lo, hi))
    kp.clear(); kp.add(len(merged))

    def put(p, k):
        p.co = (k['co'][0], k['co'][1]); p.interpolation = k['ipo']
        p.handle_left_type = k['h1']; p.handle_right_type = k['h2']
        p.handle_left = (k['hl'][0], k['hl'][1]); p.handle_right = (k['hr'][0], k['hr'][1])
        for f in ('type', 'easing', 'back', 'amplitude', 'period'):
            if k.get(f) is not None and hasattr(p, f):
                setattr(p, f, k[f])
    for p, k in zip(kp, merged):
        put(p, k)
    fc.update()   # sorts + deduplicates within 0.01 (validated gaps make dedup a no-op)
    # re-assert after update(): count first, so a merge can never pair a wanted x with the
    # next landed key (GEN 09:34: 0.9973... read back as 1.0 through exactly that shift);
    # co is float32 in Blender, so the honest readback is f32(x) exactly, no widened tolerance.
    assert len(kp) == len(merged), \
        ('write_fcurve key count after update (merged keys?)', len(merged), len(kp),
         [k['co'][0] for k in merged], [p.co[0] for p in kp])
    for p, k in zip(kp, merged):
        assert p.co[0] == f32(k['co'][0]), ('write_fcurve key did not land', k['co'][0], p.co[0])
        put(p, k)


# ------------------------------------------------------------------ decimate a stored baked curve (Decimate, Allowed Change)
def baked_runs(keys, min_run=4):
    """Index ranges [i, j] of consecutive keys spaced exactly 1 frame apart (a per-frame bake), length >= min_run."""
    runs, i = [], 0
    while i < len(keys):
        j = i
        while j + 1 < len(keys) and abs(keys[j + 1]['co'][0] - keys[j]['co'][0] - 1.0) < 1e-4:
            j += 1
        if j - i + 1 >= min_run:
            runs.append((i, j))
        i = j + 1
    return runs


def decimate_baked(keys, frames, extend='CONSTANT', tol_fit=2e-6, tol=1e-5, max_deg=2, min_run=4):
    """Replace every per-frame run in a stored F-curve by the minimal exact keys (one key per polynomial piece,
    Free handles), then drop the run's last key when it only repeats a constant hold. Keys outside runs are kept
    as stored. Proof: the new curve equals the old curve within `tol` at every frame in `frames`.
    Returns (new_keys, report). Raises AssertionError if the proof fails."""
    old_vals = [eval_fcurve(keys, f, extend) for f in frames]
    new = [dict(k) for k in keys]
    runs = baked_runs(keys, min_run)
    rep_runs = []
    for i, j in reversed(runs):
        run = keys[i:j + 1]
        fr = [k['co'][0] for k in run]; vals = [k['co'][1] for k in run]
        fit, r = fit_keys(fr, vals, tol=tol_fit, max_deg=max_deg)
        # the stored run's first key keeps its incoming interpolation side; last key keeps the outgoing one
        fit[0]['hl'] = list(run[0]['hl']); fit[0]['h1'] = 'FREE'
        fit[-1]['ipo'] = run[-1]['ipo']
        fit[-1]['hr'] = list(run[-1]['hr']) if run[-1]['ipo'] == 'BEZIER' else [f32(fr[-1] + 1.0 / 3), fit[-1]['co'][1]]
        tail = keys[j + 1:]
        dropped = None
        if r['degrees'][-1] == 0 and len(fit) > 2:
            nxt_same = (not tail) or (abs(tail[0]['co'][1] - fit[-1]['co'][1]) < 1e-9 and run[-1]['ipo'] in ('LINEAR', 'CONSTANT'))
            if nxt_same:
                dropped = fit[-1]['co'][0]
                ipo = run[-1]['ipo']; fit.pop()
                fit[-1]['ipo'] = ipo; fit[-1]['hr'] = [f32(fit[-1]['co'][0] + 1.0 / 3), fit[-1]['co'][1]]
        new = new[:i] + fit + new[j + 1:]
        rep_runs.append(dict(frames=[fr[0], fr[-1]], keys_before=len(run), keys_after=len(fit), breaks=r['breaks'],
                             degrees=r['degrees'], dropped_hold_key=dropped))
    err, wf = max_error(new, frames, old_vals, extend)
    assert err <= tol, 'decimate proof failed: %.3g at frame %s' % (err, wf)
    return new, dict(runs=rep_runs[::-1], keys_before=len(keys), keys_after=len(new), max_err=err, worst_frame=wf,
                     frames_checked=len(frames))


def apply_spec_channels(obj, spec, frames=None, tol=1e-5):
    """Blender only (builder / patch session): write a spec's sparse channels onto obj's action and prove,
    with Blender's own evaluate(), that every frame matches the spec's reference values (old per-frame curve).
    spec = {'channels': [{'path','index','keys','ref':{'frames':[...],'values':[...]}}]}"""
    act = obj.animation_data.action
    for ch in spec['channels']:
        fc = act.fcurves.find(ch['path'], index=ch['index'])
        if fc is None:
            fc = act.fcurves.new(ch['path'], index=ch['index'], action_group='Object Transforms')
        lo = min(k['co'][0] for k in fc.keyframe_points) if len(fc.keyframe_points) else ch['keys'][0]['co'][0]
        hi = max(k['co'][0] for k in fc.keyframe_points) if len(fc.keyframe_points) else ch['keys'][-1]['co'][0]
        write_fcurve(fc, ch['keys'], lo, hi)     # spec channels carry the WHOLE curve (kept + new keys)
        fc.extrapolation = ch.get('extrapolation', 'CONSTANT')
        bad = [(f, fc.evaluate(f), v) for f, v in zip(ch['ref']['frames'], ch['ref']['values']) if abs(fc.evaluate(f) - v) > tol]
        assert not bad, '%s %s[%d]: %d frames off, first %s' % (obj.name, ch['path'], ch['index'], len(bad), bad[0])


# ------------------------------------------------------------------ Blender auto handle recalculation (curve.cc calchandleNurb_intern, fcurve.cc BKE_fcurve_handles_recalc)
_AUTO = ('AUTO', 'AUTO_CLAMPED')


def recalc_handles(keys, extend='CONSTANT'):
    """Recompute AUTO / AUTO_CLAMPED handles the way Blender does after fc.update() (F-curve mode: handle x-length
    = 1/3 of each neighbour distance, clamping for AUTO_CLAMPED, flat first/last key with constant
    extrapolation). VECTOR/ALIGN not needed here (asserted absent). Free handles untouched. Returns new list."""
    out = [dict(k, hl=list(k['hl']), hr=list(k['hr'])) for k in keys]
    n = len(out)
    for a in range(n):
        b = out[a]
        if b['h1'] not in _AUTO and b['h2'] not in _AUTO:
            assert b['h1'] in ('FREE',) and b['h2'] in ('FREE',), 'unsupported handle type %s/%s' % (b['h1'], b['h2'])
            continue
        prev = out[a - 1] if a > 0 else None; nxt = out[a + 1] if a < n - 1 else None
        p2 = [float(F32(b['co'][0])), float(F32(b['co'][1]))]
        p1 = [prev['co'][0], prev['co'][1]] if prev else None
        p3 = [nxt['co'][0], nxt['co'][1]] if nxt else None
        if p1 is None and p3 is None:
            b['hl'] = [f32(p2[0] - 1), p2[1]]; b['hr'] = [f32(p2[0] + 1), p2[1]]; continue
        if p1 is None: p1 = [2 * p2[0] - p3[0], 2 * p2[1] - p3[1]]
        if p3 is None: p3 = [2 * p2[0] - p1[0], 2 * p2[1] - p1[1]]
        da = [p2[0] - p1[0], p2[1] - p1[1]]; db = [p3[0] - p2[0], p3[1] - p2[1]]
        la = da[0] or 1.0; lb = db[0] or 1.0
        tv = [db[0] / lb + da[0] / la, db[1] / lb + da[1] / la]
        ln = tv[0] * 3.0     # F-curves (Blender 4.x): handle x-length = 1/3 of the neighbour distance (verified on FIX1's 2268 used auto handles)
        if ln != 0:
            if b['h1'] in _AUTO:
                fa = la / ln; b['hl'] = [f32(p2[0] - tv[0] * fa), f32(p2[1] - tv[1] * fa)]
            if b['h2'] in _AUTO:
                fb = lb / ln; b['hr'] = [f32(p2[0] + tv[0] * fb), f32(p2[1] + tv[1] * fb)]
            if prev and nxt:
                y1 = prev['co'][1] - p2[1]; y2 = nxt['co'][1] - p2[1]
                if (y1 <= 0 and y2 <= 0) or (y1 >= 0 and y2 >= 0):
                    if b['h1'] == 'AUTO_CLAMPED': b['hl'][1] = f32(p2[1])
                    if b['h2'] == 'AUTO_CLAMPED': b['hr'][1] = f32(p2[1])
                else:
                    if b['h1'] == 'AUTO_CLAMPED':
                        if (y1 <= 0 and prev['co'][1] > b['hl'][1]) or (y1 > 0 and prev['co'][1] < b['hl'][1]):
                            b['hl'][1] = f32(prev['co'][1])
                    if b['h2'] == 'AUTO_CLAMPED':
                        if (y2 <= 0 and nxt['co'][1] > b['hr'][1]) or (y2 > 0 and nxt['co'][1] < b['hr'][1]):
                            b['hr'][1] = f32(nxt['co'][1])
        if extend == 'CONSTANT' and (a == 0 or a == n - 1):
            if b['h1'] in _AUTO: b['hl'][1] = f32(p2[1])
            if b['h2'] in _AUTO: b['hr'][1] = f32(p2[1])
    return out


def drop_redundant_holds(keys, frames, ref, extend='CONSTANT', tol=1e-5):
    """Remove interior keys that only repeat a held value (same value as the previous key, reached by a
    LINEAR/CONSTANT segment). Each removal is kept only if the curve - with auto handles recomputed as
    fc.update() does - still matches `ref` within tol at every frame. Returns (keys, dropped_frames)."""
    out = list(keys); dropped = []
    i = 1
    while i < len(out) - 1:
        k, p = out[i], out[i - 1]
        if abs(k['co'][1] - p['co'][1]) < 1e-9 and p['ipo'] in ('LINEAR', 'CONSTANT'):
            trial = out[:i] + out[i + 1:]
            trial[i - 1] = dict(trial[i - 1], ipo=k['ipo'] if k['ipo'] != 'BEZIER' else p['ipo'])
            err, _ = max_error(recalc_handles(trial, extend), frames, ref, extend)
            if err <= tol:
                out = trial; dropped.append(k['co'][0]); continue
        i += 1
    return out, dropped
