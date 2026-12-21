# Authoring aid (round 19): no stop-start in the camera.
# The engine (and camsim) eases every segment between two camera keys on its own, so with an easing such as 'sine' the camera comes
# to rest at every key, even where the move goes on in the same direction (Hadi, Dec 21: "move, stop, move" is objectively wrong).
# This pass finds every key where the move continues (the path's direction changes by less than CONT_DEG there) and gives the two
# segments that meet at it a cubic Hermite easing whose speeds match at the key, so the camera passes through it without slowing to
# zero. Keys where the move ends, reverses or turns sharply keep a rest (speed 0), as a person moving a camera would. Segments that
# touch a continuing key are written as dense linear keys (one per frame) sampled from that curve; every other segment keeps its own
# named easing. Target and position are treated the same way, the target first (a dolly with no fixed pivot follows the target).
import math
import camsim

CONT_DEG = 60.0     # a change of direction under 60 degrees is a continuing move
FPS = 30.0
MMAX = 2.5          # Hermite end slopes up to 2.5 keep the easing monotonic (the bound is 3)

def _keys(raw):
    return sorted([[camsim.resolve(x[0]), x[1], x[2] if len(x) > 2 else 'inoutquint', x[3] if len(x) > 3 else None, x[4] if len(x) > 4 else None]
                   for x in raw], key=lambda z: z[0])

def _seg_point(a, b, e, t, tgt):
    if b[3] == 'dolly' and tgt:
        ta, tb, tg = (b[4], b[4], b[4]) if b[4] else (tgt(a[0] + 1e-6), tgt(b[0]), tgt(t))
        oa = [a[1][i] - ta[i] for i in range(3)]; ob = [b[1][i] - tb[i] for i in range(3)]
        la, lb = math.hypot(*oa), math.hypot(*ob); ua = [x/la for x in oa]; ub = [x/lb for x in ob]
        w = math.acos(max(-1, min(1, sum(ua[i]*ub[i] for i in range(3))))); d = la*(lb/la)**e
        s0, s1 = ((1 - e), e) if w < 1e-4 else (math.sin((1 - e)*w)/math.sin(w), math.sin(e*w)/math.sin(w))
        return [tg[i] + d*(s0*ua[i] + s1*ub[i]) for i in range(3)]
    return [a[1][i] + (b[1][i] - a[1][i])*e for i in range(3)]

def _tangent(a, b, at_end, tgt):
    # dP/de at e = 0 or e = 1 (the path held at the segment's end time, so only the shape counts)
    t = b[0] if at_end else a[0]
    e0, e1 = (0.999, 1.0) if at_end else (0.0, 0.001)
    p0, p1 = _seg_point(a, b, e0, t, tgt), _seg_point(a, b, e1, t, tgt)
    return [(p1[i] - p0[i])/0.001 for i in range(3)]

def _length(a, b, tgt, n=24):
    L = 0.0; p = _seg_point(a, b, 0.0, a[0], tgt)
    for j in range(1, n + 1):
        u = j/n; q = _seg_point(a, b, u, a[0] + (b[0] - a[0])*u, tgt); L += math.dist(p, q); p = q
    return L

def _herm(u, m0, m1):
    u2, u3 = u*u, u*u*u
    return (u3 - 2*u2 + u)*m0 + (-2*u3 + 3*u2) + (u3 - u2)*m1

def smooth(raw, tgt=None):
    """raw: a camera track (JSON keys). Returns (new JSON keys, number of continuing keys)."""
    K = _keys(raw)
    n = len(K)
    if n < 3: return raw, 0
    segs = list(range(1, n))   # segment j runs from key j-1 to key j
    L = {j: _length(K[j - 1], K[j], tgt) for j in segs}
    T = {j: K[j][0] - K[j - 1][0] for j in segs}
    m_end = {j: 0.0 for j in segs}; m_start = {j: 0.0 for j in segs}; touched = set(); cont = 0
    for k in range(1, n - 1):   # key k joins segment k (left) and k+1 (right)
        l, r = k, k + 1
        if K[r][2] in ('hold',) or K[l][2] in ('hold',): continue
        if L[l] < 0.05 or L[r] < 0.05 or T[l] < 1e-3 or T[r] < 1e-3: continue
        tl, tr = _tangent(K[l - 1], K[l], True, tgt), _tangent(K[r - 1], K[r], False, tgt)
        nl, nr = math.hypot(*tl), math.hypot(*tr)
        if nl < 1e-6 or nr < 1e-6: continue
        ang = math.degrees(math.acos(max(-1, min(1, sum(tl[i]*tr[i] for i in range(3))/(nl*nr)))))
        if ang >= CONT_DEG: continue
        vl, vr = L[l]/T[l], L[r]/T[r]
        v = 2*vl*vr/(vl + vr)          # harmonic mean of the two segments' average speeds
        m_end[l] = min(MMAX, v*T[l]/nl); m_start[r] = min(MMAX, v*T[r]/nr)
        touched.update([l, r]); cont += 1
    out = [[raw_k[0], raw_k[1]] + list(raw_k[2:]) for raw_k in sorted(raw, key=lambda x: camsim.resolve(x[0]))]
    # rebuild: untouched segments keep their key (and its easing); touched ones become dense linear keys
    res = [out[0]]
    for j in segs:
        a, b = K[j - 1], K[j]
        if j not in touched:
            res.append(out[j])   # the key as written (its time reference and its own easing)
            continue
        steps = max(2, int(math.ceil(T[j]*FPS)))
        for s in range(1, steps + 1):
            u = s/steps; t = a[0] + T[j]*u
            e = _herm(u, m_start[j], m_end[j])
            res.append([round(t, 4), [round(x, 3) for x in _seg_point(a, b, e, t, tgt)], "linear"])
    return res, cont
