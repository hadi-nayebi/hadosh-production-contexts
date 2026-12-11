#!/usr/bin/env python3
"""P130 tests. usage: test_p130.py <sz_job.py> [tag]
Part U: structural JSON merge (no network). Part A (ledger, scratch job branch muse/sz-jobs-test-p130-<tag>): root refused
outside integrate, --force-reason logged, legacy hold warned/flagged STALE and still respected, other locks unchanged.
Part B (integrate, scratch film branches muse/sz-test-p130-<tag>-*, SZ_INTEGRATION, SZ_JOBSYNC=0): two stretches forked
from the same base integrate back to back (include add + slate drop auto-merged), root held elsewhere -> refused,
--job holder allowed, real conflict refused, time insert refused, stretch without root/slates needs no lock.
All scratch refs deleted at the end. Nothing touches live or the real job branch."""
import base64, datetime as dt, json, os, pathlib, shutil, subprocess, sys, importlib.util
H = pathlib.Path.home()
spec = importlib.util.spec_from_file_location('gh', str(H / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(spec); spec.loader.exec_module(gh)
R = '/repos/hadi-nayebi/hadosh-production-contexts'; TOOL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else 'x'
PREFIX = 'section-zero/muse-polish/'; JB = f'muse/sz-jobs-test-p130-{TAG}'; refs = [JB]
ROOT = 'system/scenes/section-zero-b001-035.final.json'; SL = 'system/scenes/section-zero/slates.json'
def call(m, p, b=None):
    st, r = gh.call(m, R + p, b); assert st in (200, 201, 204), (m, p, st, r); return r
def mkref(name, sha):
    st, _ = gh.call('GET', R + f'/git/ref/heads/{name}'); assert st == 404, f'{name} exists: pick another tag'
    call('POST', '/git/refs', {'ref': f'refs/heads/{name}', 'sha': sha}); refs.append(name) if name not in refs else None
def refsha(name): return call('GET', f'/git/ref/heads/{name}')['object']['sha']
def commit(parent, files, msg):
    base = call('GET', f'/git/commits/{parent}')['tree']['sha'] if parent else None
    tr = [{'path': p, 'mode': '100644', 'type': 'blob', 'content': c} if c is not None else {'path': p, 'mode': '100644', 'type': 'blob', 'sha': None}
          for p, c in files.items()]
    t = call('POST', '/git/trees', dict({'tree': tr}, **({'base_tree': base} if base else {})))
    return call('POST', '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [parent] if parent else []})['sha']
def adv(name, files, msg):
    c = commit(refsha(name), files, msg); call('PATCH', f'/git/refs/heads/{name}', {'sha': c, 'force': False}); return c
def getf(br, rel):
    st, r = gh.call('GET', R + f'/contents/{PREFIX}{rel}?ref={br}'); return base64.b64decode(r['content']).decode() if st == 200 else None
res = {}
def run(e, *a):
    r = subprocess.run([sys.executable, TOOL, *a], env=e, capture_output=True, text=True)
    print(f'  $ {" ".join(a[:5])} -> rc {r.returncode} | {r.stdout.strip()[-100:]} | {r.stderr.strip()[-200:]}'); return r
dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False) + '\n'
NY = dt.timezone(dt.timedelta(hours=-5))
try:
    from zoneinfo import ZoneInfo; NY = ZoneInfo('America/New_York')
except Exception: pass

# ---------------- Part U: structural merge, local
sp = importlib.util.spec_from_file_location('sz', TOOL); os.environ['SZ_JOBSYNC'] = '0'
sz = importlib.util.module_from_spec(sp); sp.loader.exec_module(sz)
inc = lambda i: {'id': f'in-film-{i}', '$include': f'section-zero/s{i}.json#/beats'}
rootj = lambda incs, dur=829.711, extra=None: dict({'duration': dur, 'title': 'T’', 'nodes': [inc(i) for i in incs]}, **(extra or {}))
grp = lambda b, t=1.0: {'id': f'slate-B{b:03d}', 'time': [t, t + 4], 'children': [{'id': f'slate-B{b:03d}-plate', 'asset': 'room'}]}
slj = lambda bs, plate_t=None: {'nodes': {'slates': [{'id': 'slates', 'time': [294.85, 1e9], 'children': [grp(b, plate_t.get(b, 1.0) if plate_t else 1.0) for b in bs]}]}}
B = dump(rootj([8, 11])).encode(); O = dump(rootj([8, 10, 11])).encode(); L = dump(rootj([8, 9, 11])).encode()
d, why = sz.json_merge(B, O, L, ROOT)
res['U1 both added an include: live first then branch, before the shared successor'] = d is not None and [n['id'] for n in json.loads(d)['nodes']] == ['in-film-8', 'in-film-9', 'in-film-10', 'in-film-11']
res['U1 output keeps live formatting (indent 1, raw unicode, newline)'] = d is not None and d.decode().endswith('}\n') and 'T’' in d.decode() and '\n "duration"' in d.decode()
bs = [46, 47, 51, 52, 56]
d, why = sz.json_merge(dump(slj(bs)).encode(), dump(slj([51, 52, 56])).encode(), dump(slj([46, 47, 56])).encode(), SL)
res['U2 adjacent slate drops on both sides merge'] = d is not None and [g['id'] for g in json.loads(d)['nodes']['slates'][0]['children']] == ['slate-B056']
d, why = sz.json_merge(dump(slj(bs)).encode(), dump(slj(bs, {46: 2.0})).encode(), dump(slj(bs, {46: 3.0})).encode(), SL)
res['U3 same value changed on both sides -> refused'] = d is None and 'slate-B046' in why
d, why = sz.json_merge(dump(slj(bs)).encode(), dump(slj([47, 51, 52, 56])).encode(), dump(slj(bs, {46: 3.0})).encode(), SL)
res['U4 branch drops a slate live changed -> refused'] = d is None and 'deleted' in why
d, why = sz.json_merge(B, dump(rootj([8, 11], dur=840.2)).encode(), L, ROOT)
res['U5 time insert (duration change) never auto-merged in integrate'] = d is None and 'duration' in why
d, why = sz.json_merge(B, dump(rootj([8, 11], dur=840.2)).encode(), L, ROOT, integrating=False)
res['U5 ...but sync may merge it structurally'] = d is not None and json.loads(d)['duration'] == 840.2

try:
    # ---------------- Part A: ledger
    jobs = (H / 'workspace/section-zero/polish/plans/JOBS.md').read_text(); hdr = ''.join(jobs.splitlines(keepends=True)[:4])
    c0 = commit(None, {'section-zero/jobs/JOBS.md': hdr, 'section-zero/jobs/QUEUE.md': '# test queue\n'}, 'test: scratch job branch (P130)')
    mkref(JB, c0)
    d = pathlib.Path(f'/tmp/p130/{TAG}/pol'); shutil.rmtree(d.parent, ignore_errors=True); (d / 'plans/playbooks').mkdir(parents=True)
    (d / 'plans/JOBS.md').write_text(hdr); (d / 'plans/QUEUE.md').write_text('# test queue\n')
    for pb in ('JSON-1', 'REVIEW'): (d / f'plans/playbooks/{pb}.md').write_text(f'# {pb}\n')
    e = dict(os.environ, SZ_POLISH=str(d), SZ_JOBS_BRANCH=JB, SZ_JOBSYNC='1')
    subprocess.run([sys.executable, TOOL, 'jobs', 'adopt', c0], env=e, check=True, capture_output=True)
    led = lambda: (d / 'plans/JOBS.md').read_text(); rootown = lambda: (d / 'plans/locks/root/owner')
    print('A1 job lock root without a reason: refused, nothing changed')
    j1 = run(e, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'authA', '--title', 'P950 build').stdout.strip()
    h0 = refsha(JB); before = led()
    r = run(e, 'job', 'lock', j1, '--lock', 'root')
    res['A1 refused, points to integrate'] = r.returncode != 0 and 'integrate' in r.stderr and not rootown().exists()
    res['A1 ledger + job branch untouched'] = led() == before and refsha(JB) == h0
    print('A2 job start --lock root without a reason: refused before any row is written')
    r = run(e, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'authB', '--title', 'P951 x', '--lock', 'b950-955,root')
    res['A2 refused, no row, no partial lock'] = r.returncode != 0 and 'P951' not in led() and not (d / 'plans/locks/b950-955').exists()
    print('A3 non-root locks unchanged')
    r = run(e, 'job', 'lock', j1, '--lock', 'b950-955')
    res['A3 fragment lock still taken without a reason'] = r.returncode == 0 and (d / 'plans/locks/b950-955/owner').exists()
    print('A4 --force-reason: taken, logged, visible')
    r = run(e, 'job', 'lock', j1, '--lock', 'root', '--force-reason', 'test: hand merge of include order')
    lg = (d / 'plans/LOCKS_LOG.md').read_text() if (d / 'plans/LOCKS_LOG.md').exists() else ''
    res['A4 forced root taken + owner says forced'] = r.returncode == 0 and rootown().exists() and 'forced: test' in rootown().read_text()
    res['A4 LOCKS_LOG row + FORCED in the job-branch commit'] = j1 in lg and any('FORCED root' in x['commit']['message'] for x in call('GET', f'/commits?sha={JB}&per_page=5'))
    run(e, 'job', 'unlock', j1, '--lock', 'root')
    print('A5 legacy hold (taken before P130, 15 min ago, holder no commits): warned on every call, STALE, still respected')
    j2 = run(e, 'job', 'start', '--family', 'FIX', '--cat', 'JSON-1', '--agent', 'authC', '--title', 'P952 legacy').stdout.strip()
    rootown().parent.mkdir(parents=True, exist_ok=True)
    rootown().write_text(f'{j2} {(dt.datetime.now(NY) - dt.timedelta(minutes=15)):%Y-%m-%d %H:%M:%S}\n')
    r = run(e, 'job', 'audit')
    res['A5 any sz_job call warns (holder + age)'] = 'WARNING root held by ' + j2 in r.stderr
    r = run(e, 'locks')
    res['A5 locks: holder + OVER 2 MIN; not STALE (holder committed on the job branch just now)'] = r.returncode == 0 and j2 in r.stdout and 'OVER 2 MIN' in r.stdout and 'STALE' not in r.stdout
    rootown().write_text(f'J7777 {(dt.datetime.now(NY) - dt.timedelta(minutes=15)):%Y-%m-%d %H:%M:%S}\n')
    r = run(e, 'locks')
    res['A5 holder with no commit for 10 min: STALE'] = 'J7777' in r.stdout and 'STALE' in r.stdout and 'last commit none' in r.stdout
    rootown().write_text(f'{j2} {(dt.datetime.now(NY) - dt.timedelta(minutes=15)):%Y-%m-%d %H:%M:%S}\n')
    r = run(e, 'job', 'lock', j1, '--lock', 'root', '--force-reason', 'test')
    res['A5 legacy hold respected (another job refused)'] = r.returncode != 0 and rootown().read_text().split()[0] == j2
    rootown().write_text(f'{j2} {(dt.datetime.now(NY) - dt.timedelta(seconds=30)):%Y-%m-%d %H:%M:%S}\n')
    r = run(e, 'locks', 'root')
    res['A5 fresh hold: no flags'] = j2 in r.stdout and 'STALE' not in r.stdout and 'OVER' not in r.stdout
    shutil.rmtree(rootown().parent)

    # ---------------- Part B: integrate
    INT = f'muse/sz-test-p130-{TAG}-int'
    base = commit(None, {PREFIX + ROOT: dump(rootj([8, 9, 10, 11])), PREFIX + SL: dump(slj(bs)),
                         PREFIX + 'CHANGELOG.json': json.dumps({'schema': 'muse-changelog/1', 'show': 5, 'entries': []}) + '\n',
                         PREFIX + 'tools/x.txt': 'x\n'}, 'test base (P130)')
    mkref(INT, base)
    eb = dict(os.environ, SZ_INTEGRATION=INT, SZ_JOBSYNC='0', SZ_POLISH=str(d))
    def review_row(jid, sha):   # a REVIEW pass row naming the commit (the integrate precondition)
        row = f'| {jid} | REVIEW | REVIEW | t | rev | test review | 2026-12-11 08:00:00 | 2026-12-11 08:01:00 | 1:00 | pass | n/a: test | [{sha[:7]}](x) | — | | ravi |\n'
        (d / 'plans/JOBS.md').write_text(led() + row)
    card = d / 'card.json'; card.write_text(json.dumps({'title': 'test card', 'bullets': ['x'], 'beats': 'B046', 'tag': 'TOOL'}))
    print('B1 two stretches forked from the same base integrate back to back')
    mkref(INT + '-s1', base); mkref(INT + '-s2', base)
    s1 = adv(INT + '-s1', {PREFIX + SL: dump(slj([47, 51, 52, 56])), PREFIX + 'system/scenes/section-zero/s9.json': '{"beats": []}\n'}, 's1: build + slate drop B046')
    s2 = adv(INT + '-s2', {PREFIX + SL: dump(slj([46, 47, 52, 56])), PREFIX + ROOT: dump(rootj([8, 9, 10, 10.5, 11])),
                           PREFIX + 'system/scenes/section-zero/s10.json': '{"beats": []}\n'}, 's2: new include + slate drop B051')
    review_row('J9001', s1); review_row('J9002', s2)
    r1 = run(eb, 'integrate', INT + '-s1', '--review', 'J9001', '-m', 'v2 s1', '--no-card', 'test (scratch base has no v1 commit for the card version)')
    r2 = run(eb, 'integrate', INT + '-s2', '--review', 'J9002', '-m', 'v3 s2', '--no-card', 'test')
    sl = json.loads(getf(INT, SL) or '{}'); rt = json.loads(getf(INT, ROOT) or '{}')
    res['B1 first integrate ok, lock taken + released'] = r1.returncode == 0 and 'taken+released' in r1.stdout
    res['B1 second integrate auto-merged (no conflict)'] = r2.returncode == 0 and 'slates.json' in r2.stdout
    res['B1 live has both slate drops'] = [g['id'] for g in sl['nodes']['slates'][0]['children']] == ['slate-B047', 'slate-B052', 'slate-B056']
    res['B1 live root has the new include in story order'] = [n['id'] for n in rt.get('nodes', [])] == ['in-film-8', 'in-film-9', 'in-film-10', 'in-film-10.5', 'in-film-11']
    res['B1 both fragments on live'] = getf(INT, 'system/scenes/section-zero/s9.json') is not None and getf(INT, 'system/scenes/section-zero/s10.json') is not None \

    res['B1 root lock free afterwards'] = not rootown().exists()
    res['B1 forward merge done (branch contains live)'] = call('GET', f'/compare/{INT}-s2...{INT}?per_page=1')['ahead_by'] == 0
    print('B2 root held by another job: refused with holder + age, live untouched')
    mkref(INT + '-s3', refsha(INT)); s3 = adv(INT + '-s3', {PREFIX + SL: dump(slj([52, 56]))}, 's3: slate drop B047'); review_row('J9003', s3)
    rootown().parent.mkdir(parents=True, exist_ok=True); rootown().write_text(f'J8888 {dt.datetime.now(NY):%Y-%m-%d %H:%M:%S}\n')
    h0 = refsha(INT); r = run(eb, 'integrate', INT + '-s3', '--review', 'J9003', '-m', 'v4 s3', '--no-card', 'test')
    res['B2 refused naming the holder'] = r.returncode != 0 and 'J8888' in r.stderr and refsha(INT) == h0
    print('B3 --job = the holder (legacy hold): allowed, the hold stays')
    r = run(eb, 'integrate', INT + '-s3', '--review', 'J9003', '-m', 'v4 s3', '--no-card', 'test', '--job', 'J8888')
    res['B3 integrated, J8888 still holds root'] = r.returncode == 0 and refsha(INT) != h0 and rootown().read_text().split()[0] == 'J8888'
    print('B4 stretch touching neither root nor slates needs no lock')
    mkref(INT + '-s4', refsha(INT)); s4 = adv(INT + '-s4', {PREFIX + 'tools/x.txt': 'x4\n'}, 's4'); review_row('J9004', s4)
    r = run(eb, 'integrate', INT + '-s4', '--review', 'J9004', '-m', 'v5 s4', '--no-card', 'test')
    res['B4 integrated while root held elsewhere'] = r.returncode == 0 and 'not needed' in r.stdout
    shutil.rmtree(rootown().parent)
    print('B5 real conflict (same slate value both sides): refused, live untouched, lock released')
    cur = json.loads(getf(INT, SL)); mkref(INT + '-s5', refsha(INT))
    o5 = json.loads(json.dumps(cur)); o5['nodes']['slates'][0]['children'][0]['time'] = [7, 9]
    s5 = adv(INT + '-s5', {PREFIX + SL: dump(o5)}, 's5 edit B052 time'); review_row('J9005', s5)
    l5 = json.loads(json.dumps(cur)); l5['nodes']['slates'][0]['children'][0]['time'] = [8, 9]; adv(INT, {PREFIX + SL: dump(l5)}, 'live edits B052 time')
    h0 = refsha(INT); r = run(eb, 'integrate', INT + '-s5', '--review', 'J9005', '-m', 'v s5', '--no-card', 'test')
    res['B5 refused with the path named'] = r.returncode != 0 and 'slate-B052' in r.stderr and '/time' in r.stderr and refsha(INT) == h0 and not rootown().exists()
    print('B6 time insert onto a moved root: refused')
    mkref(INT + '-s6', refsha(INT)); cr = json.loads(getf(INT, ROOT)); cr['duration'] = 840.2
    s6 = adv(INT + '-s6', {PREFIX + ROOT: dump(cr)}, 's6 time insert'); review_row('J9006', s6)
    lr = json.loads(getf(INT, ROOT)); lr['nodes'].append(inc(12)); adv(INT, {PREFIX + ROOT: dump(lr)}, 'live adds include 12')
    h0 = refsha(INT); r = run(eb, 'integrate', INT + '-s6', '--review', 'J9006', '-m', 'v s6', '--no-card', 'test')
    res['B6 refused (duration)'] = r.returncode != 0 and 'duration' in r.stderr and refsha(INT) == h0
finally:
    for n in refs + [f'muse/sz-test-p130-{TAG}-int-s{i}' for i in range(1, 7)] + [f'muse/sz-test-p130-{TAG}-int']:
        try: gh.call('DELETE', R + f'/git/refs/heads/{n}')
        except Exception: pass
    print('scratch refs deleted:', all(gh.call('GET', R + f'/git/ref/heads/{n}')[0] == 404 for n in set(refs)))
print('RESULTS'); [print(f'  {"PASS" if v else "FAIL"}  {k}') for k, v in res.items()]
print(f'{sum(res.values())}/{len(res)} PASS')
