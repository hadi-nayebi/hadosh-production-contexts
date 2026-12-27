"""Plants for SYS-ARCHIVE-REPORT-HOSTILE: hostile field shapes must report by name, rc0, no traceback."""
import json, os, subprocess, sys, tempfile
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SCRIPT = os.path.join(OPS, 'review-method/archive_report.py')
GOOD_JOB = {'id': 'JOB-A', 'status': 'scheduled'}
GOOD_ROW = {'disposition': 'job', 'target': 'JOB-A', 'repeat_key': 'k1'}

def run(arch_rows, jobs):
    with tempfile.TemporaryDirectory() as td:
        with open(os.path.join(td, 'review-archive.jsonl'), 'w') as f:
            for r in arch_rows:
                f.write(r if isinstance(r, str) else json.dumps(r)); f.write('\n')
        open(os.path.join(td, 'review-escapes.jsonl'), 'w').close()
        with open(os.path.join(td, 'jobs.json'), 'w') as f:
            json.dump(jobs, f)
        p = subprocess.run([sys.executable, SCRIPT], cwd=td, capture_output=True, text=True, timeout=30)
    return p.returncode, p.stdout + p.stderr

CASES = [
    # name, arch, jobs, expect substring (named in report)
    ('honest', [GOOD_ROW], {'jobs': [GOOD_JOB]}, 'without valid disposition 0'),
    ('status list', [GOOD_ROW], {'jobs': [{'id': 'JOB-A', 'status': ['scheduled']}]}, 'unknown status'),
    ('status dict', [GOOD_ROW], {'jobs': [{'id': 'JOB-A', 'status': {'s': 1}}]}, 'unknown status'),
    ('disposition list', [{'disposition': ['job'], 'target': 'JOB-A', 'repeat_key': 'k'}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('disposition dict', [{'disposition': {'d': 1}, 'target': 'JOB-A', 'repeat_key': 'k'}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('repeat_key list', [{'disposition': 'job', 'target': 'JOB-A', 'repeat_key': ['k']}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('repeat_key dict', [{'disposition': 'job', 'target': 'JOB-A', 'repeat_key': {'k': 1}}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('repeat_key int', [{'disposition': 'job', 'target': 'JOB-A', 'repeat_key': 7}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('target list', [{'disposition': 'job', 'target': ['JOB-A'], 'repeat_key': 'k'}], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('row list', [['x']], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('row garbage', ['{not json'], {'jobs': [GOOD_JOB]}, 'without valid disposition 1'),
    ('jobs not list', [GOOD_ROW], {'jobs': 5}, 'UNAVAILABLE'),
    ('jobs dict', [GOOD_ROW], {'jobs': {'JOB-A': {}}}, 'UNAVAILABLE'),
    ('skill gap still counts', [dict(GOOD_ROW, repeat_key='dup')] * 3, {'jobs': [GOOD_JOB]}, 'SKILL GAP: dup seen 3'),
    ('dead closed still named', [GOOD_ROW], {'jobs': [{'id': 'JOB-A', 'status': 'done'}]}, 'is done (closed'),
]
fails = 0
for name, arch, jobs, expect in CASES:
    rc, out = run(arch, jobs)
    ok = rc == 0 and 'Traceback' not in out and expect in out
    print(('PASS' if ok else 'FAIL'), name, 'rc', rc, '' if ok else repr(out[-300:]))
    fails += not ok
print('FAILURES', fails if fails else 'none', f'{len(CASES)-fails}/{len(CASES)}')
sys.exit(1 if fails else 0)
