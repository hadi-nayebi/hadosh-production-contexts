#!/usr/bin/env python3
"""sz_jobsync.py: keep the local job-system folder (plans/) in sync with the shared job branch (P103).

The job branch (muse/sz-jobs, folder section-zero/jobs/) is the shared truth: queue, ledger, job docs, playbooks, locks.
Every job state change runs as a transaction:
    pull (fetch the branch head; 3-way union-merge any remote change into the local copy)
    -> snapshot local state files -> run the edit -> commit the changed files on top of that head
    -> update the branch ref fast-forward only.
If another Muse moved the branch in between, GitHub refuses the update (422): the snapshot is restored, the remote change
is pulled and the edit runs again on the fresh state, so a lock or job id already taken elsewhere is seen and refused
("claim = first push wins"). If GitHub is unreachable the local edit stands and the next transaction pushes it.
Text only: binaries never go here (they live in Drive, see DRIVE_FILES.md).

    sz_job.py jobs status            local vs branch: changed files both sides
    sz_job.py jobs pull              bring every remote change into plans/ (union merge for ledgers)
    sz_job.py jobs push -m "J0116 doc P103 jobs: ..." [paths...]   commit changed job documents (text, keep rules)
    sz_job.py jobs push -m "sync: hourly"   the hourly one-liner (TLDR): every changed job doc + ledgers, nothing if none
"""
import base64, contextlib, datetime as dt, fcntl, hashlib, json, os, pathlib, re, subprocess, sys, tempfile, time

REPO = '/repos/hadi-nayebi/hadosh-production-contexts'
BRANCH = os.environ.get('SZ_JOBS_BRANCH', 'muse/sz-jobs')   # tests use a scratch branch
PFX = 'section-zero/jobs/'
POLISH = pathlib.Path(os.environ.get('SZ_POLISH', pathlib.Path.home() / 'workspace/section-zero/polish'))
PL = POLISH / 'plans'
EXTRA = {'log/TIMINGS.md': POLISH / 'TIMINGS.md', 'log/AGENT_LOG.md': POLISH / 'tldr/AGENT_LOG.md',
         'DECISIONS.md': POLISH / 'DECISIONS.md'}
STATE_FILES = ('JOBS.md', 'QUEUE.md', 'LESSONS.md', 'JOBMGMT_LOG.md', 'log/TIMINGS.md', 'log/AGENT_LOG.md', 'DECISIONS.md')
EX = re.compile(r'/(system|tools|basetree|base|new|wt\d*|wt_[^/]*|render_queue|frames|out|tmp|cache|__pycache__|try|old|pristine|scenes[^/]*|assets|site|test|applied|work|local)/')
EXT = ('.md', '.json', '.py', '.sh', '.txt', '.csv', '.yaml')
gh = None   # set by the caller (sz_job.py passes its gh module)

def _state_path(): return PL / '.sz_jobs_sync.json'
def _base_dir(): return PL / '.sz_jobs_base'
def bsha(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def lpath(rel): return EXTRA.get(rel) or PL / rel

def keep(rel, size):
    """Which local files belong on the job branch (text, small, not film copies or scratch)."""
    if rel.startswith('.') or not rel.endswith(EXT) or EX.search('/' + rel): return False
    if re.search(r'(^|/)HQ[^/]*\.json$', rel) and rel != 'HQ-noema.json': return False   # mailbox copies never go up (review J0129)
    if rel.startswith(('render_queue/', 'locks/')) or rel.endswith('.lock'): return False
    if rel.endswith('.json') and size > 100_000: return False
    return size <= 300_000

class Offline(Exception): pass
class Conflict(Exception): pass

def call(m, path, body=None):
    st, r = gh.call(m, REPO + path, body)
    if st == 429 or (st == 403 and 'rate' in json.dumps(r).lower()):
        sys.exit(f'GitHub rate limit ({st}) on the job branch: hard stop, report it; do not retry')
    if st == 422 and m == 'PATCH': raise Conflict()
    if st not in (200, 201): raise Offline(f'{m} {path} -> {st} {json.dumps(r)[:200]}')
    return r

def load_state():
    p = _state_path()
    return json.loads(p.read_text()) if p.exists() else {'head': None, 'files': {}}
def save_state(s):
    tmp = _state_path().with_suffix('.tmp'); tmp.write_text(json.dumps(s)); tmp.replace(_state_path())

def remote_files(head):
    t = call('GET', f'/git/trees/{call("GET", f"/git/commits/{head}")["tree"]["sha"]}?recursive=1')
    if t.get('truncated'): raise Offline('tree truncated')
    return {x['path'][len(PFX):]: x['sha'] for x in t['tree'] if x['type'] == 'blob' and x['path'].startswith(PFX)}

def blob(sha): return base64.b64decode(call('GET', f'/git/blobs/{sha}')['content'])

def _base(rel):
    p = _base_dir() / rel
    return p.read_bytes() if p.exists() else b''
def _set_base(rel, data):
    p = _base_dir() / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)

