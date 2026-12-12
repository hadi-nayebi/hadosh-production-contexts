#!/usr/bin/env python3
"""THE staging writer for muse/sz-next (FIX-2235, Hadi 22:34). ONE writer, ONE commit per batch.

Build workers (SKEL-FIX / EXEC / ATOM / ALT / TX-EXEC / LAYER) never call GitHub. They prepare files
locally (a working tree that mirrors the repo's section-zero/muse-polish/ subtree), validate locally,
then ENQUEUE:

  stage_writer.py enqueue <JOB-ID> --root <worktree> --msg "<stage>/<status>: what" <rel> [<rel> ...]
      rel = path inside section-zero/muse-polish/ (e.g. system/scenes/section-zero/b040-045.json)
      Files are SNAPSHOTTED into the spool at enqueue time, with the staging blob sha the worker
      started from (base), so later local edits cannot leak in.

The writer (run by the pusher supervisor or by hand; serialized by a lock):

  stage_writer.py --once | --loop 300 | --dry-run | --status

One cycle = free /rate_limit, 1 ref GET (+ commit GET + tree GET only if the head moved since the
last cycle), 1 blob POST per changed BINARY file (text goes inline), 1 tree POST, 1 commit POST,
1 PATCH (force=False). On 422: re-read the ref ONCE, re-check bases, rebuild, PATCH once; else back
in the queue. A path whose staging content changed since the worker's base is NOT overwritten:
the entry goes to STAGE_CONFLICTS.jsonl (redo on the new head), the rest of the batch lands.
Per-job ledger: plans/jobs/ledger/stage-<YYYYMMDD-HHMMSS>.json, enqueued to the jobs pusher (rides its
next batch commit on muse/sz-jobs, zero extra calls) + one line per job in the commit message.
Never force, never authored as Hadi, stops on 429/403-rate-limit, pauses below 800 remaining,
hour cap 150 calls.
"""
import os, sys, json, time, base64, hashlib, fcntl, datetime, shutil, re

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
HID = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/')
QUEUE = HID + 'STAGE_QUEUE.jsonl'
SPOOL = HID + 'spool/'
STATE = HID + 'state.json'
LOCKF = HID + 'writer.lock'
QLOCK = HID + 'queue.lock'
CONFL = HID + 'STAGE_CONFLICTS.jsonl'
LOG = HID + 'LOG.md'
R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-next'
PRE = 'section-zero/muse-polish/'
FLOOR, HOUR_CAP = 800, 150
WHO = {'name': 'Muse (Ravi)', 'email': 'ravi@muse.section-zero'}
TEXT = ('.json', '.md', '.txt', '.csv', '.html', '.js', '.css', '.py', '.yaml', '.yml', '.svg', '.sh')
try:
    import zoneinfo; NY = zoneinfo.ZoneInfo('America/New_York')
except Exception:
    NY = None


def now(): return datetime.datetime.now(NY)
def gsha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def log(s):
    os.makedirs(HID, exist_ok=True)
    with open(LOG, 'a') as f: f.write(f'- {now():%Y-%m-%d %H:%M:%S} {s}\n')
    print(s, flush=True)


def load_state():
    try: return json.load(open(STATE))
    except Exception: return {'calls': [], 'head': None, 'tree': None, 'rem': {}}


def save_state(s):
    s['calls'] = [t for t in s.get('calls', []) if t > time.time() - 3600]
    json.dump(s, open(STATE + '.tmp', 'w')); os.replace(STATE + '.tmp', STATE)


class Stop(Exception): pass


# ------------------------------------------------------------------ enqueue (build workers)
def enqueue(job_id, root, msg, rels, author='ravi'):
    st = load_state(); rem = st.get('rem', {})
    eid = f'{int(time.time() * 1000)}-{job_id}'
    files = []
    for rel in rels:
        rel = rel.lstrip('/')
        if rel.startswith(PRE): rel = rel[len(PRE):]
        src = os.path.join(root, rel)
        if not os.path.isfile(src): raise SystemExit(f'not a file: {src}')
        dst = SPOOL + eid + '/' + rel
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
        files.append({'rel': rel, 'sha': gsha(open(dst, 'rb').read()), 'base': rem.get(rel)})
    e = {'ts': time.time(), 'id': eid, 'job_id': job_id, 'msg': msg, 'author': author, 'files': files}
    os.makedirs(HID, exist_ok=True)
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        with open(QUEUE, 'a') as q: q.write(json.dumps(e) + '\n')
    print(json.dumps({'queued': eid, 'files': len(files), 'note': 'the staging writer lands it in its next batch; do not call GitHub'}))


def take_all():
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: es = [json.loads(l) for l in open(QUEUE) if l.strip()]
        except FileNotFoundError: es = []
        open(QUEUE, 'w').close()
    return es


