"""REV-U2-COMPARE-SET-INSTANCE-2 independent probes (synthetic dumps).
Imports the snapshot of compare_gen_fix1.py taken at review start so a
sibling edit mid-review cannot change what is judged."""
import importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    'cmp_snap', os.path.join(HERE, 'compare_snapshot.py'))
cmp_ = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp_)

F = 2748
CAM = 'Camera | Wide \u2192 Tray'
PROBE = 'Set | probe'
NORMS = (0.7675, 1.0411, 0.7675)   # live sign anisotropy
ORIGIN = [0.0, 4.1, -5.0]
dd = os.path.join(HERE, 'dump'); os.makedirs(dd, exist_ok=True)
chans = ['camera|lens', 'camera|sensor_width']
ch = np.tile([35.0, 36.0], (F, 1))
sets0 = cmp_.intended_sets()

def basis(norms=NORMS, rot=None, shear=0.0):
    B = np.diag(norms).astype(float)
    if rot is not None:
        B = rot @ B
    if shear:
        B[0, 1] += shear * norms[1]
        B[1, 1] = norms[1] * np.sqrt(max(0.0, 1 - shear * shear))
    return B

ROT90Z = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
PERM_XZ = np.array([[0., 0, 1], [0, 1, 0], [1, 0, 0]])  # det -1

def run(gen_keys, fix_keys, gen_mw=None, fix_mw=None, gen_col=None, fix_col=None,
        types_g=None, types_r=None, sets_over=None):
    """gen_keys/fix_keys: list of (key, basis3x3, origin3[, pres])"""
    def arr(items):
        ks = [CAM] + [k for k, *_ in items]
        mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(float)
        pres = np.ones((F, len(ks)), np.uint8)
        for j, it in enumerate(items, 1):
            mw[:, j, :, :3] = it[1]; mw[:, j, :, 3] = it[2]
            if len(it) > 3 and it[3] is not None:
                pres[:, j] = it[3]
        return ks, mw
    kg, mwg = arr(gen_keys); kr, mwr = arr(fix_keys)
    if gen_mw is not None: gen_mw(mwg, kg)
    if fix_mw is not None: fix_mw(mwr, kr)
    colg = np.ones((F, len(kg), 4)); colr = np.ones((F, len(kr), 4))
    if gen_col: gen_col(colg, kg)
    if fix_col: fix_col(colr, kr)
    tg = {k: ('CAMERA' if k == CAM else 'FONT') for k in kg}
    tr = {k: ('CAMERA' if k == CAM else 'FONT') for k in kr}
    tg.update(types_g or {}); tr.update(types_r or {})
    presg = np.ones((F, len(kg)), np.uint8); presr = np.ones((F, len(kr)), np.uint8)
    for j, it in enumerate(gen_keys, 1):
        if len(it) > 3 and it[3] is not None: presg[:, j] = it[3]
    for j, it in enumerate(fix_keys, 1):
        if len(it) > 3 and it[3] is not None: presr[:, j] = it[3]
    cmp_._write_dump(dd, 'gen', kg, tg, chans,
                     mwg.reshape(F, len(kg), 12), colg, presg, ch)
    cmp_._write_dump(dd, 'fix1', kr, tr, chans,
                     mwr.reshape(F, len(kr), 12), colr, presr, ch)
    sets = dict(sets0, labels={}, flights={}, flight_subtree={},
                p1_objects=[], p1_subtree=set(), fade_members=set(),
                fa_j22=set(), set_members={PROBE},
                set_basis_norms={PROBE: list(NORMS)},
                set_origin={PROBE: list(ORIGIN)})
    sets.update(sets_over or {})
    rep = cmp_.compare(dd, sets=sets, require_fixes=True)
    req = [r for r in rep['required'] if r['fix'] == 'U2-SET-LINK']
    bad = [r for r in rep['unmapped'] if str(r.get('key', '')).startswith(PROBE)]
    return req, bad

