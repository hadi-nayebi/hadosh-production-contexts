"""U1-SCENE-FROM-CODE pure-Python round-trip proof: the layered spec reproduces Unit 1 FIX1 on every frame 1-1356,
except the rows listed as intended fixes. No Blender. Writes unit1-build/proof/roundtrip.json; exit 1 on FAIL.

Checks
 A. every animated channel (object, curve data, shape key, material) : spec value vs FIX1 F-curve value, every frame
 B. every static channel (dead keys removed)                          : static value vs FIX1 F-curve, every frame
 C. dictionary rig (U1-DICT-CONTROL): driver F-curve(control F-curve(f)) vs FIX1, every frame
 D. camera rig (U1-CAM-RIG): all 748 object rest points projected through rig camera vs FIX1 keyed camera, every frame
 E. composition: layout + anim world matrices vs Blender-evaluated world matrices at f1,300,700,1016,1100,1356
Tolerances: identity rows 1e-6 (float32 floor); sparse-key fixes 1e-5 u / scale (kit/sparse_keys TOL_*; ~1e-3 px);
camera 0.05 px; composition 2e-5 u (dump matrices are rounded to 6 decimals).
"""
import json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa
import spec_eval as E    # noqa
P = lambda *a: os.path.join(ROOT, *a)
FR = range(1, 1357)
INTENDED = {  # fix -> (frames where a difference is intended, max allowed elsewhere)
    'U1-ARC-SIGN': ((1124, 1356), 1e-5),      # sign holds full size instead of shrinking (Hadi Dec 22 rule)
}
TOL_ID, TOL_FIX = 1e-6, 1e-5


def L(n):
    return json.load(open(P('unit1-build', 'spec', n + '.json')))


