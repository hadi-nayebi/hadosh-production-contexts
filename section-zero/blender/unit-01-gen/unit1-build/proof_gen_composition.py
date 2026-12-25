"""U1-GEN-BUILD plain-Python proof (no Blender): why the GEN build's composition assert failed on the five
pencil meshes, and that the fixed expected matrices (kit/spec_eval.composition_expected) are the ones the
built rig actually produces at the builder's proof frames.

1. Cause: verify() excluded the rig-flagged pencil empties but not their mesh descendants, and expected
   layout+anim for them. The pencil layout is un-parented for Follow Path (owner location = offset from the
   path point; Blender 4.3 manual, Constraints > Relationship > Follow Path) while its anim channels are the
   FIX1 reference keys the rig replaces ('replaced_by': U1-PENCIL-PATH). Composing those is a hybrid that
   exists in neither FIX1 nor the built scene. |FIX1 reference - hybrid| reproduces the reported 2.6698
   errors to float32 (2e-7), so the built pencil was already right; the expected side was wrong.
2. Fix: rig-subtree objects are expected from the reference composition (fix1_* layout restored). A plain
   model of the rig (card world @ path-point translation @ pencil offset/rotation/scale, heading/tilt
   drivers; same model as unit1-fix2/verify_pencil_path.py) matches that reference at every proof frame
   (1, 300, 700, 1016, 1100, 1356) to <=5.2e-8, far inside the assert's 2e-5. Proof frames sit outside the
   drawing span f531-623 where the rig intentionally differs (tip on the ink); verify_pencil asserts that
   span every frame in the build.
Writes proof/gen-composition-proof.json. Exit 1 on any failure.
"""
import copy, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S

lay = json.load(open(os.path.join(HERE, 'spec', 'layout.json')))
anim = json.load(open(os.path.join(HERE, 'spec', 'anim.json')))
ps = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'spec', 'u1-pencil-path.json')))
PARTS = ['Barrel', 'Birch', 'Brass ferrule', 'Eraser', 'Lead']
FRAMES = [1, 300, 700, 1016, 1100, 1356]
REPORTED = {(1, 'Barrel'): 2.6697944028223235, (1, 'Birch'): 2.669879198074341,
            (1, 'Brass ferrule'): 2.6697281098340984, (1, 'Eraser'): 2.669718402375185,
            (1, 'Lead'): 2.669879198074341, (300, 'Barrel'): 2.6697944028223235}
TOL = 2e-5

# reference layout (fix1_* restored), as roundtrip.py check E composes it
lay1 = copy.deepcopy(lay)
for o in lay1['objects'].values():
    if 'fix1_parent' in o:
        o.update(parent=o['fix1_parent'], mpi=o['fix1_mpi'], loc=o['fix1_loc'], rot_euler=o['fix1_rot_euler'])

# stroke polyline points (for the Follow Path arc-length model)
d = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'keys-FIX1-camrig.json')))
pts = np.array([p[:3] for p in d['curves'][ps['stroke']]['splines'][0]['points']])
seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); acc = np.concatenate([[0], np.cumsum(seg)]); Lt = acc[-1]


def arc_point(s):
    s = min(max(s, 0), 1) * Lt
    i = min(int(np.searchsorted(acc, s, side='right') - 1), len(seg) - 1)
    return pts[i] + (pts[i + 1] - pts[i]) * ((s - acc[i]) / seg[i])


