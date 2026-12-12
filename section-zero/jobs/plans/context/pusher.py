#!/usr/bin/env python3
"""The ONE serialized pusher for muse/sz-jobs (GITQ-1837, Hadi 18:36: schedule pushes so the GitHub
limit is never hit). Nobody else commits to this branch: jobcommit.py only enqueues.

  pusher.py --once        one cycle, then exit
  pusher.py --loop [60]   cycle forever every N seconds (run under the supervisor)
  pusher.py --status      queue depth, budget, last cycle

Each cycle:
  1. GET /rate_limit (free). core.remaining < 800 -> pause until reset. Own spend capped at
     2,500 calls per rolling hour (state file). On any 403/429 the cycle stops at once.
  2. Read the branch once: ref + commit + ONE recursive tree  (3 calls) -> remote blob sha per path.
  3. Take every queued entry; group by job_id (one commit per job keeps attribution). For each job:
     files whose local blob sha == remote are dropped; the rest go into ONE create-tree call with
     inline content on the previous tree, then create-commit, chained (no ref update in between).
  4. Drift sweep: text files in scope whose sha differs from remote, untouched for 2 min, NOT in any
     queued entry, and NOT job/report/beat files (house rule: sync never commits those) -> one
     SWEEP-<HHMM> commit, author Muse (Ravi).
  5. ONE update-ref (fast-forward) for the whole chain. Non-FF (another writer moved the head):
     keep the chain, land it with ONE merge commit (parents [new head, chain head], tree =
     new head's tree + our overlay files; overlap detected from the recursive tree GET, never
     a compare call — FIX-2220), max 3 tries, else entries go back to the queue.
  Burn guard (FIX-2220): token remaining down >600 in 10 min -> one cycle per 3 min, logged.
  Cost: 2 quota calls per commit (tree+commit) + 1 ref update per cycle; ref/commit/tree GETs
  report a separate remaining pool in CALLERS.log.
Log: hidden_files/gitq/LOG.md (commits, calls, remaining, queue depth).
"""
import sys, os, re, json, time, glob, hashlib, difflib, subprocess, tempfile, datetime, base64
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
os.environ.setdefault('GH_CALLER', 'pusher')
import gh, gitq
from zoneinfo import ZoneInfo

R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
L = os.path.realpath(os.path.expanduser('~/workspace/section-zero/polish/plans')) + '/'
PRE = 'section-zero/jobs/plans/'
HID = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/')
LOGMD = HID + 'LOG.md'
STATE = HID + 'state.json'
CACHE = HID + 'cache/'          # blob-sha -> content we pushed/read (for +A -D line counts, beat-bytes)
STOP = HID + 'STOP'             # touch to pause the pusher (saved stop state)
HOUR_CAP = 2500
FLOOR = 800
MAX_COMMITS = 8                 # FIX-2220: was 40; a 19-commit chain took ~40 s to build while
                                # the other writer moved the head, then merge failed 3x: 76 calls,
                                # 0 landed (22:27). 8 builds in ~16 s; failure waste is capped.
FOLDERS = ['jobs/ctx/', 'context/', 'playbooks/', 'knowledge/', 'hq/', 'plan/', 'condensed/']
EXT = {'.md', '.json', '.csv', '.py', '.txt', '.yaml', '.yml'}
NY = ZoneInfo('America/New_York')
SWEEP_NAME = ('Muse (Ravi)', 'ravi@muse.section-zero')


class Stop(Exception): pass


def now_ny(): return datetime.datetime.now(NY)
def blob_sha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def load_state():
    try: return json.load(open(STATE))
    except Exception: return {'calls': [], 'last': None}


def save_state(s):
    os.makedirs(HID, exist_ok=True)
    s['calls'] = [t for t in s['calls'] if t > time.time() - 3600]
    json.dump(s, open(STATE + '.tmp', 'w')); os.replace(STATE + '.tmp', STATE)


