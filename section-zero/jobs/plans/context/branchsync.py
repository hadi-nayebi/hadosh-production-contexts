#!/usr/bin/env python3
"""branchsync.py — merge-before-push + pull-down for muse/sz-jobs (SYNC-0231, 2026-12-12 02:35 EST).

Why (DIAGNOSIS-0226): pusher.py uploaded whole LOCAL files for every queued path. Nothing pulled
branch changes down, so local B041–B048 never had Noema's ## GAPCLOSE / ## TX sections and every
Ravi batch touching them erased her work (e.g. 0fe079ad deleted the B044 TX block). 2,136 job
files differed between branch and local.

Rule now, every pusher cycle, before plan_batch:
  base[path] = blob sha we last pushed or pulled (hidden_files/gitq/base.json).
  remote == local                      -> in sync, base = it.
  remote == base, local changed        -> ours is newer: push as before (only if queued).
  remote changed, local == base        -> PULL: write remote into local (job files: jobguard,
                                          newest full `updated` wins, body never stripped).
  both changed                         -> 3-way merge (git merge-file, base = last known).
                                          clean -> write merged locally + push it.
                                          conflict -> hidden_files/gitq/CONFLICTS.jsonl, file skipped
                                          (neither pushed nor overwritten).
                                          job files: jobguard newest-wins instead of a text merge.
  remote-only (no local file)          -> PULL (create local).
Bootstrap (no base yet): remote blob already in our cache = ours (base = remote); otherwise foreign
with unknown base -> job files jobguard; beat files context/B*.md 2-way line union (never drops a
line); anything else -> conflict log, skipped.
Remote contents come from ONE codeload tarball per head (public repo, 0 API calls); blobs whose
sha does not match the read tree fall back to the pusher's cache_get (1 blob GET each).
"""
import os, re, io, json, base64, time, tarfile, hashlib, difflib, subprocess, tempfile, datetime, urllib.request, urllib.error, http.client, fcntl, secrets, contextlib

HERE = os.path.dirname(os.path.realpath(__file__))
L = os.path.realpath(os.path.expanduser('~/workspace/section-zero/polish/plans')) + '/'
PRE = 'section-zero/jobs/plans/'
HID = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/')
CACHE = HID + 'cache/'
BASE = HID + 'base.json'
CONFLICTS = HID + 'CONFLICTS.jsonl'
SNAP = HID + 'snapshot_head'
REPO = '/repos/hadi-nayebi/hadosh-production-contexts'
API_BUDGET = 30                 # PUSHER-API-SNAP-1500: blob GETs per cycle (shared 5,000/h pool with Noema)
LAST = {}                       # stats of the last snapshot, logged by pusher
TAR_URL = 'https://codeload.github.com/hadi-nayebi/hadosh-production-contexts/tar.gz/{}'
# A-666: context/units/**/*.pdf is pull-down scope (pusher.in_scope) so a seal
# target in git materializes locally; this cap refuses materializing an absurd
# blob. Keep equal to pusher.UNIT_PDF_PULL_MAX_BYTES (pusher selftest asserts).
UNIT_PDF_PULL_MAX_BYTES = 32_000_000
UNIT_PDF_RE = re.compile(r'^context/units/.+\.pdf$', re.I)


def _unit_pdf_oversize(rel, data):
    return bool(UNIT_PDF_RE.match(rel)) and len(data) > UNIT_PDF_PULL_MAX_BYTES


def blob_sha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def now():
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S EST')


def cache_has(s): return bool(s) and os.path.exists(CACHE + s)


def cache_put(d):
    os.makedirs(CACHE, exist_ok=True); s = blob_sha(d)
    if not os.path.exists(CACHE + s): open(CACHE + s, 'wb').write(d)
    return s


def load_base():
    try: return json.load(open(BASE))
    except Exception: return None


