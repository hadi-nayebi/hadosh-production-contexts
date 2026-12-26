# timewarp.py — the ONE time-warp interpolation for Unit 5 retimes (A00c, Dec 24 2026).
# Shared by u5_timemap.py (Blender resample) and stability/atomic/u5_world.py (pure-Python frame maths),
# so the scene and every frame constant computed outside Blender use the same curve.
#
# Map: anchors [[g_new, w_old], ...], both non-decreasing (flat w = hold). Anchors sit on narrated beats and
# are hit exactly. Between anchors a C1 monotone cubic.
#
# Why not plain Fritsch-Carlson (the pre-A00c curve): its interior tangent is a weighted harmonic mean of the
# two neighbouring slopes. Next to a short fast segment (e.g. f1593->1600 covering 43 old frames) the tangent
# at f1593 became ~4.6 instead of 1, and the Hermite over the 1,592-frame "unchanged" segment f1-1593 sagged
# up to 296 frames (10 s) behind the voice; f2113-3036 sagged 124 frames. Rule now: at each anchor the
# tangent is the slope of the LONGER neighbouring straight run (equal lengths: F-C mean). Long stretches of
# unchanged or uniformly warped material therefore play exactly linear at their own rate, and the easing
# happens only inside the short transition segments. Fritsch-Carlson's alpha^2+beta^2<=9 limiter keeps every
# segment monotone (never runs backwards).

HOLD_EASE = 4.0   # frames: a hold (freeze) is entered/left with a 4-frame quadratic ease taken from the hold
                  # itself (2 f each side of the border), so the moving material beside it stays exactly on its
                  # line; worst content offset inside the ease = HOLD_EASE/8 = 0.5 frame.

def ease_holds(xs, ys, E=HOLD_EASE):
    """Insert ease knots at every hold border that meets a moving segment. The knot on the moving side lies ON
    that segment's line (E/2 before the border); the knot on the hold side is E/2 into the hold. With
    longer-neighbour tangents (moving slope, then 0) the Hermite between them is an exact quadratic ease."""
    pts = list(zip(xs, ys))
    res = [pts[0]]
    for i in range(1, len(pts) - 1):
        (xa, ya), (xb, yb), (xc, yc) = pts[i-1], pts[i], pts[i+1]
        da = (yb - ya) / (xb - xa); dc = (yc - yb) / (xc - xb)
        e = min(E, xb - xa, xc - xb) / 2.0
        if da > 0 and dc == 0 and e > 0:        # moving -> hold
            res += [(xb - e, yb - e * da), (xb + e, yb)]
        elif da == 0 and dc > 0 and e > 0:      # hold -> moving
            res += [(xb - e, yb), (xb + e, yb + e * dc)]
        else:
            res.append((xb, yb))
    res.append(pts[-1])
    return [p[0] for p in res], [p[1] for p in res]

def make_w(A, m_start=None, m_end=None):
    xs = [float(p[0]) for p in A]; ys = [float(p[1]) for p in A]
    assert all(b > c for b, c in zip(xs[1:], xs)), 'anchor new frames must increase'
    assert all(b >= c for b, c in zip(ys[1:], ys)), 'anchor old frames must not decrease'
    xs, ys = ease_holds(xs, ys)
    n = len(xs)
    h = [xs[i+1]-xs[i] for i in range(n-1)]
    d = [(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    # run length: a segment's length counts every consecutive segment with the same slope (collinear knots,
    # e.g. a knot kept only for a camera join, must not make a long straight stretch look short)
    run = h[:]
    i = 0
    while i < n - 1:
        j = i
        while j + 1 < n - 1 and abs(d[j+1] - d[i]) < 1e-9: j += 1
        L = sum(h[i:j+1])
        for k in range(i, j + 1): run[k] = L
        i = j + 1
    m = [d[0]] + [0.0]*(n-2) + [d[-1]]
    for i in range(1, n-1):
        if d[i-1] * d[i] <= 0:
            m[i] = 0.0
        elif abs(d[i-1] - d[i]) < 1e-9:
            m[i] = d[i]
        elif run[i-1] > run[i]:
            m[i] = d[i-1]
        elif run[i] > run[i-1]:
            m[i] = d[i]
        else:
            m[i] = 2 * d[i-1] * d[i] / (d[i-1] + d[i])
    for i in range(n-1):
        if d[i] == 0:
            m[i] = m[i+1] = 0.0
    if m_start is not None: m[0] = m_start      # explicit end tangents (prefix window joins the default curve C1)
    if m_end is not None: m[-1] = m_end
    for i in range(n-1):                       # Fritsch-Carlson monotonicity limiter
        if d[i] == 0: continue
        a, b = m[i]/d[i], m[i+1]/d[i]
        s = a*a + b*b
        if s > 9:
            tau = 3 / s**0.5; m[i] = tau*a*d[i]; m[i+1] = tau*b*d[i]
    def w(g):
        if g <= xs[0]: return ys[0] + (g - xs[0]) * d[0]
        if g >= xs[-1]: return ys[-1] + (g - xs[-1]) * d[-1]
        lo, hi = 0, n - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if xs[mid] <= g: lo = mid
            else: hi = mid
        i = lo; hh = h[i]; t = (g - xs[i]) / hh
        return ((2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*hh*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*hh*m[i+1])
    w.knots = list(zip(xs, ys, m))
    return w


def tangent_at(w, x):
    for kx, ky, km in w.knots:
        if abs(kx - x) < 1e-9: return km
    raise KeyError('no knot at %s' % x)


def make_prefix(A_default, A_prefix, w_default=None):
    """A prefix clock (camera only) equals the default curve EXACTLY outside its window; the window runs from the
    last shared anchor before the first difference to the first shared anchor after the last difference, and
    joins the default curve with the default's own tangents (C1, no kink)."""
    wd = w_default or make_w(A_default)
    D = {float(a[0]): float(a[1]) for a in A_default}
    P = [(float(a[0]), float(a[1])) for a in A_prefix]
    shared = [i for i, (x, y) in enumerate(P) if x in D and abs(D[x] - y) < 1e-9]
    diff = [i for i in range(len(P)) if i not in shared]
    if not diff: return wd
    i0 = max(i for i in shared if i < diff[0]); i1 = min(i for i in shared if i > diff[-1])
    x0, x1 = P[i0][0], P[i1][0]
    # the window ends must be knots of the default curve after hold easing too
    win = make_w([list(p) for p in P[i0:i1+1]], m_start=tangent_at(wd, x0), m_end=tangent_at(wd, x1))
    def w(g): return win(g) if x0 < g < x1 else wd(g)
    w.window = (x0, x1)
    return w


def build(M):
    """(w_default, {prefix: w}) for a map dict {anchors, prefix_anchors}."""
    wd = make_w(M['anchors'])
    return wd, {p: make_prefix(M['anchors'], A, wd) for p, A in M.get('prefix_anchors', {}).items()}
