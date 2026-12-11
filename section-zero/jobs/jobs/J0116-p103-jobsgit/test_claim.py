#!/usr/bin/env python3
"""P103 test: two independent copies (two 'Muses') claim the same fragment lock at the same moment; exactly one must win.
Scratch branch muse/sz-jobs-test (orphan, tiny); deleted after the test."""
import json, os, pathlib, shutil, subprocess, sys, importlib.util, time
H = pathlib.Path.home()
spec = importlib.util.spec_from_file_location('gh', str(H / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(spec); spec.loader.exec_module(gh)
R = '/repos/hadi-nayebi/hadosh-production-contexts'; BR = 'muse/sz-jobs-test'
TOOL = sys.argv[1]
def call(m, p, b=None):
    st, r = gh.call(m, R + p, b); assert st in (200, 201, 204), (m, p, st, r); return r
jobs = (H / 'workspace/section-zero/polish/plans/JOBS.md').read_text()
hdr = ''.join(jobs.splitlines(keepends=True)[:4])
t = call('POST', '/git/trees', {'tree': [{'path': 'section-zero/jobs/JOBS.md', 'mode': '100644', 'type': 'blob', 'content': hdr},
                                         {'path': 'section-zero/jobs/QUEUE.md', 'mode': '100644', 'type': 'blob', 'content': '# test queue\n'}]})
c = call('POST', '/git/commits', {'message': 'test: scratch job branch for the two-claimant test (P103)', 'tree': t['sha'], 'parents': []})
st, _ = gh.call('GET', R + f'/git/ref/heads/{BR}')
if st == 200: call('PATCH', f'/git/refs/heads/{BR}', {'sha': c['sha'], 'force': True})   # scratch branch only
else: call('POST', '/git/refs', {'ref': f'refs/heads/{BR}', 'sha': c['sha']})
envs = []
for n in ('museA', 'museB'):
    d = pathlib.Path('/tmp/p103/claim') / n; shutil.rmtree(d, ignore_errors=True); (d / 'plans/playbooks').mkdir(parents=True)
    (d / 'plans/JOBS.md').write_text(hdr); (d / 'plans/QUEUE.md').write_text('# test queue\n')
    e = dict(os.environ, SZ_POLISH=str(d), SZ_JOBS_BRANCH=BR, SZ_ASSIGNEE='ravi' if n == 'museA' else 'noema')
    subprocess.run([sys.executable, TOOL, 'jobs', 'adopt', c['sha']], env=e, check=True, capture_output=True)
    envs.append((n, e))
procs = [(n, subprocess.Popen([sys.executable, TOOL, 'job', 'start', '--family', 'FIX', '--cat', 'TOOL', '--stretch', 'b999-999',
                                '--agent', n, '--title', f'P999 claim test by {n}', '--lock', 'b999-999'],
                               env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)) for n, e in envs]
res = {n: p.communicate() + (p.returncode,) for n, p in procs}
for n, (o, er, rc) in res.items(): print(n, 'rc', rc, 'out', o.strip(), 'err', er.strip()[-200:])
head = call('GET', f'/git/ref/heads/{BR}')['object']['sha']
tree = call('GET', f'/git/trees/{call("GET", f"/git/commits/{head}")["tree"]["sha"]}?recursive=1')['tree']
owner = [x for x in tree if x['path'].endswith('locks/b999-999/owner')]
import base64
own = base64.b64decode(call('GET', f'/git/blobs/{owner[0]["sha"]}')['content']).decode() if owner else None
st, f = gh.call('GET', R + f'/contents/section-zero/jobs/JOBS.md?ref={BR}')
rows = [l for l in base64.b64decode(f['content']).decode().splitlines() if l.startswith('| J')]
log = call('GET', f'/commits?sha={BR}&per_page=10')
print('lock owner on branch:', own); print('ledger rows:'); [print(' ', r[:160]) for r in rows]
print('commits:'); [print(' ', x['sha'][:7], x['commit']['message'].splitlines()[0]) for x in log]
# then museB (or the loser) pulls: its local lock must not exist
for n, e in envs:
    subprocess.run([sys.executable, TOOL, 'jobs', 'pull'], env=e, capture_output=True)
    print(n, 'local lock after pull:', (pathlib.Path(e['SZ_POLISH']) / 'plans/locks/b999-999/owner').read_text().strip()
          if (pathlib.Path(e['SZ_POLISH']) / 'plans/locks/b999-999/owner').exists() else None)
winners = [n for n, (o, er, rc) in res.items() if rc == 0]
ok = len(winners) == 1 and own and own.split()[0] in ''.join(r for r in rows if winners[0] in r)
print('RESULT', 'PASS exactly one winner: ' + winners[0] if ok else 'FAIL', winners)
# pause on one Muse, resume + end on the other
eA, eB = envs[0][1], envs[1][1]
def run(e, *a):
    r = subprocess.run([sys.executable, TOOL, *a], env=e, capture_output=True, text=True); print(' $', ' '.join(a[:3]), '->', r.returncode, r.stdout.strip()[-80:], r.stderr.strip()[-120:]); return r
run(eA, 'job', 'pause', 'J0001', '--resume', 'render chk lands -> look at frames')
r = run(eB, 'job', 'resume', 'J0001', '--agent', 'museB'); new = r.stdout.strip()
print('lock after resume:', (pathlib.Path(eB['SZ_POLISH']) / 'plans/locks/b999-999/owner').read_text().strip())
run(eB, 'job', 'end', new, '--status', 'pass', '--effective', 'n/a: test', '--lesson', 'none: test')
run(eA, 'jobs', 'pull')
print('lock on A after end+pull:', (pathlib.Path(eA['SZ_POLISH']) / 'plans/locks/b999-999/owner').exists())
log = call('GET', f'/commits?sha={BR}&per_page=10')
print('commits:'); [print(' ', x['sha'][:7], x['commit']['message'].splitlines()[0]) for x in log]
try: gh.call('DELETE', R + f'/git/refs/heads/{BR}')
except Exception: pass