def put_back(es):
    if not es: return
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: cur = open(QUEUE).read()
        except FileNotFoundError: cur = ''
        open(QUEUE, 'w').write(''.join(json.dumps(e) + '\n' for e in es) + cur)


# ------------------------------------------------------------------ writer
def main_cycle(dry=False):
    import gh
    st = load_state()
    if os.path.exists(HID + 'STOP') and not dry: return 'stopped (STOP file)'
    n = [0]

    def api(m, p, body=None):
        if not dry and len([t for t in st['calls'] if t > time.time() - 3600]) >= HOUR_CAP:
            raise Stop(f'hour cap {HOUR_CAP} reached')
        n[0] += 1; st['calls'].append(time.time())
        code, r = gh.call(m, p, body)
        if code == 429 or (code == 403 and 'rate' in str(r).lower()): raise Stop(f'{code} rate limit on {p} - hard stop')
        return code, r

    entries = [json.loads(l) for l in open(QUEUE) if l.strip()] if dry and os.path.exists(QUEUE) else ([] if dry else None)
    if not dry:
        code, rl = gh.call('GET', '/rate_limit')
        rem_q = (rl or {}).get('resources', {}).get('core', {}).get('remaining', 0) if code == 200 else 0
        if rem_q < FLOOR: return f'PAUSED remaining {rem_q} < {FLOOR}'
        entries = take_all()
    if not entries: return 'queue empty'
    # latest snapshot per path wins (film order = enqueue order)
    try:
        if dry:
            head, rem = st.get('head') or 'DRYRUN', dict(st.get('rem', {}))
            tree = st.get('tree')
        else:
            head, tree, rem = read_head(api, st)
        batch, conflicts, by_path = plan(entries, rem)
        if dry:
            return (f'DRY-RUN staging: {len(entries)} entries, {len(batch)} jobs land, {len(conflicts)} conflicts, '
                    f'{len(by_path)} paths, binary blobs {sum(1 for r in by_path if not r.endswith(TEXT))}; '
                    f'calls = 1 ref GET (+2 if moved) + blobs + tree + commit + PATCH')
        if not by_path:
            record_conflicts(conflicts); return 'nothing to land (all unchanged or conflicting)'
        sha, ok = commit_and_patch(api, head, tree, by_path, batch)
        if not ok:   # ONE retry on the moved head
            head, tree, rem = read_head(api, st, force=True)
            batch2, conf2, by_path = plan(entries, rem)
            conflicts += [c for c in conf2 if c not in conflicts]; batch = batch2
            if by_path:
                sha, ok = commit_and_patch(api, head, tree, by_path, batch)
        if not ok:
            put_back(entries); save_state(st); log(f'NOT LANDED (head moved twice) {len(entries)} entries back in queue | calls {n[0]}')
            return 'not landed'
        for rel, (d, _) in by_path.items(): st['rem'][rel] = gsha(d)
        st['head'] = sha; st['tree'] = globals().get('_last_tree', st.get('tree'))
        record_conflicts(conflicts)
        led = write_ledger(sha, batch)
        for e in entries: shutil.rmtree(SPOOL + e['id'], ignore_errors=True)
        save_state(st)
        s = f'BATCH {sha[:7]} on {BR}: {len(batch)} jobs, {len(by_path)} files, conflicts {len(conflicts)} | calls {n[0]} | ledger {led}'
        log(s); return s
    except Stop as ex:
        put_back(entries); save_state(st); log(f'STOP {ex} | calls {n[0]}'); return f'STOP {ex}'


def read_head(api, st, force=False):
    code, ref = api('GET', f'{R}/git/ref/heads/{BR}')
    if code != 200: raise Stop(f'ref read {code}')
    head = ref['object']['sha']
    if head == st.get('head') and st.get('tree') and not force:
        return head, st['tree'], st['rem']
    code, c = api('GET', f'{R}/git/commits/{head}')
    code2, t = api('GET', f"{R}/git/trees/{c['tree']['sha']}?recursive=1")
    if code2 != 200 or t.get('truncated'): raise Stop('tree read failed/truncated')
    rem = {x['path'][len(PRE):]: x['sha'] for x in t['tree'] if x['type'] == 'blob' and x['path'].startswith(PRE)}
    st.update(head=head, tree=c['tree']['sha'], rem=rem)
    return head, c['tree']['sha'], rem


def plan(entries, rem):
    by_path, batch, conflicts, owner = {}, {}, [], {}
    for e in entries:
        for f in e['files']:
            rel = f['rel']; p = SPOOL + e['id'] + '/' + rel
            if not os.path.exists(p): continue
            d = open(p, 'rb').read()
            cur = rem.get(rel)
            if cur == gsha(d): continue
            if f.get('base') and cur and f['base'] != cur and owner.get(rel) is None:
                conflicts.append({'job_id': e['job_id'], 'rel': rel, 'base': f['base'], 'head_blob': cur, 'ts': time.time()})
                continue
            by_path[rel] = (d, e['job_id']); owner[rel] = e['job_id']
            j = batch.setdefault(e['job_id'], {'job_id': e['job_id'], 'author': e.get('author', 'ravi'),
                                               'msg': e.get('msg', ''), 'files': []})
            if rel not in j['files']: j['files'].append(rel)
    return list(batch.values()), conflicts, by_path


