#!/usr/bin/env python3
"""THE staging writer for muse/sz-next (FIX-2235, Hadi 22:34). ONE writer, ONE commit per batch.

Build workers (SKEL-FIX / EXEC / ATOM / ALT / TX-EXEC / LAYER) never call GitHub. They prepare files
locally (a working tree that mirrors the repo's section-zero/muse-polish/ subtree), validate locally,
then ENQUEUE:

  stage_writer.py enqueue <JOB-ID> --root <worktree> --msg "<stage>/<status>: what" <rel> [<rel> ...]
      rel = path inside section-zero/muse-polish/ (e.g. system/scenes/section-zero/b040-045.json)
      Files are SNAPSHOTTED into the spool at enqueue time, with the staging blob sha the worker
      started from (base), so later local edits cannot leak in.
      BASE GUARD (STAGE-WRITER-BASE-GUARD, 23:45): the base is the blob YOU BUILT FROM, not whatever
      staging holds at enqueue time. Pass it:
        --base <rel>=<gitsha>      (repeatable; git blob sha of the copy you started from)
        --base-from <dir>          (pristine copy of the subtree you started from; blob sha of <dir>/<rel>)
      The current blob = newest QUEUED copy of that path (not landed yet), else staging (state.json rem).
      base != current  -> REFUSED, exit 5, nothing queued: rebuild on the current copy (path printed).
      No base on a SHARED path (root section-zero-b001-035.final.json, system/scenes/section-zero/*.json)
      that already exists -> REFUSED, exit 6. No base elsewhere -> WARNING, base = staging blob (old way).
      New files (not in staging/queue) need no base. Env STAGE_HID overrides the state dir (tests only).

The writer (run by the pusher supervisor or by hand; serialized by a lock):

  stage_writer.py enqueue-delete <JOB-ID> --msg "..." --base <rel>=<blob> <rel> [...]
      STAGE-DELETE (2026-12-21): delete paths on staging; lands as tree entry sha:null in the ONE batch
      commit. --base REQUIRED per path = current copy (queued or staging). Refused: 5 stale base,
      6 absent path / no base, 7 writer loop runs code older than this file. Selftest: --selftest-delete.

  stage_writer.py --once | --loop 300 | --dry-run | --status
  stage_writer.py --staging-drift [--fix]
      LOCAL-ONLY (MACH-STAGEREFRESH 2026-12-20): staging tree (env STAGE_TREE) vs state.json rem.
      Lists missing / stale (equals a former head blob) / local (another worker's unlanded edit).
      --fix rewrites missing+stale from the repo mirror (env STAGE_MIRROR), never local edits,
      never paths queued for landing. Exit 0 = no missing/stale left, 3 = drift left.
      Every landing also refreshes staging itself (refresh_staging).
  stage_writer.py --head-check [--head <sha>] [--head-source <text>] [--head-time <iso>]
      LOCAL-ONLY (DASH-STAGE-HEAD, row 5778): compares the stage LOG's last BATCH sha with the
      sz-next head already on disk (state.json 'head', written by the writer's last cycle; or an
      explicitly passed --head from a local mirror). Never calls GitHub. Prints JSON with
      result match|mismatch; on mismatch, mismatch_note names both SHAs + lag minutes.
      Exit 0 = match, 3 = mismatch / no local head / no LOG batch.

One cycle = free /rate_limit, 1 ref GET (+ commit GET + tree GET only if the head moved since the
last cycle), 1 blob POST per changed BINARY file (text goes inline), 1 tree POST, 1 commit POST,
1 PATCH (force=False). On 422: re-read the ref ONCE, re-check bases, rebuild, PATCH once; else back
in the queue. ANY failure after take_all() (Stop or generic exception, e.g. RemoteDisconnected)
puts the taken entries back in the queue for the next cycle (FIX-STAGEWRITER-PUTBACK, row 18813);
only a landed batch is consumed. JOURNAL (FIX-STAGEWRITER-JOURNAL, 2026-12-20): put_back cannot
run when the process is KILLED mid-cycle (VM restarts ~07:30/~09:15 that day lost both queued
entries after take_all() emptied the queue; spools survived, queue entries did not). So take_all()
first writes the taken entries to STAGE_JOURNAL.jsonl (atomic replace + fsync) under the queue
lock, and only then truncates the queue; the journal is cleared only after the batch lands
(state saved), the entries are back in the queue, or they are consumed as conflicts/no-ops. On
the next cycle recover_journal() re-queues journaled entries that are neither already queued
(dedupe by entry id) nor already landed (every file sha == state.json rem; plan() also skips
content staging already holds, so a recovered entry can never re-land). A path whose staging content changed since the worker's base is NOT overwritten:
the entry goes to STAGE_CONFLICTS.jsonl (redo on the new head), the rest of the batch lands.
Per-job ledger: plans/jobs/ledger/stage-<YYYYMMDD-HHMMSS>.json, enqueued to the jobs pusher (rides its
next batch commit on muse/sz-jobs, zero extra calls) + one line per job in the commit message.
Never force, never authored as Hadi, stops on 429/403-rate-limit, pauses below 800 remaining,
hour cap 150 calls. Entries over one hour's calls land in <=140-blob parts, JSON with the last part
(CHUNKS, M5 2026-12-20; stage_writer.py --selftest-chunks).
"""
import os, sys, json, time, base64, hashlib, fcntl, datetime, shutil, re

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
HID = os.path.join(os.environ.get('STAGE_HID') or os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/'), '')
QUEUE = HID + 'STAGE_QUEUE.jsonl'
JOURNAL = HID + 'STAGE_JOURNAL.jsonl'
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


# ------------------------------------------------------------------ head check (local only, row 5778)
def last_log_batch():
    """(sha, naive-NY datetime) of the last 'BATCH <sha> on ...' line in the stage LOG, else (None, None)."""
    sha = when = None
    try:
        for line in open(LOG):
            m = re.match(r'- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) BATCH ([0-9a-f]{7,40}) on ', line)
            if m:
                when = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M:%S'); sha = m.group(2)
    except FileNotFoundError:
        pass
    return sha, when


def head_check(head=None, head_source=None, head_time=None):
    """Stage LOG last batch vs the sz-next head already on disk. No GitHub call, ever.

    head defaults to state.json 'head' (the writer's last observed/landed head) and head_time
    to state.json's mtime; a caller with a fresher local mirror passes --head/--head-source/
    --head-time. lag_minutes = head_time minus LOG batch time (negative = LOG ahead of the
    local head copy). match = one sha is a prefix of the other (LOG carries 7 chars)."""
    if head is None:
        head = load_state().get('head')
        head_source = head_source or f'state.json head ({STATE}, local, no GitHub call)'
        if head_time is None and os.path.exists(STATE):
            head_time = datetime.datetime.fromtimestamp(os.path.getmtime(STATE), NY).replace(tzinfo=None)
    else:
        head_source = head_source or 'caller-supplied local head (no GitHub call)'
    if isinstance(head_time, str):
        head_time = datetime.datetime.fromisoformat(head_time).replace(tzinfo=None)
    log_sha, log_when = last_log_batch()
    ref = head_time or now().replace(tzinfo=None)
    lag = round((ref - log_when).total_seconds() / 60, 1) if log_when else None
    match = bool(log_sha and head and (head.startswith(log_sha) or log_sha.startswith(head)))
    note = None
    if not match:
        note = (f"mismatch: stage LOG last batch {log_sha or 'none (no BATCH line in LOG)'}"
                f" at {log_when:%Y-%m-%d %H:%M:%S} EST" if log_when else
                "mismatch: stage LOG has no BATCH line")
        note += (f" != sz-next head {head or 'none (no local head on disk)'}"
                 f" from {head_source}"
                 + (f" at {head_time:%Y-%m-%d %H:%M:%S} EST" if head_time else " (no head timestamp)")
                 + (f"; lag {lag} min ((head_time or now) - log_batch_time)" if lag is not None
                    else "; lag unknown (no LOG batch time)"))
    return {'result': 'match' if match else 'mismatch', 'match': match,
            'log_batch_sha': log_sha,
            'log_batch_time': f'{log_when:%Y-%m-%d %H:%M:%S} EST' if log_when else None,
            'head_sha': head, 'head_source': head_source,
            'head_time': f'{head_time:%Y-%m-%d %H:%M:%S} EST' if head_time else None,
            'lag_minutes': lag, 'mismatch_note': note}


# ------------------------------------------------------------------ enqueue (build workers)
ROOT_JSON = 'section-zero-b001-035.final.json'


def is_shared(rel):
    return os.path.basename(rel) == ROOT_JSON or (rel.startswith('system/scenes/section-zero/') and rel.endswith('.json'))


def queued_heads():
    """rel -> (sha, entry id, job id) of the NEWEST queued (not yet landed) copy. Caller holds QLOCK.
    Journaled (taken, not yet landed) entries count as queued: a writer killed mid-cycle must not
    let an enqueuer base a build on the pre-take staging copy. Queue entries are newer, so win."""
    out = {}
    for path in (JOURNAL, QUEUE):
        try:
            for l in open(path):
                if not l.strip(): continue
                e = json.loads(l)
                for f in e.get('files', []): out[f['rel']] = (f['sha'], e['id'], e['job_id'])
        except FileNotFoundError: pass
    return out


class Refused(SystemExit): pass


def enqueue(job_id, root, msg, rels, author='ravi', bases=None, base_from=None, known_errors=None):
    # ORDER GATE (ORDER-GATE-1732, Hadi 17:31): no scene-JSON write until JSON-COMPARTMENTS is done (plans/context/order_gate.py).
    import order_gate; order_gate.check(job_id, rels)
    # BEAT COMPARTMENTS (2026-12-13): a scene edit that stores film time must never land.
    _root_json = os.path.join(root, 'system/scenes/section-zero-b001-035.final.json')
    _vc = os.path.join(root, 'tools/validate_compartments.py')
    if os.path.isfile(_root_json) and os.path.isfile(_vc) and any(r.endswith('.json') for r in rels):
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location('validate_compartments', _vc)
        _mod = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_mod)
        _errs, _, _ = _mod.check(_root_json)
        # KNOWN-ERRORS (2026-12-19 15:35, video build): with --known-errors <file> (validator ERROR lines of the base the
        # job started from) only errors NOT already in the base refuse; pre-existing debt (562 stale U06 map errors) no
        # longer blocks unrelated landings. Without the flag the old all-errors rule stands.
        if known_errors:
            _kn = {l.split('ERROR', 1)[-1].strip() for l in open(known_errors, encoding='utf-8') if l.lstrip().startswith('ERROR')}
            _errs = [e for e in _errs if str(e).split('ERROR', 1)[-1].strip() not in _kn]
        if _errs:
            raise SystemExit('REFUSED beat compartments: ' + '; '.join(_errs[:5]) +
                             ' (plans/context/JSON_COMPARTMENTS.md)')
    bases = dict(bases or {})
    st = load_state(); rem = st.get('rem', {})
    eid = f'{int(time.time() * 1000)}-{job_id}'
    norm = []
    for rel in rels:
        rel = rel.lstrip('/')
        if rel.startswith(PRE): rel = rel[len(PRE):]
        src = os.path.join(root, rel)
        if not os.path.isfile(src): raise SystemExit(f'not a file: {src}')
        norm.append(rel)
    for k in list(bases):
        k2 = k.lstrip('/'); k2 = k2[len(PRE):] if k2.startswith(PRE) else k2
        if k2 != k: bases[k2] = bases.pop(k)
    if base_from:
        for rel in norm:
            if rel not in bases and os.path.isfile(os.path.join(base_from, rel)):
                bases[rel] = gsha(open(os.path.join(base_from, rel), 'rb').read())
    os.makedirs(HID, exist_ok=True)
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)          # check + append under ONE lock: no race between two enqueuers
        qh = queued_heads()
        files, refused, warns = [], [], []
        for rel in norm:
            if rel in qh: cur, where = qh[rel][0], f'queued by {qh[rel][2]} ({SPOOL}{qh[rel][1]}/{rel})'
            else: cur, where = rem.get(rel), 'staging muse/sz-next (state.json rem)'
            b = bases.get(rel)
            if b:
                if cur and b != cur:
                    refused.append(f'STALE BASE {rel}: you built on {b} but current is {cur} [{where}] -> rebuild on the current copy, then re-enqueue')
                    continue
                base = b
            else:
                if cur and is_shared(rel):
                    refused.append(f'NO BASE on shared path {rel} (current {cur} [{where}]) -> pass --base {rel}=<blob you built from> or --base-from <pristine dir>')
                    continue
                if cur: warns.append(f'WARNING no --base for {rel}: recording current {cur} as base (cannot detect a stale build)')
                base = rem.get(rel)
            files.append({'rel': rel, 'base': base})
        if refused:
            for r in refused: print('REFUSED ' + r, file=sys.stderr)
            code = 5 if any(r.startswith('STALE') for r in refused) else 6
            print(json.dumps({'refused': len(refused), 'queued': None, 'note': 'nothing queued (whole entry refused)'}))
            raise Refused(code)
        for w in warns: print(w, file=sys.stderr)
        for f in files:
            dst = SPOOL + eid + '/' + f['rel']
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(os.path.join(root, f['rel']), dst)
            f['sha'] = gsha(open(dst, 'rb').read())
        e = {'ts': time.time(), 'id': eid, 'job_id': job_id, 'msg': msg, 'author': author,
             'files': [{'rel': f['rel'], 'sha': f['sha'], 'base': f['base']} for f in files]}
        with open(QUEUE, 'a') as q: q.write(json.dumps(e) + '\n')
    print(json.dumps({'queued': eid, 'files': len(files), 'based': sum(1 for f in files if bases.get(f['rel'])),
                      'note': 'the staging writer lands it in its next batch; do not call GitHub'}))