class API:
    def __init__(self, st): self.st, self.n = st, 0
    def __call__(self, method, path, body=None):
        if len([t for t in self.st['calls'] if t > time.time() - 3600]) >= HOUR_CAP:
            raise Stop(f'own cap {HOUR_CAP}/hr reached')
        code, res = gh.call(method, path, body)
        self.n += 1; self.st['calls'].append(time.time())
        if code in (403, 429):
            raise Stop(f'{code} on {method} {path.split("?")[0]}: {str(res)[:200]}')
        return code, res


def cache_put(data):
    os.makedirs(CACHE, exist_ok=True); s = blob_sha(data)
    p = CACHE + s
    if not os.path.exists(p): open(p, 'wb').write(data)
    return s


def cache_get(api, sha):
    if not sha: return b''
    p = CACHE + sha
    if os.path.exists(p): return open(p, 'rb').read()
    code, b = api('GET', R + '/git/blobs/' + sha)
    if code != 200: return None
    d = base64.b64decode(b['content']); cache_put(d); return d


def counts(old, new):
    a = d = 0
    for l in difflib.unified_diff((old or b'').decode(errors='replace').splitlines(),
                                  new.decode(errors='replace').splitlines(), lineterm='', n=0):
        if l.startswith('+') and not l.startswith('+++'): a += 1
        elif l.startswith('-') and not l.startswith('---'): d += 1
    return a, d


def fmval(t, k):
    m = re.search(rf'^{k}: ?"?([^"\n]*)', t, re.M); return m.group(1).strip() if m else ''


BRC = {}   # FIX-2136: head/tree/rem cached between cycles of one loop process


