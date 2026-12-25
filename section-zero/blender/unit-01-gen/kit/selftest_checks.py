"""kit/selftest_checks.py: prove the unit builder's CHECKS before Blender runs them (CHECK-SELFTEST-REF, Dec 25 2026).

    python3 kit/selftest_checks.py [SPEC_DIR] [--relist]   (default unit1-build/spec; exit 1 on FAIL)
    build_unit.main() calls run(spec_dir) first and refuses to start unless it passes.

Every expectation build_unit.verify_* asserts comes from kit/check_expect (the same functions run in Blender).
Here each one is run, in plain Python, against
  POSITIVE control  the approved reference (FIX1 evaluated dump unit1-fix2/proof/dump-fix1.json, the approved
                    dash proof u1-dash-stroke-proof.json, the spec) -> must PASS;
  NEGATIVE controls known-bad versions of the expectation, including the three wrong expectations that stopped the
                    GEN build on Dec 25 00:58-01:06 -> each must FAIL.
Plus the re-list (unit1-inventory/recheck_gen/recheck.py) own selftest: synthetic-good from the spec passes, every
known-bad mutation is caught.
Why: three of four GEN build stops that night were the check being wrong, each found one Blender session at a time
on the critical path. A check is code; it needs a positive and a negative control before it gates anything.
"""
import copy, json, math, os, sys, time
import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import spec_eval as E      # noqa: E402
import check_expect as X   # noqa: E402
import ink_dash            # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)
CAM_PX = 0.05              # camera rig vs FIX1 keyed camera (roundtrip D tolerance)
PEN_TOL = 2e-5             # pencil tip/eraser world points vs FIX1 dump (outside the drawing span)


def _load(d):
    L = lambda n: json.load(open(os.path.join(d, n + '.json')))
    S = dict(layout=L('layout'), anim=L('anim'), camera=L('camera'), assets=L('assets'), sets=L('sets'))
    S['hide'] = L('u1-hide-render') if os.path.exists(os.path.join(d, 'u1-hide-render.json')) else None
    S['dash'] = json.load(open(P(S['assets']['procedural'][0]['spec']))) if S['assets'].get('procedural') else None
    S['dash_proof'] = json.load(open(P('unit1-fix2', 'proof', 'u1-dash-stroke-proof.json')))['paths']
    S['ref'] = json.load(open(P('unit1-fix2', 'proof', 'dump-fix1.json')))
    S['pencil_ref'] = json.load(open(P('unit1-build', 'proof', 'pencil-ref.json')))
    return S


# ------------------------------------------------------------------ checks: (S, expectation provider) -> (ok, evidence)
def chk_composition(S, targets=X.composition_targets, frames=X.PROOF_FRAMES):
    lay, anim, ref = S['layout'], S['anim'], S['ref']
    names = X.composition_names(lay)
    span = X.rig_drawing_span(S['pencil_ref'])
    inside = [f for f in frames if span[0] <= f <= span[1]]
    if inside:
        return False, dict(proof_frames_inside_rig_span=inside, span=span)
    bad, worst, missing, n = [], 0.0, [], 0
    for f in frames:
        fr = ref['per_frame'].get(str(f))
        if fr is None:
            return False, dict(no_reference_frame=f)
        W = targets(lay, anim, f, names)
        for nm in names:
            if X.composition_intended(lay, nm, f):
                continue
            o = fr['objects'].get(nm)
            if o is None:
                missing.append(nm); continue
            e = float(np.abs(W[nm] - np.array(o['mw'])).max()); n += 1
            worst = max(worst, e)
            if e > X.COMP_TOL:
                bad.append((f, nm, round(e, 6)))
    return (not bad and not missing), dict(compared=n, worst=worst, bad=len(bad), first_bad=bad[:6], missing=missing[:6])


