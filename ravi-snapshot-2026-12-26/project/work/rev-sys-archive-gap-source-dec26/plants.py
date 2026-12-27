#!/usr/bin/env python3
"""Reviewer plants for SYS-ARCHIVE-GAP-SOURCE-DEC26, temp cwds only."""
import json, os, shutil, subprocess, sys, tempfile
SCRIPT = os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops/review-method/archive_report.py')
T0 = '2026-12-26T06:00:00-05:00'

def run(rows, baselines_raw, jobs=None):
    d = tempfile.mkdtemp(prefix='rev-archive-gap-')
    try:
        os.makedirs(os.path.join(d, 'review-method'))
        with open(os.path.join(d, 'review-archive.jsonl'), 'w') as f:
            for r in rows:
                f.write(json.dumps(r) + '\n')
        open(os.path.join(d, 'review-escapes.jsonl'), 'w').close()
        with open(os.path.join(d, 'jobs.json'), 'w') as f:
            json.dump({'jobs': jobs if jobs is not None
                       else [{'id': 'FIX-1', 'status': 'done'}]}, f)
        if baselines_raw is not None:
            with open(os.path.join(d, 'review-method', 'gap-baselines.json'), 'w') as f:
                f.write(baselines_raw if isinstance(baselines_raw, str)
                        else json.dumps(baselines_raw))
        p = subprocess.run([sys.executable, SCRIPT, '--check'], cwd=d,
                           capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d)

def row(key='some key', t=T0):
    return {'repeat_key': key, 'disposition': 'dropped', 'target': 'reason', 't': t}

def base(**kw):
    e = {'t': T0, 'count_at_fix': 3, 'fix_job': 'FIX-1', 'evidence': 'landed'}
    e.update(kw)
    return {'some key': e}

rows3 = [row() for _ in range(3)]
cases = []

# 1 future baseline suppresses, then a new row must break the census by name
rc, out = run(rows3, base(t='2027-01-01T00:00:00-05:00'))
cases.append(('future baseline, no new row: GAP BASELINE 0 since, rc0',
              rc == 0 and '0 since source fix' in out, out))
rc, out = run(rows3 + [row(t='2026-12-26T07:00:00-05:00')],
              base(t='2027-01-01T00:00:00-05:00'))
cases.append(('future baseline + new row: census mismatch named, rc1',
              rc == 1 and 'BASELINE PROBLEM' in out and 'census 4' in out, out))

# 2 baseline key absent from archive
rc, out = run([], {'ghost key': {'t': T0, 'count_at_fix': 0,
                                 'fix_job': 'FIX-1', 'evidence': 'x'}})
cases.append(('absent-key baseline count 0: observe output', True, f'rc={rc}\n{out}'))

# 3 empty-string canonical key
rc, out = run([row(key='!!!') for _ in range(3)],
              {'': {'t': T0, 'count_at_fix': 3, 'fix_job': 'FIX-1', 'evidence': 'x'}})
cases.append(('punctuation-only repeat_key + empty baseline key: observe', True,
              f'rc={rc}\n{out}'))

# 4 duplicate JSON keys: first bad, second good
dup = ('{"some key": {"t": "garbage", "count_at_fix": 3, "fix_job": "FIX-1",'
       ' "evidence": "x"}, "some key": {"t": "%s", "count_at_fix": 3,'
       ' "fix_job": "FIX-1", "evidence": "x"}}' % T0)
rc, out = run(rows3, dup)
cases.append(('duplicate JSON baseline keys bad-then-good: observe', True, f'rc={rc}\n{out}'))

# 5 fix_job exists but only scheduled
rc, out = run(rows3, base(), jobs=[{'id': 'FIX-1', 'status': 'scheduled'}])
cases.append(('fix_job scheduled not done: observe', True, f'rc={rc}\n{out}'))

# 6 boundary: row at exactly baseline t = census, 1s after = since
rc, out = run(rows3 + [row(t='2026-12-26T06:00:01-05:00')], base())
cases.append(('row 1s after baseline counts since=1, rc0',
              rc == 0 and '1 since source fix' in out, out))

# 7 extra field + Z/fractional t spellings
rc, out = run(rows3, base(t='2026-12-26T11:00:00.500Z', surprise='field'))
cases.append(('extra field + Z fractional t accepted, census holds',
              rc == 0 and 'GAP BASELINE' in out, out))

# 8 float / negative / string count refused by name
for label, n in [('float 3.0', 3.0), ('negative', -1), ('string', '3')]:
    rc, out = run(rows3, base(count_at_fix=n))
    cases.append((f'count_at_fix {label} refused rc1',
                  rc == 1 and 'BASELINE PROBLEM' in out, out))

# 9 padded fix_job / evidence-only-whitespace
rc, out = run(rows3, base(fix_job=' FIX-1 '))
cases.append(('padded fix_job named not-in-register rc1',
              rc == 1 and 'not in register' in out, out))

# 10 baseline suppressing a key whose rows all lack t, then 3 t-less rows added:
#    census grows (t-less counts before) so mismatch must name it
notime = [{'repeat_key': 'some key', 'disposition': 'dropped', 'target': 'r'}
          for _ in range(6)]
rc, out = run(notime, base())
cases.append(('3 extra t-less rows break census by name rc1',
              rc == 1 and 'census 6' in out, out))

fails = 0
for name, ok, out in cases:
    print(('PASS ' if ok else 'FAIL ') + name)
    if not ok or 'observe' in name:
        print('  ' + out.replace('\n', '\n  '))
    fails += 0 if ok else 1
print('FAILURES:', fails)
sys.exit(1 if fails else 0)