def read_branch(api):
    code, ref = api('GET', R + '/git/ref/heads/' + BR)
    if code != 200: raise Stop(f'cannot read ref ({code})')
    head = ref['object']['sha']
    if BRC.get('head') == head: return head, BRC['tree'], BRC['rem']
    code, c = api('GET', R + '/git/commits/' + head)
    code, t = api('GET', R + '/git/trees/' + c['tree']['sha'] + '?recursive=1')
    if code != 200 or t.get('truncated'): raise Stop('tree read failed or truncated')
    rem = {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob' and e['path'].startswith(PRE)}
    BRC.update(head=head, tree=c['tree']['sha'], rem=rem)
    return head, c['tree']['sha'], rem


def in_scope(rel):
    base = os.path.basename(rel)
    if base.startswith('.') or '__pycache__' in rel or 'bak-corrupt' in rel or base.endswith(('.lock', '.claim', '.files', '.fmtmp', '.tmp')):
        return False
    if rel.startswith('context/gitq/'): return False
    return os.path.splitext(base)[1].lower() in EXT


def sweepable(rel):
    """House rule (context/AGENTS.md): sync never commits job, report or beat files."""
    if rel.startswith('jobs/') or rel.startswith('context/reports/'): return False
    if re.match(r'context/B\d{3}', rel): return False
    return True


def fm_only(rel, rsha):
    if not re.match(r'context/B\d{3}', rel) or not rsha or not os.path.exists(CACHE + rsha): return False
    body = lambda t: re.sub(r'^---\n.*?\n---\n', '', t, count=1, flags=re.S)
    return body(open(CACHE + rsha, 'rb').read().decode(errors='replace')) == body(open(L + rel, 'rb').read().decode(errors='replace'))


def drift(rem, skip):
    out, unowned = [], 0
    nowt = time.time()
    paths = []
    for f in FOLDERS:
        paths += glob.glob(L + f + '**/*', recursive=True)
    paths += glob.glob(L + '*.md')
    for p in paths:
        if not os.path.isfile(p) or os.path.getsize(p) > 1_000_000: continue
        rel = os.path.relpath(p, L)
        if not in_scope(rel) or rel in skip: continue
        if rem.get(PRE + rel) == blob_sha(open(p, 'rb').read()): continue
        if nowt - os.path.getmtime(p) < 120: continue
        if sweepable(rel): out.append(rel)
        elif fm_only(rel, rem.get(PRE + rel)): out.append(rel)   # beat front matter recomputed, body unchanged
        else: unowned += 1
    return sorted(out), unowned


def build_commit(api, parent, tree, rem, job_id, msgs, author, rels, overlay):
    """overlay: path->bytes already committed earlier in this chain (acts as remote for diffs)."""
    items, names, trailers, ta, td, changed = [], [], [], 0, 0, {}
    ledger_files = []  # GHBUDGET-1849: local commit ledger so jobgrowth/hub never GET commits back
    for rel in rels:
        p = L + rel
        if not os.path.exists(p): continue
        data = open(p, 'rb').read()
        rp = PRE + rel
        cur = overlay.get(rp)
        cur_sha = blob_sha(cur) if cur is not None else rem.get(rp)
        if cur_sha == blob_sha(data): continue
        try: txt = data.decode()
        except UnicodeDecodeError: continue
        # FIX-2136: never GET blobs back for line counts (150 GETs/12 min); local cache or nothing
        old = cur if cur is not None else (open(CACHE + cur_sha, 'rb').read() if cur_sha and os.path.exists(CACHE + cur_sha) else None)
        a, d = counts(old, data) if old is not None else (txt.count('\n'), 0) if cur_sha is None else (0, 0)
        ta += a; td += d; names.append(os.path.basename(rel)); ledger_files.append([rp, a, d])
        if rel.startswith('context/') and rel.endswith('.md'):
            trailers.append(f'beat-bytes: {os.path.basename(rel)} {len(old or b"")}->{len(data)} +{a} -{d}')
        items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'content': txt}); changed[rp] = data
    if not items: return None
    first = msgs[0] if len(msgs) == 1 else f'{msgs[-1]} [+{len(msgs) - 1} earlier steps]'
    msg = (f'{job_id} {first} (+{ta} -{td} lines {" ".join(sorted(names))[:300]})\n\n'
           + '\n'.join(trailers + [f'job: {job_id}', f'author-agent: {author}', 'pushed-by: gitq-pusher']
                       + ([f'step: {m}' for m in msgs] if len(msgs) > 1 else [])))
    code, t = api('POST', R + '/git/trees', {'base_tree': tree, 'tree': items})
    if code not in (200, 201): raise Stop(f'tree failed {code} {str(t)[:200]}')
    ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    if job_id.startswith('SWEEP'): who = {'name': SWEEP_NAME[0], 'email': SWEEP_NAME[1], 'date': ts}
    else: who = {'name': author, 'email': f'{author}@muse.section-zero', 'date': ts}
    code, c = api('POST', R + '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [parent],
                                               'author': who, 'committer': who})
    if code not in (200, 201): raise Stop(f'commit failed {code}')
    if 'hadi' in (c['author']['name'] + c['committer']['name']).lower(): raise Stop('AUTHOR WRONG - refusing')
    for d in changed.values(): cache_put(d)
    try:
        with open(HID + 'commits.jsonl', 'a') as lf:
            lf.write(json.dumps({'sha': c['sha'], 'parent': parent, 'msg': msg, 'date': ts, 'author': c['author']['name'],
                                 'files': ledger_files}) + '\n')
    except Exception: pass
    return c['sha'], t['sha'], changed, msg.splitlines()[0], c['author']['name']


