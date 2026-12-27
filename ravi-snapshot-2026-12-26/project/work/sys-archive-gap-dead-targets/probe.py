"""Probe for SYS-ARCHIVE-GAP-DEAD-TARGETS. Run from OPS:
python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-dead-targets/probe.py
Enumeration disposition {lesson,job,dropped} x target status
{scheduled,running,code-done,done,done+resolved,done+bad-resolution,superseded,missing}
asserting dead-target verdict; repeat_key variant merging; --check exit codes on
planted files in a temp dir; hostile shapes from SYS-ARCHIVE-REPORT-HOSTILE."""
import json, os, subprocess, sys, tempfile

OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, os.path.join(OPS, 'review-method'))
import archive_report as ar

fails = []
def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f' {detail}' if detail and not cond else ''))
    if not cond:
        fails.append(name)

def row(disp, tgt, **kw):
    r = {'disposition': disp, 'target': tgt, 'repeat_key': 'k'}
    r.update(kw)
    return (1, r)

RES = {'by': 'JOB-X', 't': '2026-12-26T03:56:00-05:00', 'evidence': 'owner done right way'}
# enumeration: job disposition x status
for st, expect_dead in [('scheduled', False), ('held', False), ('running', False),
                        ('waiting_blender_admission', False), ('code-done', False),
                        ('done', True), ('superseded', True), ('bogus', True),
                        ('!non-str:list', True)]:
    dead = ar.dead_targets([row('job', 'JOB-X')], {'JOB-X': {st}})
    check(f'job target {st} dead={expect_dead}', bool(dead) == expect_dead, str(dead))
check('job target missing dead', bool(ar.dead_targets([row('job', 'NOPE')], {'JOB-X': {'done'}})))
check('job target duplicate dead',
      bool(ar.dead_targets([row('job', 'JOB-X')], {'JOB-X': {'done', 'running'}})))
check('jobs unreadable dead by name',
      'unverifiable' in ar.dead_targets([row('job', 'JOB-X')], None)[0])
# done + resolution lifecycle
check('done+valid resolution resolved',
      ar.dead_targets([row('job', 'JOB-X', resolved=RES)], {'JOB-X': {'done'}}) == [])
for name, res in [('done+resolution wrong by', dict(RES, by='OTHER')),
                  ('done+resolution empty evidence', dict(RES, evidence='  ')),
                  ('done+resolution non-dict', 'yes'),
                  ('done+resolution missing evidence', {'by': 'JOB-X'})]:
    dead = ar.dead_targets([row('job', 'JOB-X', resolved=res)], {'JOB-X': {'done'}})
    check(name + ' dead by name', bool(dead) and 'done but' in dead[0], str(dead))
check('superseded+resolution still dead',
      bool(ar.dead_targets([row('job', 'JOB-X', resolved=RES)], {'JOB-X': {'superseded'}})))
# lesson / dropped
check('lesson existing path ok',
      ar.dead_targets([row('lesson', '~/workspace/custom-skills/worker_build/SKILL.md')], {}) == [])
check('lesson missing path dead',
      bool(ar.dead_targets([row('lesson', '~/workspace/nope/SKILL.md')], {})))
check('lesson no path dead', bool(ar.dead_targets([row('lesson', 'some lesson')], {})))
check('dropped never dead', ar.dead_targets([row('dropped', 'any reason')], {}) == [])
# hostile shapes (previous job): no crash
hostile = [(1, {'disposition': ['job'], 'target': 'X', 'repeat_key': 'k'}),
           (2, {'disposition': 'job', 'target': ['X'], 'repeat_key': ['k']}),
           (3, None), (4, 'text'), (5, {'disposition': 'job', 'target': 'JOB-X',
                                        'repeat_key': 'k', 'resolved': ['x']})]
try:
    dead = ar.dead_targets(hostile, {'JOB-X': {'done'}})
    check('hostile shapes no crash, done+list-resolution dead', len(dead) == 1, str(dead))
except Exception as e:
    check('hostile shapes no crash', False, repr(e))
# repeat_key canonicalisation: variants count once
arch = [(i, {'disposition': 'dropped', 'target': 'r', 'repeat_key': k}) for i, k in
        enumerate(['worker_build: fail closed by name'] * 8
                  + ['worker_build fail-closed by name'] * 3
                  + ['Worker_Build  FAIL   closed-by-name']
                  + ['worker_build rule 1'] * 6 + ['named limit accepted'] * 2, 1)]
gaps = ar.repeat_gaps(arch)
check('variant repeat_keys merged 8+3+1=12', gaps[0][0] == 12 and len(gaps[0][2]) == 3, str(gaps))
check('rule 1 gap 6 separate', gaps[1][0] == 6, str(gaps))
check('below-threshold key not a gap', all(g[0] >= 3 for g in gaps) and len(gaps) == 2, str(gaps))
check('canon punctuation/case', ar.canon_key('Worker_Build: fail-closed  by name')
      == 'worker build fail closed by name')
# --check exit codes on planted files (temp cwd, live files untouched)
def run_check(arch_rows, jobs):
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'review-archive.jsonl'), 'w').write(
            '\n'.join(json.dumps(r) for r in arch_rows) + '\n')
        open(os.path.join(d, 'review-escapes.jsonl'), 'w').write('')
        open(os.path.join(d, 'jobs.json'), 'w').write(json.dumps({'jobs': jobs}))
        p = subprocess.run([sys.executable, os.path.join(OPS, 'review-method/archive_report.py'),
                            '--check'], cwd=d, capture_output=True, text=True)
        q = subprocess.run([sys.executable, os.path.join(OPS, 'review-method/archive_report.py')],
                           cwd=d, capture_output=True, text=True)
        return p, q
planted_dead = [{'disposition': 'job', 'target': 'DONE-JOB', 'repeat_key': 'x'}]
p, q = run_check(planted_dead, [{'id': 'DONE-JOB', 'status': 'done'}])
check('planted done-job target: --check rc1 named', p.returncode == 1
      and 'DEAD TARGET' in p.stdout and 'DONE-JOB' in p.stdout, p.stdout)
check('planted done-job target: default report rc0', q.returncode == 0, str(q.returncode))
p, _ = run_check([dict(planted_dead[0], resolved={'by': 'DONE-JOB', 'evidence': 'verified'})],
                 [{'id': 'DONE-JOB', 'status': 'done'}])
check('planted done+resolved: --check rc0, 0 dead', p.returncode == 0
      and 'dead disposition targets 0' in p.stdout, p.stdout)
p, _ = run_check([{'disposition': 'job', 'target': 'LIVE-JOB', 'repeat_key': 'x'}],
                 [{'id': 'LIVE-JOB', 'status': 'scheduled'}])
check('planted live target: --check rc0', p.returncode == 0, p.stdout)
p = subprocess.run([sys.executable, os.path.join(OPS, 'review-method/archive_report.py'),
                    '--bogus'], cwd=OPS, capture_output=True, text=True)
check('unknown argument rc2', p.returncode == 2, str(p.returncode))

print(f'FAILURES {fails if fails else "none"}')
sys.exit(1 if fails else 0)