def main():
    keys = json.load(open(P('unit1-fix2', 'keys-FIX1.json')))
    anim, look, layout, cam = L('anim'), L('look'), L('layout'), L('camera')
    drig = L('dictionary_rig')
    fix1 = {(a, fc['path'], fc['index']): fc for a, fcs in keys['actions'].items() for fc in fcs}

    def fx(a, p, i, f):
        fc = fix1[(a, p, i)]
        return S.eval_fcurve([dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo']) for k in fc['keys']], f,
                             fc['extend'] if fc['extend'] != 0 else 'CONSTANT')
    rows, fails = [], []

    def check(kind, c, getv):
        worst, wf, outside = 0.0, None, 0.0
        intended = INTENDED.get(c.get('fix'))
        for f in FR:
            d = abs(getv(f) - fx(c['action'], c['path'], c['index'], f))
            if d > worst: worst, wf = d, f
            if not (intended and intended[0][0] <= f <= intended[0][1]):
                outside = max(outside, d)
        tol = TOL_ID if (c.get('fix') in (None, 'U1-CLEAN-CHANNELS', 'U1-DICT-CONTROL') or c.get('source') == 'FIX1') else TOL_FIX
        ok = outside <= tol
        r = dict(check=kind, owner=c['owner'], path=c['path'], index=c['index'], fix=c.get('fix'), max_diff=worst,
                 worst_frame=wf, max_diff_outside_intended=outside, tol=tol, ok=ok,
                 intended_frames=intended[0] if intended else None)
        rows.append(r)
        if not ok: fails.append(r)
    for c in anim['channels']:
        check('A anim', c, lambda f, c=c: E.ch_value(c, f))
    for c in look['params']:
        check('A look', c, lambda f, c=c: E.ch_value(c, f))
    for s in anim['static']:
        check('B static', s, lambda f, s=s: s['value'])
    # C dictionary rig
    for prop, r in drig['rig'].items():
        ck = [S.key(k[0], k[1], {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[int(k[2])], (k[3], k[4]), (k[5], k[6])) for k in r['control_keys']]
        for c in r['channels']:
            dk = [S.key(k[0], k[1], {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[int(k[2])], (k[3], k[4]), (k[5], k[6])) for k in c['driver_keys']]
            cc = dict(c, owner=c['owner'][1], fix='U1-DICT-CONTROL')
            check('C dict rig:' + prop, cc, lambda f, dk=dk, ck=ck: S.eval_fcurve(dk, S.eval_fcurve(ck, f), 'CONSTANT'))
    # D camera
    inv = json.load(open(P('unit1-inventory', 'inv_method', 'dump-FIX1.json')))
    pts = [np.array(o['world_loc']) for o in inv['objects'] if o['type'] != 'CAMERA']
    CA = 'Camera | Wide → TrayAction'
    worst = (0.0, None)
    for f in FR:
        loc = [fx(CA, 'location', i, f) for i in range(3)]; rot = [fx(CA, 'rotation_euler', i, f) for i in range(3)]
        A = E.trs(loc, rot, [1, 1, 1]); B = E.camera_rig_matrix(cam, f)
        for p in pts:
            a = E.project(A, p)
            if a is None or not (-100 < a[0] < 1380 and -100 < a[1] < 820): continue
            b = E.project(B, p)
            e = 1e9 if b is None else float(np.abs(a - b).max())
            if e > worst[0]: worst = (e, f)
    camrow = dict(check='D camera rig', points=len(pts), frames=len(FR), worst_px=worst[0], worst_frame=worst[1],
                  tol=0.05, ok=worst[0] <= 0.05)
    if not camrow['ok']: fails.append(camrow)
    # E composition at evaluated frames. Objects re-rigged by U1-PENCIL-PATH are composed with their FIX1 layout
    # (kept in the fix1_* fields) here; the rigged result is proven by the pencil proof and asserted in the build.
    import copy
    lay1 = copy.deepcopy(layout)
    for n, o in lay1['objects'].items():
        if 'fix1_parent' in o:
            o.update(parent=o['fix1_parent'], mpi=o['fix1_mpi'], loc=o['fix1_loc'], rot_euler=o['fix1_rot_euler'])
    ev = json.load(open(P('unit1-fix2', 'proof', 'dump-fix1.json')))
    comp = []
    for fs, fr in ev['per_frame'].items():
        f = int(fs)
        W = E.world_matrices(lay1, anim, f)
        for n, o in fr['objects'].items():
            if layout['objects'][n]['type'] == 'CAMERA': continue
            d = float(np.abs(W[n] - np.array(o['mw'])).max())
            intended = n == 'B007 | On the back bench' or layout['objects'][n]['parent'] in (
                'B007 | On the back bench', 'Models | base', 'Models | panel', 'Models | body')
            comp.append(dict(frame=f, object=n, diff=d, intended=bool(intended and f >= 1124)))
    bad = [c for c in comp if not c['intended'] and c['diff'] > 2e-5]
    comprow = dict(check='E composition', compared=len(comp), worst=max(comp, key=lambda c: c['diff'] if not c['intended'] else 0),
                   intended_rows=[c for c in comp if c['intended']][:20], n_bad=len(bad), bad=sorted(bad, key=lambda c: -c['diff'])[:40],
                   tol=2e-5, ok=not bad)
    if bad: fails.append(dict(check='E composition', n_bad=len(bad)))
    # G desk-word glint (LIB-DESKWORDS): instancer attribute 'glint' + rest == FIX1 material value, every frame
    dwj = json.load(open(P('unit1-build', 'spec', 'desk_words.json')))['glint']
    gk = [S.key(k[0], k[1], {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[int(k[2])], (k[3], k[4]), (k[5], k[6])) for k in dwj['keys']]
    gc = [c for c in look['params'] if c.get('replaced_by') == 'LIB-DESKWORDS'][0]
    check('G glint', dict(gc, fix='LIB-DESKWORDS'), lambda f: S.eval_fcurve(gk, f, 'CONSTANT') + dwj['rest'])
    # F pencil reference for the build-session asserts (U1-PENCIL-PATH): FIX1 tip + eraser world points, reveal
    rig = [r for r in anim['rigs'] if r['job'] == 'U1-PENCIL-PATH'][0]
    ps = json.load(open(P(rig['spec'])))
    bev = [c for c in anim['channels'] if c['owner'] == ps['stroke'] and c['path'] == 'bevel_factor_end'][0]
    ref = dict(job='U1-PENCIL-PATH', from_='FIX1 keys via the spec (layout fix1_* + anim reference channels)',
               eraser_local_z=2.05, pencil=ps['pencil'], tilt_child=ps['tilt_child'], stroke=ps['stroke'],
               asserts=rig['asserts'], frames={})
    for f in range(rig['asserts']['frames'][0], rig['asserts']['frames'][1] + 1):
        W = E.world_matrices(lay1, anim, f, [ps['pencil'], ps['tilt_child']])
        tip = W[ps['pencil']][:3, 3]; er = (W[ps['tilt_child']] @ np.array([0, 0, 2.05, 1.0]))[:3]
        ref['frames'][f] = dict(tip=[float(x) for x in tip], eraser=[float(x) for x in er], reveal=float(E.ch_value(bev, f)))
    json.dump(ref, open(P('unit1-build', 'proof', 'pencil-ref.json'), 'w'), indent=0)
    out = dict(verdict='PASS' if not fails else 'FAIL', frames=[1, 1356],
               counts=dict(channels=len(rows), fails=len(fails)), camera=camrow, composition=comprow,
               fix_rows=[r for r in rows if r['fix']], fails=fails, all_rows=rows)
    os.makedirs(P('unit1-build', 'proof'), exist_ok=True)
    json.dump(out, open(P('unit1-build', 'proof', 'roundtrip.json'), 'w'), indent=1, default=float)
    print('ROUNDTRIP', out['verdict'], 'channels', len(rows), 'fails', len(fails))
    print('camera worst px %.4f f%s' % worst)
    print('composition compared', len(comp), 'bad', len(bad), 'worst', comprow['worst'])
    for r in fails[:30]: print('FAIL', {k: r.get(k) for k in ('check', 'owner', 'path', 'index', 'fix', 'max_diff_outside_intended', 'worst_frame', 'n_bad')})
    for r in out['fix_rows']:
        if r['fix'] not in ('U1-CLEAN-CHANNELS', 'U1-DICT-CONTROL'):
            print('fix', r['fix'], r['owner'], r['path'], r['index'], 'max %.2e outside %.2e f%s' % (r['max_diff'], r['max_diff_outside_intended'], r['worst_frame']))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