def rig_model_parts(f):
    """Built-scene world matrices of the pencil meshes, modelled: card world (the stroke curve is the card's
    child, identity local) @ translation(path point) @ pencil (offset loc, heading delta-rot, rot, scale),
    then Cedar tilt, then each part's static local transform."""
    Mc = E.world_matrices(lay1, anim, f, [ps['card']])[ps['card']]
    dv = S.eval_fcurve(ps['draw']['keys'], f, 'CONSTANT')
    vec = arc_point(S.eval_fcurve(ps['follow']['remap_keys'], dv, 'CONSTANT'))
    ch = {(c['path'], c['index']): c['keys'] for c in ps['pencil_channels']}
    ev = lambda k: S.eval_fcurve(ch[k], f, 'CONSTANT') if k in ch else 0.0
    own = np.array([ev(('location', i)) for i in range(3)])
    s = np.array([ev(('scale', i)) for i in range(3)])
    rotb = [0.0, ev(('rotation_euler', 1)), ps['pencil_static']['rotation_euler'][2]]
    Mp = np.eye(4)
    Mp[:3, :3] = E.euler_xyz([0, 0, -math.radians(25) * dv]) @ E.euler_xyz(rotb) @ np.diag(s)
    Mp[:3, 3] = own
    T = np.eye(4); T[:3, 3] = vec
    Mw = Mc @ T @ Mp
    Mced = Mw.copy()
    Mced[:3, :3] = Mw[:3, :3] @ (E.euler_xyz([0, -math.radians(9) * math.sin(math.pi * dv), 0])
                                  @ E.euler_xyz([0, math.pi / 2, 0]))
    return {n: Mced @ E.trs(lay['objects'][n]['loc'], lay['objects'][n]['rot_euler'],
                             lay['objects'][n]['scale']) for n in PARTS}


rows, fails = [], []
sub = E.rig_subtree(lay)
assert set(PARTS) <= sub, ('pencil parts not in rig subtree', sub)
for f in FRAMES:
    hybrid = E.world_matrices(lay, anim, f, PARTS)          # old expected (the bug)
    fixed = E.composition_expected(lay, anim, f, PARTS)     # new expected
    ref = E.world_matrices(lay1, anim, f, PARTS)            # FIX1 reference composition
    model = rig_model_parts(f)                              # modelled built scene
    for n in PARTS:
        cause = float(np.abs(ref[n] - hybrid[n]).max())
        fix_is_ref = float(np.abs(fixed[n] - ref[n]).max())
        model_vs_fixed = float(np.abs(model[n] - fixed[n]).max())
        rows.append(dict(frame=f, object=n, hybrid_vs_ref=cause, fixed_vs_ref=fix_is_ref,
                         model_vs_fixed=model_vs_fixed))
        if fix_is_ref > 0:
            fails.append((f, n, 'fixed expected is not the reference', fix_is_ref))
        if model_vs_fixed > TOL:
            fails.append((f, n, 'modelled rig differs from fixed expected', model_vs_fixed))
        if (f, n) in REPORTED and abs(cause - REPORTED[(f, n)]) > 1e-6:
            fails.append((f, n, 'cause does not reproduce reported error', cause, REPORTED[(f, n)]))
# ordinary objects: fixed expected must be identical to layout+anim (no behaviour change outside the subtree)
names = [n for n in lay['objects'] if lay['objects'][n]['type'] != 'CAMERA'
         and lay['objects'][n]['group'] != 'replaced:U1-DASH-METHOD' and not lay['objects'][n].get('rig')]
for f in FRAMES:
    W0 = E.world_matrices(lay, anim, f, names); W1 = E.composition_expected(lay, anim, f, names)
    changed = sorted(n for n in names if float(np.abs(W0[n] - W1[n]).max()) > 0)
    if changed != sorted(PARTS):
        fails.append((f, 'changed set', changed))

out = dict(job='U1-GEN-BUILD', frames=FRAMES, tol=TOL, rows=rows,
           worst_model_vs_fixed=max(r['model_vs_fixed'] for r in rows),
           reported_reproduced={('%d %s' % k): v for k, v in REPORTED.items()},
           verdict='PASS' if not fails else 'FAIL', fails=fails)
json.dump(out, open(os.path.join(HERE, 'proof', 'gen-composition-proof.json'), 'w'), indent=1)
print('GEN COMPOSITION PROOF', out['verdict'], 'worst model-vs-fixed %.3e' % out['worst_model_vs_fixed'],
      'frames', FRAMES)
for r in rows:
    if r['frame'] in (1, 700, 1356):
        print(r['frame'], r['object'], 'hybrid-vs-ref %.6f' % r['hybrid_vs_ref'],
              'model-vs-fixed %.3e' % r['model_vs_fixed'])
sys.exit(0 if not fails else 1)
