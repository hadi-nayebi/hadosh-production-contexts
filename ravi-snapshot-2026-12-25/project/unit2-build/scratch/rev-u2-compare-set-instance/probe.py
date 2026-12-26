"""Reviewer probes for U2-COMPARE-SET-INSTANCE (REV, Dec 25 2026).
Novel shapes not in builder selftest:
 A anisotropic squash of declared member (max basis = declared, one axis 0.5/0.2)
 B FIX1-only rendered #2 instance of declared member, absent in GEN
 C GEN-only recoloured #2 instance at declared pose
 D gen-only declared member reflected (negative basis column)
Controls: correct, uniform wrong scale, base recolour, undeclared mesh, shifted.
Judge per key: unmapped kinds + U2-SET-LINK required rows (synthetic pair
lacks dissolve/FA-J22 by construction)."""
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/projects/section-zero-blender/unit2-build'))
import numpy as np
import compare_gen_fix1 as C

dd = os.path.expanduser('~/workspace/projects/section-zero-blender/'
                        'unit2-build/scratch/rev-u2-compare-set-instance/dump')
os.makedirs(dd, exist_ok=True)
F = 2748
cam = 'Camera | Wide \u2192 Tray'
probe = 'Set | probe'
chans = ['camera|lens', 'camera|sensor_width']
ch = np.tile([35.0, 36.0], (F, 1))
sets0 = C.intended_sets()

def case(gen_keys, fix_keys, declared=True):
    """gen_keys/fix_keys: {key: dict(basis=diag3, col=float, pres=int, shift=float)}"""
    for side, spec in (('gen', gen_keys), ('fix1', fix_keys)):
        ks = [cam] + list(spec)
        mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
        mw[:, 1:, 2, 3] = -5.0
        pres = np.ones((F, len(ks)), np.uint8)
        col = np.ones((F, len(ks), 4))
        for k, v in spec.items():
            i = ks.index(k)
            mw[:, i, :, :3] = np.diag(v.get('basis', (1.041,) * 3))
            mw[:, i, 0, 3] += v.get('shift', 0.0)
            col[:, i, 0] = v.get('col', 1.0)
            pres[:, i] = v.get('pres', 1)
        types = {k: ('CAMERA' if k == cam else 'FONT') for k in ks}
        C._write_dump(dd, side, ks, types, chans,
                      mw.reshape(F, len(ks), 12), col, pres, ch)
    sets = dict(sets0, labels={}, flights={}, flight_subtree={},
                p1_objects=[], p1_subtree=set(), fade_members=set(),
                fa_j22=set(),
                set_members={probe} if declared else set(),
                set_scale={probe: 1.041} if declared else {},
                set_origin={probe: [0.0, 0.0, -5.0]} if declared else {})
    return C.compare(dd, sets=sets, require_fixes=True)

def judge(rep, key=probe):
    bad = sorted(r['kind'] for r in rep['unmapped'] if r.get('key') == key)
    req = [r['ok'] for r in rep['required'] if r['fix'] == 'U2-SET-LINK'
           and r['check'].startswith(key + ' ')]
    notes = sorted(f for f, v in rep['mapped'].items()
                   for r in v['rows'] if r['key'] == key)
    return bad, req, notes

shrunk = {probe: dict(basis=(1e-4,) * 3)}
good = {probe: dict()}

tests = []
def show(tag, rep, key=probe):
    bad, req, notes = judge(rep, key)
    print('%-44s bad=%s req=%s notes=%s' % (tag, bad, req, notes))
    tests.append((tag, bad, req, notes))

show('control correct', case(good, shrunk))
show('control uniform wrong scale 0.5',
     case({probe: dict(basis=(0.5,) * 3)}, shrunk))
show('control base recolour 0.5', case({probe: dict(col=0.5)}, shrunk))
show('control shifted 0.01', case({probe: dict(shift=0.01)}, shrunk))
show('control undeclared mesh/font gen', case(good, {}, declared=False))
# A anisotropic squash: max column norm == declared 1.041, other axes squashed
show('A squash diag(0.5,1.041,1.041)',
     case({probe: dict(basis=(0.5, 1.041, 1.041))}, shrunk))
show('A squash diag(1.041,0.2,0.2)',
     case({probe: dict(basis=(1.041, 0.2, 0.2))}, shrunk))
show('A squash gen-only diag(0.5,1.041,1.041)',
     case({probe: dict(basis=(0.5, 1.041, 1.041))}, {}))
# B FIX1-only rendered #2 instance (full size in FIX1, absent GEN)
rep = case(good, {probe: dict(basis=(1e-4,) * 3),
                  probe + '#2': dict(basis=(1.041,) * 3)})
show('B fix1-only rendered #2 (base)', rep)
show('B fix1-only rendered #2 (#2 key)', rep, probe + '#2')
# C GEN-only recoloured #2 at declared pose
rep = case({probe: dict(), probe + '#2': dict(col=0.5)}, shrunk)
show('C gen-only recoloured #2 (#2 key)', rep, probe + '#2')
# D gen-only reflected member
show('D gen-only reflected diag(-1.041,1.041,1.041)',
     case({probe: dict(basis=(-1.041, 1.041, 1.041))}, {}))
show('D reflected both-present',
     case({probe: dict(basis=(-1.041, 1.041, 1.041))}, shrunk))
