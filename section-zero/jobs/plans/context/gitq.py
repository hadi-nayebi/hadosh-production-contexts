#!/usr/bin/env python3
"""Shared queue for muse/sz-jobs commits (GITQ-1837, Hadi 18:36: "schedule pushes so you don't hit
the GitHub limits"). Agents NEVER call GitHub to commit: they append an entry here and return.
One serialized pusher (pusher.py) drains the queue.

Queue file: plans/context/gitq/QUEUE.jsonl, one JSON object per line:
  {"ts": epoch, "job_id": "CTX-W-B036", "msg": "...", "author": "ravi", "files": ["context/B036.md", ...],
   "deletes": ["job_types/tldr/TLDR-MAIN.md", ...]}
files/deletes are paths relative to plans/. The pusher reads file CONTENT at push time (latest
state wins); a deletes path becomes a Trees API entry with sha: null at push time (only if it is
still missing locally and still present on the branch then). Entries queued before deletes
existed simply have no "deletes" key.
"""
import os, json, time, fcntl, contextlib, hashlib, re, datetime
from zoneinfo import ZoneInfo

def plans_root(env=None, here=None):
    """Plans root = $SZ_PLANS_ROOT, else the tree this file lives in
    (plans/context/gitq.py -> plans/). Must match jobcommit.plans_root:
    the old hardcoded polish path is Ravi-VM-only and stale on Noema's,
    so queued claim files resolved against the wrong tree (exit 33,
    ASSET-PLAN-U3-noema-R13 four wakes). Identical on Ravi's VM."""
    env = os.environ if env is None else env
    root = env.get('SZ_PLANS_ROOT', '').strip()
    if root:
        return os.path.join(os.path.expanduser(root), '')
    here = here or os.path.dirname(os.path.realpath(__file__))
    return os.path.join(os.path.dirname(here), '')

L = plans_root()
QD = L + 'context/gitq/'
QUEUE = QD + 'QUEUE.jsonl'
LOCK = QD + 'QUEUE.lock'


