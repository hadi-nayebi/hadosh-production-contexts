#!/usr/bin/env python3
"""Dashboard git history (Hadi, 2026-12-11 15:37: "leave a good Git history in your dashboard so
you can review your history for context when building new features").

  python3 ship.py "<type>: <what changed and why>"   commit every tracked change locally, then mirror
                                                      to GitHub branch muse/sz-dashboard
  python3 ship.py --mirror                            mirror the local HEAD only (no new commit)

Local repo = this folder (the primary history: `git log -p`, `git log --stat`).
Remote mirror = hadi-nayebi/hadosh-production-contexts @ muse/sz-dashboard, path section-zero/dashboard/,
one remote commit per ship with the same message. Text only. Never the video branch.
Commit message convention: "<area>: <change> — <why / Hadi rule>" with area in
collector | page | job | data | docs. Page versions (artifact builds) are recorded in SPACE_VERSIONS.md.
"""
import sys, os, subprocess, hashlib
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-dashboard'
BASE_BR = 'muse/sz-jobs'
PRE = 'section-zero/dashboard/'

def git(*a):
    return subprocess.run(['git', '-C', D, *a], capture_output=True, text=True)

def blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def mirror(msg):
    # FIX-2235 (crons <=100/h): at most ONE remote mirror per 15 min; local commits always happen,
    # the next mirror carries every local change since (mirror = local HEAD tree).
    import time, json
    stamp = D + '/.last_mirror'
    try: last = float(open(stamp).read())
    except Exception: last = 0
    if time.time() - last < 900:
        print(f'mirror deferred (last {int(time.time() - last)} s ago, min 900 s; local commit kept)'); return True
    # FIX-0156 (Reviews, 2026-12-12 01:56): stop under the shared 800 floor and on any 403/429;
    # 01:49-01:50 ship.py kept POSTing trees at 0 remaining (gitq/CALLERS.log). Local commit kept.
    st0, rl = gh.call('GET', '/rate_limit')
    try: rem = rl['resources']['core']['remaining']
    except Exception: rem = 0
    if st0 in (403, 429) or rem < 800:
        print(f'mirror deferred (GitHub core remaining {rem}, floor 800; local commit kept)'); return True
    # v32: stamp only on success — a failed mirror (23:10 KeyError 'tree')
    # used to throttle its own retry for 15 min.
    st, ref = gh.call('GET', R + '/git/ref/heads/' + BR)
    if st == 404:
        st, b = gh.call('GET', R + '/git/ref/heads/' + BASE_BR)
        st, r = gh.call('POST', R + '/git/refs', {'ref': 'refs/heads/' + BR, 'sha': b['object']['sha']})
        if st not in (200, 201): print('mirror: cannot create branch', st, r); return False
        st, ref = gh.call('GET', R + '/git/ref/heads/' + BR)
    # v32: reader-cap synthetic 304 bodies have no object/tree — the old
    # code KeyError'd (23:10, again 23:44) and the stamp throttled retry.
    # Unavailable = defer cleanly, local commit kept, stamp untouched.
    if 'object' not in ref:
        print(f'mirror deferred: ref read {st} {str(ref)[:160]}'); return False
    head = ref['object']['sha']
    st, c = gh.call('GET', R + '/git/commits/' + head)
    if 'tree' not in c:
        print(f'mirror deferred: commit read {st} {str(c)[:160]}'); return False
    st, tr = gh.call('GET', R + '/git/trees/' + c['tree']['sha'] + '?recursive=1')
    if 'tree' not in tr:
        print(f'mirror deferred: tree read {st} {str(tr)[:160]}'); return False
    remote = {e['path']: e['sha'] for e in tr.get('tree', []) if e['type'] == 'blob' and e['path'].startswith(PRE)}
    files = git('ls-files').stdout.split()
    changes = []
    for f in files:
        data = open(os.path.join(D, f), 'rb').read()
        p = PRE + f
        if remote.get(p) != blob_sha(data):
            changes.append({'path': p, 'mode': '100644', 'type': 'blob', 'content': data.decode('utf-8', 'replace')})
    for p in remote:
        if p[len(PRE):] not in files:
            changes.append({'path': p, 'mode': '100644', 'type': 'blob', 'sha': None})
    if not changes:
        open(stamp, 'w').write(str(time.time())); print('mirror: remote already matches'); return True
    st, t = gh.call('POST', R + '/git/trees', {'base_tree': c['tree']['sha'], 'tree': changes})
    if st not in (200, 201): print('mirror: tree failed', st, t); return False
    # Reviews 16:47: the API defaults author/committer to the token identity
    # (Hadi Nayebi), so every mirrored commit was re-authored under Hadi's name
    # — the same disease as the bare SWEEP commits on muse/sz-jobs. The local
    # commits are Ravi (Muse); set both explicitly so the mirror matches.
    ident = {'name': 'Ravi (Muse)', 'email': 'ravi@muse.local'}
    if 'sha' not in t: print('mirror: tree response has no sha', st, str(t)[:200]); return False
    st, nc = gh.call('POST', R + '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head], 'author': ident, 'committer': ident})
    if 'sha' not in nc: print('mirror: commit failed', st, str(nc)[:200]); return False
    st, r = gh.call('PATCH', R + '/git/refs/heads/' + BR, {'sha': nc['sha'], 'force': False})
    ok = st == 200
    if ok: open(stamp, 'w').write(str(time.time()))
    print(f'mirror: {"ok" if ok else "FAILED"} {len(changes)} files -> {BR}@{nc["sha"][:7]}' if ok else f'mirror FAILED {st} {r}')
    return ok

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--mirror':
        msg = git('log', '-1', '--format=%B').stdout.strip()
    else:
        msg = ' '.join(args).strip()
        if not msg: sys.exit('need a commit message: "<area>: <change> — <why>"')
        git('add', '-A')
        r = git('commit', '-m', msg)
        print(r.stdout.strip().splitlines()[0] if r.returncode == 0 else 'local: nothing to commit')
    mirror(msg)