def chk_camera(S, rig_matrix=E.camera_rig_matrix, frames=X.PROOF_FRAMES):
    cam, lay, ref = S['camera'], S['layout'], S['ref']
    cn = [n for n, o in lay['objects'].items() if o['type'] == 'CAMERA'][0]
    worst = (0.0, None)
    for f in frames:
        fr = ref['per_frame'][str(f)]['objects']
        A = np.array(fr[cn]['mw']); B = rig_matrix(cam, f)
        for nm, o in fr.items():
            if nm == cn: continue
            p = np.array(o['mw'])[:3, 3]
            a = E.project(A, p)
            if a is None or not (-100 < a[0] < 1380 and -100 < a[1] < 820): continue
            b = E.project(B, p)
            e = 1e9 if b is None else float(np.abs(a - b).max())
            if e > worst[0]: worst = (e, f)
    return worst[0] <= CAM_PX, dict(worst_px=worst[0], frame=worst[1], tol=CAM_PX)


def chk_pencil(S, pref=None):
    """pencil-ref.json (what verify_pencil asserts the built pencil against) vs the FIX1 evaluated dump at proof
    frames inside the pencil assert range and outside the drawing span."""
    pr = pref or S['pencil_ref']; ref = S['ref']
    lo, hi = pr['asserts']['frames']; span = X.rig_drawing_span(pr)
    fr_ = [f for f in X.PROOF_FRAMES if lo <= f <= hi and not (span[0] <= f <= span[1])]
    if not fr_:
        return False, 'no proof frame to compare the pencil reference with'
    worst = 0.0
    for f in fr_:
        o = ref['per_frame'][str(f)]['objects']
        tip = np.array(o[pr['pencil']]['mw'])[:3, 3]
        er = (np.array(o[pr['tilt_child']]['mw']) @ np.array([0, 0, pr['eraser_local_z'], 1.0]))[:3]
        r = pr['frames'][str(f)] if str(f) in pr['frames'] else pr['frames'][f]
        worst = max(worst, float(np.abs(tip - np.array(r['tip'])).max()), float(np.abs(er - np.array(r['eraser'])).max()))
    return worst <= PEN_TOL, dict(frames=fr_, worst=worst, tol=PEN_TOL)


def chk_dash(S, expectations=X.dash_expectations):
    if S['dash'] is None:
        return True, 'unit has no ink-dash strokes'
    try:
        tab = expectations(S['dash'], S['dash_proof'])
    except AssertionError as e:
        return False, dict(expectation_raised=str(e)[:200])
    bad, n = [], 0
    for i, st in enumerate(S['dash']['strokes'], 1):
        pe = S['dash_proof'][str(i)]; f0, f1 = pe['drawon_frames']
        for f in ink_dash.check_frames(st):          # every frame verify_dash measures must have an expectation
            exp = tab.get(st['name'], {}).get(f)
            if f0 <= f <= f1:
                want = X.dash_reference_islands(pe, f)
            else:
                want = int(pe['dashes_drawn_fix1'][0] if f < f0 else pe['dashes_drawn_fix1'][-1])
            n += 1
            if exp != want:
                bad.append((st['name'][-30:], f, exp, want))
    return not bad, dict(compared=n, bad=bad[:8])


def _built_hidden_model(S, plan, f):
    """What the built scene's render-hidden listing is made of, from the build's own declarations: every keyed
    carrier inside its runs + every object a kit rig declares with base hide_render True (never keyed)."""
    decl = X.camera_rig_objects(S['camera']['rig'])
    return {n for n, r in list(plan['keyed'].items()) + list(plan['driven'].items()) if E.in_runs(r, f)} | \
           {n for n, o in decl.items() if o['hide_render']}


