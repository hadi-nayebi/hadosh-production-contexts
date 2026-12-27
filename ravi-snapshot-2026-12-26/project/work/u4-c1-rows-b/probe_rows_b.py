"""Hostile/known-bad probes for check_rows_b.py. Each probe writes a bad fill under work/u4-c1-rows-b/probes/ and
expects the named exit code. Run from PROJ: python3 work/u4-c1-rows-b/probe_rows_b.py"""
import copy, json, os, subprocess, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
W = os.path.join(ROOT, 'work/u4-c1-rows-b'); P = os.path.join(W, 'probes'); os.makedirs(P, exist_ok=True)
good = json.load(open(os.path.join(ROOT, 'unit4-build/spec-rows-B-fill.json')))


def run(name, obj, want, raw=None):
    p = os.path.join(P, name + '.json')
    with open(p, 'w') as fh:
        fh.write(raw if raw is not None else json.dumps(obj))
    r = subprocess.run([sys.executable, os.path.join(W, 'check_rows_b.py'), '--fill', p], capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if l][-1:] or ['']
    print('%-22s rc=%d want=%d %s | %s' % (name, r.returncode, want, 'OK' if r.returncode == want else 'WRONG', last[0][:110]))
    return r.returncode == want


ok = True
ok &= run('missing', None, 2, raw=None) if False else True
r = subprocess.run([sys.executable, os.path.join(W, 'check_rows_b.py'), '--fill', os.path.join(P, 'nope.json')], capture_output=True, text=True)
print('%-22s rc=%d want=2 %s' % ('missing-file', r.returncode, 'OK' if r.returncode == 2 else 'WRONG')); ok &= r.returncode == 2
ok &= run('empty-file', None, 2, raw='')
ok &= run('empty-entries', dict(good, entries=[]), 2)
ok &= run('bad-op', dict(good, entries=[dict(good['entries'][0], op='merge')]), 2)
b = copy.deepcopy(good); b['entries'][0]['value']['owner'] = 'Arrowhead.001'
ok &= run('identity-mismatch', b, 2)
# known-bad content: each removes one row's fix -> that row must FAIL (rc 1)
for row in ('MG-3', 'AR-4', 'CC-1/RD-J28/REFV5-2', 'RD-J28', 'SO-5'):
    b = copy.deepcopy(good); b['entries'] = [e for e in b['entries'] if e['row'] != row]
    if row == 'AR-4':
        b = copy.deepcopy(good)
        for e in b['entries']:
            if e['row'] == 'AR-4+MG-3':
                for k in e['value']['keys']:
                    if abs(k['co'][1] - 0.7083333) < 1e-4:
                        k['co'][1] = 1.0; k['hl'][1] = 1.0; k['hr'][1] = 1.0
    ok &= run('drop-' + row.replace('/', '_'), b, 1)
print('PROBES ALL OK' if ok else 'PROBE FAILURE')
sys.exit(0 if ok else 1)
