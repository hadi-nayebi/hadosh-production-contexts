"""Plain dry-run of gate_ref_proof.py logic on a SIMULATED reference: FIX1's Dec 24 frame dump (fixes-u12/fd-u1.json,
read from stored keys) with provenance fields patched to depsgraph, and a world dump built from its own camera path
plus 3 world-fixed objects. Proves the harness wiring and that each known-bad bites; the REAL reference proof runs in
the session (run_u1_gen_proof.sh step 2) on genuine depsgraph dumps of FIX1 before GEN is gated."""
import json, os, subprocess, sys
R = os.path.expanduser('~/workspace/projects/section-zero-blender')
fd = json.load(open(os.path.join(R, 'fixes-u12', 'fd-u1.json')))
fd['eval_mode'] = 'depsgraph'; fd['not_evaluated'] = []
d = '/tmp/u1-gate-dry'; os.makedirs(d, exist_ok=True)
objs = {n: dict(text=False, type='MESH', m={f: [[1, 0, 0, x], [0, 1, 0, 0.5], [0, 0, 1, 0.8], [0, 0, 0, 1]] for f in fd['camera']})
        for n, x in (('Dry | a', 0.0), ('Dry | b', 0.7), ('Dry | c', -0.7))}
wd = dict(source=fd['source'], res=fd['res'], lens=fd['lens'], sensor=fd['sensor'], camera=fd['camera'], grids={},
          objects=objs, static_flags=[], eval_mode='depsgraph', not_evaluated=[])
json.dump(fd, open(d + '/fd.json', 'w')); json.dump(wd, open(d + '/wd.json', 'w'))
rc = subprocess.call([sys.executable, os.path.join(R, 'unit1-build', 'gate_ref_proof.py'), d + '/fd.json', d + '/wd.json',
                      os.path.join(R, 'unit1-build', 'proof', 'gate-ref-dryrun.json')])
print('DRYRUN rc', rc); sys.exit(rc)