def _merge(local, base, remote):
    """3-way merge; ledgers are append-mostly tables, so overlapping additions keep both sides (union)."""
    with tempfile.TemporaryDirectory() as d:
        fs = []
        for n, b in (('l', local), ('b', base), ('r', remote)):
            f = os.path.join(d, n); open(f, 'wb').write(b); fs.append(f)
        out = subprocess.run(['git', 'merge-file', '--union', '-p'] + fs, capture_output=True)
        return out.stdout

def _locks_local():
    out = {}
    for d in (PL / 'locks').glob('*') if (PL / 'locks').exists() else []:
        if (d / 'owner').is_file(): out[f'locks/{d.name}/owner'] = d / 'owner'
    return out

def _write_local(rel, data):
    p = lpath(rel); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.szsync'); tmp.write_bytes(data); tmp.replace(p)

def pull(rels=None):
    """Bring remote changes into the local copy. rels=None: every file on the branch. Returns (head, remote map)."""
    s = load_state()
    h = call('GET', f'/git/ref/heads/{BRANCH}')['object']['sha']
    if h == s['head'] and rels is not None and not set(rels) & set(s.get('lag', ())): return h, s['files']
    rf = remote_files(h); old = s['files']
    want = set(rf) | {r for r in old if r.startswith('locks/')} if rels is None else (set(rels) | {r for r in set(rf) | set(old) if r.startswith('locks/')})
    for rel in sorted(want):
        r_sha, o_sha = rf.get(rel), old.get(rel)
        if r_sha == o_sha: continue
        p = lpath(rel)
        if rel.startswith('locks/'):            # locks: the branch decides (first push won)
            if r_sha is None:
                if p.exists() and o_sha and bsha(p.read_bytes()) == o_sha: p.unlink(); _rmdir(p.parent)
            else: _write_local(rel, blob(r_sha))
            continue
        if r_sha is None:                         # deleted remotely
            if p.exists() and o_sha and bsha(p.read_bytes()) == o_sha: p.unlink()
            continue
        rraw = blob(r_sha); rdata = rraw
        if p.exists():
            ldata = p.read_bytes(); lsha = bsha(ldata)
            if o_sha is not None and lsha not in (o_sha, r_sha):        # both sides changed: 3-way union merge
                base = _base(rel)
                if bsha(base) != o_sha: base = blob(o_sha)
                rdata = _merge(ldata, base, rraw)
            elif o_sha is None and lsha != r_sha:                        # new on both sides: shared leading lines are the
                rdata = _merge(ldata, _common_prefix(ldata, rraw), rraw)  # base, so a common file is never doubled (review J0129)
        if rel == 'JOBS.md' and rdata is not rraw: rdata = dedupe_jobs(rdata)   # a merge happened (P111)
        _write_local(rel, rdata); _set_base(rel, rraw)
    if rels is None: files, lag = rf, set()
    else:                                         # partial pull: only the files actually brought in count as synced;
        files = dict(old)                         # the rest keep their old sha (listed in 'lag') so the next pull of
        for rel in want:                          # them still fetches the remote change (review J0129)
            if rel in rf: files[rel] = rf[rel]
            else: files.pop(rel, None)
        lag = (set(s.get('lag', ())) | {r for r in set(rf) | set(old) if rf.get(r) != old.get(r)}) - set(want)
    save_state({'head': h, 'files': files, 'lag': sorted(lag)})
    return h, files