def commit_and_patch(api, head, tree, by_path, batch):
    items = []
    for rel, (d, _) in sorted(by_path.items()):
        if rel.endswith(TEXT):
            try:
                items.append({'path': PRE + rel, 'mode': '100644', 'type': 'blob', 'content': d.decode()}); continue
            except UnicodeDecodeError: pass
        code, b = api('POST', f'{R}/git/blobs', {'content': base64.b64encode(d).decode(), 'encoding': 'base64'})
        if code not in (200, 201) or b['sha'] != gsha(d): raise Stop(f'blob failed {code}')
        items.append({'path': PRE + rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
    code, t = api('POST', f'{R}/git/trees', {'base_tree': tree, 'tree': items})
    if code not in (200, 201): raise Stop(f'tree failed {code}')
    lines = [f"{j['job_id']} {j['msg'][:140]} ({' '.join(os.path.basename(x) for x in j['files'])[:200]})" for j in batch]
    msg = f'staging batch {now():%H:%M:%S}: {len(batch)} jobs, {len(by_path)} files\n\n' + '\n'.join(lines) + \
          '\n\nwritten-by: stage_writer.py (FIX-2235, the one staging writer)'
    ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    who = dict(WHO, date=ts)
    code, c = api('POST', f'{R}/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head], 'author': who, 'committer': who})
    if code not in (200, 201): raise Stop(f'commit failed {code}')
    code, r = api('PATCH', f'{R}/git/refs/heads/{BR}', {'sha': c['sha'], 'force': False})
    if code == 200:
        globals()['_last_tree'] = t['sha']
        return c['sha'], True
    return c['sha'], False


def record_conflicts(cs):
    if not cs: return
    with open(CONFL, 'a') as f:
        for c in cs: f.write(json.dumps(c) + '\n')
    log(f'CONFLICTS {len(cs)}: ' + ', '.join(f"{c['job_id']}:{os.path.basename(c['rel'])}" for c in cs)[:400] + ' -> redo on the new staging head')


def write_ledger(sha, batch):
    """Per-job ledger on muse/sz-jobs via the jobs pusher queue (rides its next batch, 0 extra calls)."""
    try:
        import gitq
        L = os.path.dirname(HERE) + '/'
        rel = f"jobs/ledger/stage-{now():%Y%m%d-%H%M%S}.json"
        led = [{'job_id': j['job_id'], 'stage': 'execute', 'status': 'landed-staging', 'what': j['msg'][:200],
                'files': j['files'], 'lines_added': None, 'author': j['author'], 'branch': BR, 'commit': sha} for j in batch]
        os.makedirs(L + 'jobs/ledger', exist_ok=True)
        json.dump(led, open(L + rel, 'w'), indent=1)
        gitq.enqueue('STAGE-LEDGER', f'sync/done: staging batch {sha[:7]} ledger ({len(batch)} jobs)', [rel], author='ravi')
        return rel
    except Exception as ex:
        return f'ledger-failed {ex}'


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'enqueue':
        job = a[1]; root = a[a.index('--root') + 1]; msg = a[a.index('--msg') + 1] if '--msg' in a else 'execute/ready: staging change'
        skip = {a.index('--root'), a.index('--root') + 1} | ({a.index('--msg'), a.index('--msg') + 1} if '--msg' in a else set())
        rels = [x for i, x in enumerate(a[2:], 2) if i not in skip]
        enqueue(job, root, msg, rels); return 0
    if a[0] == '--status':
        st = load_state()
        q = sum(1 for _ in open(QUEUE)) if os.path.exists(QUEUE) else 0
        print(json.dumps({'queue': q, 'head': st.get('head'), 'calls_last_hour': len([t for t in st.get('calls', []) if t > time.time() - 3600])}, indent=1)); return 0
    if a[0] == '--dry-run': print(main_cycle(dry=True)); return 0
    os.makedirs(HID, exist_ok=True)
    os.environ['GH_CALLER'] = 'stage-writer'
    with open(LOCKF, 'a') as lf:
        try: fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: print('another staging writer holds the lock - exiting (never two writers)'); return 0
        if a[0] == '--once': print(main_cycle()); return 0
        if a[0] == '--loop':
            every = int(a[1]) if len(a) > 1 else 300
            while True:
                t0 = time.time()
                try: main_cycle()
                except Exception as ex: log(f'LOOP ERROR {type(ex).__name__}: {ex}')
                time.sleep(max(30, every - (time.time() - t0)))
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
