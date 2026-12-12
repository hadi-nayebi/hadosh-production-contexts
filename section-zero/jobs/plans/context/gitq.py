#!/usr/bin/env python3
"""Shared queue for muse/sz-jobs commits (GITQ-1837, Hadi 18:36: "schedule pushes so you don't hit
the GitHub limits"). Agents NEVER call GitHub to commit: they append an entry here and return.
One serialized pusher (pusher.py) drains the queue.

Queue file: plans/context/gitq/QUEUE.jsonl, one JSON object per line:
  {"ts": epoch, "job_id": "CTX-W-B036", "msg": "...", "author": "ravi", "files": ["context/B036.md", ...]}
files are paths relative to plans/. The pusher reads file CONTENT at push time (latest state wins).
"""
import os, json, time, fcntl, contextlib, hashlib

L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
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


def _key(job_id, msg, files):
    # Idempotency key: same job + same message + same file CONTENTS = same commit.
    # (2026-12-11 22:32 TLDR: TX-B089/B093/B094a/B094c/B092a each landed twice with
    # identical messages ~4 min apart; enqueue had no dedupe, burning GitHub quota.)
    h = hashlib.sha1()
    for r in files:
        h.update(r.encode()); h.update(b'\0')
        try: h.update(open(L + r, 'rb').read())
        except OSError: pass
        h.update(b'\0')
    return hashlib.sha1(f'{job_id}\0{msg}\0{h.hexdigest()}'.encode()).hexdigest()

def enqueue(job_id, msg, author, files):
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
         'files': sorted({rel(f) for f in files})}
    e['key'] = _key(job_id, msg, e['files'])
    recent = QD + 'RECENT.keys'
    with locked():
        seen = set()
        if os.path.exists(recent):
            seen = {l.strip() for l in open(recent) if l.strip()}
        if e['key'] in seen:
            e['deduped'] = True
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
                try: s.update(json.loads(l).get('files', []))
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
