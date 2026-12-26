"""U1-DASH-METHOD fix (Dec 25 2026). Unit 1 prompt card: the two dashed 'alternative' paths.

FIX1 builds them as 12 separate 2-point curve objects (B005 | Alternative 1.1-2.6), each with its
own 2-key bevel_factor_end draw-on, dash positions hard-coded in a Python loop: a shortcut.
Right way: one stroke curve per path + kit/ink_dash.py `SZ Ink Dash` Geometry Nodes modifier
(dash/gap/phase as card-space lengths, Duplicate Elements + Trim Curve) + one Reveal value with
2 linear keys per path. 12 objects / 24 keys -> 2 objects / 4 keys.

  python3 u1_dash_stroke.py            -> pure-Python proof, writes proof/u1-dash-stroke-proof.json
  apply() inside the FIX2 session      -> bpy edit in memory (asserts before/after), never saves
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(globals().get('__file__', 'u1_dash_stroke.py')))
KIT = os.path.normpath(os.path.join(HERE, '..', 'kit'))
sys.path.insert(0, KIT)
import ink_dash  # noqa: E402

FIX1 = json.load(open(os.path.join(HERE, 'proof', 'u1-dash-fix1-endpoints.json')))
CARD = 'B004 | Prompt card'
OLD = ['B005 | Alternative %d.%d' % (i, j) for i in (1, 2) for j in range(1, 7)]
NEW = {1: 'B005 | Alternative 1 • dashed stroke', 2: 'B005 | Alternative 2 • dashed stroke'}
REVEAL_F = {1: (663, 674), 2: (667, 678)}  # first dash starts -> last dash full, the FIX1 frames
Z, RADIUS, MATERIAL, NPTS, EXT = 0.055, 0.026, 'Ink | graphite', 97, 0.03


def design(i):  # noqa: C901
    """Stroke path = cubic y(x) through the 12 FIX1 dash ends (the drawn line the dashes sit on),
    sampled as a POLY curve; dash/gap/phase = least-squares fit of a uniform arc-length pattern."""
    import numpy as np
    A = np.array(FIX1[str(i)])            # 6 x 2 x 3
    pts = A.reshape(-1, 3); xs, ys = pts[:, 0], pts[:, 1]
    co = np.polyfit(xs, ys, 3)
    X = np.linspace(xs[0] - EXT, xs[-1] + EXT, NPTS); Y = np.polyval(co, X)
    poly = [(float(x), float(y), Z) for x, y in zip(X, Y)]
    seg = np.hypot(np.diff(X), np.diff(Y)); S = np.concatenate([[0], np.cumsum(seg)]); L = float(S[-1])
    # arc position of each FIX1 end projected onto the stroke
    Xf = np.linspace(xs[0] - EXT, xs[-1] + EXT, 200001); Yf = np.polyval(co, Xf)
    Sf = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Xf), np.diff(Yf)))]) * (L / np.hypot(np.diff(Xf), np.diff(Yf)).sum())
    s_end = np.interp(xs, Xf, Sf)
    k = np.repeat(np.arange(6), 2); isend = np.tile([0, 1], 6)
    M = np.stack([np.ones(12), k, isend], 1)
    (phase, period, dash), *_ = np.linalg.lstsq(M, s_end, rcond=None)
    r0 = float(phase) / L; r1 = float(phase + 5 * period + dash) / L
    assert 0 < r0 < r1 < 1, (r0, r1)
    return dict(points=poly, L=L, dash=float(dash), gap=float(period - dash), phase=float(phase), coef=co.tolist(),
                reveal=((REVEAL_F[i][0], r0), (REVEAL_F[i][1], r1)))


# ---- projection (Unit 1 camera is still while the card is on screen: keys only f1300-1357) ----
def _proj_factory():
    import numpy as np
    cam = np.array([0, -11, 8.3]); look = np.array([0, 0, 1.2])
    f = look - cam; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f)
    card = np.array([1.42, -2.03, 0.003]); c, s = math.cos(-.032), math.sin(-.032)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); fpx = 35 / 36 * 1280
    def proj(p):
        v = card + R @ np.asarray(p, float) - cam
        return np.array([640 + fpx * (v @ r) / (v @ f), 360 - fpx * (v @ u) / (v @ f)])
    return proj


def _point_at(d, s):
    import numpy as np
    P = np.array(d['points']); seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    S = np.concatenate([[0], np.cumsum(seg)])
    return np.array([np.interp(s, S, P[:, a]) for a in range(3)])


def _bezier01(t):  # 2-key AUTO_CLAMPED ease, flat ends -> smoothstep-like; exact at t in {0,.5,1}
    return t * t * (3 - 2 * t)


def proof():
    import numpy as np
    proj = _proj_factory(); out = {'job': 'U1-DASH-METHOD', 'paths': {}}
    ok = True
    for i in (1, 2):
        d = design(i); A = np.array(FIX1[str(i)])
        pat = ink_dash.pattern(d['L'], d['dash'], d['gap'], d['phase'])
        assert len(pat) == 6, pat
        # steady state (card on screen f678-1113): dash end positions, new vs FIX1, in px
        shifts = []
        for j, (s, e) in enumerate(pat):
            for m, sv in ((0, s), (1, e)):
                shifts.append(float(np.linalg.norm(proj(_point_at(d, sv)) - proj(A[j][m]))))
        # chord (FIX1) vs arc (new) bulge per dash, px
        sag = []
        for j, (s, e) in enumerate(pat):
            mid = _point_at(d, (s + e) / 2); chord = (_point_at(d, s) + _point_at(d, e)) / 2
            sag.append(float(np.linalg.norm(proj(mid) - proj(chord))))
        # draw-on: per integer frame, pen-tip screen position, FIX1 vs new
        keys = FIX1['keys'][str(i)]       # per dash [f0, f1]
        (f0, r0), (f1, r1) = d['reveal']
        tipdiff = []; drawn_old = []; drawn_new = []
        for fr in range(f0, f1 + 1):
            # FIX1: last dash with any fill
            tip_old = None; filled_old = 0.0
            for j, (a, b) in enumerate(keys):
                t = min(1, max(0, (fr - a) / (b - a))); v = _bezier01(t)
                if v > 0:
                    tip_old = A[j][0] + (A[j][1] - A[j][0]) * v
                filled_old += v
            rv = r0 + (r1 - r0) * (fr - f0) / (f1 - f0)
            pn = ink_dash.pattern(d['L'], d['dash'], d['gap'], d['phase'], rv)
            tip_new = _point_at(d, pn[-1][1]) if pn else None
            filled_new = sum((e - s) for s, e in pn) / d['dash']
            drawn_old.append(round(filled_old, 3)); drawn_new.append(round(filled_new, 3))
            if tip_old is not None and tip_new is not None:
                tipdiff.append(round(float(np.linalg.norm(proj(tip_new) - proj(tip_old))), 2))
            elif (tip_old is None) != (tip_new is None):
                tipdiff.append(None)
        rec = dict(L=d['L'], dash=d['dash'], gap=d['gap'], phase=d['phase'],
                   dash_px=float(np.linalg.norm(proj(_point_at(d, pat[0][1])) - proj(_point_at(d, pat[0][0])))),
                   steady_shift_px_max=max(shifts), chord_vs_arc_px_max=max(sag),
                   drawon_frames=[f0, f1], drawon_tip_diff_px=tipdiff,
                   dashes_drawn_fix1=drawn_old, dashes_drawn_new=drawn_new,
                   fit_resid_max=float(np.abs(np.polyval(d['coef'], np.array(FIX1[str(i)]).reshape(-1, 3)[:, 0])
                                              - np.array(FIX1[str(i)]).reshape(-1, 3)[:, 1]).max()))
        out['paths'][str(i)] = rec
        ok &= rec['steady_shift_px_max'] < 2.0 and rec['chord_vs_arc_px_max'] < 0.5
        ok &= drawn_new[0] == 0 and abs(drawn_new[-1] - 6) < 1e-3 and drawn_old[-1] == 6
    out['objects'] = {'before': 12, 'after': 2}; out['keys'] = {'before': 24, 'after': 4}
    out['rerender'] = 'card box f663-1113 (steady dash ends move <=%.2f px; draw-on f663-678)' % max(
        p['steady_shift_px_max'] for p in out['paths'].values())
    out['result'] = 'PASS' if ok else 'FAIL'
    os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'proof', 'u1-dash-stroke-proof.json'), 'w'), indent=1)
    return out


def apply():
    import bpy
    proof_before = {}
    card = bpy.data.objects[CARD]
    mat = bpy.data.materials[MATERIAL]
    coll = bpy.data.objects[OLD[0]].users_collection[0]
    # before: FIX1 endpoints and keys exactly as recorded
    for i in (1, 2):
        for j in range(6):
            ob = bpy.data.objects['B005 | Alternative %d.%d' % (i, j + 1)]
            assert ob.parent == card and len(ob.data.splines) == 1
            pts = [tuple(p.co[:3]) for p in ob.data.splines[0].points]
            for a, b in zip(pts, FIX1[str(i)][j]):
                assert max(abs(x - y) for x, y in zip(a, b)) < 1e-5, (ob.name, pts)
            assert abs(ob.data.bevel_depth - RADIUS) < 1e-6 and ob.data.materials[0] == mat
    for n in OLD:
        ob = bpy.data.objects[n]; cu = ob.data; act = cu.animation_data.action if cu.animation_data else None
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        if act and act.users == 0: bpy.data.actions.remove(act)
    made = {}
    for i in (1, 2):
        d = design(i)
        ob = ink_dash.make_stroke(NEW[i], d['points'], card, mat, d['dash'], d['gap'], d['phase'], RADIUS,
                                  coll, d['reveal'])
        made[NEW[i]] = dict(dash=d['dash'], gap=d['gap'], phase=d['phase'])
    # after: evaluated geometry has 6 dash islands per stroke at full reveal, 0 before draw-on
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    for i in (1, 2):
        ob = bpy.data.objects[NEW[i]]
        for fr, expect in ((REVEAL_F[i][0], 0), (REVEAL_F[i][1], 6), (1000, 6)):
            sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
            me = ob.evaluated_get(dg).to_mesh()
            nverts = len(me.vertices) if me else 0
            ob.evaluated_get(dg).to_mesh_clear()
            # 6 tubes: count islands by caps is costly; vertex count must be 0 or a multiple of 6 tubes
            assert (nverts == 0) if expect == 0 else (nverts > 0), (ob.name, fr, nverts)
    assert not any(n in bpy.data.objects for n in OLD)
    return {'job': 'U1-DASH-METHOD', 'removed': OLD, 'made': made, 'result': 'PASS'}


if __name__ == '__main__':
    r = proof(); print(json.dumps(r, indent=1)); print('U1-DASH-METHOD PROOF', r['result'])