def merge_moved(api, old_head, new_head, groups, rem):
    """Someone else moved the branch. FIX-2220: NO compare call (quota-pool, and it sat in the
    race window: 22:18 PATCH 422 -> compare -> commit -> tree -> commit -> PATCH 422 again).
    Git-database GETs (ref/commit/tree) report a separate remaining pool in CALLERS.log, so
    overlap is detected from ONE recursive tree GET of the new head vs the cached rem map.
    Paths they touched that we also touch: job files -> first claim wins (theirs kept if
    another owner holds it); other files -> 3-way union merge written locally.
    Returns (new_tree_sha, rem_new) so the caller merge-lands with base_tree=new_tree_sha:
    quota calls = POST tree + POST commit + PATCH only."""
    code, nc = api('GET', R + '/git/commits/' + new_head)
    if code != 200: raise Stop(f'merge: cannot read moved head commit ({code})')
    new_tree = nc['tree']['sha']
    code, t = api('GET', R + '/git/trees/' + new_tree + '?recursive=1')
    if code != 200 or t.get('truncated'): raise Stop('merge: moved-head tree read failed/truncated')
    rem_new = {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob' and e['path'].startswith(PRE)}
    mine = {PRE + r for _, _, rels in groups for r in rels}
    moved = {rp for rp in mine if rem_new.get(rp) != rem.get(rp)}
    for rp in sorted(moved):
        rel = rp[len(PRE):]; p = L + rel
        if not os.path.exists(p): continue
        # FIX-2220: fetch by blob sha (known from rem/rem_new), never contents GET (quota pool;
        # blob GETs report the separate pool and usually hit the local cache = 0 calls).
        if not rem_new.get(rp): continue   # they deleted it / never had it: our overlay stands
        theirs = cache_get(api, rem_new.get(rp))
        if theirs is None: continue
        local = open(p, 'rb').read()
        if rel.startswith('jobs/ctx/'):
            rt, lt = theirs.decode(errors='replace'), local.decode(errors='replace')
            if fmval(rt, 'owner') and fmval(rt, 'owner') != fmval(lt, 'owner') and fmval(rt, 'status') in ('claimed', 'running', 'done', 'done-unreviewed'):
                open(p, 'wb').write(theirs); log_line(f'LOST {rel}: {fmval(rt, "owner")} committed first, kept theirs')
            continue
        base = cache_get(api, rem.get(rp)) or b''
        with tempfile.TemporaryDirectory() as d:
            for n, v in (('l', local), ('b', base), ('r', theirs)): open(os.path.join(d, n), 'wb').write(v)
            out = subprocess.run(['git', 'merge-file', '-p', '--union'] + [os.path.join(d, n) for n in 'lbr'], capture_output=True).stdout
        open(p, 'wb').write(out)
    return new_tree, rem_new


def log_line(s):
    os.makedirs(HID, exist_ok=True)
    if not os.path.exists(LOGMD):
        open(LOGMD, 'w').write('# gitq pusher log (GITQ-1837) — one line per cycle, EST\n\n')
    open(LOGMD, 'a').write(f'{now_ny():%Y-%m-%d %H:%M:%S} | {s}\n')


def cycle():
    st = load_state()
    if os.path.exists(STOP): return 'stopped (STOP file present)'
    code, rl = gh.call('GET', '/rate_limit')
    core = (rl or {}).get('resources', {}).get('core', {}) if code == 200 else {}
    remaining, reset = core.get('remaining', 0), core.get('reset', 0)
    if code != 200 or remaining < FLOOR:
        st['paused_until'] = reset; save_state(st)
        msg = f'PAUSED remaining {remaining} < {FLOOR}, reset {datetime.datetime.fromtimestamp(reset, NY):%H:%M:%S} | queue {gitq.depth()}'
        log_line(msg); return msg
    api = API(st)
    # FIX-2220 hard burn guard (tightens FIX-2136's 1,250/15 min, which never fired while the
    # token fell 2,907->2,286 in ~7 min): token down >600 in any 10-min window -> batch one
    # cycle per 3 min (bigger chains amortize the per-cycle PATCH/merge overhead) and LOG it.
    hist = [h for h in st.get('rem_hist', []) if h[0] > time.time() - 600] + [[time.time(), remaining]]
    st['rem_hist'] = hist
    drop = max(h[1] for h in hist) - remaining
    if drop > 600 and time.time() - st.get('last_burn_cycle', 0) < 180:
        msg = f'BURN-GUARD token fell {drop} in 10 min (remaining {remaining}); batching every 3 min, cycle skipped | queue {gitq.depth()}'
        log_line(msg); save_state(st); return msg
    st['last_burn_cycle'] = time.time()
    entries, held = [], []
    for e in gitq.take_all():   # one commit per job at its end: hold entries of jobs still running
        jf = next((L + f for f in e.get('files', []) if f.startswith('jobs/ctx/')), None)
        stt = fmval(open(jf).read(3000), 'status') if jf and os.path.exists(jf) else ''
        if stt in ('claimed', 'running', 'RUNNING') and time.time() - e.get('ts', 0) < 1800 and not e['job_id'].startswith(('SWEEP', 'MERGE', 'HUB', 'GITQ', 'ACT', 'CONVERGE')):
            held.append(e)
        else:
            entries.append(e)
    gitq.put_back(held)
    groups_d = {}
    for e in entries:
        g = groups_d.setdefault(e['job_id'], {'msgs': [], 'author': e.get('author', 'ravi'), 'files': set(), 'entries': []})
        g['msgs'].append(e.get('msg', '')); g['files'].update(e.get('files', [])); g['entries'].append(e)
        g['author'] = e.get('author', g['author'])
    order = list(groups_d)[:MAX_COMMITS]
    later = [e for j in list(groups_d)[MAX_COMMITS:] for e in groups_d[j]['entries']]
    groups = [(j, groups_d[j], sorted(groups_d[j]['files'])) for j in order]
    made, notes = [], []
    try:
        head, tree, rem = read_branch(api)
        skip = gitq.queued_paths() | {r for _, _, rels in groups for r in rels}
        sweep, unowned = drift(rem, skip)
        for attempt in range(2):
            parent, cur_tree, overlay, made = head, tree, {}, []
            todo = []
            for j, g, rels in groups:          # keep each create-tree payload <= ~2.5 MB
                parts, cur, size = [], [], 0
                for r in rels:
                    sz = os.path.getsize(L + r) if os.path.exists(L + r) else 0
                    if cur and size + sz > 2_500_000: parts.append(cur); cur, size = [], 0
                    cur.append(r); size += sz
                if cur: parts.append(cur)
                for k, part in enumerate(parts):
                    m = g['msgs'] if len(parts) == 1 else g['msgs'][:-1] + [g['msgs'][-1] + f' (part {k + 1}/{len(parts)})']
                    todo.append((j, m, g['author'], part))
            if sweep:
                todo.append((f'SWEEP-{now_ny():%H%M}', [f'sync/done: push {len(sweep)} drifted text files'], 'ravi', sweep))
            for job_id, msgs, author, rels in todo:
                r = build_commit(api, parent, cur_tree, rem, job_id, msgs, author, rels, overlay)
                if r is None: continue
                parent, cur_tree, changed, line, who = r
                overlay.update(changed); made.append((job_id, parent[:7], line, who))
            if not made: break
            # FIX-2220: re-read ref (free pool) before the quota PATCH; if the head already
            # moved during the chain build, skip the doomed PATCH and merge-land instead.
            code, ref = api('GET', R + '/git/ref/heads/' + BR)
            if ref['object']['sha'] == head:
                code, res = api('PATCH', R + '/git/refs/heads/' + BR, {'sha': parent, 'force': False})
                if code == 200:
                    for rp, data in overlay.items(): rem[rp] = blob_sha(data)
                    BRC.update(head=parent, tree=cur_tree, rem=rem)
                    break
                notes.append(f'non-FF ({code}) attempt {attempt + 1}')
            else:
                notes.append('head moved during chain build; skipped doomed PATCH')
            # FIX-2136: another writer (Noema, direct route) moved the branch. Do NOT rebuild the
            # whole chain (2 calls/job, discarded each time: 189 orphan commits 21:22-21:34).
            # Keep the job-attributed chain and land it with ONE merge commit on the new head.
            # FIX-2220: no compare in the race window (quota call; 22:18 it helped the head move
            # again -> second 422, 13 quota calls for one landing). Overlap comes from the
            # recursive tree GET (separate remaining pool); quota cost per landing attempt is
            # POST tree + POST commit + PATCH = 3, any queue size.
            ok = False
            for _m in range(6):
                code, ref = api('GET', R + '/git/ref/heads/' + BR)
                new = ref['object']['sha']
                new_tree, rem_new = merge_moved(api, head, new, groups, rem)
                # FIX-2220: if the head moved again during the (free) overlap read, restart the
                # merge on the newest head BEFORE spending quota on tree/commit/PATCH.
                code, ref = api('GET', R + '/git/ref/heads/' + BR)
                if ref['object']['sha'] != new:
                    head, rem = new, rem_new
                    continue
                items = []
                for rp in sorted(overlay):
                    lp = L + rp[len(PRE):]
                    if not os.path.exists(lp): continue
                    try: items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'content': open(lp, 'rb').read().decode()})
                    except UnicodeDecodeError: pass
                code, mt = api('POST', R + '/git/trees', {'base_tree': new_tree, 'tree': items})
                if code not in (200, 201): raise Stop(f'merge tree failed {code}')
                ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                who = {'name': SWEEP_NAME[0], 'email': SWEEP_NAME[1], 'date': ts}
                code, mc = api('POST', R + '/git/commits', {'message': f'GITQ-MERGE land {len(made)} job commits on moved head {new[:7]}\n\npushed-by: gitq-pusher',
                                                            'tree': mt['sha'], 'parents': [new, parent], 'author': who, 'committer': who})
                if code not in (200, 201): raise Stop(f'merge commit failed {code}')
                code, res = api('PATCH', R + '/git/refs/heads/' + BR, {'sha': mc['sha'], 'force': False})
                if code == 200:
                    for it in items: rem_new[it['path']] = blob_sha(it['content'].encode())
                    BRC.update(head=mc['sha'], tree=mt['sha'], rem=rem_new)
                    ok = True; notes.append(f'landed via merge {mc["sha"][:7]}'); break
                head, parent, rem = new, mc['sha'], rem_new
            if ok: break
            notes.append('merge landing failed 6x - entries back in queue')
            gitq.put_back(entries); made = []; break
        else:
            gitq.put_back(entries); made = []
            notes.append('ref update failed twice - entries back in queue')
        gitq.put_back(later)
    except Stop as s:
        gitq.put_back(entries); made = []
        notes.append(f'STOP: {s}')
        sweep, unowned = [], 0
    except Exception as ex:
        gitq.put_back(entries); made = []
        notes.append(f'ERROR {type(ex).__name__}: {str(ex)[:200]}')
        sweep, unowned = [], 0
    gitq.done_inflight()
    st['last'] = {'at': now_ny().isoformat(), 'commits': len(made), 'calls': api.n}
    save_state(st)
    hour = len([t for t in st['calls'] if t > time.time() - 3600])
    summary = (f'commits {len(made)} ({", ".join(f"{j} {s}" for j, s, _, _ in made)[:600]}) | calls {api.n} | own last hr {hour}/{HOUR_CAP} | '
               f'remaining ~{remaining - api.n} | queue {gitq.depth()} | unowned drift (job/beat/report, waits for its job) {unowned}'
               + (f' | {"; ".join(notes)}' if notes else ''))
    if made or notes or entries: log_line(summary)
    return summary


def main(a):
    if '--status' in a:
        st = load_state(); hour = len([t for t in st['calls'] if t > time.time() - 3600])
        print(json.dumps({'queue': gitq.depth(), 'own_calls_last_hour': hour, 'last': st.get('last'),
                          'paused_until': st.get('paused_until'), 'stop_file': os.path.exists(STOP)}, indent=1)); return 0
    if '--loop' in a:
        i = a.index('--loop'); every = int(a[i + 1]) if len(a) > i + 1 and a[i + 1].isdigit() else 60
        open(HID + 'pusher.pid', 'w').write(str(os.getpid()))
        n = gitq.recover_inflight()
        if n: log_line(f'START: {n} in-flight entries from a killed cycle put back in the queue')
        while True:
            t0 = time.time()
            try: cycle()
            except Exception as ex: log_line(f'LOOP ERROR {type(ex).__name__}: {ex}')
            open(HID + 'heartbeat', 'w').write(now_ny().isoformat())
            st = load_state(); pu = st.get('paused_until') or 0
            wait = max(5, every - (time.time() - t0))
            if pu and pu > time.time(): wait = max(wait, min(pu - time.time() + 5, 900))
            time.sleep(wait)
    print(cycle()); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