def _common_prefix(a, b):
    la, lb = a.splitlines(keepends=True), b.splitlines(keepends=True); n = 0
    while n < min(len(la), len(lb)) and la[n] == lb[n]: n += 1
    return b''.join(la[:n])

def _rmdir(d):
    with contextlib.suppress(OSError): d.rmdir()

def changed(rf, rels):
    """Files whose local bytes differ from the branch; locks present on the branch but gone locally are deletions."""
    items, deletes = [], []
    loc = dict(_locks_local())
    for rel in set(rels) | set(loc):
        p = loc.get(rel) or lpath(rel)
        if p.is_file():
            data = p.read_bytes()
            if bsha(data) != rf.get(rel): items.append((rel, data))
    for rel in rf:
        if rel.startswith('locks/') and rel not in loc: deletes.append(rel)
    return items, deletes

def commit(parent, items, deletes, msg):
    tree = []
    for rel, data in items:
        try: tree.append({'path': PFX + rel, 'mode': '100644', 'type': 'blob', 'content': data.decode('utf-8')})
        except UnicodeDecodeError: continue
    tree += [{'path': PFX + rel, 'mode': '100644', 'type': 'blob', 'sha': None} for rel in deletes]
    if not tree: return None
    bt = call('GET', f'/git/commits/{parent}')['tree']['sha']
    t = call('POST', '/git/trees', {'base_tree': bt, 'tree': tree})
    c = call('POST', '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [parent]})
    call('PATCH', f'/git/refs/heads/{BRANCH}', {'sha': c['sha'], 'force': False})   # Conflict if someone pushed first
    return c['sha']

def _after_push(sha, items, deletes, rf):
    rf = dict(rf)
    for rel, data in items: rf[rel] = bsha(data); _set_base(rel, data)
    for rel in deletes: rf.pop(rel, None)
    save_state({'head': sha, 'files': rf, 'lag': load_state().get('lag', [])})

def _restore(snap):
    """Put the state files and locks back exactly as they were before the edit ran."""
    for rel, data in snap.items():
        p = lpath(rel)
        if data is None:
            if p.exists(): p.unlink(); rel.startswith('locks/') and _rmdir(p.parent)
        else: _write_local(rel, data)
    for rel, p in _locks_local().items():
        if rel not in snap: p.unlink(); _rmdir(p.parent)

_STATUS_RANK = {'queued': 0, 'running': 1, 'paused': 2, 'ready': 3}
def dedupe_jobs(data):
    """After a merge of JOBS.md, two versions of the same row (same job id, same start and agent: one side updated it,
    the union merge kept both) collapse to the version with the latest state change, at the first row's position.
    Rows that share an id but are different jobs (other start or agent) are kept and reported; `job audit` lists them."""
    lines = data.decode('utf-8', 'replace').splitlines(keepends=True)
    def cells(l): return [x.strip() for x in l.strip().strip('|').split('|')]
    def score(c):
        end = c[7] if len(c) > 7 and c[7] not in ('', '—', '-') else ''
        st = c[9].split()[0] if len(c) > 9 and c[9].split() else ''
        return (end, _STATUS_RANK.get(st, 4 if st else -1), sum(1 for x in c if x not in ('', '—')))
    best, first, warn = {}, {}, []
    for i, l in enumerate(lines):
        m = re.match(r'\| (J\d+) ', l)
        if not m: continue
        c = cells(l); key = (m.group(1), c[6] if len(c) > 6 else '', (c[4].split() or [''])[0] if len(c) > 4 else '')
        if key not in best or score(c) > score(cells(best[key][1])): best[key] = (first.get(key, i), l)
        first.setdefault(key, i)
    keep = {i: best[k][1] for k, i in first.items()}
    out, seen_ids = [], {}
    for i, l in enumerate(lines):
        m = re.match(r'\| (J\d+) ', l)
        if not m: out.append(l); continue
        if i not in keep: continue
        jid = m.group(1)
        if jid in seen_ids: warn.append(jid)
        seen_ids[jid] = 1; out.append(keep[i])
    if warn: print(f'WARNING JOBS.md: {sorted(set(warn))} are different jobs with the same id (other start/agent): '
                   'kept both; renumber the newer one (`job audit`)', file=sys.stderr)
    return ''.join(out).encode('utf-8')

@contextlib.contextmanager
def _local_lock():
    PL.mkdir(parents=True, exist_ok=True)
    with open(PL / '.sz_jobs.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); yield

def txn(edit, extra=()):
    """Run edit() as one job-branch commit. edit returns the commit message (str) or None. SystemExit from edit is
    committed too (e.g. a 'queued' row) and then re-raised."""
    rels = set(STATE_FILES) | set(extra)
    with _local_lock():
        for attempt in range(6):
            try: h, rf = pull(rels)
            except Offline as e:
                print(f'WARNING job branch unreachable ({e}); edit kept locally, next sz_job.py call pushes it', file=sys.stderr)
                return edit()
            snap = {rel: (lpath(rel).read_bytes() if lpath(rel).is_file() else None) for rel in rels}
            snap.update({rel: p.read_bytes() for rel, p in _locks_local().items()})
            exc, msg = None, None
            try: msg = edit()
            except SystemExit as e: exc = e
            if exc is not None and not getattr(exc, 'commit_msg', None):
                _restore(snap)                    # the command refused its own checks: undo any partial write and make
                raise exc                         # NO job-branch commit (P111; was 'sync: <error text>', d4587a0)
            items, deletes = changed(rf, rels)
            if items or deletes:
                m = msg or (getattr(exc, 'commit_msg', None) or f'sync: {exc}' if exc else 'sync: local edits')
                try:
                    sha = commit(h, items, deletes, m)
                    if sha: _after_push(sha, items, deletes, rf)
                except Conflict:
                    _restore(snap)                                       # restore, pull the other push, redo the edit
                    time.sleep(0.5 + attempt); continue
                except Offline as e:
                    print(f'WARNING push failed ({e}); edit kept locally, next sz_job.py call pushes it', file=sys.stderr)
            if exc: raise exc
            return msg
        sys.exit('job branch kept moving under 6 attempts: try again in a minute')

# ------------------------------------------------------------------ docs + status commands
def doc_candidates(paths=None):
    out = {}
    if paths:
        for p in paths:
            p = pathlib.Path(p).resolve()
            for f in ([p] if p.is_file() else p.rglob('*')):
                if f.is_file():
                    try: rel = f.relative_to(PL.resolve()).as_posix()
                    except ValueError: continue
                    if keep(rel, f.stat().st_size): out[rel] = f
        return out
    for f in PL.rglob('*'):
        if f.is_file():
            rel = f.relative_to(PL).as_posix()
            if keep(rel, f.stat().st_size): out[rel] = f
    for rel, f in EXTRA.items():
        if f.is_file(): out[rel] = f
    return out

def push_docs(msg, paths=None):
    cands = doc_candidates(paths)
    def edit(): return msg
    return txn(edit, extra=tuple(cands))

def status():
    s = load_state(); h = call('GET', f'/git/ref/heads/{BRANCH}')['object']['sha']; rf = remote_files(h)
    loc = doc_candidates(); loc.update(_locks_local())
    local_changed = sorted(r for r, p in loc.items() if bsha(p.read_bytes()) != s['files'].get(r))
    remote_changed = sorted(r for r in set(rf) | set(s['files']) if rf.get(r) != s['files'].get(r))
    print(json.dumps({'branch': BRANCH, 'head': h[:7], 'synced_at': (s['head'] or '')[:7],
                      'local_changed': local_changed[:60], 'n_local_changed': len(local_changed),
                      'remote_changed': remote_changed[:60], 'n_remote_changed': len(remote_changed)}, indent=1))

def adopt(head):
    """Cut-over: record that the local copy equals the branch at `head` (after seeding)."""
    rf = remote_files(head); s = {'head': head, 'files': rf}
    for rel, sha in rf.items():
        p = lpath(rel)
        if not p.is_file(): continue
        data = p.read_bytes()
        _set_base(rel, data if bsha(data) == sha else blob(sha))   # changed since seeding: base = branch copy
    save_state(s); print(json.dumps({'adopted': head[:7], 'files': len(rf)}))
