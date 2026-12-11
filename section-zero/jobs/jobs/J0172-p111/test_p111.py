#!/usr/bin/env python3
"""P111 tests on a scratch job branch (muse/sz-jobs-test-p111, deleted at the end). Usage: test_p111.py <sz_job.py>"""
import base64, json, os, pathlib, shutil, subprocess, sys, importlib.util
H = pathlib.Path.home()
spec = importlib.util.spec_from_file_location('gh', str(H / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(spec); spec.loader.exec_module(gh)
R = '/repos/hadi-nayebi/hadosh-production-contexts'; BR = 'muse/sz-jobs-test-p111'
TOOL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else 'x'
def call(m, p, b=None):
    st, r = gh.call(m, R + p, b); assert st in (200, 201, 204), (m, p, st, r); return r
jobs = (H / 'workspace/section-zero/polish/plans/JOBS.md').read_text()
hdr = ''.join(jobs.splitlines(keepends=True)[:4])
t = call('POST', '/git/trees', {'tree': [{'path': 'section-zero/jobs/JOBS.md', 'mode': '100644', 'type': 'blob', 'content': hdr},
                                         {'path': 'section-zero/jobs/QUEUE.md', 'mode': '100644', 'type': 'blob', 'content': '# test queue\n'}]})
c = call('POST', '/git/commits', {'message': 'test: scratch job branch (P111)', 'tree': t['sha'], 'parents': []})
st, _ = gh.call('GET', R + f'/git/ref/heads/{BR}')
if st == 200: call('PATCH', f'/git/refs/heads/{BR}', {'sha': c['sha'], 'force': True})   # scratch branch only
else: call('POST', '/git/refs', {'ref': f'refs/heads/{BR}', 'sha': c['sha']})
envs = {}
for n in ('museA', 'museB'):
    d = pathlib.Path(f'/tmp/p111/scr-{TAG}') / n; shutil.rmtree(d, ignore_errors=True); (d / 'plans/playbooks').mkdir(parents=True)
    (d / 'plans/JOBS.md').write_text(hdr); (d / 'plans/QUEUE.md').write_text('# test queue\n')
    (d / 'plans/playbooks/JSON-1.md').write_text('# JSON-1\n')
    e = dict(os.environ, SZ_POLISH=str(d), SZ_JOBS_BRANCH=BR)
    subprocess.run([sys.executable, TOOL, 'jobs', 'adopt', c['sha']], env=e, check=True, capture_output=True)
    envs[n] = e
eA, eB = envs['museA'], envs['museB']
def run(e, *a, env2=None):
    r = subprocess.run([sys.executable, TOOL, *a], env=dict(e, **(env2 or {})), capture_output=True, text=True)
    print(f'  $ {" ".join(a[:3])} -> rc {r.returncode} | {r.stdout.strip()[-70:]} | {r.stderr.strip()[-150:]}'); return r
def headsha(): return call('GET', f'/git/ref/heads/{BR}')['object']['sha']
def msgs(n=12): return [x['commit']['message'].splitlines()[0] for x in call('GET', f'/commits?sha={BR}&per_page={n}')]
def local(e, f='plans/JOBS.md'): return (pathlib.Path(e['SZ_POLISH']) / f).read_text()
res = {}

print('T1 claim: two copies claim the same lock at the same moment (P103 regression)')
procs = {n: subprocess.Popen([sys.executable, TOOL, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--stretch', 'b999-999',
                              '--agent', n, '--title', f'P999 claim by {n}', '--lock', 'b999-999'],
                             env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for n, e in envs.items()}
rc = {n: p.wait() for n, p in procs.items()}
res['T1 exactly one claim wins'] = sorted(rc.values()) == [0, 1]
print('  rc', rc)
for e in envs.values(): run(e, 'jobs', 'pull')

print('T2 failed check (job end without --effective) makes no commit and changes nothing')
h0 = headsha(); j0 = local(eA)
(pathlib.Path(eA['SZ_POLISH']) / 'plans/QUEUE.md').write_text('# test queue\n| P998 | local unpushed row |\n')   # pending local edit
r = run(eA, 'job', 'end', 'J0001', '--status', 'pass')
res['T2 refused'] = r.returncode != 0
res['T2 no new commit'] = headsha() == h0
res['T2 ledger untouched'] = local(eA) == j0
print('  newest commit:', msgs(1)[0])

print('T3 TOOL needs plans/playbooks/TOOL.md now')
h0 = headsha()
r = run(eA, 'job', 'start', '--family', 'FIX', '--cat', 'TOOL', '--agent', 'museA', '--title', 'P997 tool without playbook')
res['T3 refused without TOOL.md'] = r.returncode != 0 and headsha() == h0
(pathlib.Path(eA['SZ_POLISH']) / 'plans/playbooks/TOOL.md').write_text('# TOOL\n')
r = run(eA, 'job', 'start', '--family', 'FIX', '--cat', 'TOOL', '--agent', 'museA', '--title', 'P997 tool with playbook')
res['T3 accepted with TOOL.md'] = r.returncode == 0
tool_job = r.stdout.strip()
res['T2b pending local edit pushed by the next good command'] = 'P998' in base64.b64decode(
    call('GET', f'/contents/section-zero/jobs/QUEUE.md?ref={BR}')['content']).decode()

print('T4 job ready --note (P100 runner) still works')
run(eA, 'job', 'pause', tool_job, '--resume', 'wait render: look at frames')
r = run(eA, 'job', 'ready', tool_job, '--note', 'renders done')
res['T4 ready --note'] = r.returncode == 0 and f'| {tool_job} ' in local(eA) and 'ready' in [l for l in local(eA).splitlines() if l.startswith(f'| {tool_job} ')][0]

print('T5 same row changed on both sides -> one row after merge (latest state wins)')
run(eB, 'jobs', 'pull')
run(eB, 'job', 'set', tool_job, '--status', 'running', '--note', 'offline edit on B', env2={'SZ_JOBSYNC': '0'})   # B, offline
r = run(eA, 'job', 'end', tool_job, '--status', 'pass', '--effective', 'n/a: test', '--lesson', 'none: test')       # A pushes
run(eB, 'jobs', 'pull')
rows = [l for l in local(eB).splitlines() if l.startswith(f'| {tool_job} ')]
print('  B rows for', tool_job, ':', [l[:20] + '…' + l.split('|')[10].strip() for l in rows])
res['T5 one row'] = len(rows) == 1
res['T5 kept the ended row'] = len(rows) == 1 and rows[0].split('|')[10].strip() == 'pass'
a = run(eB, 'job', 'audit')
res['T5 audit clean'] = 'duplicate ids 0' in a.stdout

print('T6 two different jobs with the same id (offline start) are both kept and reported')
run(eB, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'museB', '--title', 'P996 offline', env2={'SZ_JOBSYNC': '0'})
run(eA, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'museA', '--title', 'P995 online')
p = run(eB, 'jobs', 'pull')
a = run(eB, 'job', 'audit')
res['T6 both kept + warned'] = 'different jobs with the same id' in p.stderr and 'duplicate ids 1' in a.stdout

print('T7 hourly one-liner: jobs push -m (no changes -> no commit; a doc change -> one commit)')
run(eA, 'jobs', 'push', '-m', 'sync: first push of scratch playbooks')
h0 = headsha(); r = run(eA, 'jobs', 'push', '-m', 'sync: hourly test')
res['T7 nothing to push -> no commit'] = r.returncode == 0 and headsha() == h0
(pathlib.Path(eA['SZ_POLISH']) / 'plans/NOTE.md').write_text('hourly test doc\n')
r = run(eA, 'jobs', 'push', '-m', 'sync: hourly test')
res['T7 doc change -> one commit'] = r.returncode == 0 and headsha() != h0 and msgs(1)[0] == 'sync: hourly test'

print('commits on scratch branch, newest first:'); [print('  ', m) for m in msgs(20)]
print('RESULTS'); [print(f'  {"PASS" if v else "FAIL"}  {k}') for k, v in res.items()]
try: gh.call('DELETE', R + f'/git/refs/heads/{BR}')
except Exception: pass
print('scratch branch deleted:', gh.call('GET', R + f'/git/ref/heads/{BR}')[0] == 404)
print('ALL PASS' if all(res.values()) else 'SOME FAIL')