def chk_hide(S, listing=None):
    if S['hide'] is None:
        return True, 'unit has no hide layer'
    listing = listing or (lambda plan, f: X.hide_listing(plan, X.rig_helpers(S['camera']), f))
    dm = S['sets']['groups'].get('rigged_assets', {}).get('dictionary', {}).get('members', [])
    plan = E.hide_plan(S['hide'], S['assets'], S['sets'], S['dash'] or dict(replaces=[], strokes=[]), dm)
    bad = []
    # (a) the expected listing accounts for every object the build makes render-hidden
    for f in X.HIDE_FRAMES:
        want, model = listing(plan, f), _built_hidden_model(S, plan, f)
        if want != model:
            bad.append(('listing', f, sorted(model - want)[:4], sorted(want - model)[:4]))
    # (b) helpers are static: no hide keys planned on them
    for n in X.rig_helpers(S['camera']):
        if n in plan['keyed'] or n in plan['driven']:
            bad.append(('rig helper keyed', n))
    # (c) the hide runs agree with the reference: FIX1 at HIDE_FRAMES rendered nothing for objects inside their runs
    #     (FIX1 hid by hide_render or by ~0 world scale), and showed the ones outside (intended: sign hold f1124+)
    lay, ref = S['layout'], S['ref']
    rb = []
    for nm, v in S['hide']['objects'].items():
        for f in X.HIDE_FRAMES:
            fr = ref['per_frame'].get(str(f), {}).get('objects', {})
            if nm not in fr or X.composition_intended(lay, nm, f):
                continue
            m = np.array(fr[nm]['mw'])[:3, :3]
            gone = bool(fr[nm].get('hide')) or float(np.linalg.norm(m, axis=0).min()) < 1e-3
            if gone != E.in_runs(v['hidden_runs'], f):
                rb.append((nm, f, 'FIX1 gone' if gone else 'FIX1 shown'))
    bad += [('runs vs FIX1',) + r for r in rb]
    return not bad, dict(keyed=len(plan['keyed']), helpers=sorted(X.rig_helpers(S['camera'])), bad=bad[:8], n_bad=len(bad))


def chk_relist(S):
    rd = P('unit1-inventory', 'recheck_gen')
    if not os.path.exists(os.path.join(rd, 'recheck.py')):
        return True, 'no re-list for this unit'
    sys.path.insert(0, rd)
    import recheck as RC
    Sp = RC.spec_all(); Ex = RC.expected(Sp)
    INV = RC.J('unit1-inventory/INV-METHOD-U1.json'); REV = RC.J('unit1-inventory/REV-INV-U1.json')
    st = RC.selftest(Sp, Ex, INV, REV)
    bad = [d for d, ok, ev in st if not ok]
    return not bad, dict(selftest='%d/%d' % (len(st) - len(bad), len(st)), failed=bad)


# ------------------------------------------------------------------ known-bad expectations (negative controls)
def _hybrid_targets(lay, anim, f, names):
    """Dec 25 00:58 wrong expectation: rig subtree composed from layout+anim (re-parented root + replaced channels)."""
    return E.world_matrices(lay, anim, f, names)


def _shared6_dash(ds, proof):
    """Dec 25 01:01 wrong expectation: '6 tubes at f674 and f678' for both strokes."""
    return {st['name']: {f: (6 if f in (674, 678) else ink_dash.expected_islands(st, proof[str(i)]['L'], f))
                         for f in ink_dash.check_frames(st)} for i, st in enumerate(ds['strokes'], 1)}


def _no_helpers_listing(plan, f):
    """Dec 25 01:05 wrong expectation: render-hidden listing = keyed carriers only (camera rails missing)."""
    return X.hide_listing(plan, set(), f)


def _no_eps_dash(ds, proof):
    """Mirror without the node group's 1e-6 zero-length cutoff (U1-GEN-DASH second bug)."""
    old = ink_dash.EPS; ink_dash.EPS = 0.0
    try:
        return X.dash_expectations(ds, proof)
    finally:
        ink_dash.EPS = old


