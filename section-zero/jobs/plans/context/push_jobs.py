#!/usr/bin/env python3
"""Shared job files on muse/sz-jobs (HQ order hq-20261211-1524 rule 2, Hadi 15:19).
  pull : fetch every remote job file whose content differs from local and is NEWER by its
         `updated:` field (or missing locally) -> write locally. Remote wins ties only if local
         is not running/claimed by ravi.
  push : one commit with every local job file (plans/jobs/ctx/*.md) + the context scripts that
         differ from the remote tree. Non-force ref update: if the branch moved (someone else
         committed first), it pulls and retries once; a file whose remote copy was claimed by
         someone else in between is NOT overwritten (first commit wins) and is reported.
Remote path: section-zero/jobs/plans/jobs/ctx/<row>.md . Text only, never the video branch."""
import sys as _s0, os as _o0; _s0.path.insert(0, _o0.path.dirname(_o0.path.realpath(__file__)))
import sys, os, re, glob, hashlib, base64, json
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
PRE = 'section-zero/jobs/plans/'
EXTRA = ['context/jobs_migrate.py', 'context/jobstats.py', 'context/jobviews.py', 'context/jobs_repair.py',
         'context/beat_fm.py', 'context/push_jobs.py', 'playbooks/CTX.md', 'context/WORKER_BRIEF.md',
         'CTX_JOBLIST.md', 'context/STATS.csv']

VIEWS = ['CTX_JOBLIST.md', 'context/STATS.csv', 'context/STATS_LATEST.md', 'context/BLOCKERS.md']

def blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def fmval(t, k):
    m = re.search(rf'^{k}: ?"?([^"\n]*)', t, re.M); return m.group(1).strip() if m else ''

def remote_tree():
    st, ref = gh.call('GET', R + '/git/ref/heads/' + BR)
    head = ref['object']['sha']
    st, c = gh.call('GET', R + '/git/commits/' + head)
    st, tr = gh.call('GET', R + '/git/trees/' + c['tree']['sha'] + '?recursive=1')
    if tr.get('truncated'): print('WARN tree truncated')
    return head, c['tree']['sha'], {e['path']: e['sha'] for e in tr['tree'] if e['type'] == 'blob' and e['path'].startswith(PRE)}

def get_blob(sha):
    st, b = gh.call('GET', R + '/git/blobs/' + sha); return base64.b64decode(b['content'])

LAST = L + 'jobs/.last_pull'

def changed_since(head):
    """Remote job-file paths changed between the last pulled commit and head (None = unknown, check all)."""
    if not os.path.exists(LAST): return None
    base = open(LAST).read().strip()
    if base == head: return set()
    st, c = gh.call('GET', R + f'/compare/{base}...{head}')
    if st != 200 or len(c.get('files', [])) >= 300: return None
    return {f['filename'] for f in c['files']}

def pull(tree=None):
    head, _, tree = tree or remote_tree()
    only = changed_since(head)
    got = []
    for path, sha in tree.items():
        if not path.startswith(PRE + 'jobs/ctx/'): continue
        if only is not None and path not in only: continue
        loc = L + path[len(PRE):]
        ld = open(loc, 'rb').read() if os.path.exists(loc) else None
        if ld is not None and blob_sha(ld) == sha: continue
        rd = get_blob(sha).decode()
        if ld is not None:
            lt = ld.decode()
            if fmval(lt, 'owner') == 'ravi' and fmval(lt, 'status') in ('claimed', 'running') and fmval(rd, 'owner') != 'noema': continue
        import jobguard  # FIX-OVERWRITE-0151: full-date newest-wins (old check was a string compare), body never stripped
        if not jobguard.guarded_write(loc, rd, 'push_jobs.pull'): continue
        got.append(os.path.basename(loc))
    open(LAST, 'w').write(head)
    print(f'pull: {len(got)} job files updated from {BR}@{head[:7]} {got[:20]}')
    return got

def push(msg):
    for attempt in range(2):
        head, base, tree = remote_tree()
        only = changed_since(head)
        changes, lost = [], []
        if '--views-only' in sys.argv:  # HQ 15:53: sweep = generated views only, never job/beat files
            locs = [L + f for f in VIEWS if os.path.exists(L + f)]
        else:
            locs = sorted(glob.glob(L + 'jobs/ctx/*.md')) + [L + f for f in EXTRA if os.path.exists(L + f)]
        for loc in locs:
            rel = PRE + os.path.relpath(loc, L); data = open(loc, 'rb').read()
            if tree.get(rel) == blob_sha(data): continue
            if rel in tree and '/jobs/ctx/' in rel and (only is None or rel in only):
                rd = get_blob(tree[rel]).decode()
                if fmval(rd, 'owner') == 'noema' and fmval(rd, 'status') in ('claimed', 'running') and fmval(data.decode(), 'owner') != 'noema':
                    import jobguard
                    if jobguard.guarded_write(loc, rd, 'push_jobs.push'): lost.append(os.path.basename(loc)); continue
            changes.append({'path': rel, 'mode': '100644', 'type': 'blob', 'content': data.decode()})
        if not changes: print('push: nothing to push', 'lost to noema:', lost); return
        for k in range(6):  # re-base the same change set on a moving branch (mirror commits often)
            if k:
                st, ref = gh.call('GET', R + '/git/ref/heads/' + BR); new = ref['object']['sha']
                st, cmp = gh.call('GET', R + f'/compare/{head}...{new}')
                moved = {f['filename'] for f in cmp.get('files', [])}
                clash = [ch['path'] for ch in changes if ch['path'] in moved and '/jobs/ctx/' in ch['path']]
                if clash:
                    print('push: job files changed remotely meanwhile, dropped from this push:', clash)
                    changes = [ch for ch in changes if ch['path'] not in clash]
                st, nc = gh.call('GET', R + '/git/commits/' + new); head, base = new, nc['tree']['sha']
            st, t = gh.call('POST', R + '/git/trees', {'base_tree': base, 'tree': changes})
            st, c = gh.call('POST', R + '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head]})
            st, r = gh.call('PATCH', R + '/git/refs/heads/' + BR, {'sha': c['sha'], 'force': False})
            if st == 200: break
        if st == 200:
            open(LAST, 'w').write(c['sha'])
            print(f'push: {len(changes)} files in {c["sha"][:7]} on {BR}; lost to noema (first commit wins): {lost}'); return
        print('push: branch moved, pulling and retrying'); pull()
    print('push: FAILED twice')

if __name__ == '__main__':
    if 'pull' in sys.argv: pull()
    if 'push' in sys.argv: push(' '.join(a for a in sys.argv[1:] if a not in ('pull', 'push', '--views-only')) or 'CTX job files')
