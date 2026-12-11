#!/usr/bin/env python3
"""P134 tests. usage: test_p134.py <sz_job.py> [tag]
Part A (ledger, scratch job branch muse/sz-jobs-test-p134-<tag>): REVIEW resume keeps --of, reviewer rule, job lock/unlock,
resume --lock refused atomically. Part B (sync, scratch film branches muse/sz-test-p134-<tag>-*, tiny tree, SZ_INTEGRATION):
already-contained no-op, insert/insert conflict merged locally, real conflict refused untouched, clean merge via GitHub.
All scratch refs are deleted at the end. Nothing touches live or the real job branch."""
import base64, json, os, pathlib, shutil, subprocess, sys, importlib.util
H = pathlib.Path.home()
spec = importlib.util.spec_from_file_location('gh', str(H / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(spec); spec.loader.exec_module(gh)
R = '/repos/hadi-nayebi/hadosh-production-contexts'; TOOL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else 'x'
PREFIX = 'section-zero/muse-polish/'; JB = f'muse/sz-jobs-test-p134-{TAG}'; refs = [JB]
def call(m, p, b=None):
    st, r = gh.call(m, R + p, b); assert st in (200, 201, 204), (m, p, st, r); return r
def mkref(name, sha):
    st, _ = gh.call('GET', R + f'/git/ref/heads/{name}'); assert st == 404, f'{name} exists: pick another tag'
    call('POST', '/git/refs', {'ref': f'refs/heads/{name}', 'sha': sha}); refs.append(name) if name not in refs else None
def refsha(name): return call('GET', f'/git/ref/heads/{name}')['object']['sha']
def commit(parent, files, msg):
    base = call('GET', f'/git/commits/{parent}')['tree']['sha'] if parent else None
    t = call('POST', '/git/trees', dict({'tree': [{'path': p, 'mode': '100644', 'type': 'blob', 'content': c} for p, c in files.items()]},
                                         **({'base_tree': base} if base else {})))
    return call('POST', '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [parent] if parent else []})['sha']
def adv(name, files, msg):
    c = commit(refsha(name), files, msg); call('PATCH', f'/git/refs/heads/{name}', {'sha': c, 'force': False}); return c
res = {}
def run(e, *a):
    r = subprocess.run([sys.executable, TOOL, *a], env=e, capture_output=True, text=True)
    print(f'  $ {" ".join(a[:4])} -> rc {r.returncode} | {r.stdout.strip()[-80:]} | {r.stderr.strip()[-160:]}'); return r
try:
    # ---------------- Part A: ledger
    jobs = (H / 'workspace/section-zero/polish/plans/JOBS.md').read_text(); hdr = ''.join(jobs.splitlines(keepends=True)[:4])
    c0 = commit(None, {'section-zero/jobs/JOBS.md': hdr, 'section-zero/jobs/QUEUE.md': '# test queue\n'}, 'test: scratch job branch (P134)')
    mkref(JB, c0)
    d = pathlib.Path(f'/tmp/p134/{TAG}/pol'); shutil.rmtree(d.parent, ignore_errors=True); (d / 'plans/playbooks').mkdir(parents=True)
    (d / 'plans/JOBS.md').write_text(hdr); (d / 'plans/QUEUE.md').write_text('# test queue\n')
    for pb in ('JSON-1', 'REVIEW'): (d / f'plans/playbooks/{pb}.md').write_text(f'# {pb}\n')
    e = dict(os.environ, SZ_POLISH=str(d), SZ_JOBS_BRANCH=JB)
    subprocess.run([sys.executable, TOOL, 'jobs', 'adopt', c0], env=e, check=True, capture_output=True)
    led = lambda: (d / 'plans/JOBS.md').read_text()
    row = lambda j: next((l for l in led().splitlines() if l.startswith(f'| {j} ')), '')
    print('A1 REVIEW job paused then resumed by another agent keeps its --of')
    j1 = run(e, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'authorA', '--title', 'P900 build').stdout.strip()
    j2 = run(e, 'job', 'start', '--family', 'REVIEW', '--cat', 'REVIEW', '--of', j1, '--agent', 'revB', '--title', 'P900 review').stdout.strip()
    run(e, 'job', 'pause', j2, '--resume', 'step 3')
    r = run(e, 'job', 'resume', j2, '--agent', 'revC'); j3 = r.stdout.strip()
    res['A1 REVIEW resume accepted'] = r.returncode == 0 and j3.startswith('J')
    res['A1 new row reviews the same job, once'] = row(j3).count(f'(reviews {j1})') == 1 and '| REVIEW |' in row(j3)
    res['A1 old row marked resumed'] = f'resumed→{j3}' in row(j2)
    print('A2 the author of the reviewed job cannot resume its review; nothing changes')
    run(e, 'job', 'pause', j3, '--resume', 'step 4'); before = led(); h0 = refsha(JB)
    r = run(e, 'job', 'resume', j3, '--agent', 'authorA')
    res['A2 author refused'] = r.returncode != 0 and 'cannot review' in r.stderr
    res['A2 ledger + branch untouched'] = led() == before and refsha(JB) == h0
    print('A3 job lock / unlock on running jobs')
    j4 = run(e, 'job', 'resume', j3, '--agent', 'revD').stdout.strip()
    j5 = run(e, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'otherE', '--title', 'P901 other').stdout.strip()
    r = run(e, 'job', 'lock', j4, '--lock', 'root', '--force-reason', 'test')
    res['A3 lock added to a running job'] = r.returncode == 0 and (d / 'plans/locks/root/owner').read_text().split()[0] == j4
    r = run(e, 'job', 'lock', j5, '--lock', 'root,b900-905', '--force-reason', 'test')
    res['A3 held lock refused, other job stays running, no partial lock'] = (r.returncode != 0 and '| running |' in row(j5)
                                                                           and not (d / 'plans/locks/b900-905').exists())
    r = run(e, 'job', 'unlock', j5, '--lock', 'root', '--force-reason', 'test')
    res['A3 non-owner cannot unlock'] = r.returncode != 0 and (d / 'plans/locks/root').exists()
    run(e, 'job', 'unlock', j4, '--lock', 'root', '--force-reason', 'test')
    r = run(e, 'job', 'lock', j5, '--lock', 'root', '--force-reason', 'test')
    res['A3 released lock can be taken'] = r.returncode == 0 and (d / 'plans/locks/root/owner').read_text().split()[0] == j5
    res['A3 lock commits on the job branch'] = any(f'{j5} lock' in x['commit']['message'] for x in call('GET', f'/commits?sha={JB}&per_page=5'))
    print('A4 resume --lock with the lock held elsewhere: refused, ledger/branch untouched')
    run(e, 'job', 'pause', j4, '--resume', 'step 5'); before = led(); h0 = refsha(JB)
    r = run(e, 'job', 'resume', j4, '--agent', 'revF', '--lock', 'root', '--force-reason', 'test')
    res['A4 refused'] = r.returncode != 0
    res['A4 ledger + branch untouched'] = led() == before and refsha(JB) == h0
    run(e, 'job', 'unlock', j5, '--lock', 'root', '--force-reason', 'test')
    r = run(e, 'job', 'resume', j4, '--agent', 'revF', '--lock', 'root', '--force-reason', 'test'); j6 = r.stdout.strip()
    res['A4 resume --lock ok once free'] = r.returncode == 0 and (d / 'plans/locks/root/owner').read_text().split()[0] == j6

    # ---------------- Part B: sync
    INT = f'muse/sz-test-p134-{TAG}-int'
    inc = lambda xs: json.dumps({'nodes': xs, 'v': 1}, indent=1) + '\n'
    base = commit(None, {PREFIX + 'system/root.json': inc(['a.json#/n', 'b.json#/n', 'z.json#/n']), PREFIX + 'tools/x.txt': 'x\n'}, 'test base')
    mkref(INT, base)
    eb = dict(os.environ, SZ_INTEGRATION=INT, SZ_JOBSYNC='0', SZ_POLISH=str(d))
    def wt(br):
        p = d.parent / br.split('-')[-1]; shutil.rmtree(p, ignore_errors=True)
        subprocess.run([sys.executable, TOOL, 'worktree', br, str(p)], env=eb, check=True, capture_output=True); return p
    print('B1 branch already contains the integration head: no crash, no-op')
    mkref(INT + '-b1', base); p = wt(INT + '-b1'); h0 = refsha(INT + '-b1')
    r = run(eb, 'sync', str(p))
    res['B1 already-contained sync ok'] = r.returncode == 0 and 'already contained' in r.stdout and refsha(INT + '-b1') == h0
    print('B2 both sides insert an include line at the same place (GitHub 409) -> local merge keeps both')
    mkref(INT + '-b2', base); p = wt(INT + '-b2')
    adv(INT + '-b2', {PREFIX + 'system/root.json': inc(['a.json#/n', 'b.json#/n', 'd.json#/n', 'z.json#/n'])}, 'branch adds d')
    adv(INT, {PREFIX + 'system/root.json': inc(['a.json#/n', 'b.json#/n', 'c.json#/n', 'z.json#/n'])}, 'live adds c')
    p = wt(INT + '-b2'); r = run(eb, 'sync', str(p))
    got = json.loads((p / 'system/root.json').read_text()) if (p / 'system/root.json').exists() else {}
    hc = call('GET', f'/git/commits/{refsha(INT + "-b2")}')
    res['B2 local merge succeeded'] = r.returncode == 0 and 'local 3-way' in r.stdout
    res['B2 both lines kept, JSON valid'] = got.get('nodes') == ['a.json#/n', 'b.json#/n', 'c.json#/n', 'd.json#/n', 'z.json#/n']
    res['B2 merge commit has branch + live parents'] = [x['sha'] for x in hc['parents']] == [hc['parents'][0]['sha'], refsha(INT)] and len(hc['parents']) == 2
    print('B3 both sides change the same value -> refused, nothing written')
    lb = refsha(INT); mkref(INT + '-b3', lb); p = wt(INT + '-b3')
    adv(INT + '-b3', {PREFIX + 'system/root.json': inc(['a.json#/n', 'b.json#/n', 'c.json#/n', 'z2.json#/n'])}, 'branch edits z')
    adv(INT, {PREFIX + 'system/root.json': inc(['a.json#/n', 'b.json#/n', 'c.json#/n', 'z3.json#/n'])}, 'live edits z')
    p = wt(INT + '-b3'); h0 = refsha(INT + '-b3'); f0 = (p / 'system/root.json').read_text()
    r = run(eb, 'sync', str(p))
    res['B3 refused with the file named'] = r.returncode != 0 and 'system/root.json' in r.stderr
    res['B3 branch + worktree untouched'] = refsha(INT + '-b3') == h0 and (p / 'system/root.json').read_text() == f0
    print('B4 clean, non-overlapping change -> merged by GitHub')
    mkref(INT + '-b4', refsha(INT)); adv(INT + '-b4', {PREFIX + 'tools/x.txt': 'x2\n'}, 'branch edits x')
    adv(INT, {PREFIX + 'tools/y.txt': 'y\n'}, 'live adds y'); p = wt(INT + '-b4')
    r = run(eb, 'sync', str(p))
    res['B4 GitHub merge + worktree has both'] = r.returncode == 0 and "'merged'" in repr(json.loads(r.stdout.strip().splitlines()[-1])) and \
        (p / 'tools/y.txt').read_text() == 'y\n' and (p / 'tools/x.txt').read_text() == 'x2\n'
finally:
    for n in refs + [f'muse/sz-test-p134-{TAG}-int-b{i}' for i in range(1, 5)] + [f'muse/sz-test-p134-{TAG}-int']:
        try: gh.call('DELETE', R + f'/git/refs/heads/{n}')
        except Exception: pass
    print('scratch refs deleted:', all(gh.call('GET', R + f'/git/ref/heads/{n}')[0] == 404 for n in set(refs)))
print('RESULTS'); [print(f'  {"PASS" if v else "FAIL"}  {k}') for k, v in res.items()]
print(f'{sum(res.values())}/{len(res)} PASS')