@contextlib.contextmanager
def _file_lock(path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path + '.lock', 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(lf, fcntl.LOCK_UN)


def atomic_write_json(path, obj, indent=None):
    """ENG-PUSHER-RACE-1955: unique tmp per writer. The shared
    '<path>.tmp' let two concurrent pusher cycles replace each other's
    tmp (19:41 base.json.tmp -> base.json FileNotFoundError)."""
    d = os.path.dirname(path) or '.'
    os.makedirs(d, exist_ok=True)
    tmp = f'{path}.tmp-{os.getpid()}-{secrets.token_hex(6)}'
    try:
        with open(tmp, 'w') as f:
            json.dump(obj, f, indent=indent); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        try: os.remove(tmp)
        except OSError: pass


def _save_base_locked(b):
    atomic_write_json(BASE, b)


def save_base(b):
    with _file_lock(BASE):
        _save_base_locked(b)


def bootstrap(rem):
    """First run: base from what we can prove (equal, or remote blob is one we pushed/read)."""
    b = {}
    for rp, rs in rem.items():
        p = L + rp[len(PRE):]
        if os.path.isfile(p) and blob_sha(open(p, 'rb').read()) == rs: b[rp] = rs
        elif cache_has(rs): b[rp] = rs
    save_base(b); return b


def _download(url, attempts=4, seed=b''):
    """Chunked download with resume+backoff (PUSHER-INCOMPLETEREAD-0405, row 38284).

    The old single urlopen().read() of the whole codeload tarball raised
    http.client.IncompleteRead most cycles (gitq LOG 2026-12-14 02:19-04:53),
    so pull-down fell back to <=20 blob GETs and local stayed stale. Now:
    read in chunks; on IncompleteRead keep the partial bytes and retry with
    a Range header (206 = append the rest; a 200 means Range was ignored,
    restart from zero); transport errors retry with 2/4/8s backoff.

    ESC-BRANCHSYNC-EOF-0744 (row 46655): EOFError recurred 07:01-07:27 despite
    rows 38284/41251. Two holes: (1) a silently truncated body (read returns
    b'' early, no IncompleteRead) was returned as success, so snapshot()'s
    tar parse raised EOFError and restarted the WHOLE download from zero,
    discarding the partial bytes every attempt; (2) EOFError raised by
    r.read() itself was not caught here, same whole-restart. Now: a body
    shorter than its Content-Length/Content-Range total is treated as
    truncated and Range-resumed from the bytes kept; EOFError is caught and
    resumed the same way.

    GATE-PUSHER-EOF-1045 (row 48813): EOFError recurred 09:36-10:39 despite
    46655. Two poison paths: (1) snapshot() seeded the next attempt with the
    truncated/corrupt tar bytes and Range-resumed them against a NEWLY
    GENERATED codeload tarball -- a splice of two representations EOFs on
    every attempt, so all retries were poisoned by the seed; (2) this resume
    never validated that the 206 actually continues the kept bytes (no
    If-Range/ETag, no Content-Range start check), so a mismatched tail was
    appended silently. Now: resume sends If-Range with the first ETag, a 206
    whose Content-Range start != bytes kept (or whose ETag changed) discards
    the seed and restarts fresh, and snapshot() never seeds across attempts."""
    data = bytearray(seed); last = None; etag = None
    for attempt in range(attempts):
        headers = {'Range': 'bytes=%d-' % len(data)} if data else {}
        if data and etag: headers['If-Range'] = etag
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                hdrs = getattr(r, 'headers', None)
                r_etag = hdrs.get('ETag') if hdrs else None
                if data and getattr(r, 'status', 200) == 206:
                    cr0 = hdrs.get('Content-Range') if hdrs else None
                    m0 = re.match(r'bytes (\d+)-', cr0 or '')
                    if (m0 and int(m0.group(1)) != len(data)) or (etag and r_etag and r_etag != etag):
                        data = bytearray(); etag = None
                        raise EOFError('range continuation mismatch (Content-Range %r, etag %r); seed discarded' % (cr0, r_etag))
                if data and getattr(r, 'status', 200) != 206:
                    data = bytearray()          # Range ignored: full body follows
                if r_etag: etag = r_etag
                expected = None
                cr = hdrs.get('Content-Range') if hdrs else None
                cl = hdrs.get('Content-Length') if hdrs else None
                if cr and cr.rsplit('/', 1)[-1].isdigit():
                    expected = int(cr.rsplit('/', 1)[-1])
                elif cl and str(cl).isdigit():
                    expected = len(data) + int(cl)
                while True:
                    chunk = r.read(262144)
                    if not chunk: break
                    data += chunk
            if expected is not None and len(data) < expected:
                last = EOFError('truncated download: %d of %d bytes' % (len(data), expected))
            else:
                return bytes(data)
        except http.client.IncompleteRead as ex:
            if ex.partial: data += ex.partial  # bytes from THIS response, in order
            last = ex
        except urllib.error.HTTPError as ex:
            if ex.code == 416 and data:
                data = bytearray(); etag = None  # seed at/past EOF: restart fresh
            last = ex
        except (EOFError, urllib.error.URLError, ConnectionError, TimeoutError, OSError) as ex:
            last = ex                           # keep bytes read so far; Range-resume
        if attempt + 1 < attempts: time.sleep(min(2 * 2 ** attempt, 15))
    raise last


class SnapBehind(Exception):
    """Pull-down incomplete this cycle (budget, missing or mismatched blob): the pusher refuses the cycle."""


class _ApiDown(Exception): pass


def read_tree(api, root_tree):
    """PUSHER-API-SNAP-1500: path->blob sha under PRE from the REST tree API. A truncated recursive
    tree is walked: descend to the PRE subtree, then recurse per directory until each part fits."""
    code, t = api('GET', REPO + '/git/trees/' + root_tree + '?recursive=1')
    if code != 200: raise SnapBehind(f'tree read failed ({code})')
    if not t.get('truncated'):
        return {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob' and e['path'].startswith(PRE)}
    sha, prefix = root_tree, ''
    for comp in PRE.strip('/').split('/'):
        code, t = api('GET', REPO + '/git/trees/' + sha)
        if code != 200: raise SnapBehind(f'tree walk failed at {prefix or "/"} ({code})')
        ent = next((e for e in t['tree'] if e['path'] == comp and e['type'] == 'tree'), None)
        if ent is None: raise SnapBehind(f'tree walk: {prefix}{comp} missing')
        sha, prefix = ent['sha'], prefix + comp + '/'
    return _walk(api, sha, prefix)


def _walk(api, sha, prefix):
    code, t = api('GET', REPO + '/git/trees/' + sha + '?recursive=1')
    if code != 200: raise SnapBehind(f'tree walk failed at {prefix} ({code})')
    if not t.get('truncated'):
        return {prefix + e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob'}
    code, t = api('GET', REPO + '/git/trees/' + sha)
    if code != 200 or t.get('truncated'): raise SnapBehind(f'tree walk: directory {prefix} too large or unreadable ({code})')
    out = {}
    for e in t['tree']:
        if e['type'] == 'blob': out[prefix + e['path']] = e['sha']
        elif e['type'] == 'tree': out.update(_walk(api, e['sha'], prefix + e['path'] + '/'))
    return out


def snapshot_api(head, rem, api, in_scope=lambda rel: True, budget=None, priority=frozenset()):
    """PUSHER-API-SNAP-1500 (2026-12-15): the codeload tarball (~96 MB) arrived truncated every cycle
    from 14:22 (91.0/96.3 MB), so every cycle was refused and the queue stalled. Now only the blobs
    the reconcile can need are read: remote blob not cached AND local file missing or different.
    A local file equal to its remote blob seeds the cache for free. Each blob is checked against its
    sha; a missing or mismatched blob refuses the cycle. More needed than the budget no longer
    refuses (A-628, 2026-12-17 23:43/23:55: 47 then 32 blobs needed, whole cycle refused, queue
    23->44, 0 landed): one budget-sized chunk is fetched and cached, LAST['behind_paths'] names
    the rels still unpulled, and the pusher lands everything else this cycle, holding only entries
    that touch a behind path. The next cycle fetches the next chunk; nothing is dropped.
    priority rels (queued files) are fetched in the first chunk. Returns blobs fetched."""
    budget = API_BUDGET if budget is None else budget
    LAST.clear(); LAST.update(mode='api', need=0, fetched=0, seeded=0, calls=0, behind=0,
                              behind_paths=[], behind_shas=set())
    try:
        if open(SNAP).read().strip() == head: LAST['mode'] = 'api-cached'; return 0
    except Exception: pass
    need = {}                                   # blob sha -> [rels needing it]
    for rp, rs in rem.items():
        if cache_has(rs): continue
        rel = rp[len(PRE):]
        if not in_scope(rel): continue
        p = L + rel
        if os.path.isfile(p):
            d = open(p, 'rb').read()
            if blob_sha(d) == rs: cache_put(d); LAST['seeded'] += 1; continue
        need.setdefault(rs, []).append(rel)
    # queued paths first, then sha order (deterministic chunks across cycles)
    need = sorted(need.items(), key=lambda kv: (0 if any(r in priority for r in kv[1]) else 1, kv[0]))
    LAST['need'] = len(need)
    # A-335 (2026-12-17): the >=50 fetch_gate pre-refusal (n-2121) deadlocked the
    # pusher — refusing before any fetch let the remote gap grow 147->318 blobs
    # while queue 381->616, 0 landing, because the gap could never shrink below
    # the limit without fetching. The budget chunking below is the real guard:
    # fetch budget/cycle, cache persists, refuse the cycle, next cycle continues.
    # PUSHFIX-1429: budget caps REST blob GETs (shared pool). An api serving blobs from
    # local git objects (hybrid transport, anonymous fetch) costs 0 pool per read, so its
    # reads are uncapped; only its REST fallbacks count against the budget. Capping local
    # reads at 30/cycle made the gap unclosable whenever it exceeded ~30 + one minute of
    # Noema pushes: 208->110 needed over 4 refused cycles, queue 154, 0 landed.
    free_local = bool(getattr(api, 'local_blob_free', False))
    LAST['free_local'] = free_local
    # A-628: budget = REST blob GETs this cycle (API_BUDGET source above: shared
    # 5,000/h pool; 30/cycle at the 60 s floor = <=1,800/h, inside Ravi's 40% share).
    # Count this call's REST fallbacks as a delta (the api object may outlive a cycle),
    # and stop BEFORE spending past the budget: the old check raised after the
    # (budget+1)th fetch and threw that blob away uncached every cycle.
    rest0 = getattr(api, 'rest_blob_gets', 0)
    has_local = getattr(api, 'has', None)
    for s, rels in need:
        if free_local:
            local = bool(has_local(s)) if callable(has_local) else None
            if local is not True and getattr(api, 'rest_blob_gets', 0) - rest0 >= budget:
                break                           # chunk done; rest next cycle
        elif LAST['fetched'] >= budget:
            break
        code, b = api('GET', REPO + '/git/blobs/' + s); LAST['calls'] += 1
        if code >= 500: raise _ApiDown(f'blob GET {code}')
        if code != 200 or not isinstance(b, dict) or 'content' not in b:
            raise SnapBehind(f'remote blob {s[:10]} unreadable ({code}); cycle refused')
        d = base64.b64decode(b['content'])
        # A-973 (Noema n-2944): assert byte length == blob size (byteSize) as
        # well as sha, so a truncated >512k fetch refuses the cycle by name
        # instead of materializing a cut checker input (false REJECTED).
        if isinstance(b.get('size'), int) and len(d) != b['size']:
            raise SnapBehind(f'remote blob {s[:10]} truncated: {len(d)} of {b["size"]} bytes; cycle refused')
        if blob_sha(d) != s: raise SnapBehind(f'remote blob {s[:10]} content does not match its sha; cycle refused')
        cache_put(d); LAST['fetched'] += 1
    behind = [(s, rels) for s, rels in need if not cache_has(s)]
    LAST['behind'] = len(behind)
    LAST['behind_shas'] = {s for s, _ in behind}
    LAST['behind_paths'] = sorted(r for _, rels in behind for r in rels)
    if not behind:
        open(SNAP, 'w').write(head)            # head fully pulled; partial never stamps SNAP
    return LAST['fetched']


def snapshot(head, rem, api=None, in_scope=lambda rel: True, priority=frozenset()):
    """api given: REST blob path (snapshot_api). Tarball only as fallback (no api, or GitHub 5xx)."""
    if api is not None:
        try: return snapshot_api(head, rem, api, in_scope, priority=priority)
        except _ApiDown: LAST['mode'] = 'tarball-fallback'
    return snapshot_tar(head, rem)


def snapshot_tar(head, rem):
    """ONE tarball of `head` -> every matching blob into the cache. Returns blobs added."""
    try:
        if open(SNAP).read().strip() == head: return 0
    except Exception: pass
    want = {rs for rs in rem.values() if not cache_has(rs)}
    if not want: open(SNAP, 'w').write(head); return 0
    n = 0; last = None
    for attempt in range(3):                    # GATE-PUSHER-EOF-1045: fresh download per attempt,
        try:                                    # never seed truncated bytes into a new tarball
            data = _download(TAR_URL.format(head))
        except Exception as ex:                 # ESC-BRANCHSYNC-0550: _download raising
            last = ex                           # IncompleteRead escaped this loop, so one
            if attempt + 1 < 3: time.sleep(2 * 2 ** attempt)  # bad download = snap fail that cycle
            continue
        try:
            with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tf:
                for m in tf:
                    if not m.isfile(): continue
                    parts = m.name.split('/', 1)
                    if len(parts) < 2 or not parts[1].startswith(PRE): continue
                    d = tf.extractfile(m).read(); s = blob_sha(d)
                    if s in want and not cache_has(s): cache_put(d); n += 1
            break
        except (tarfile.TarError, EOFError, OSError) as ex:
            last = ex                           # bytes are truncated/corrupt: discard, fresh retry
            if attempt + 1 < 3: time.sleep(2 * 2 ** attempt)
    else:
        raise last
    open(SNAP, 'w').write(head)
    return n


def conflict(rel, why, **kw):
    with open(CONFLICTS, 'a') as f:
        f.write(json.dumps(dict(at=now(), path=rel, why=why, **kw)) + '\n')


def union2(remote, local):
    """2-way line union: remote order, local-only lines inserted where they sit; nothing dropped."""
    r, l = remote.splitlines(True), local.splitlines(True)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, r, l, autojunk=False).get_opcodes():
        if op == 'equal': out += r[i1:i2]
        else: out += r[i1:i2] + l[j1:j2]
    return ''.join(out)


def merge3(local, base, remote):
    with tempfile.TemporaryDirectory() as d:
        fs = []
        for n, v in (('l', local), ('b', base), ('r', remote)):
            fp = os.path.join(d, n); open(fp, 'wb').write(v); fs.append(fp)
        p = subprocess.run(['git', 'merge-file', '-p', '-L', 'ravi', '-L', 'base', '-L', 'branch'] + fs, capture_output=True)
    return p.stdout, p.returncode   # rc 0 clean, >0 = number of conflicts, <0 error


def _retired(rel):
    """BEAT-IDS-2308 (Hadi 23:08): context/B094j.md|json etc. were renamed to point ids (B094.10.md); the
    old remote copy must not be pulled back as a local file (would double-count the beat)."""
    import re as _re, sys as _sys
    m = _re.match(r'^context/(B\d{3}[a-z])\.(md|json)$', rel)
    if not m: return False
    _sys.path.insert(0, HERE)
    try:
        import beatids
        return beatids.is_old_alias(m.group(1))
    except ImportError:
        return False


# Hadi 2026-12-16 03:57 / Context 0320 F1: at 03:21:51 a 3-way conflict on a job
# instance .md fell to the "md append log" --union merge, which interleaved two
# YAML front matters and reverted a lane's live claim to CLAIMABLE mid-run.
# Job instances are state records, never append logs: resolve by lifecycle.
_LC_RANK = {'TYPE': 0, 'PLANNED': 1, 'PENDING': 2, 'HELD': 2, 'FROZEN': 2, 'CLAIMABLE': 3,
            'CLAIMED': 4, 'RUNNING': 5, 'KILLED': 5, 'SUBMITTED': 6, 'SEALED': 7, 'IN REVIEW': 8,
            'IN_REVIEW': 8,   # BACKLOG-W13: canonical spelling (jobs.py/batch_gate); rank = IN REVIEW
            'DONE': 9, 'REJECTED': 9, 'ESCALATED': 9, 'CONDENSED': 10, 'INVALIDATED': 10, 'CANCELLED': 10}
_LIVE = {'CLAIMED', 'RUNNING', 'SUBMITTED'}
_INST_RX = re.compile(r'^job_instances/[^/]+\.md$')

def _lifecycle(data):
    m = re.match(rb'^---\n(.*?)\n---\n', data, re.S)
    if not m: return None
    # BACKLOG-W13: [A-Z ]+ never matched IN_REVIEW (underscore) -> None ->
    # false 'instance corrupt side' conflicts (PDF-ASSEMBLE-U12-ravi-REG6
    # local IN_REVIEW vs remote DONE, 2026-12-17 17:06). Underscore in class.
    lm = re.findall(rb'^lifecycle:\s*["\']?([A-Z_ ]+?)["\']?\s*$', m.group(1), re.M)
    return lm[0].decode() if len(lm) == 1 else None   # 0 or 2+ lifecycle lines = corrupt, decide nothing

def instance_resolve(local, base, remote):
    """('local'|'remote'|'merged', bytes) or None (skip, both kept untouched).
    Never unions. A live local claim (CLAIMED/RUNNING/SUBMITTED) is never
    replaced by a remote state that is not further along the lifecycle."""
    ll, rl = _lifecycle(local), _lifecycle(remote)
    if ll is None or rl is None: return None
    lr, rr = _LC_RANK.get(ll, -1), _LC_RANK.get(rl, -1)
    if lr > rr: return ('local', local)
    if rr > lr: return ('remote', remote)
    if base is not None:
        out, rc = merge3(local, base, remote)
        if rc == 0 and _lifecycle(out) == ll: return ('merged', out)
    if ll in _LIVE: return ('local', local)   # same stage, live claim here: the running lane's file wins
    # MAIN-1958c: both sides reached the SAME terminal state independently (60 pool PROD
    # files reviewed DONE by Production-agent AND noema-queue; 3 KILLED by both kill sweeps).
    # Same outcome -> the landed (remote) record stands; the local duplicate is archived by
    # the caller, never pushed over it. Different verdicts stay a skip with a named reason.
    if ll in _TERMINAL and _verdict(local) == _verdict(remote):
        return ('remote', remote)
    return None

_TERMINAL = {'DONE', 'REJECTED', 'KILLED', 'ESCALATED', 'CONDENSED', 'INVALIDATED', 'CANCELLED'}

def _verdict(data):
    m = re.search(rb'^review:\s*\n(?:\s+.*\n)*?\s+verdict:\s*["\']?([A-Za-z]+)', data, re.M)
    return m.group(1).decode().lower() if m else None

def instance_conflict_why(local, base, remote):
    """MAIN-1958c: named reason for a skipped instance (was logged as '?')."""
    ll, rl = _lifecycle(local), _lifecycle(remote)
    if ll is None or rl is None:
        return f'instance corrupt side (lifecycle local {ll} remote {rl})'
    if ll in _TERMINAL:
        return f'instance both {ll}, verdicts differ (local {_verdict(local)} remote {_verdict(remote)})'
    return f'instance same stage {ll}, fields conflict' + ('' if base is not None else ', base unknown')

def archive_local(rel, data):
    d = os.path.join(os.path.dirname(CONFLICTS), 'superseded')
    os.makedirs(d, exist_ok=True)
    import hashlib
    fn = os.path.join(d, rel.replace('/', '__') + '.' + hashlib.sha1(data).hexdigest()[:8])
    open(fn, 'wb').write(data); return fn

def selftest_instances():
    def inst(lc, by='', extra=''):
        return (f"---\ninstance_id: X\nlifecycle: {lc}\nclaimed_by: '{by}'\n{extra}---\n# body\n").encode()
    ok = 0
    base = inst('CLAIMABLE')
    # 1. Context 0320 replay: local claimed by a lane, remote edited (other fields) still CLAIMABLE -> local kept
    loc = inst('CLAIMED', 'Context-0320'); rem = inst('CLAIMABLE', '', 'priority: 5\n')
    r = instance_resolve(loc, base, rem); assert r and r[0] == 'local' and b'Context-0320' in r[1], r; ok += 1
    assert b'lifecycle: CLAIMABLE' not in r[1]; ok += 1
    # 2. remote further along (reviewed DONE) beats local SUBMITTED
    r = instance_resolve(inst('SUBMITTED', 'w'), base, inst('DONE', 'w')); assert r[0] == 'remote'; ok += 1
    # 3. RUNNING local vs remote CLAIMED by same -> local
    r = instance_resolve(inst('RUNNING', 'w'), inst('CLAIMED', 'w'), inst('CLAIMED', 'w', 'note: x\n')); assert r[0] == 'local'; ok += 1
    # 4. same stage, not live, conflicting -> skip (None), never union
    r = instance_resolve(inst('CLAIMABLE', '', 'priority: 1\n'), inst('CLAIMABLE', '', 'priority: 3\n'), inst('CLAIMABLE', '', 'priority: 2\n'))
    assert r is None; ok += 1
    # 5. corrupt (two lifecycle lines, what --union produced) -> skip
    bad = b"---\nlifecycle: CLAIMED\nlifecycle: CLAIMABLE\n---\n"
    assert instance_resolve(bad, base, inst('CLAIMABLE')) is None; ok += 1
    # 7. MAIN-1958c replay: both reviewed DONE yes (Production-agent vs noema-queue) -> remote kept
    def done(by, v='yes'):
        return inst('DONE', 'w', f"review:\n  by: {by}\n  verdict: '{v}'\n  evidence: e {by}\n")
    r = instance_resolve(done('Production-agent'), inst('SUBMITTED', 'w'), done('noema-queueR262'))
    assert r and r[0] == 'remote' and b'noema-queueR262' in r[1], r; ok += 1
    # 8. both DONE, verdicts differ -> skip, named reason
    L8, R8 = done('Production-agent', 'yes'), done('noema-q', 'no')
    assert instance_resolve(L8, inst('SUBMITTED', 'w'), R8) is None; ok += 1
    assert 'verdicts differ' in instance_conflict_why(L8, None, R8); ok += 1
    # 9. both KILLED by the two kill sweeps -> remote kept
    r = instance_resolve(inst('KILLED', 'a', 'note: ravi sweep\n'), inst('CLAIMED', 'a'), inst('KILLED', 'a', 'note: noema sweep\n'))
    assert r and r[0] == 'remote'; ok += 1
    # 10. same non-terminal stage still skips, reason named (never '?')
    assert 'same stage CLAIMABLE' in instance_conflict_why(inst('CLAIMABLE', '', 'priority: 1\n'), None, inst('CLAIMABLE', '', 'priority: 2\n')); ok += 1
    # 11. BACKLOG-W13 IN_REVIEW: parses (underscore), ranks after
    # SUBMITTED/SEALED and before DONE; corrupt spellings still None.
    assert _lifecycle(inst('IN_REVIEW')) == 'IN_REVIEW'; ok += 1
    assert _LC_RANK['SUBMITTED'] < _LC_RANK['IN_REVIEW'] < _LC_RANK['DONE']; ok += 1
    r = instance_resolve(inst('IN_REVIEW', 'w'), inst('SUBMITTED', 'w'), inst('SUBMITTED', 'w', 'note: x\n'))
    assert r and r[0] == 'local'; ok += 1
    r = instance_resolve(inst('SUBMITTED', 'w'), inst('SUBMITTED', 'w'), inst('IN_REVIEW', 'w'))
    assert r and r[0] == 'remote'; ok += 1
    # live replay: local IN_REVIEW vs remote DONE -> remote (was 'corrupt side')
    r = instance_resolve(inst('IN_REVIEW', 'w'), inst('SUBMITTED', 'w'), inst('DONE', 'w'))
    assert r and r[0] == 'remote'; ok += 1
    assert 'corrupt' not in instance_conflict_why(inst('IN_REVIEW'), None, inst('DONE')); ok += 1
    assert _lifecycle(b"---\nlifecycle: IN_REVIEW2\n---\n") is None; ok += 1
    assert _lifecycle(b"---\nlifecycle: ???\n---\n") is None; ok += 1
    assert instance_resolve(b"---\nlifecycle: IN_REVIEW\nlifecycle: DONE\n---\n", base, inst('DONE')) is None; ok += 1
    # 6. path guard matches instances only
    assert _INST_RX.match('job_instances/A-ravi-R1.md') and not _INST_RX.match('job_instances/A/pages.md'); ok += 1
    print(f"branchsync instance selftest PASS {ok}/{ok}")


def reconcile(rem, queued, get_blob, in_scope=lambda rel: True, deletes=frozenset()):
    """Returns dict(pulled, merged, local_wins, conflicts, skip=set(rels), push=set(rels), base=dict).
    deletes: rels with a queued deletion -- a locally-missing one is NOT pulled
    back down (that resurrection is what made queued deletions unlandable);
    plan_batch turns it into a sha:null tree entry instead."""
    import sys; sys.path.insert(0, HERE); import jobguard
    base = load_base()
    if base is None: base = bootstrap(rem)
    res = dict(pulled=0, created=0, merged=0, local_wins=0, conflicts=0, skip=set(), push=set(), kept=0,
               why={})   # CONFLICT-ALERT-0400: reason per skipped path, fed to note_streaks by the pusher
    for rp, rs in rem.items():
        rel = rp[len(PRE):]
        if not in_scope(rel): continue
        p = L + rel
        b = base.get(rp)
        if not os.path.isfile(p):
            if rel in deletes: continue   # queued deletion: never resurrect it locally
            if _retired(rel): res['kept'] += 0; continue        # BEAT-IDS-2308: renamed letter-alias beat file, never resurrect
            d = get_blob(rs)
            if d is None: continue
            if _unit_pdf_oversize(rel, d):   # A-666 size guard: named skip, never materialize
                conflict(rel, f'unit PDF {len(d)}B over pull cap {UNIT_PDF_PULL_MAX_BYTES}B -> skipped (A-666)',
                         remote=rs)
                res['conflicts'] += 1; res['skip'].add(rel)
                res['why'][rel] = f'unit PDF over pull cap {len(d)}B (A-666)'; continue
            os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d)
            base[rp] = rs; res['created'] += 1; continue
        local = open(p, 'rb').read(); ls = blob_sha(local)
        if ls == rs: base[rp] = rs; continue
        remote_changed = (rs != b)
        local_changed = (b is None) or (ls != b)
        if not remote_changed:                                  # remote is ours; local edited since
            if rel.startswith('jobs/ctx/') and rel not in queued:
                rd = get_blob(rs)
                if rd is not None:
                    lt, rt = local.decode(errors='replace'), rd.decode(errors='replace')
                    if jobguard.incoming_wins(rt, lt): res['push'].add(rel); res['local_wins'] += 1
                    elif jobguard.incoming_wins(lt, rt): open(p, 'wb').write(rd); res['pulled'] += 1
                    elif jobguard.has_objective(lt) or not jobguard.has_objective(rt):
                        res['push'].add(rel); res['local_wins'] += 1   # remote is our own older blob, same stamp: local is newer
            continue                                            # queued: normal push path
        theirs = get_blob(rs)
        if theirs is None:
            if rel in queued: res['skip'].add(rel); res['why'][rel] = f'remote blob unreadable (remote {rs[:8]})'; conflict(rel, 'remote blob unreadable', remote=rs)
            continue
        is_job = rel.startswith('jobs/ctx/')
        if not local_changed:                                   # PULL
            if is_job:   # STAMP-LOSS-ROOT: local == base, so remote is a descendant; merge, never keep-and-push over it
                out = jobguard.merge_row(local.decode(errors='replace'), theirs.decode(errors='replace'), local.decode(errors='replace')).encode()
                open(p, 'wb').write(out); base[rp] = rs
                if out != theirs: res['push'].add(rel)
                res['pulled'] += 1; continue
            if _unit_pdf_oversize(rel, theirs):   # A-666 size guard on overwrite-pull too
                conflict(rel, f'unit PDF {len(theirs)}B over pull cap {UNIT_PDF_PULL_MAX_BYTES}B -> skipped (A-666)',
                         base=b, local=ls, remote=rs)
                res['conflicts'] += 1; res['skip'].add(rel)
                res['why'][rel] = f'unit PDF over pull cap {len(theirs)}B (A-666)'; continue
            open(p, 'wb').write(theirs); base[rp] = rs; res['pulled'] += 1; continue
        # both changed (or base unknown)
        if is_job:   # STAMP-LOSS-ROOT: field-wise merge, both sides' body lines kept
            bd = get_blob(b) if b else None
            out = jobguard.merge_row(local.decode(errors='replace'), theirs.decode(errors='replace'),
                                     bd.decode(errors='replace') if bd is not None else None).encode()
            open(p, 'wb').write(out); base[rp] = rs
            if out == theirs: res['pulled'] += 1
            else: res['merged'] += 1; res['push'].add(rel)
            continue
        if rel == 'hq/HQ.json':
            # PUSHER-STAMP-ISOLATE-0426: append-only log, both leads append at
            # the tail, so merge3 collides every cycle and (base unknown) the
            # old path skipped it outright, holding every queued HQ job. Route
            # to id-union FIRST, before merge3 and regardless of base; union
            # output is JSON-validated inside hq_union, None -> skip + alert.
            hu = hq_union(theirs, local)
            if hu is not None:
                if hu != local: open(p, 'wb').write(hu)
                base[rp] = rs; res['merged'] += 1; res['push'].add(rel); continue
            conflict(rel, 'HQ id-union failed (unparseable side or tail shape) -> skipped', base=b, local=ls, remote=rs)
            res['conflicts'] += 1; res['skip'].add(rel); res['why'][rel] = 'HQ id-union failed'
            continue
        if rel in SHARED_JSONL:                                  # MAIN-1858x: append ledger, line-union both sides
            ju = jsonl_union(theirs, local)
            if ju is not None:
                if ju != local: open(p, 'wb').write(ju)
                base[rp] = rs; res['merged'] += 1
                if ju != theirs: res['push'].add(rel)
                continue
            conflict(rel, 'jsonl union refused (unparseable line)', base=b, local=ls, remote=rs)
            res['conflicts'] += 1; res['skip'].add(rel); res['why'][rel] = 'jsonl union refused'; continue
        bd = get_blob(b) if b else None
        if _INST_RX.match(rel):                                 # job instance: lifecycle-aware, never union
            r = instance_resolve(local, bd, theirs)
            if r is None:
                w = instance_conflict_why(local, bd, theirs)
                conflict(rel, w + ' -> skipped (no union)', base=b, local=ls, remote=rs)
                res['conflicts'] += 1; res['skip'].add(rel); res['why'][rel] = w; continue
            how, out = r
            if how == 'remote':
                if _lifecycle(local) == _lifecycle(out) and local != out:   # MAIN-1958c same-terminal duplicate
                    conflict(rel, f'instance both {_lifecycle(out)} same verdict -> remote kept, local archived {archive_local(rel, local)}', base=b, local=ls, remote=rs)
                open(p, 'wb').write(out); base[rp] = rs; res['pulled'] += 1; continue
            if out != local: open(p, 'wb').write(out)
            base[rp] = rs; res['merged' if how == 'merged' else 'local_wins'] += 1; res['push'].add(rel); continue
        if bd is not None:
            out, rc = merge3(local, bd, theirs)
            if rc == 0:
                open(p, 'wb').write(out); res['merged'] += 1; res['push'].add(rel); continue
            if rel == 'hq/HQ.json':                             # CONFLICT-ALERT-0400: append-only message log
                hu = hq_union(theirs, local)                    # (both leads append; 3-way always collides at the tail)
                if hu is not None:
                    conflict(rel, f'3-way conflict ({rc}) -> HQ id-union (remote + local-only messages)', base=b, local=ls, remote=rs)
                    open(p, 'wb').write(hu); res['merged'] += 1; res['push'].add(rel); continue
            conflict(rel, f'3-way conflict ({rc})' + (' -> union (md append log, nothing dropped)' if rel.endswith('.md') else ' -> skipped'), base=b, local=ls, remote=rs)
            res['conflicts'] += 1
            if rel.endswith('.md'):                             # .md here = append logs: union keeps both sides
                with tempfile.TemporaryDirectory() as d:
                    fs = []
                    for n_, v in (('l', local), ('b', bd), ('r', theirs)):
                        fp = os.path.join(d, n_); open(fp, 'wb').write(v); fs.append(fp)
                    out = subprocess.run(['git', 'merge-file', '-p', '--union'] + fs, capture_output=True).stdout
                open(p, 'wb').write(out); res['merged'] += 1; res['push'].add(rel); continue
            res['skip'].add(rel); res['why'][rel] = f'3-way conflict ({rc}) base {b[:8]} local {ls[:8]} remote {rs[:8]}'; continue
        if re.match(r'context/B\d{3}[a-z]?\.md$', rel):          # bootstrap, unknown base
            out = union2(theirs.decode(errors='replace'), local.decode(errors='replace')).encode()
            open(p, 'wb').write(out); res['merged'] += 1; res['push'].add(rel); continue
        conflict(rel, 'both changed, base unknown', local=ls, remote=rs)
        res['conflicts'] += 1; res['skip'].add(rel); res['why'][rel] = f'both changed, base unknown local {ls[:8]} remote {rs[:8]}'
    save_base(base); res['base'] = base
    return res


SHARED_JSONL = {'hq/gap_stamps.jsonl', 'hq/blind_scores.jsonl', 'hq/asks.jsonl'}   # keep equal to pusher.SHARED_JSONL (A-1172)

def jsonl_union(remote, local):
    """MAIN-1858x: remote lines in order, then local-only lines; every line must parse as JSON, else None."""
    rl = [l for l in remote.decode('utf-8', 'replace').splitlines() if l.strip()]
    ll = [l for l in local.decode('utf-8', 'replace').splitlines() if l.strip()]
    try:
        for l in rl + ll: json.loads(l)
    except Exception: return None
    seen = set(rl); out = rl + [l for l in ll if l not in seen]
    return ('\n'.join(out) + '\n').encode()

def hq_union(remote, local):
    """CONFLICT-ALERT-0400: hq/HQ.json is an append-only message list. Result = the remote bytes untouched
    with every local-only message (by id) spliced before the closing tail, one compact line each (the
    hq_append.py shape; never json.dump the whole file). Shared ids keep the remote version. Returns
    None (caller skips + alerts) if either side does not parse or the tail is not the expected shape."""
    try:
        rt, lt = remote.decode(), local.decode()
        rm, lm = json.loads(rt)['messages'], json.loads(lt)['messages']
    except Exception:
        return None
    rid = {m.get('id') for m in rm if isinstance(m, dict)}
    extra = [m for m in lm if isinstance(m, dict) and m.get('id') and m['id'] not in rid]
    m = re.search(r'\n?\s*\]\s*\}\s*$', rt)
    if not m: return None
    if not extra: return remote
    out = rt[:m.start()] + ''.join(',\n' + json.dumps(x, ensure_ascii=False) for x in extra) + rt[m.start():]
    try:
        chk = json.loads(out)['messages']
    except Exception:
        return None
    if chk[:len(rm)] != rm or len(chk) != len(rm) + len(extra): return None
    return out.encode()


STREAK = HID + 'conflict_streak.json'
ALERT = HID + 'CONFLICT_ALERT.md'
ALERT_AFTER = 2      # Ravi-main 2026-12-16 03:49: a path skipped more than 2 consecutive cycles is never silent
ALERT_EVERY = 10     # while it stays skipped, repeat the alert every 10 further cycles (not every cycle)
ALERT_HEAD = ('# CONFLICT_ALERT.md - files the pusher could not land (read by the sprint every run)\n\n'
              'Written by branchsync.note_streaks (CONFLICT-ALERT-0400). A line appears when a path has been skipped\n'
              'on a branch conflict for more than 2 consecutive pusher cycles; CLEARED when it lands or syncs.\n'
              'Fix: decide local vs git vs merge (keep the other lead\'s real changes), land it, then reset\n'
              'its base (branchsync.mark_pushed). Queued jobs on that path are held in the queue meanwhile.\n\n')


def note_streaks(skip, why=None, streak_path=None, alert_path=None, at=None, held=None):
    """CONFLICT-ALERT-0400 (lane_wake.py was skipped 133 cycles over ~4 h with only a CONFLICTS.jsonl
    line). Count consecutive skipped cycles per path; on cycle ALERT_AFTER+1 (and every ALERT_EVERY
    after) append an alert line to CONFLICT_ALERT.md; when a streak ends after alerting, append
    CLEARED. held = {rel: [job ids held in the queue on it]}. Returns the rels alerted this call."""
    streak_path = streak_path or STREAK; alert_path = alert_path or ALERT
    at = at or now(); why = why or {}; held = held or {}
    try: st = json.load(open(streak_path))
    except Exception: st = {}
    lines, alerted = [], []
    for rel in sorted(skip):
        s = st.get(rel) or {'first': at, 'cycles': 0}
        s['cycles'] += 1; s['last'] = at; s['why'] = why.get(rel, s.get('why', '?'))
        n = s['cycles']
        if n > ALERT_AFTER and (n - ALERT_AFTER - 1) % ALERT_EVERY == 0:
            jobs = ', '.join(held.get(rel, [])) or 'none'
            lines.append(f"- {at} | CONFLICT {n} cycles since {s['first']} | {rel} | {s['why']} | queued jobs held: {jobs}\n")
            alerted.append(rel); s['alerted'] = True
        st[rel] = s
    for rel in [r for r in st if r not in skip]:
        if st[rel].get('alerted'):
            lines.append(f"- {at} | CLEARED after {st[rel]['cycles']} cycles | {rel}\n")
        del st[rel]
    if lines:
        new = not os.path.exists(alert_path)
        with open(alert_path, 'a') as f:
            if new: f.write(ALERT_HEAD)
            f.writelines(lines)
    atomic_write_json(streak_path, st, indent=1)
    return alerted


def mark_pushed(items):
    """After a landed commit: base[path] = sha we pushed; a None item is a
    landed deletion, so its base entry goes away with it."""
    with _file_lock(BASE):   # load-modify-save is one critical section
        b = load_base() or {}
        for rp, txt in items.items():
            if txt is None: b.pop(rp, None)
            else: b[rp] = blob_sha(txt.encode() if isinstance(txt, str) else txt)
        _save_base_locked(b)


def selftest_hq_union():
    """Planted (PUSHER-STAMP-ISOLATE-0426): union merges BOTH directions
    (remote-only + local-only ids all present, shared id keeps remote),
    splice output parses as JSON, corrupt side -> None (skip, never write)."""
    def doc(msgs):
        return ('{\n"messages": [\n' + ',\n'.join(json.dumps(m) for m in msgs) + '\n]\n}\n').encode()
    remote = doc([{'id': 'a', 't': 'remote-a'}, {'id': 'fwd-0409', 't': 'theirs'}])
    local = doc([{'id': 'a', 't': 'local-a'}, {'id': 'ctx-0411'}, {'id': 'ctx-0417'}])
    out = hq_union(remote, local)
    ids = [m['id'] for m in json.loads(out)['messages']] if out else []
    ok = (ids == ['a', 'fwd-0409', 'ctx-0411', 'ctx-0417']
          and json.loads(out)['messages'][0]['t'] == 'remote-a'
          and hq_union(b'{broken', local) is None
          and hq_union(remote, b'not json') is None
          and hq_union(remote, remote) == remote)
    print('branchsync hq-union selftest', 'PASS' if ok else f'FAIL ids={ids}')
    return 0 if ok else 1


def selftest_fetch_gate():
    """Plants (A-335): >=50 needed now FETCHES (no pre-refusal deadlock).
    A-628: budget caps REST fetches per cycle, cached blobs persist, and the
    cycle no longer refuses: chunks land over cycles until the gap closes."""
    import uuid
    calls = []
    def fake500(method, path):
        calls.append(path); return 500, {}
    rem = {PRE + f'fetch-gate-plant-{i}.md': f'{i:040d}' for i in range(50)}
    try:
        snapshot_api('fetch-gate-plant-head', rem, fake500); ok1 = False
    except _ApiDown:
        ok1 = len(calls) == 1  # fetch loop entered at >=50 (first GET 500s)
    except SnapBehind:
        ok1 = False  # pre-refusal is the deadlock being removed
    tag = uuid.uuid4().hex
    bodies = {blob_sha(f'fetch-gate-plant-{tag}-{i}'.encode()):
              f'fetch-gate-plant-{tag}-{i}'.encode() for i in range(50)}
    rem50 = {PRE + f'fetch-gate-plant-{tag}-{i}.md': s
             for i, s in enumerate(bodies)}
    calls.clear()
    def fake_ok(method, path):
        calls.append(path)
        return 200, {'content': base64.b64encode(bodies[path.rsplit('/', 1)[1]]).decode()}
    # A-628 plant: 50 needed, budget 2 -> partial chunk, NO refusal, behind named;
    # repeated cycles sync all 50, <=2 REST fetches per cycle, nothing dropped.
    try:
        got = snapshot_api('fetch-gate-plant-head', rem50, fake_ok, budget=2)
        ok2 = (got == 2 and len(calls) == 2 and LAST['behind'] == 48
               and len(LAST['behind_paths']) == 48
               and all(cache_has(c.rsplit('/', 1)[1]) for c in calls))
        cycles = 1
        while LAST['behind'] and cycles < 40:
            before = len(calls)
            snapshot_api('fetch-gate-plant-head', rem50, fake_ok, budget=2)
            ok2 = ok2 and len(calls) - before <= 2
            cycles += 1
        ok2 = (ok2 and LAST['behind'] == 0 and cycles == 25
               and all(cache_has(s) for s in bodies))
    except SnapBehind:
        ok2 = False
    # PUSHFIX-1429 plants: local-object reads are free (50 needed, budget 2, all fetched,
    # no refusal); REST fallbacks still cap (refuse once fallbacks pass the budget).
    tag2 = uuid.uuid4().hex
    bodies2 = {blob_sha(f'pushfix-plant-{tag2}-{i}'.encode()): f'pushfix-plant-{tag2}-{i}'.encode()
               for i in range(50)}
    rem_free = {PRE + f'pushfix-plant-{tag2}-{i}.md': s for i, s in enumerate(bodies2)}
    class FreeApi:
        local_blob_free = True
        def __init__(self, fallback=False): self.rest_blob_gets = 0; self.fallback = fallback; self.n = 0
        def __call__(self, method, path):
            self.n += 1
            if self.fallback: self.rest_blob_gets += 1
            return 200, {'content': base64.b64encode(bodies2[path.rsplit('/', 1)[1]]).decode()}
    fa = FreeApi()
    try:
        got = snapshot_api('pushfix-plant-head-' + tag2, rem_free, fa, budget=2)
        ok3 = got == 50 and fa.n == 50 and fa.rest_blob_gets == 0
    except SnapBehind:
        ok3 = False
    tag3 = uuid.uuid4().hex
    bodies2 = {blob_sha(f'pushfix-plant-{tag3}-{i}'.encode()): f'pushfix-plant-{tag3}-{i}'.encode()
               for i in range(50)}
    rem_fb = {PRE + f'pushfix-plant-{tag3}-{i}.md': s for i, s in enumerate(bodies2)}
    fb = FreeApi(fallback=True)
    try:
        # A-628: REST fallbacks stop AT the budget (old code spent budget+1 and
        # discarded that blob); partial chunk returned, behind named, no refusal.
        got = snapshot_api('pushfix-plant-head-' + tag3, rem_fb, fb, budget=2)
        ok4 = got == 2 and fb.rest_blob_gets == 2 and LAST['behind'] == 48
        snapshot_api('pushfix-plant-head-' + tag3, rem_fb, fb, budget=2)
        ok4 = ok4 and fb.rest_blob_gets == 4 and LAST['behind'] == 46  # delta per cycle
    except SnapBehind:
        ok4 = False
    # A-628 priority plant: a queued path's blob is in the first chunk even when
    # its sha sorts last; non-priority paths wait in behind_paths.
    tag4 = uuid.uuid4().hex
    bodies4 = {blob_sha(f'a628-plant-{tag4}-{i}'.encode()):
               f'a628-plant-{tag4}-{i}'.encode() for i in range(10)}
    rem_pri = {PRE + f'a628-plant-{tag4}-{i}.md': s for i, s in enumerate(bodies4)}
    pri_rel = max(rem_pri, key=lambda rp: rem_pri[rp])[len(PRE):]
    def fake_pri(method, path):
        return 200, {'content': base64.b64encode(bodies4[path.rsplit('/', 1)[1]]).decode()}
    try:
        snapshot_api('a628-plant-head-' + tag4, rem_pri, fake_pri, budget=2,
                     priority=frozenset({pri_rel}))
        ok5 = (cache_has(rem_pri[PRE + pri_rel]) and pri_rel not in LAST['behind_paths']
               and LAST['behind'] == 8)
    except SnapBehind:
        ok5 = False
    # A-973 plant: a >512k blob whose payload arrives cut at 512k (size says
    # 916435) refuses the cycle and is never cached for a checker to read.
    big973 = (b'{"id": "A-851"}\n' * 60000)[:916435]
    sha973 = blob_sha(big973)
    def fake_trunc(method, path):
        return 200, {'sha': sha973, 'size': len(big973), 'encoding': 'base64',
                     'content': base64.b64encode(big973[:512 * 1024]).decode()}
    try:
        snapshot_api('a973-plant-head', {PRE + 'hq/asks.jsonl': sha973}, fake_trunc)
        ok6 = False
    except SnapBehind as ex:
        ok6 = 'truncated' in str(ex) and not cache_has(sha973)
    ok = ok1 and ok2 and ok3 and ok4 and ok5 and ok6
    print('branchsync fetch-gate selftest', 'PASS 6/6' if ok else f'FAIL ok1={ok1} ok2={ok2} ok3={ok3} ok4={ok4} ok5={ok5} ok6={ok6}')
    return 0 if ok else 1



def selftest_atomic_base():
    """Planted ENG-PUSHER-RACE-1955: concurrent save_base/mark_pushed
    from many threads never raises FileNotFoundError (shared .tmp race)
    and base.json always parses; mark_pushed updates are not lost."""
    global BASE, HID
    import threading
    _BASE, _HID = BASE, HID
    tmp = tempfile.mkdtemp(); HID = tmp + '/'; BASE = HID + 'base.json'
    ok, why, errs = True, [], []
    try:
        def saver(n):
            try:
                for i in range(30): save_base({f'k{n}': str(i)})
            except Exception as ex: errs.append(repr(ex))
        def marker(n):
            try:
                for i in range(30):
                    mark_pushed({PRE + f'f{n}.md': f'content {n} {i}'})
            except Exception as ex: errs.append(repr(ex))
        ts = [threading.Thread(target=saver, args=(n,)) for n in range(4)] + \
             [threading.Thread(target=marker, args=(n,)) for n in range(4)]
        [t.start() for t in ts]; [t.join() for t in ts]
        if errs: ok = False; why.append(f'errors {errs[:3]}')
        b = load_base()
        if not isinstance(b, dict): ok = False; why.append('base unparseable')
        # after the savers finish, concurrent markers must all survive
        ts = [threading.Thread(target=marker, args=(n,)) for n in range(4)]
        [t.start() for t in ts]; [t.join() for t in ts]
        b = load_base() or {}
        missing = [n for n in range(4) if PRE + f'f{n}.md' not in b]
        if missing: ok = False; why.append(f'mark_pushed lost updates {missing}')
        leftovers = [f for f in os.listdir(tmp) if '.tmp-' in f]
        if leftovers: ok = False; why.append(f'tmp leftovers {leftovers}')
    finally:
        BASE, HID = _BASE, _HID
        import shutil; shutil.rmtree(tmp, ignore_errors=True)
    print('branchsync atomic-base selftest', 'PASS' if ok else 'FAIL ' + '; '.join(why))
    return 0 if ok else 1

if __name__ == '__main__':
    import sys as _sys
    if '--selftest-atomic-base' in _sys.argv: raise SystemExit(selftest_atomic_base())
    if '--selftest-instances' in _sys.argv: selftest_instances()
    if '--selftest-hq-union' in _sys.argv: raise SystemExit(selftest_hq_union())
    if '--selftest-fetch-gate' in _sys.argv: raise SystemExit(selftest_fetch_gate())