def _writer_runs_current_code():
    """STAGE-DELETE guard: a writer loop started before this file's mtime runs old code, and old
    plan() silently DROPS a delete entry (no spool file -> skipped -> journal cleared). Refuse a
    delete unless no loop runs (next start loads this code) or the loop started after the edit."""
    pidf = HID + 'writer.pid'
    try: pid = int(open(pidf).read().strip())
    except Exception: return True, 'no writer pid file (next writer start loads current code)'
    try: os.kill(pid, 0)
    except OSError: return True, f'writer pid {pid} not running'
    try: start = os.stat(f'/proc/{pid}').st_mtime
    except OSError: return True, 'cannot stat writer'
    mt = os.stat(os.path.abspath(__file__)).st_mtime
    if mt > start: return False, f'writer pid {pid} started before stage_writer.py was edited (runs old code that drops deletes); restart it first (pusher_supervise.sh restart_if_stale)'
    return True, f'writer pid {pid} runs current code'


def enqueue_delete(job_id, msg, rels, bases, author='ravi'):
    """STAGE-DELETE (2026-12-21): queue deletion of paths on muse/sz-next. Lands as a tree entry
    {sha: null} inside the writer's ONE batch commit. --base <rel>=<blob> is REQUIRED for every path
    and must equal the current copy (newest queued, else staging): you delete exactly what you
    checked, never a copy someone changed since. A path absent from staging and queue -> REFUSED
    (nothing to delete). Exit 5 stale base, 6 missing base/absent path, 7 writer on old code."""
    ok, why = _writer_runs_current_code()
    if not ok:
        print('REFUSED ' + why, file=sys.stderr); raise Refused(7)
    norm = []
    for rel in rels:
        rel = rel.lstrip('/'); rel = rel[len(PRE):] if rel.startswith(PRE) else rel; norm.append(rel)
    bs = {}
    for k, v in (bases or {}).items():
        k2 = k.lstrip('/'); bs[k2[len(PRE):] if k2.startswith(PRE) else k2] = v
    st = load_state(); rem = st.get('rem', {})
    os.makedirs(HID, exist_ok=True)
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        qh = queued_heads(); refused = []; files = []
        for rel in norm:
            cur = qh[rel][0] if rel in qh else rem.get(rel)
            b = bs.get(rel)
            if not cur: refused.append(f'ABSENT {rel}: not on staging and not queued -> nothing to delete'); continue
            if not b: refused.append(f'NO BASE {rel}: pass --base {rel}={cur} after checking that copy is the one to delete'); continue
            if b != cur: refused.append(f'STALE BASE {rel}: you checked {b} but current is {cur}'); continue
            files.append({'rel': rel, 'sha': None, 'base': b, 'delete': True})
        if refused:
            for r in refused: print('REFUSED ' + r, file=sys.stderr)
            raise Refused(5 if any(r.startswith('STALE') for r in refused) else 6)
        eid = f'{int(time.time() * 1000)}-{job_id}'
        e = {'ts': time.time(), 'id': eid, 'job_id': job_id, 'msg': msg, 'author': author, 'files': files}
        with open(QUEUE, 'a') as q: q.write(json.dumps(e) + '\n')
    print(json.dumps({'queued': eid, 'deletes': len(files), 'note': 'lands as sha:null in the next staging batch'}))
    return eid


