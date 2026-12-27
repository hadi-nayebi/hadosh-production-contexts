#!/usr/bin/env python3
"""REV-U4-COMPARE-FIX: coexistence plant + full C1 1-680 verdict reproduction."""
import json, os, shutil, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# reuse harness pieces without running probes main body: copy minimal parts
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(ROOT, 'unit4-build', 'dump', 'v3')
CMP = os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py')

src = open(os.path.join(HERE, 'probes.py')).read()
head = src.split('# --- A:')[0]
g = {'__file__': os.path.join(HERE, 'probes.py')}
exec(head, g)
write_case, run, kinds, BOAT = g['write_case'], g['run'], g['kinds'], g['BOAT']

dst = write_case('coexist', 58, 70, ['Arrowhead', 'Scale notch'],
                 {'Arrowhead': 'Arrowhead | galleon'}, BOAT,
                 [{'boat': 'galleon', 'angle_deg': 0.0}],
                 {'Arrowhead': 'Arrowhead | galleon'}, {'Arrowhead': 0.5})
rc, p, crash, err = run(dst, 'coexist')
ok = (not crash and rc == 1 and p['fails'][0][2] == 'head-geometry-refused'
      and p['fails_by_kind'].get('head-geometry-refused') == 1
      and p['fails_by_kind'].get('head-geometry', 0) == 13
      and sum(p['fails_by_kind'].values()) == p['n_fails'])
print('coexist', 'OK' if ok else 'BAD', 'first', p['fails'][0],
      'by_kind', p['fails_by_kind'], 'n', p['n_fails'], flush=True)

# full C1 reproduction: slice GEN 1-680 into own dir, live spec, compare vs v3
srcp = os.path.join(ROOT, 'unit4-build', 'dump-gen-c01', 'gen')
dst = os.path.join(HERE, 'gen-c01-680')
shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
h = json.load(open(srcp + '.json'))
NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
for suf, dt, shape in (('.mw.f32', '<f4', (NF, NO, 12)), ('.col.f32', '<f4', (NF, NO, 4)),
                       ('.pres.u8', 'u1', (NF, NO)), ('.ch.f32', '<f4', (NF, NC))):
    a = np.fromfile(srcp + suf, dtype=dt).reshape(shape)
    np.ascontiguousarray(a[:680]).tofile(os.path.join(dst, 'gen' + suf))
gh = dict(h); gh['frames'] = [1, 680]; gh['n_frames'] = 680
json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
out = os.path.join(HERE, 'compare-c01-680-rev.json')
r = subprocess.run([sys.executable, CMP, dst, '--gen', 'gen', '--ref', REF,
                    '--out', out], capture_output=True, text=True)
print('C1 rerun rc', r.returncode, 'traceback', 'Traceback' in r.stderr)
print([l for l in r.stdout.splitlines() if 'REFUSED' in l or 'U4-COMPARE' in l])
p = json.load(open(out)); q = json.load(open(os.path.join(
    ROOT, 'work', 'u4-compare-fix', 'compare-c01-680.json')))
for k in ('verdict', 'n_fails', 'frames', 'fails_by_kind', 'judged'):
    print(k, 'match' if p[k] == q[k] else ('DIFF rev=%r builder=%r' % (p[k], q[k])))
print('first fail', p['fails'][0])
shutil.rmtree(dst, ignore_errors=True)
