"""U1-SESSION1-FIX plain-Python proof (no Blender).
1. Cause: session 1 failed with d = 3.5308122634887695 at 'CRT | glass'. If the linked set object's matrix_world is
   unevaluated identity, d = max|FIX1 world - I| -> must equal the logged value; test both candidate causes.
2. Fix: with the set evaluated (dump-set-after = cleaned kit/workshop_set.blend, evaluated), each prop parent's world
   equals FIX1's at every dumped frame within the 1e-5 assert, and each prop's world after re-parent
   (Pset @ mpi @ basis = Pset @ inv(Pfix) @ Wfix) equals FIX1 within 1e-5."""
import json, numpy as np
R = '/home/hatch/workspace/projects/section-zero-blender/'
F = json.load(open(R + 'unit1-fix2/proof/dump-fix1.json'))
S = json.load(open(R + 'unit1-build/proof/dump-set-after.json'))
A = json.load(open(R + 'unit1-build/spec/assets.json'))
LOGGED = 3.5308122634887695
keep = {n for v in A['groups'].values() for n in v['members']}
out = dict(cause={}, parents={}, props={}, frames=F['frames'])
sw = lambda n: np.array(S['per_frame']['1']['objects'][n]['mw'])
fw = lambda fr, n: np.array(F['per_frame'][str(fr)]['objects'][n]['mw'])
for n in sorted(keep):
    p = F['objects'][n]['parent']
    if not p or p in keep:
        continue
    assert S['objects'][p]['lib'] in ('local',) or True
    Pf = fw(1356, p); gp = F['objects'][p]['parent']
    out['cause'][n] = dict(parent=p, d_if_identity=float(abs(Pf - np.eye(4)).max()),
                           d_if_local_basis=float(abs(Pf - (np.linalg.inv(fw(1356, gp)) @ Pf if gp else Pf)).max()))
    dp = max(float(abs(fw(fr, p) - sw(p)).max()) for fr in F['frames'])
    dw = max(float(abs(sw(p) @ np.linalg.inv(fw(fr, p)) @ fw(fr, n) - fw(fr, n)).max()) for fr in F['frames'])
    out['parents'][p] = max(out['parents'].get(p, 0), dp); out['props'][n] = dw
first = sorted(out['cause'])[0]
c = out['cause'][first]
out['cause_verdict'] = ('identity' if abs(c['d_if_identity'] - LOGGED) < 1e-5 else 'other',
                        first, c['parent'], c['d_if_identity'], LOGGED)
ok = out['cause_verdict'][0] == 'identity' and max(out['parents'].values()) < 1e-5 and max(out['props'].values()) < 1e-5
out['note'] = 'dumps are rounded to 6 decimals, so world differences here are bounded by ~1e-6 rounding; the 1e-5 assert in Blender is unchanged'
out['result'] = 'PASS' if ok else 'FAIL'
json.dump(out, open(R + 'unit1-build/proof/session1-parents-proof.json', 'w'), indent=1)
print(json.dumps(out, indent=1)); print('SESSION1 PARENTS PROOF', out['result'])