def _fsync_dir():
    try:
        fd = os.open(HID, os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    except OSError: pass


def journal_write(es):
    """Durably record taken entries BEFORE the queue is truncated (caller holds QLOCK).
    Atomic replace + fsync: a kill leaves either the old journal or the new one, never a torn file."""
    os.makedirs(HID, exist_ok=True)
    with open(JOURNAL + '.tmp', 'w') as f:
        for e in es: f.write(json.dumps(e) + '\n')
        f.flush(); os.fsync(f.fileno())
    os.replace(JOURNAL + '.tmp', JOURNAL); _fsync_dir()


def journal_clear():
    """Drop the journal once its entries are landed (state saved), back in the queue, or consumed.
    A kill before this leaves the journal for recover_journal(), which dedupes, so clearing late
    is safe and clearing early is the only unsafe order - never call this before put_back/landing."""
    for p in (JOURNAL, JOURNAL + '.tmp'):
        try: os.remove(p)
        except FileNotFoundError: pass
    _fsync_dir()


def journal_entries():
    out = []
    try:
        for l in open(JOURNAL):
            if not l.strip(): continue
            try: out.append(json.loads(l))
            except ValueError: pass   # atomic replace should prevent this; skip a torn line, keep the rest
    except FileNotFoundError: pass
    return out


def recover_journal(rem=None):
    """Re-queue journaled entries a killed cycle never finished. Exactly once: entries already in
    the queue (put_back ran, kill before journal_clear) are skipped by id, and entries already
    landed (every file sha == staging rem) are dropped, never re-landed. A partly-landed entry
    (budget parts) is re-queued whole; plan() skips the files staging already holds. Recovered
    entries go to the FRONT of the queue - they were ahead of anything enqueued after the take.
    The journal is deleted only after the queue write is fsynced, so a kill during recovery
    itself just re-runs this dedupe next cycle."""
    es = journal_entries()
    if not es:
        if os.path.exists(JOURNAL): journal_clear()
        return []
    if rem is None: rem = load_state().get('rem', {})
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: cur = [json.loads(l) for l in open(QUEUE) if l.strip()]
        except FileNotFoundError: cur = []
        queued = {e.get('id') for e in cur}
        rec, landed = [], 0
        for e in es:
            if e.get('id') in queued: continue
            files = e.get('files', [])
            if not files or all(rem.get(f['rel']) == f.get('sha') for f in files):
                landed += 1; continue
            rec.append({k: v for k, v in e.items() if k != '_partial'})
        if rec:
            with open(QUEUE, 'w') as q:
                for e in rec + cur: q.write(json.dumps(e) + '\n')
                q.flush(); os.fsync(q.fileno())
    journal_clear()
    if rec or landed:
        log(f'JOURNAL RECOVERED {len(rec)} entries back in queue, {landed} already landed (dropped): '
            + ','.join(e.get('id', '?') for e in rec)[:400])
    return rec


def take_all():
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: es = [json.loads(l) for l in open(QUEUE) if l.strip()]
        except FileNotFoundError: es = []
        if es:
            prev = journal_entries()   # recovery normally cleared this; if it failed, never overwrite it
            seen = {e.get('id') for e in prev}
            journal_write(prev + [e for e in es if e.get('id') not in seen])
            # durable BEFORE the queue is emptied: a kill after this recovers
        open(QUEUE, 'w').close()
    return es


def put_back(es):
    es = [e for e in (es or []) if not e.get('_partial')]   # a partial slice's whole entry is already back
    if not es: return
    with open(QLOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: cur = open(QUEUE).read()
        except FileNotFoundError: cur = ''
        with open(QUEUE, 'w') as q:
            q.write(''.join(json.dumps(e) + '\n' for e in es) + cur)
            q.flush(); os.fsync(q.fileno())


# ------------------------------------------------------------------ writer
def main_cycle(dry=False):
    import gh
    if not dry:
        try: recover_journal()   # a killed previous cycle's taken entries, before anything else
        except Exception as ex: log(f'JOURNAL RECOVERY FAILED {type(ex).__name__}: {ex} (journal kept)')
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
        # FIX-STAGEWRITER-BUDGET (2026-12-20 07:25, U4-FIX-0450 stuck): one cycle took ALL entries
        # (11-file U4 + 209-file U8 job = ~225 calls) while HOUR_CAP is 150, so every cycle uploaded
        # blobs until the cap, raised Stop, put everything back and wasted the calls (07:07 98, 07:16 33)
        # - a livelock in which nothing could ever land. Now each cycle takes only what fits the
        # remaining hour budget, FIFO; the rest stays queued in order.
        if entries:
            used = len([t for t in st['calls'] if t > time.time() - 3600])
            entries, rest = budget_split(entries, HOUR_CAP - used - RESERVE, st.get('rem', {}))
            if rest: put_back(rest)
            if not entries:
                journal_clear()   # everything taken is back in the queue (rest); nothing in flight
                _c = entry_cost(rest[0], st.get("rem", {}))
                log(f'WAIT budget {HOUR_CAP - used}/{HOUR_CAP} calls left this hour; next entry {rest[0]["id"]} needs {_c + RESERVE}'
                    + (f' (over one hour: lands in parts of <= {CHUNK_MAX} blobs as budget frees, JSON with the last part)' if _c > HOUR_CAP - RESERVE else ''))
                return f'WAIT budget {HOUR_CAP - used} calls left this hour, next entry needs more'
    if not entries: return 'queue empty'
    # latest snapshot per path wins (film order = enqueue order)
    landed = False   # PATCH succeeded: batch is on staging, never re-queue it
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
            record_conflicts(conflicts)
            if not dry: journal_clear()   # consumed: unchanged on staging or recorded as conflicts
            return 'nothing to land (all unchanged or conflicting)'
        sha, ok = commit_and_patch(api, head, tree, by_path, batch)
        if not ok:   # ONE retry on the moved head
            head, tree, rem = read_head(api, st, force=True)
            batch2, conf2, by_path = plan(entries, rem)
            conflicts += [c for c in conf2 if c not in conflicts]; batch = batch2
            if by_path:
                sha, ok = commit_and_patch(api, head, tree, by_path, batch)
        if not ok:
            put_back(entries); journal_clear(); save_state(st); log(f'NOT LANDED (head moved twice) {len(entries)} entries back in queue | calls {n[0]}')
            return 'not landed'
        landed = True
        prev = {rel: st['rem'].get(rel) for rel in by_path}
        bases = {}
        for e in entries:
            for f in e['files']:
                if f.get('base'): bases.setdefault(f['rel'], set()).add(f['base'])
        for rel, (d, _) in by_path.items():
            note_history(st, rel, prev.get(rel))
            if d is None: st['rem'].pop(rel, None)
            else: st['rem'][rel] = gsha(d)
        try: refresh_staging(by_path, bases, prev)   # STAGING-REFRESH: local tree follows every landing
        except Exception as ex: log(f'STAGING-REFRESH FAILED {type(ex).__name__}: {ex} (landing stands; drift_check will report)')
        st['head'] = sha; st['tree'] = globals().get('_last_tree', st.get('tree'))
        record_conflicts(conflicts)
        led = write_ledger(sha, batch)
        for e in entries:
            if not e.get('_partial'): shutil.rmtree(SPOOL + e['id'], ignore_errors=True)
        save_state(st); journal_clear()   # landed + rem saved: recovery would drop these as landed anyway
        s = f'BATCH {sha[:7]} on {BR}: {len(batch)} jobs, {len(by_path)} files, conflicts {len(conflicts)} | calls {n[0]} | ledger {led}'
        log(s); return s
    except Stop as ex:
        if not dry and not landed: put_back(entries); journal_clear()
        save_state(st); log(f'STOP {ex} | calls {n[0]}'); return f'STOP {ex}'
    except Exception as ex:
        # FIX-STAGEWRITER-PUTBACK (row 18813): a generic failure after take_all()
        # emptied the queue (14:37 RemoteDisconnected from gh.call) used to
        # propagate to the --loop handler, which only logged LOOP ERROR, so the
        # taken entries were silently dropped (spools 1797190385607 +
        # 1797190341145-11161). Put them back so the next cycle retries them.
        # Dry-run entries were never taken (put_back would duplicate them) and
        # a landed batch is already on staging, so neither is re-queued.
        restored = 0
        if not dry and not landed:
            try:
                put_back(entries); restored = len(entries); journal_clear()
            except Exception as pb:   # journal kept: recover_journal() retries next cycle
                log(f'PUT_BACK FAILED {type(pb).__name__}: {pb} | entries NOT restored: '
                    + ','.join(e.get('id', '?') for e in entries)[:400]
                    + ' (spool dirs kept; re-enqueue by hand)')
        try: save_state(st)
        except Exception: pass
        log(f'ERROR {type(ex).__name__}: {ex} | {restored}/{len(entries)} entries back in queue | calls {n[0]}')
        return f'ERROR {type(ex).__name__}: {ex} ({restored} entries back in queue)'


# STAGING-REFRESH (2026-12-20, MACH-STAGEREFRESH): the writer landed spool snapshots on sz-next but
# never touched the shared local staging tree (STAGE_TREE). Staging only stayed current when a
# worker edited it in place and enqueued with --root <staging>. Workers that built in scratch
# (U3 arrows 2cbded27a13, 78 files; U8 B079.1/B079.2 layers) left staging on the old copy, so every
# default vb_gate run judged a stale tree (false G8 FAIL B026-B030). Now: after every landing the
# landed bytes are written into staging where the staging copy is missing, equals the job's base or
# equals the pre-landing head blob (= nobody else edited it). A staging copy that differs from all
# of those is another worker's unlanded edit: kept, logged DRIFT-KEPT. Writes replace the file
# (new inode) so hardlinked pristine/mirror copies are never altered. drift_check() (--staging-drift)
# compares staging with state.json rem (local, no GitHub) and --fix resyncs missing/known-stale paths.
STAGE_TREE = os.environ.get('STAGE_TREE') or os.path.expanduser('~/workspace/section-zero/video_build/staging/section-zero/muse-polish')
HIST_N = 8


def _blob(p):
    try: return gsha(open(p, 'rb').read())
    except FileNotFoundError: return None


def _replace(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.sw-refresh-tmp'
    with open(tmp, 'wb') as f: f.write(d)
    os.replace(tmp, p)


def note_history(st, rel, old):
    """Remember former head blobs of rel, so drift_check can tell a stale copy from a local edit."""
    if not old: return
    h = st.setdefault('hist', {}).setdefault(rel, [])
    if old not in h: h.append(old); del h[:-HIST_N]


def refresh_staging(by_path, bases, prev, tree=None):
    """Write landed bytes into the local staging tree. by_path rel->(data, job); bases rel->set of
    worker base blobs; prev rel->head blob before this landing. Returns (written, kept)."""
    tree = tree or STAGE_TREE
    if not os.path.isdir(tree): return [], []
    written, kept = [], []
    for rel, (d, job) in sorted(by_path.items()):
        p = os.path.join(tree, rel); cur = _blob(p)
        if d is None:   # STAGE-DELETE: remove the local copy only if nobody edited it
            if cur is None: continue
            if cur in bases.get(rel, set()) or cur == prev.get(rel):
                try: os.replace(p, p + '.sw-deleted')
                except OSError: pass
                written.append(rel)
            else: kept.append(rel)
            continue
        new = gsha(d)
        if cur == new: continue
        if cur is None or cur in bases.get(rel, set()) or cur == prev.get(rel):
            _replace(p, d); written.append(rel)
        else:
            kept.append(rel)
    if written or kept:
        log(f'STAGING-REFRESH wrote {len(written)} kept {len(kept)}'
            + (' DRIFT-KEPT (local unlanded edits): ' + ', '.join(kept)[:400] if kept else ''))
    return written, kept


def drift_check(fix=False, tree=None, st=None):
    """Compare the local staging tree with the sz-next head blobs in state.json (no GitHub).
    missing = absent locally; stale = local equals a former head blob; local = unknown blob
    (another worker's unlanded edit, never overwritten). --fix rewrites missing+stale from the
    local repo mirror, skipping paths queued/journaled for landing."""
    import subprocess
    tree = tree or STAGE_TREE; st = st or load_state(); rem = st.get('rem', {}); hist = st.get('hist', {})
    out = {'head': st.get('head'), 'tree': tree, 'checked': len(rem), 'missing': [], 'stale': [], 'local': [], 'fixed': [], 'fix_failed': []}
    if not os.path.isdir(tree): out['error'] = 'no staging tree'; return out
    for rel, sha in sorted(rem.items()):
        cur = _blob(os.path.join(tree, rel))
        if cur == sha: continue
        if cur is None: out['missing'].append(rel)
        elif cur in hist.get(rel, []): out['stale'].append(rel)
        else: out['local'].append(rel)
    if fix and (out['missing'] or out['stale']):
        busy = set(queued_heads())
        mirror = os.environ.get('STAGE_MIRROR') or os.path.expanduser('~/workspace/section-zero/repo')
        for rel in out['missing'] + out['stale']:
            if rel in busy: continue
            r = subprocess.run(['git', '-C', mirror, 'cat-file', 'blob', rem[rel]], capture_output=True)
            if r.returncode != 0 or gsha(r.stdout) != rem[rel]: out['fix_failed'].append(rel); continue
            _replace(os.path.join(tree, rel), r.stdout); out['fixed'].append(rel)
        if out['fixed']: log(f"STAGING-DRIFT fixed {len(out['fixed'])} (missing/stale) failed {len(out['fix_failed'])}")
    out['drift'] = len(out['missing']) + len(out['stale']) - len(out['fixed'])
    return out


# CHUNKS (M5, job-timing trial 2026-12-20): an entry costing more than one hour's calls (B079.5: 271
# blobs vs HOUR_CAP 150) lands in parts: each part is one atomic commit of <= CHUNK_MAX binary files
# (new assets nothing references yet); the entry's text/JSON files land only with its LAST binaries
# (the whole entry is taken once its remaining cost fits), so staging never points at a missing file.
# Resumable: the whole entry stays queued, landed files are skipped by sha (plan/entry_cost), the
# journal re-queues it whole after a kill. A part smaller than MIN_CHUNK waits (5 calls of overhead
# per commit). --selftest-chunks simulates it with no GitHub call.
CHUNK_MAX, MIN_CHUNK = 140, 20
RESERVE = 7   # ref GET (+commit GET +tree GET if moved) + tree POST + commit POST + PATCH + 1 spare


def _is_bin(rel): return not rel.endswith(TEXT)


def entry_cost(e, rem):
    """Blob POSTs this entry needs: binary files whose spool content differs from staging."""
    n = 0
    for f in e['files']:
        if f.get('delete'): continue
        if _is_bin(f['rel']) and rem.get(f['rel']) != f.get('sha'): n += 1
    return n


def budget_split(entries, budget, rem):
    """(take, rest): FIFO entries whose blob cost fits budget. An entry that can NEVER fit one hour
    (cost > HOUR_CAP - RESERVE) is landed in parts when it is first in line: only its binary files
    that fit (new assets nothing references yet), its text/JSON files held back until every binary
    has landed, so staging never points at a missing file. The remainder stays first in the queue."""
    take, rest, spent = [], [], 0
    for i, e in enumerate(entries):
        c = entry_cost(e, rem)
        if not rest and spent + c <= budget:
            take.append(e); spent += c; continue
        if not take and not rest and min(budget, CHUNK_MAX) >= MIN_CHUNK:   # first in line, over budget: land binaries in parts
            pend = [f for f in e['files'] if not f.get('delete') and _is_bin(f['rel']) and rem.get(f['rel']) != f.get('sha')]
            part = dict(e, files=pend[:min(budget, CHUNK_MAX)], _partial=True)
            take.append(part)
            rest.append(e)   # whole entry stays queued; landed files are skipped next cycle (same sha)
            rest.extend(entries[i + 1:]); break
        rest.append(e)
    return take, rest


def selftest_chunks():
    """Simulate a 271-binary + 2-JSON entry (B079.5 shape) through budget_split hour by hour. No GitHub."""
    ok = True
    def ent(nb, nt, eid='E1'):
        fs = [{'rel': f'system/scenes/assets/unit-08/b079.5/f{i:03d}.png', 'sha': f'{i:040x}'} for i in range(nb)]
        fs += [{'rel': f'system/scenes/section-zero/frag{i}.json', 'sha': f'{9000 + i:040x}'} for i in range(nt)]
        return {'id': eid, 'job_id': 'J-' + eid, 'files': fs}
    def chunk_ok(part, rem, whole):
        bins = [f for f in part['files'] if _is_bin(f['rel'])]
        texts = [f for f in part['files'] if not _is_bin(f['rel'])]
        if part.get('_partial'):
            return len(bins) <= CHUNK_MAX and not texts
        missing = [f for f in whole['files'] if _is_bin(f['rel']) and rem.get(f['rel']) != f['sha'] and f not in bins]
        return not missing   # JSON lands only together with / after every binary
    e = ent(271, 2); rem, hours, parts = {}, 0, []
    queue = [e]
    while queue and hours < 6:
        hours += 1
        take, rest = budget_split(queue, HOUR_CAP - RESERVE, rem)
        for t in take:
            good = chunk_ok(t, rem, e); ok &= good
            parts.append((len(t['files']), bool(t.get('_partial')), good))
            for f in t['files']: rem[f['rel']] = f['sha']
        queue = [q for q in rest if not all(rem.get(f['rel']) == f['sha'] for f in q['files'])]
    c1 = not queue and hours <= 3 and all(g for _, _, g in parts)
    print(f"{'ok' if c1 else 'FAIL'}: 271-blob entry lands in {hours} hourly cycles, parts {[(n, 'part' if p else 'final') for n, p, _ in parts]}"); ok &= c1
    c2 = all(n <= CHUNK_MAX for n, p, _ in parts if p)
    print(f"{'ok' if c2 else 'FAIL'}: every partial chunk <= {CHUNK_MAX} binaries"); ok &= c2
    take, rest = budget_split([ent(271, 2)], 5, {})
    c3 = not take and len(rest) == 1
    print(f"{'ok' if c3 else 'FAIL'}: budget 5 < MIN_CHUNK -> waits, nothing taken, entry kept"); ok &= c3
    small = ent(10, 1, 'S'); take, rest = budget_split([small, ent(271, 2, 'B')], HOUR_CAP - RESERVE, {})
    c4 = take and take[0]['id'] == 'S' and not take[0].get('_partial') and len(take) == 1 and rest[0]['id'] == 'B'
    print(f"{'ok' if c4 else 'FAIL'}: small entry ahead lands whole; big one waits its turn (FIFO)"); ok &= c4
    bad = dict(ent(150, 1), _partial=True)   # planted: oversized part carrying JSON
    c5 = not chunk_ok(bad, {}, ent(150, 1))
    print(f"{'ok' if c5 else 'FAIL'}: planted part of 151 files with JSON -> check rejects it"); ok &= c5
    print('SELFTEST-CHUNKS', 'PASS' if ok else 'FAIL'); return 0 if ok else 1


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
    for rel, old in (st.get('rem') or {}).items():   # head moved by someone else: keep former blobs
        if rem.get(rel) != old: note_history(st, rel, old)
    st.update(head=head, tree=c['tree']['sha'], rem=rem)
    return head, c['tree']['sha'], rem


def plan(entries, rem):
    by_path, batch, conflicts, owner = {}, {}, [], {}
    for e in entries:
        for f in e['files']:
            rel = f['rel']; p = SPOOL + e['id'] + '/' + rel
            if f.get('delete'):   # STAGE-DELETE: data None = tree entry sha:null
                cur = rem.get(rel)
                if cur is None: by_path.pop(rel, None); owner.pop(rel, None); continue   # not on staging (or only added in this batch): net nothing
                if f.get('base') and f['base'] != cur and owner.get(rel) is None:
                    conflicts.append({'job_id': e['job_id'], 'rel': rel, 'base': f['base'], 'head_blob': cur, 'ts': time.time(), 'delete': True})
                    continue
                by_path[rel] = (None, e['job_id']); owner[rel] = e['job_id']
                j = batch.setdefault(e['job_id'], {'job_id': e['job_id'], 'author': e.get('author', 'ravi'), 'msg': e.get('msg', ''), 'files': []})
                if rel not in j['files']: j['files'].append(rel)
                continue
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
        if d is None:   # STAGE-DELETE
            items.append({'path': PRE + rel, 'mode': '100644', 'type': 'blob', 'sha': None}); continue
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
    dels = [rel for rel, (d, _) in by_path.items() if d is None]
    if dels: lines.append('deleted: ' + ' '.join(dels)[:400])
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
        gitq.enqueue('STAGE-LEDGER', f'sync/done: staging batch {sha[:7]} ledger ({len(batch)} jobs)', 'ravi', [rel])
        return rel
    except Exception as ex:
        return f'ledger-failed {ex}'


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'enqueue':
        job = a[1]; root = a[a.index('--root') + 1]; msg = a[a.index('--msg') + 1] if '--msg' in a else 'execute/ready: staging change'
        skip = {a.index('--root'), a.index('--root') + 1} | ({a.index('--msg'), a.index('--msg') + 1} if '--msg' in a else set())
        bases, base_from, author, known = {}, None, 'ravi', None
        for i, x in enumerate(a):
            if x == '--base':
                kv = a[i + 1]
                if '=' not in kv: raise SystemExit(f'--base needs <rel>=<gitsha>, got {kv}')
                k, v = kv.rsplit('=', 1); bases[k] = v.strip(); skip |= {i, i + 1}
            elif x == '--base-from': base_from = a[i + 1]; skip |= {i, i + 1}
            elif x == '--author': author = a[i + 1]; skip |= {i, i + 1}   # STAGE-INBOX: teammate credit in ledger
            elif x == '--known-errors': known = a[i + 1]; skip |= {i, i + 1}
        rels = [x for i, x in enumerate(a[2:], 2) if i not in skip]
        try: enqueue(job, root, msg, rels, author=author, bases=bases, base_from=base_from, known_errors=known)
        except Refused as r: return r.code
        return 0
    if a[0] == 'enqueue-delete':   # STAGE-DELETE: enqueue-delete <JOB> --msg "..." --base <rel>=<blob> <rel> ...
        job = a[1]; msg = 'delete: staging file'; bases = {}; rels = []; author = 'ravi'; i = 2
        while i < len(a):
            if a[i] == '--msg': msg = a[i + 1]; i += 2
            elif a[i] == '--author': author = a[i + 1]; i += 2
            elif a[i] == '--base':
                k, v = a[i + 1].rsplit('=', 1); bases[k] = v.strip(); i += 2
            else: rels.append(a[i]); i += 1
        try: enqueue_delete(job, msg, rels, bases, author=author)
        except Refused as r: return r.code
        return 0
    if a[0] == '--selftest-delete': return selftest_delete()
    if a[0] == '--head-check':
        kw = {}
        for flag, key in (('--head', 'head'), ('--head-source', 'head_source'), ('--head-time', 'head_time')):
            if flag in a: kw[key] = a[a.index(flag) + 1]
        r = head_check(**kw)
        print(json.dumps(r, indent=1)); return 0 if r['match'] else 3
    if a[0] == '--status':
        st = load_state()
        q = sum(1 for _ in open(QUEUE)) if os.path.exists(QUEUE) else 0
        j = sum(1 for _ in open(JOURNAL)) if os.path.exists(JOURNAL) else 0
        print(json.dumps({'queue': q, 'journal': j, 'head': st.get('head'), 'calls_last_hour': len([t for t in st.get('calls', []) if t > time.time() - 3600]), 'head_check': head_check()}, indent=1)); return 0
    if a[0] == '--staging-drift':   # local only: staging tree vs state.json rem (exit 0 clean, 3 drift left)
        r = drift_check(fix='--fix' in a)
        brief = {k: (len(v) if isinstance(v, list) else v) for k, v in r.items()}
        brief['examples'] = {k: r[k][:5] for k in ('missing', 'stale', 'local', 'fix_failed') if r.get(k)}
        print(json.dumps(brief, indent=1)); return 0 if r.get('drift', 1) == 0 else 3
    if a[0] == '--selftest-chunks': return selftest_chunks()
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


def selftest_delete():
    """Planted test for STAGE-DELETE: enqueue guards, plan, tree entry sha:null, state, local refresh, cost."""
    import tempfile
    g = globals(); saved = {k: g[k] for k in ('HID', 'QUEUE', 'JOURNAL', 'SPOOL', 'STATE', 'QLOCK', 'LOG', 'CONFL')}
    d = tempfile.mkdtemp(prefix='sw-del-', dir=os.path.expanduser('~/workspace/scratch/u1u4lock'))
    ok, fails = 0, []
    def chk(name, cond):
        nonlocal ok
        if cond: ok += 1
        else: fails.append(name)
    try:
        h = d + '/'
        g.update(HID=h, QUEUE=h + 'Q.jsonl', JOURNAL=h + 'J.jsonl', SPOOL=h + 'spool/', STATE=h + 'state.json', QLOCK=h + 'q.lock', LOG=h + 'LOG.md', CONFL=h + 'C.jsonl')
        rel = 'system/scenes/section-zero/ab/ab-u2-3.json'; blob = 'a' * 40
        json.dump({'rem': {rel: blob, 'keep.json': 'b' * 40}, 'calls': []}, open(g['STATE'], 'w'))
        def code(fn):
            try: fn(); return 0
            except Refused as r: return r.code
        chk('absent refused 6', code(lambda: enqueue_delete('T', 'm', ['nope.json'], {'nope.json': blob})) == 6)
        chk('no base refused 6', code(lambda: enqueue_delete('T', 'm', [rel], {})) == 6)
        chk('stale base refused 5', code(lambda: enqueue_delete('T', 'm', [rel], {rel: 'c' * 40})) == 5)
        chk('nothing queued after refusals', not os.path.exists(g['QUEUE']))
        chk('valid enqueued', code(lambda: enqueue_delete('T', 'm', [PRE + rel], {rel: blob})) == 0)
        es = [json.loads(l) for l in open(g['QUEUE'])]
        chk('entry marks delete', es[0]['files'][0] == {'rel': rel, 'sha': None, 'base': blob, 'delete': True})
        chk('delete costs no blob', entry_cost(es[0], {rel: blob}) == 0)
        batch, conf, by_path = plan(es, {rel: blob})
        chk('plan data None', by_path.get(rel, (1,))[0] is None and not conf and batch[0]['files'] == [rel])
        chk('already gone -> nothing', plan(es, {})[2] == {})
        chk('moved head -> conflict', len(plan(es, {rel: 'd' * 40})[1]) == 1)
        calls = []
        def api(m, p_, body=None):
            calls.append((m, p_, body))
            if p_.endswith('/git/trees'): return 201, {'sha': 't' * 40}
            if p_.endswith('/git/commits'): return 201, {'sha': 'c' * 40}
            return 200, {}
        sha, landed = commit_and_patch(api, 'h' * 40, 'T' * 40, by_path, batch)
        tree_body = [b for m, p_, b in calls if p_.endswith('/git/trees')][0]
        chk('tree entry sha null', tree_body['tree'] == [{'path': PRE + rel, 'mode': '100644', 'type': 'blob', 'sha': None}])
        chk('one commit one patch', landed and sum(1 for m, *_ in calls if m == 'PATCH') == 1 and 'deleted: ' + rel in [b for m, p_, b in calls if p_.endswith('/git/commits')][0]['message'])
        tree = d + '/tree'; os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
        data = b'{"x":1}\n'; open(os.path.join(tree, rel), 'wb').write(data)
        w, k = refresh_staging(by_path, {rel: {gsha(data)}}, {rel: gsha(data)}, tree=tree)
        chk('local copy removed', w == [rel] and not os.path.exists(os.path.join(tree, rel)))
        open(os.path.join(tree, rel), 'wb').write(b'local edit')
        w, k = refresh_staging(by_path, {rel: {blob}}, {rel: blob}, tree=tree)
        chk('local edit kept', k == [rel] and os.path.exists(os.path.join(tree, rel)))
        rem = {rel: blob}; rem.pop(rel, None)
        chk('journal treats as landed', all(rem.get(f['rel']) == f.get('sha') for f in es[0]['files']))
    finally:
        g.update(saved); shutil.rmtree(d, ignore_errors=True)
    print(f'stage_writer delete selftest: {ok}/{ok + len(fails)} PASS' + ('' if not fails else ' FAIL: ' + ', '.join(fails)))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