def _hybrid_pencil_ref(S):
    pr = copy.deepcopy(S['pencil_ref'])
    for f in list(pr['frames']):
        W = E.world_matrices(S['layout'], S['anim'], int(f), [pr['pencil'], pr['tilt_child']])
        pr['frames'][f]['tip'] = [float(x) for x in W[pr['pencil']][:3, 3]]
    return pr


def _shifted_rig(cam, f):
    c = copy.deepcopy(cam); c['rig']['end'] = [c['rig']['end'][0] + 0.02, c['rig']['end'][1], c['rig']['end'][2]]
    return E.camera_rig_matrix(c, f)


def run(spec_dir=None, verbose=False, relist=False):
    """relist=False is the build gate (build_unit's own verify_* expectations, ~10 s). relist=True also runs the
    re-list selftest (~100 s; a re-list check is not a build check, so it does not gate the build)."""
    t0 = time.time()
    S = _load(spec_dir or P('unit1-build', 'spec'))
    res = []

    def pos(name, fn):
        try:
            ok, ev = fn()
        except Exception as e:            # an expectation that crashes on the reference is a failing check
            ok, ev = False, 'raised %r' % e
        res.append(dict(kind='reference must PASS', check=name, ok=bool(ok), evidence=ev))

    def neg(name, fn):
        try:
            caught, ev = fn()
            caught = not caught
        except Exception as e:
            caught, ev = True, 'raised %r' % e
        res.append(dict(kind='known-bad must FAIL', check=name, ok=bool(caught), evidence=ev))
    pos('composition (proof frames vs FIX1 evaluated dump)', lambda: chk_composition(S))
    pos('camera rig vs FIX1 keyed camera', lambda: chk_camera(S))
    pos('pencil reference vs FIX1 evaluated dump', lambda: chk_pencil(S))
    pos('dash islands vs approved stroke / FIX1 ends', lambda: chk_dash(S))
    pos('hide_render listing incl. rig helpers; runs vs FIX1', lambda: chk_hide(S))
    if relist:
        pos('re-list selftest (synthetic good + mutations)', lambda: chk_relist(S))
    neg('KNOWN-BAD 00:58 pencil parts expected from hybrid layout+anim', lambda: chk_composition(S, _hybrid_targets))
    neg('KNOWN-BAD proof frame inside the pencil drawing span', lambda: chk_composition(S, frames=(1, 560, 1356)))
    neg('KNOWN-BAD pencil reference from hybrid layout', lambda: chk_pencil(S, _hybrid_pencil_ref(S)))
    neg('KNOWN-BAD 01:01 dash "6 at f674/f678" for both strokes', lambda: chk_dash(S, _shared6_dash))
    neg('KNOWN-BAD dash mirror without the 1e-6 cutoff', lambda: chk_dash(S, _no_eps_dash))
    neg('KNOWN-BAD 01:05 hide listing without the camera rails', lambda: chk_hide(S, _no_helpers_listing))
    neg('KNOWN-BAD camera rig end moved 0.02 u', lambda: chk_camera(S, _shifted_rig))
    failed = [r['check'] for r in res if not r['ok']]
    out = dict(verdict='PASS' if not failed else 'FAIL', passed=len(res) - len(failed), total=len(res),
               failed=failed, seconds=round(time.time() - t0, 2), results=res)
    if verbose:
        for r in res:
            print('%-4s %-19s %s :: %s' % ('ok' if r['ok'] else 'FAIL', r['kind'], r['check'], json.dumps(r['evidence'], default=str)[:260]))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    o = run(args[0] if args else None, verbose=True, relist='--relist' in sys.argv)
    os.makedirs(P('unit1-build', 'proof'), exist_ok=True)
    json.dump(o, open(P('unit1-build', 'proof', 'selftest-checks.json'), 'w'), indent=1, default=str)
    print('SELFTEST CHECKS', o['verdict'], '%d/%d' % (o['passed'], o['total']), '%.1fs' % o['seconds'], o['failed'] or '')
    sys.exit(0 if o['verdict'] == 'PASS' else 1)
