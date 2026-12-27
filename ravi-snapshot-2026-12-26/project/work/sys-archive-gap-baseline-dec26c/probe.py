"""SYS-ARCHIVE-GAP-BASELINE-DEC26C probes on temp copies. Run from OPS."""
import copy, importlib.util, io, json, os, tempfile
from contextlib import redirect_stdout
HERE = os.getcwd()
spec = importlib.util.spec_from_file_location(
    'archive_report', os.path.join(HERE, 'review-method', 'archive_report.py'))
ar = importlib.util.module_from_spec(spec); spec.loader.exec_module(ar)
fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond:
        fails.append(name); print(extra[:800])

T0 = '2026-12-26T12:06:05-05:00'
def row(key, t='2026-12-26T11:00:00-05:00'):
    return {'t': t, 'review': 'REV-X', 'job': 'X', 'finding': 'f',
            'why_archive': 'w', 'repeat_key': key, 'disposition': 'dropped',
            'reason': 'r'}
def run(rows, baselines, argv=('--check',)):
    with tempfile.TemporaryDirectory() as td:
        os.mkdir(os.path.join(td, 'review-method'))
        with open(os.path.join(td, 'review-archive.jsonl'), 'w') as f:
            for r in rows:
                f.write(json.dumps(r) + '\n')
        open(os.path.join(td, 'review-escapes.jsonl'), 'w').close()
        json.dump({'jobs': [{'id': 'SYS-FIX', 'status': 'done'}]},
                  open(os.path.join(td, 'jobs.json'), 'w'))
        json.dump(baselines, open(os.path.join(
            td, 'review-method', 'gap-baselines.json'), 'w'))
        cwd = os.getcwd(); os.chdir(td)
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = ar.main(list(argv))
            return rc, buf.getvalue()
        finally:
            os.chdir(cwd)

rows = [row('new: census near-miss objects unnamed')] * 4 + \
       [row('census near-miss objects unnamed')] * 8
base = {'census near miss objects unnamed':
        {'t': T0, 'count_at_fix': 12, 'fix_job': 'SYS-FIX', 'evidence': 'merged'}}
rc, out = run(rows, {})
check('removing baseline re-fires one merged gap seen 12',
      'seen 12 times' in out and out.count('SKILL GAP') == 1, out)
rc, out = run(rows, base)
check('merged baseline bound: total 12, 0 since, rc 0',
      rc == 0 and 'total 12, 0 since' in out and 'SKILL GAP' not in out, out)
rc, out = run(rows + [row('new: census near-miss objects unnamed',
                          '2026-12-26T13:00:00-05:00')] * 3, base)
check('3 variant rows after fix re-fire the one gap',
      'seen 3 times since source fix SYS-FIX' in out
      and out.count('SKILL GAP') == 1, out)
bad = copy.deepcopy(base); bad['census near miss objects unnamed']['count_at_fix'] = 11
rc, out = run(rows, bad)
check('count_at_fix off by one named, rc 1',
      rc == 1 and 'BASELINE PROBLEM' in out and 'census 12' in out, out)
for name, mut in [
        ('no fix_job', lambda e: e.pop('fix_job')),
        ('fix_job not in register', lambda e: e.update(fix_job='NOPE')),
        ('empty evidence (no census reason)', lambda e: e.update(evidence=' ')),
        ('bool count', lambda e: e.update(count_at_fix=True))]:
    b = copy.deepcopy(base); mut(b['census near miss objects unnamed'])
    rc, out = run(rows, b)
    check(f'baseline with {name} named, rc 1',
          rc == 1 and 'BASELINE PROBLEM' in out, out)
rc, out = run(rows, {'new census near miss objects unnamed':
                     base['census near miss objects unnamed']})
check('baseline key carrying new prefix named non-canonical, rc 1',
      rc == 1 and 'not canonical' in out, out)
check('canon idempotent; lone new and empty stay named shapes',
      ar.canon_key(ar.canon_key('New: New X')) == 'x'
      and ar.canon_key('new') == 'new' and ar.canon_key('') == '')
print('PROBE', 'FAIL' if fails else 'PASS', f"{10 - len(fails)}/10")
raise SystemExit(1 if fails else 0)