SHRUNK = basis((1e-4, 1e-4, 1e-4))
GOOD = basis()
results = []
def case(tag, want_req_ok, want_bad, *a, **kw):
    try:
        req, bad = run(*a, **kw)
        got_req = bool(req) and all(r['ok'] for r in req)
        got_bad = sorted(r['kind'] for r in bad)
        ok = (got_req == want_req_ok and got_bad == want_bad)
        results.append(ok)
        print('%-58s req_ok=%s (want %s) bad=%s (want %s) %s'
              % (tag, got_req, want_req_ok, got_bad, want_bad,
                 'OK' if ok else '<<< MISS'))
        for r in req:
            if not r['ok']:
                print('    req FAIL:', r['check'][:160])
    except Exception as exc:
        results.append(False)
        print('%-58s CRASH %s: %s <<< MISS' % (tag, type(exc).__name__, exc))

M = lambda B=GOOD, o=ORIGIN, p=None: (PROBE, B, o, p)
D2 = lambda B=GOOD, o=ORIGIN, p=None: (PROBE + '#2', B, o, p)
D3 = lambda B=GOOD, o=ORIGIN, p=None: (PROBE + '#3', B, o, p)
case('correct anisotropic, FIX1 shrunk', True, [], [M()], [M(SHRUNK)])
for ax in range(3):
    n = list(NORMS); n[ax] *= 0.5
    case('squash axis %d member' % ax, False, [], [M(basis(n))], [M(SHRUNK)])
    n = list(NORMS); n[ax] *= -1
    case('reflection axis %d gen-only member' % ax, False, [],
         [M(basis(n))], [])
case('shear gen-only member (norms preserved)', False, [],
     [M(basis(shear=0.5))], [])
case('FIX1-only rendered #2', False, ['presence'],
     [M()], [M(SHRUNK), D2(GOOD)])
case('FIX1-only dark #2', True, [], [M()], [M(SHRUNK), D2(SHRUNK)])
case('GEN-only recoloured #2', False, [],
     [M(), D2()], [M(SHRUNK)],
     gen_col=lambda c, ks: c.__setitem__((slice(None), ks.index(PROBE + '#2'), 0), 0.5))
case('GEN-only correct #2', True, [], [M(), D2()], [M(SHRUNK)])
case('extra GEN-only #3 duplicate, correct pose/colour', False, [],
     [M(), D2(), D3()], [M(SHRUNK), D2(SHRUNK)])
case('rotated 90deg GEN-only member (norms/det/orth ok)', False, [],
     [M(basis(rot=ROT90Z))], [])
case('permuted x/z columns member, both dumps', False, [],
     [M(basis(rot=PERM_XZ))], [M(SHRUNK)])
case('rotated 90deg member, both dumps (direction vs FIX1)', False, [],
     [M(basis(rot=ROT90Z))], [M(SHRUNK)])
case('GEN-only member recoloured (no FIX1 reference)', False, [],
     [M()], [], gen_col=lambda c, ks: c.__setitem__((slice(None), 1, 0), 0.5))
case('NaN matrix one frame member',
     False, ['matrix'], [M()], [M(SHRUNK)],
     gen_mw=lambda mw, ks: mw.__setitem__((100, 1, 0, 0), np.nan))
case('NaN colour GEN-only #2', False, [],
     [M(), D2()], [M(SHRUNK)],
     gen_col=lambda c, ks: c.__setitem__((slice(None), ks.index(PROBE + '#2'), 1), np.nan))
case('#2 origin shifted only', False, [],
     [M(), D2(o=[0.01, 4.1, -5.0])], [M(SHRUNK), D2(SHRUNK)])
case('member squash one frame only (f100)', False, [],
     [M()], [M(SHRUNK)],
     gen_mw=lambda mw, ks: mw.__setitem__((99, 1, 0, 0), 0.3))
case('#2 rendered in FIX1 too (both full size)', False, [],
     [M(), D2()], [M(SHRUNK), D2(GOOD)])
case('member missing GEN, #2 correct GEN-only', False, ['presence'],
     [D2()], [M(SHRUNK)])
case('hand-built origin malformed (string)', False, [],
     [M()], [M(SHRUNK)], sets_over=dict(set_origin={PROBE: 'here'}))
case('hand-built basis tuple norms', True, [],
     [M()], [M(SHRUNK)], sets_over=dict(set_basis_norms={PROBE: NORMS}))
print('PROBES %d/%d as wanted' % (sum(results), len(results)))