@contextlib.contextmanager
def locked():
    os.makedirs(QD, exist_ok=True)
    with open(LOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def rel(p):
    p = os.path.realpath(p if p.startswith('/') else (L + p[len('plans/'):] if p.startswith('plans/') else L + p))
    base = os.path.realpath(L)
    if not p.startswith(base + '/'):
        raise ValueError(f'outside plans/: {p}')
    return os.path.relpath(p, base)


def _key(job_id, msg, files, deletes=()):
    # Idempotency key: same job + same message + same file CONTENTS = same commit.
    # (2026-12-11 22:32 TLDR: TX-B089/B093/B094a/B094c/B092a each landed twice with
    # identical messages ~4 min apart; enqueue had no dedupe, burning GitHub quota.)
    # Deletes hash as a DELETE marker per path, so a delete entry never dedupes
    # against a same-message entry without it.
    h = hashlib.sha1()
    for r in files:
        h.update(r.encode()); h.update(b'\0')
        try: h.update(open(L + r, 'rb').read())
        except OSError: pass
        h.update(b'\0')
    for r in deletes:
        h.update(b'DELETE\0' + r.encode() + b'\0')
    return hashlib.sha1(f'{job_id}\0{msg}\0{h.hexdigest()}'.encode()).hexdigest()

def future_updated_offenders(rels, now=None):
    """FUTURE-STAMP GATE at the enqueue layer (row 10618 DASH-FUTURE-BYPASS-0051):
    jobcommit.py's gate (row 10510) only ran for the committing job, so a row
    written directly (10513 stamped 7 min ahead, no gitq entry under its id)
    landed via another commit/sweep unchecked. Every path that lands a job
    file funnels through enqueue() or pusher.plan_batch(), so both call this:
    returns [(rel, stamp)] for jobs/ctx/*.md whose updated: is >2 min ahead
    of America/New_York now (minute-precision rounding stays legal)."""
    now = now or datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    out = []
    for r in rels:
        if not re.match(r'jobs/ctx/[^/]+\.md$', r):
            continue
        try:
            t = open(L + r, errors='ignore').read(3000)
        except OSError:
            continue
        m = re.search(r'^updated:\s*"?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', t, re.M)
        if not m:
            continue
        try:
            stamp = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
        except ValueError:
            continue
        if (stamp - now).total_seconds() > 120:
            out.append((r, m.group(1)))
    return out


_REVIEW_CLAIM_ALIASES = [
    {'learning', 'learn'}, {'reviews', 'review', 'rev'}, {'context', 'ctx'},
    {'teamwork'}, {'dispatcher', 'disp'}, {'dashboard', 'dash'}, {'manifesto'},
    {'execute', 'exec'}, {'forward', 'fwd'}, {'main'},
]
def _fmval(text, key):
    m = re.search(r'(?m)^' + key + r':\s*"?([^"\n]*)"?\s*$', text)
    return m.group(1).strip() if m else ''
def _identity_tokens(s):
    return set(re.findall(r'[a-z]+', (s or '').lower())) - {'ravi', 'noema'}
def _expand_aliases(tokens):
    out = set(tokens)
    for group in _REVIEW_CLAIM_ALIASES:
        if tokens & group: out |= group
    return out
def review_claim_flip_text(text, flipper_ids=(), now=None):
    """GATE-REVIEW-CLAIM-ENFORCE-0843-R (row 47437-R, learn1043-1214):
    jobcommit (46194) and gh.py (learn0927) refuse a status:done flip
    under another lane's live (<=40m) review_claimed_by, but a direct
    gitq.enqueue() call or a pusher sweep landing a direct edit bypassed
    both. This is the shared check both of those paths now call.
    Flipper identity = fm reviewed_by/reviewer + flipper_ids (job id),
    lane-alias tokens; own-claim, expired/unparseable claim and
    done-unreviewed producer flips pass. Returns refusal str or ''."""
    if _fmval(text, 'status') != 'done': return ''
    claim_by = _fmval(text, 'review_claimed_by')
    if not claim_by: return ''
    m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', _fmval(text, 'review_claimed_at'))
    if not m: return ''
    try: at = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
    except ValueError: return ''
    now = now or datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    if (now - at).total_seconds() > 40 * 60: return ''
    flipper_tokens = set()
    for ident in (_fmval(text, 'reviewed_by'), _fmval(text, 'reviewer')) + tuple(flipper_ids):
        flipper_tokens |= _identity_tokens(ident)
    if _expand_aliases(_identity_tokens(claim_by)) & _expand_aliases(flipper_tokens):
        return ''
    rid = _fmval(text, 'id') or '?'
    return (f'{rid} status done flip refused: review claim live by {claim_by} at '
            f'{m.group(1)} EST (<=40m) and flipper identity does not match it '
            f'-- let {claim_by} flip it, wait out the 40m claim, or stamp '
            f'reviewed_by: {claim_by} if the claim is yours (47437-R)')
def review_claim_flip_offenders(rels, flipper_ids=(), now=None):
    """[(rel, refusal)] for jobs/ctx/*.md in rels flipped done under a
    live other review claim. enqueue() and pusher.plan_batch() call this."""
    out = []
    for r in rels:
        if not re.match(r'jobs/ctx/[^/]+\.md$', r):
            continue
        try: text = open(L + r, errors='ignore').read(4000)
        except OSError: continue
        why = review_claim_flip_text(text, flipper_ids, now)
        if why: out.append((r, why))
    return out


def enqueue(job_id, msg, author, files, deletes=()):
    # FIX-0158 (Context): a directory path in a queued entry crashed the pusher
    # (IsADirectoryError 01:55, all commits stalled). Expand directories to their files.
    _ex = []
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(os.getcwd(), f)
        if os.path.isdir(p):
            for d, _, fs in os.walk(p):
                _ex += [os.path.join(d, x) for x in fs if not x.endswith('.pyc')]
        else:
            _ex.append(f)
    files = _ex
    e = {'ts': time.time(), 'job_id': job_id, 'msg': msg, 'author': author,
         'files': sorted({rel(f) for f in files}),
         'deletes': sorted({rel(f) for f in deletes})}
    _overlap = sorted(set(e['files']) & set(e['deletes']))
    if _overlap:
        raise ValueError('path queued as both file and delete: ' + ', '.join(_overlap))
    _fut = future_updated_offenders(e['files'])
    if _fut:
        raise ValueError('future-stamp gate (row 10618): refusing to enqueue job file(s) '
                         + ', '.join(f'{r} updated "{s}"' for r, s in _fut)
                         + ' >2 min ahead of America/New_York now '
                         + datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
                         + '; stamp from the clock at write, never an estimated end')
    _rc = review_claim_flip_offenders(e['files'], (job_id,))
    if _rc:
        raise ValueError('review-claim flip gate (row 47437-R): refusing to enqueue '
                         + '; '.join(why for _r, why in _rc))
    e['key'] = _key(job_id, msg, e['files'], e['deletes'])
    # A-747 seal dedupe by instance: same instance seal queued under two job
    # ids (TLDR-0043a/0133c) took 2 of 3 queue slots; key ignored job/msg.
    _inst = sorted({m.group(1) for r in e['files'] for m in [re.match(r'job_instances/([^/]+)\.md$', r)] if m})
    e['seal_key'] = _key('seal:' + ','.join(_inst), '', e['files'], e['deletes']) if _inst else ''
    recent = QD + 'RECENT.keys'
    with locked():
        seen = set()
        if os.path.exists(recent):
            seen = {l.strip() for l in open(recent) if l.strip()}
        if e['key'] in seen:
            e['deduped'] = True
            return e
        if e.get('seal_key') and os.path.exists(QUEUE):
            for _l in open(QUEUE):
                try: _q = json.loads(_l)
                except Exception: continue
                if _q.get('seal_key') == e['seal_key']:
                    e['deduped'] = True; e['deduped_against'] = _q.get('job_id')
                    return e
        with open(QUEUE, 'a') as f:
            f.write(json.dumps(e) + '\n')
        keys = list(seen)[-499:] + [e['key']]
        with open(recent, 'w') as f:
            f.write('\n'.join(keys) + '\n')
    return e


def take_all():
    """Atomically take every queued entry (new enqueues go to a fresh QUEUE.jsonl)."""
    with locked():
        if not os.path.exists(QUEUE):
            return []
        lines = open(QUEUE).read().splitlines()
        # crash safety: keep a copy until the pusher confirms the cycle (done_inflight)
        with open(QD + 'INFLIGHT.jsonl', 'a') as f: f.write(''.join(l + '\n' for l in lines))
        os.remove(QUEUE)
    out = []
    for l in lines:
        try: out.append(json.loads(l))
        except Exception: pass
    return out


def put_back(entries):
    # FIX-0205 (Context): failed cycles + inflight recovery re-appended the same entries,
    # doubling the queue each cycle (128 -> 257 -> 465, 264 duplicate keys at 02:04). Dedupe by key.
    if not entries: return
    with locked():
        old = open(QUEUE).read().splitlines() if os.path.exists(QUEUE) else []
        seen, out = set(), []
        for e in list(entries) + [json.loads(l) for l in old if l.strip()]:
            k = e.get('key') or json.dumps(e, sort_keys=True)
            if k in seen: continue
            seen.add(k); out.append(e)
        with open(QUEUE + '.tmp', 'w') as f:
            f.write(''.join(json.dumps(e) + '\n' for e in out))
        os.replace(QUEUE + '.tmp', QUEUE)


def queued_paths():
    """Paths sitting in unpushed entries (drift sweep must skip these)."""
    s = set()
    with locked():
        if os.path.exists(QUEUE):
            for l in open(QUEUE):
                try:
                    _e = json.loads(l)
                    s.update(_e.get('files', [])); s.update(_e.get('deletes', []))
                except Exception: pass
    return s


def queued_deletes():
    """DELETE-LANDING-1250: rels with a queued deletion in unpushed entries, so a
    pull-down never resurrects a deletion enqueued after the cycle drained."""
    s = set()
    with locked():
        if os.path.exists(QUEUE):
            for l in open(QUEUE):
                try: s.update(json.loads(l).get('deletes', []))
                except Exception: pass
    return s


def depth():
    if not os.path.exists(QUEUE): return 0
    return sum(1 for _ in open(QUEUE))


def done_inflight():
    with locked():
        if os.path.exists(QD + 'INFLIGHT.jsonl'): os.remove(QD + 'INFLIGHT.jsonl')


def recover_inflight():
    """On pusher start: entries taken by a killed cycle go back to the queue (re-push is idempotent:
    files already equal to the branch are dropped)."""
    p = QD + 'INFLIGHT.jsonl'
    if not os.path.exists(p): return 0
    es = []
    for l in open(p):
        try: es.append(json.loads(l))
        except Exception: pass
    put_back(es); os.remove(p); return len(es)


def selftest_seal_dedupe():
    import tempfile, shutil
    global L, QD, QUEUE, LOCK
    _L, _QD, _Q, _LK = L, QD, QUEUE, LOCK
    tmp = tempfile.mkdtemp(); L = tmp + '/'; QD = L + 'context/gitq/'; QUEUE = QD + 'QUEUE.jsonl'; LOCK = QD + 'QUEUE.lock'
    os.makedirs(QD); os.makedirs(L + 'job_instances')
    open(L + 'job_instances/X-ravi-R1.md', 'w').write('lifecycle: DONE\n')
    open(L + 'job_instances/X-ravi-R1.pdf', 'wb').write(b'pdf')
    try:
        a = enqueue('TLDR-0043a', 'seal X', 'ravi', ['job_instances/X-ravi-R1.md', 'job_instances/X-ravi-R1.pdf'])
        b = enqueue('TLDR-0133c', 'seal X again', 'ravi', ['job_instances/X-ravi-R1.md', 'job_instances/X-ravi-R1.pdf'])
        c = enqueue('TLDR-0133d', 'other', 'ravi', ['job_instances/X-ravi-R1.md'])
        ok = (not a.get('deduped') and b.get('deduped') and b.get('deduped_against') == 'TLDR-0043a'
              and not c.get('deduped') and depth() == 2)
    finally:
        L, QD, QUEUE, LOCK = _L, _QD, _Q, _LK; shutil.rmtree(tmp)
    print('seal-dedupe selftest:', 'PASS' if ok else 'FAIL')
    return ok

def selftest_future_gate():
    """Planted bad case + real row (row 10618): a scratch job file stamped
    30 min ahead must be refused by enqueue() itself (the direct path that
    bypassed jobcommit), and the real row 10618 must pass the same check.
    The scratch file is removed; nothing is queued."""
    now = datetime.datetime.now(ZoneInfo('America/New_York'))
    fut = (now + datetime.timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M')
    scratch = L + 'jobs/ctx/ZZ-FUTURE-GATE-TEST.md'
    ok = True
    try:
        open(scratch, 'w').write(f'---\nid: ZZ-FUTURE-GATE-TEST\nstatus: pending\nupdated: "{fut}"\n---\nplanted\n')
        try:
            enqueue('ZZ-FUTURE-GATE-TEST', 'pending: planted future stamp', 'ravi', [scratch])
            print(f'FAIL planted future-stamped job file (updated {fut}) was enqueued')
            ok = False
        except ValueError as ex:
            print(f'planted refused: {ex}')
        real = future_updated_offenders(['jobs/ctx/10618.md'])
        print(f'real row 10618 offenders: {real}')
        ok = ok and real == []
    finally:
        if os.path.exists(scratch):
            os.remove(scratch)
    print('future-gate selftest:', 'PASS' if ok else 'FAIL')
    return ok


def selftest_review_claim_gate():
    """Planted (47437-R): direct enqueue() of a status:done flip under a
    live other review claim is refused (43531 bypass shape); holder flip
    and producer done-unreviewed pass the offender check. Scratch removed,
    nothing queued (refusal happens before queue write; pass cases use the
    offender check only, never enqueue)."""
    now = datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    live = now.strftime('%Y-%m-%d %H:%M')
    scratch = L + 'jobs/ctx/ZZ-REVIEW-CLAIM-TEST.md'
    def row(status, flipper):
        return ('---\nid: ZZ-REVIEW-CLAIM-TEST\nstatus: ' + status +
                '\nreview_claimed_by: "reviews"\nreview_claimed_at: "' + live +
                ' EST"\nreviewed_by: ' + flipper + '\n---\nplanted\n')
    ok = True
    try:
        open(scratch, 'w').write(row('done', 'dashboard'))
        try:
            enqueue('DASH-TEST-1043', 'done: planted bypass', 'ravi', [scratch])
            print('FAIL planted other-claim flip was enqueued'); ok = False
        except ValueError as ex:
            print(f'planted bypass refused at enqueue: {ex}')
        open(scratch, 'w').write(row('done', 'reviews'))
        holder = review_claim_flip_offenders(['jobs/ctx/ZZ-REVIEW-CLAIM-TEST.md'], ('REV-1043-1214',))
        print('holder flip offenders:', holder); ok = ok and holder == []
        open(scratch, 'w').write(row('done-unreviewed', 'dashboard'))
        prod = review_claim_flip_offenders(['jobs/ctx/ZZ-REVIEW-CLAIM-TEST.md'], ('DASH-TEST-1043',))
        print('producer done-unreviewed offenders:', prod); ok = ok and prod == []
    finally:
        if os.path.exists(scratch): os.remove(scratch)
    print('review-claim-gate selftest:', 'PASS' if ok else 'FAIL')
    return ok


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest-review-claim-gate':
        sys.exit(0 if selftest_review_claim_gate() else 1)
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest-seal-dedupe':
        sys.exit(0 if selftest_seal_dedupe() else 1)
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest-future-gate':
        sys.exit(0 if selftest_future_gate() else 1)
    print(f'gitq depth {depth()}')
