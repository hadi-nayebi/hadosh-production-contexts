#!/usr/bin/env python3
"""The ONE serialized pusher for muse/sz-jobs (GITQ-1837, Hadi 18:36: schedule pushes so the GitHub
limit is never hit). Nobody else commits to this branch: jobcommit.py only enqueues.

  pusher.py --once        one cycle, then exit
  pusher.py --loop [60]   cycle forever every N seconds (run under the supervisor)
  pusher.py --loop adaptive   ADAPT-1905: interval from the rate budget (60-300 s, idle 180 s, pause <300)
  pusher.py --selftest-adaptive   planted test of the interval rule (no GitHub)
  pusher.py --selftest-moved-merge   planted A-27 replay: moved-head merge never unions instances, refuses unparseable front matter (no GitHub)
  pusher.py --status      queue depth, budget, last cycle
  pusher.py --selftest-queue-drop   planted MAIN-0342a/b replay: conflict hold, logged drop, CONFLICT_ALERT (no GitHub)
  pusher.py --selftest-pusher-race  planted ENG-PUSHER-RACE-1955: cycle lock skip, landed!=dropped, drop dedupe, atomic state (no GitHub)
  pusher.py --selftest-verify   planted LANDED-VERIFY-1410: payload-cap stall replay + post-push tree verify -> ALARMS.jsonl (no GitHub)
  pusher.py --selftest-push-retry   planted MAIN-1915p: bounded in-cycle retry on non-FF 422 (no GitHub)
  pusher.py --selftest-seal-atomic   planted A-384 replay: sealed instance lands only in the same commit as its target_files (no GitHub)
  pusher.py --selftest-stamp-regress planted A-383/A-367 replay: review stamp older/different-by vs head never pushes (no GitHub)
  pusher.py --selftest-delete-precedence planted DELETE-PRECEDENCE-1510: newest queued op per path wins, delete vs content both ways (no GitHub)
  pusher.py --selftest-delete-live planted DELETE-LIVE: queued deletion of a CLAIMED/RUNNING/SUBMITTED/IN_REVIEW instance refused at push (no GitHub)
  pusher.py --selftest-noema-pull   planted-fixture test of the Noema row pull (no GitHub)
  pusher.py --selftest-eof-retry    planted A-528 replay: bounded retry on transient URLError/SSL EOF (no GitHub)
  pusher.py --selftest-blob-size    planted A-973 replay: >512k blob whole, truncated refused, small unchanged (no GitHub)
  pusher.py --selftest-drift-scope   planted PLANS-DRIFT-0210: core/ sweeps, unswept tracked folders named each cycle
  pusher.py --selftest-reexec   planted PUSHER-REEXEC-0228: loop re-execs itself between cycles on code mtime change (no GitHub)
  pusher.py --selftest-unit-pdf-pull planted A-666: context/units/**/*.pdf pull-down only, size+sweep guards (no GitHub)
  pusher.py --selftest-admit-after-conflict planted A-1427: conflict-held group never takes first slot, oversize admitted alone (no GitHub)

Each cycle:
  1. GET /rate_limit (free). core.remaining < 800 -> pause until reset. Own spend capped at
     HOUR_CAP=320 calls per rolling hour (state file; FIX-2235, raised 2026-12-13 21:13). On any
     403/429 the cycle stops at once.
  2. Read the branch once: ref + commit + ONE recursive tree  (3 calls) -> remote blob sha per path.
  3. Take every queued entry; ALL jobs land as ONE batch commit per 3-min cycle (FIX-2235),
     attribution in the per-job ledger plans/jobs/ledger/<ts>.json inside that commit. Files
     whose local blob sha == remote are dropped; the rest go into ONE create-tree call with
     inline content on the previous tree, then create-commit.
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
import sys as _s0, os as _o0; _s0.path.insert(0, _o0.path.dirname(_o0.path.realpath(__file__)))
import sys, os, re, json, time, glob, hashlib, difflib, subprocess, tempfile, datetime, base64, shutil, urllib.error, fcntl, secrets, contextlib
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
HOUR_CAP = 320                  # FIX-2235 raised 2026-12-13 21:13 (Ravi): queue 22 while GitHub remaining ~4734/5000; sync pulls + batches shared the 160 cap and starved landings ~15 min. Still under the <=500/h Ravi-side budget.
REGIME_START = 1797047310       # 22:48:30 EST reset: calls before the batch regime do not count against the new cap
FLOOR = 300                     # ADAPT-1905 (Hadi 19:02): pause only under 300 left (was 800)
# ADAPT-1905 (Hadi 19:02: push as close to real time as the budget allows). The loop interval is
# computed every cycle from the free /rate_limit read: projected pusher use until reset stays within
# BUDGET_SHARE of what remains (the rest is left for Noema and readers). Floor/ceiling below.
BUDGET_SHARE = 0.40
INTERVAL_MIN, INTERVAL_MAX, INTERVAL_IDLE, IDLE_TICK = 60, 300, 180, 60
NOEMA_PULL_FLOOR = 1500         # NOEMA-ROW-SYNC-0108: extra row/beat pull-down only above this
NOEMA_PULL_MAX_BLOBS = 40       # cache-miss blob GETs per cycle for that pull (never contents GETs)
MAX_COMMITS = 8                 # FIX-2220: was 40; a 19-commit chain took ~40 s to build while
                                # the other writer moved the head, then merge failed 3x: 76 calls,
                                # 0 landed (22:27). 8 builds in ~16 s; failure waste is capped.
FOLDERS = ['jobs/ctx/', 'context/', 'playbooks/', 'knowledge/', 'hq/', 'plan/', 'condensed/', 'stage_inbox/', 'core/']  # STAGE-INBOX: records sweep up
# PLANS-DRIFT-0210 (2026-12-21 02:10 EST): core/ (CHANGE_STANDARD, checks/, edit_ops/, jobs/) became the
# system's code home on 2026-12-19/20 but was never added here, so drift() never globbed it: structure_gate.py,
# supervision_check.py, review_deadline.py and _flaw_conditions.json sat local-only (some since 12-19) while the log
# said "queue 0", because files outside FOLDERS were not even counted. core/ now sweeps, and OUTSIDE_DRIFT names any
# remote-tracked text file that differs locally in a folder NOT swept, every cycle in the BATCH line, so a new
# code folder can never go silently local-only again (--selftest-drift-scope).
OUTSIDE_IGNORE = ('jobs/', 'job_instances/', '_archive', 'archive/')   # job files: house rule, never swept or flagged
OUTSIDE_DRIFT = []      # rels, refreshed by drift() each cycle
_OUT_SHA = {}           # (rel, mtime, size) -> blob sha cache, keeps the outside scan cheap
EXT = {'.md', '.json', '.csv', '.py', '.txt', '.yaml', '.yml'}
# MAIN-1858x: append-only JSONL ledgers both leads write. '.jsonl' was outside EXT, so
# hq/gap_stamps.jsonl (Noema watchdog stamps) never reached this tree and
# hourly_rates printed side quests UNINSTRUMENTED. Named list, not the extension:
# local-only *.jsonl logs must not sweep. branchsync line-unions these on conflict.
SHARED_JSONL = {'hq/gap_stamps.jsonl', 'hq/blind_scores.jsonl', 'hq/asks.jsonl'}  # A-1172 manifesto04: blind ledger was in git, missing locally
# A-666 (2026-12-18): unit PDFs under context/units/ are pull-down scope, like
# sealed job_instances binaries. A DONE instance whose target_files named a
# context/units/**/*.pdf already in git but missing locally was seal-atomic
# held forever, because EXT excludes .pdf and branchsync never created it.
# Pull-down ONLY: sweepable() refuses them and drift() skips them, so a local
# unit PDF is never swept up by sync (queued entries still land it normally).
# Size guard: branchsync refuses to materialize one over the cap (largest
# real unit PDF 2026-12-19: 20.8 MB; cap leaves headroom, blocks absurd blobs).
# Keep equal to branchsync.UNIT_PDF_PULL_MAX_BYTES (selftest asserts it).
UNIT_PDF_PULL_MAX_BYTES = 32_000_000
UNIT_PDF_RE = re.compile(r'^context/units/.+\.pdf$', re.I)


def unit_pdf_pull_ok(rel, size):
    """A-666 size guard: a context/units PDF may pull down only at/under cap."""
    return not UNIT_PDF_RE.match(rel) or size <= UNIT_PDF_PULL_MAX_BYTES
NY = ZoneInfo('America/New_York')
SWEEP_NAME = ('Muse (Ravi)', 'ravi@muse.section-zero')


class Stop(Exception): pass


def snap_pull(branchsync, head, rem, attempts=2, sleep=time.sleep, api=None, scope=None,
              priority=frozenset()):
    """GATE-PUSHER-EOF-1045 (row 48813): the sync snapshot is the pull-down
    that keeps local from going stale (DIAGNOSIS-0226). The old code caught
    its EOFError, noted 'sync snap fail' and pushed anyway against stale
    local with pulled possibly 0 (10:31 pulled 0, queue 64->74->94, head
    moved, batch non-FF) -- a silent stale push, and Noema judged from
    stale counts (L-768). Now: retry once with backoff; still failing, the
    cycle is REFUSED (Stop -> entries back in queue, loud LOG line, retry
    next cycle) rather than landing a batch built on an unpulled tree."""
    last = None
    for attempt in range(attempts):
        try:
            if api is None: return branchsync.snapshot(head, rem)
            return branchsync.snapshot(head, rem, api=api, in_scope=scope or (lambda r: True),
                                       priority=priority)
        except getattr(branchsync, 'SnapBehind', ()) as ex:   # PUSHER-API-SNAP-1500: incomplete pull = refuse, no retry
            raise Stop(f'sync snap REFUSED ({ex}); entries back in queue -- never push on unpulled tree')
        except (EOFError, OSError) as ex:
            last = ex
            if attempt + 1 < attempts: sleep(2 * 2 ** attempt)
    raise Stop(f'sync snap REFUSED after {attempts} attempts ({type(last).__name__}: {str(last)[:120]}); '
               f'cycle refused, entries back in queue, retry next cycle -- never push on unpulled tree')


def now_ny(): return datetime.datetime.now(NY)
def blob_sha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def load_state():
    try: return json.load(open(STATE))
    except Exception: return {'calls': [], 'last': None}


def atomic_write_json(path, obj):
    """ENG-PUSHER-RACE-1955: unique tmp per writer + os.replace. Shared
    '<path>.tmp' names let concurrent pusher cycles truncate/replace each
    other's tmp (19:41 base.json.tmp FileNotFoundError; state.json and
    remote_map.json had the same shape)."""
    d = os.path.dirname(path) or '.'
    os.makedirs(d, exist_ok=True)
    tmp = f'{path}.tmp-{os.getpid()}-{secrets.token_hex(6)}'
    try:
        with open(tmp, 'w') as f:
            json.dump(obj, f); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        try: os.remove(tmp)
        except OSError: pass


def save_state(s):
    os.makedirs(HID, exist_ok=True)
    s['calls'] = [t for t in s['calls'] if t > time.time() - 3600]
    atomic_write_json(STATE, s)


def adaptive_interval(remaining, reset, now, calls_per_cycle, queue_depth, share=BUDGET_SHARE):
    """ADAPT-1905: seconds until the next cycle, and why. Pure function (selftested).
    remaining < FLOOR -> pause until reset; empty queue -> idle (local queue checked every 60 s);
    else the shortest interval whose projected use until reset fits share * remaining."""
    to_reset = max(0, (reset or 0) - now)
    if remaining is not None and remaining < FLOOR:
        return max(INTERVAL_MIN, to_reset + 5), f'pause: remaining {remaining} < {FLOOR} until reset'
    if queue_depth == 0:
        return INTERVAL_IDLE, f'idle: queue empty (local check every {IDLE_TICK}s)'
    cpc = max(1.0, calls_per_cycle or 10.0)
    budget = share * max(1, remaining or 0)
    need = to_reset * cpc / budget if to_reset else INTERVAL_MIN
    secs = int(min(INTERVAL_MAX, max(INTERVAL_MIN, need)))
    return secs, (f'budget: {cpc:.1f} calls/cycle x {to_reset/60:.0f} min to reset vs {share:.0%} of '
                  f'{remaining} -> {need:.0f}s, clamped {secs}s')


# MAIN-1958c content pace. GitHub REST docs, "About secondary rate limits"
# (docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api, read 2026-12-16):
# "no more than 80 content-generating requests per minute and no more than 500 content-generating
# requests per hour", shared per user - both leads write as the same user. Measured 18:32-19:32 EST:
# this VM made 350 POST/PATCH (pusher 335) in the hour before the 19:32:49 403 while core showed
# 4,195 left. Own share was BUDGET_SHARE (40%, rest left for Noema).
# A-1523/queue-56 (2026-12-19 19:00 manifesto, queue 56): Noema stopped 16:42
# (Hadi: Ravi runs everything), so reserving 60% of the content budget for her
# is stale. Measured 19:20: 234 writes/h total on this VM (stage-writer 115,
# direct landers ~99, pusher only 20) -- the 200 cap then blocked the pusher's
# own 3-write batches and the queue regrew 17->53 while total writes sat at
# 234/500 documented. Content share is now 80% (400/h, 64/min): under the
# documented limits with 20% headroom for direct writers/readers. Revert to
# BUDGET_SHARE if a second lead writes as this user again.
CONTENT_SHARE = 0.80
CONTENT_HOUR_CAP = int(CONTENT_SHARE * 500)    # 400 / rolling hour
CONTENT_MIN_CAP = int(CONTENT_SHARE * 80)      # 64 / rolling minute
CONTENT_METHODS = ('POST', 'PATCH', 'PUT', 'DELETE')

def content_pace(times, now, hour_cap=CONTENT_HOUR_CAP, min_cap=CONTENT_MIN_CAP):
    """Pure (selftested): (ok, why) from epoch times of this VM's content-generating calls."""
    h = sum(1 for t in times if now - 3600 < t <= now); m = sum(1 for t in times if now - 60 < t <= now)
    if h >= hour_cap: return False, f'CONTENT-PACE {h}/{hour_cap} writes last hour (GitHub 500/h shared per user)'
    if m >= min_cap: return False, f'CONTENT-PACE {m}/{min_cap} writes last minute (GitHub 80/min shared per user)'
    return True, f'content {h}/{hour_cap} h, {m}/{min_cap} min'

def content_times(path=None, now=None):
    """Epoch times of content-generating calls in CALLERS.log over the last hour (all callers on this VM)."""
    path = path or os.path.join(HID, 'CALLERS.log'); now = now or time.time(); out = []
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2); f.seek(max(0, f.tell() - 400000)); lines = f.read().decode('utf-8', 'replace').splitlines()[1:]
    except OSError: return out
    for ln in lines:
        c = ln.split('\t')
        if len(c) > 2 and c[2] in CONTENT_METHODS:
            try: t = datetime.datetime.strptime(c[0][:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=NY).timestamp()
            except ValueError: continue
            if t > now - 3600: out.append(t)
    return out

def selftest_content_pace():
    now = 1_000_000.0; why = []
    ok, w = content_pace([now - 10 * i for i in range(150)], now)           # 150/h spread: allowed
    if not ok: why.append('1 150/h must pass: ' + w)
    ok, w = content_pace([now - 15 * i for i in range(234)], now)           # A-1523 queue-56 shape: 234/h total, pusher batch must not pace
    if not ok: why.append('2 234/h (Ravi-only measured) must pass: ' + w)
    ok, w = content_pace([now - 9 * i for i in range(400)], now)            # 400 in the hour: paced
    if ok or 'last hour' not in w: why.append('3 400/h must pace')
    ok, w = content_pace([now - 1 - 0.5 * i for i in range(70)], now)       # burst 70 in 35 s: paced
    if ok or 'last minute' not in w: why.append('4 minute burst must pace')
    ok, w = content_pace([now - 4000] * 999, now)                           # old calls ignored
    if not ok: why.append('5 calls older than an hour must not count')
    if not (CONTENT_HOUR_CAP < 500 and CONTENT_MIN_CAP < 80):
        why.append('6 caps must stay under documented 500/h and 80/min')
    import tempfile as _t
    with _t.NamedTemporaryFile('w', delete=False, suffix='.log') as f:
        ts = datetime.datetime.fromtimestamp(now - 30, NY).strftime('%Y-%m-%dT%H:%M:%S')
        f.write('head\n' + ts + '\tpusher\tPOST\t/x\t201\t1\n' + ts + '\tpusher\tGET\t/x\t200\t1\n')
    if len(content_times(f.name, now)) != 1: why.append('7 log parse must count POST only')
    os.unlink(f.name)
    print('pusher content-pace selftest', 'PASS 7/7' if not why else 'FAIL ' + '; '.join(why)); return 0 if not why else 1


def own_cap(st):
    """ADAPT-1905: own rolling-hour cap = max(HOUR_CAP, share of remaining at the last rate read)."""
    return max(HOUR_CAP, int(BUDGET_SHARE * (st.get('rl') or {}).get('remaining', 0)))


def selftest_adaptive():
    """Planted: lots left -> floor 60; little left -> long (ceiling); under 300 -> pause; empty -> idle."""
    now = 1_000_000; ok = True
    cases = [('lots left', (4900, now + 2400, now, 11, 3), lambda s, r: s == 60 and r.startswith('budget')),
             ('little left', (320, now + 3600, now, 11, 3), lambda s, r: s == 300 and r.startswith('budget')),
             ('middle', (1500, now + 3600, now, 30, 3), lambda s, r: 60 < s < 300),
             ('under 300', (250, now + 1200, now, 11, 3), lambda s, r: s == 1205 and r.startswith('pause')),
             ('empty queue', (4900, now + 2400, now, 11, 0), lambda s, r: s == 180 and r.startswith('idle')),
             ('reset passed', (4900, now - 5, now, 11, 2), lambda s, r: s == 60)]
    for name, args, good in cases:
        s, r = adaptive_interval(*args)
        res = good(s, r); ok &= res
        print(f"{'PASS' if res else 'FAIL'} {name}: {s}s ({r})")
    st = {'rl': {'remaining': 4900}}; c = own_cap(st); res = c == 1960; ok &= res
    print(f"{'PASS' if res else 'FAIL'} own cap at 4900 left: {c}")
    res = own_cap({}) == HOUR_CAP; ok &= res
    print(f"{'PASS' if res else 'FAIL'} own cap with no rate read: {own_cap({})}")
    # tldr0604: a 403 zeroes the budget until reset (planted gh.call)
    _st = {'calls': [], 'rl': {'remaining': 4900, 'reset': now + 1200}}
    _old = gh.call; gh.call = lambda m, p, b=None: (403, {'message': 'rate limit'})
    try:
        API(_st)('GET', '/x'); res = False
    except Stop:
        res = _st['rl']['remaining'] == 0 and _st.get('paused_until') == now + 1200
    finally:
        gh.call = _old
    _s, _r = adaptive_interval(_st['rl']['remaining'], _st['rl']['reset'], now, 11, 3)
    res = res and _r.startswith('pause'); ok &= res
    print(f"{'PASS' if res else 'FAIL'} 403-as-budget-0 pauses until reset: {_s}s ({_r})")
    print('selftest-adaptive', 'PASS' if ok else 'FAIL'); return 0 if ok else 1


REST_BLOCK = HID + 'REST_BLOCK_UNTIL'   # RESTBLOCK-1345: a GitHub rate-limit refusal survives restarts


def write_rest_block(code, res, reset, now=None, path=None):
    """RESTBLOCK-1345 (2026-12-17 13:38: pusher_supervise restarted the paused loop 19 min into a
    403 'API rate limit exceeded' block; the new loop's /rate_limit read said 4697 left, so it called
    GitHub again and got the same 403). Only a 403/429 whose body names a rate limit (or any 429)
    writes the block; cycle() refuses every GitHub call until it passes (A-986: the
    supervisor/watchdog still starts the loop locally -- heartbeat, in-flight recovery,
    queue kept -- so a dead pusher is never held down by the block; only REST waits).
    Epoch, plain text."""
    now = now or time.time()
    body = str(res).lower()
    if not (code == 429 or 'rate limit' in body or 'secondary rate' in body or 'abuse' in body):
        return None
    until = int(max(reset or 0, now + 600))
    try:
        with open(path or REST_BLOCK, 'w') as f: f.write(f'{until}\n')
    except OSError: return None
    return until


def rest_block_until(now=None, path=None):
    """A-986: epoch until which REST calls are refused, 0 when no live block.
    Missing/garbage/past file = no block (a corrupt stamp must not stall landing)."""
    try:
        until = int(open(path or REST_BLOCK).read().strip())
    except (OSError, ValueError):
        return 0
    return until if until > (now or time.time()) else 0


def selftest_rest_block():
    import tempfile
    d = tempfile.mkdtemp(prefix='restblock-'); f = d + '/R'; now = 1_000_000
    c1 = write_rest_block(403, {'message': 'API rate limit exceeded for user ID 1'}, now + 2500, now, f) == now + 2500 \
        and open(f).read().strip() == str(now + 2500)
    os.remove(f)
    c2 = write_rest_block(403, {'message': 'Resource not accessible by integration'}, now + 2500, now, f) is None \
        and not os.path.exists(f)
    c3 = write_rest_block(429, {}, None, now, f) == now + 600
    # A-986 plant: live block read back; past/garbage/missing = no block.
    c4 = rest_block_until(now, f) == now + 600 and rest_block_until(now + 601, f) == 0
    open(f, 'w').write('garbage\n')
    c4 = c4 and rest_block_until(now, f) == 0 and rest_block_until(now, d + '/missing') == 0
    # A-986 plant: cycle() under a live block makes NO GitHub call (the watchdog
    # may restart the loop locally; REST still waits) and keeps the queue.
    open(f, 'w').write(f'{int(time.time()) + 600}\n')
    g = globals(); saved = {k: g.get(k) for k in
                            ('REST_BLOCK', 'TRANSPORT', 'load_state', 'save_state', 'log_line', 'gh_call_retry')}
    saved_depth = gitq.depth; logs = []
    try:
        g['REST_BLOCK'] = f; g['TRANSPORT'] = 'hybrid'
        g['load_state'] = lambda: {}
        g['save_state'] = lambda s: logs.append(('saved', s.get('paused_until')))
        g['log_line'] = logs.append
        def _no_github(*a, **k): raise AssertionError('GitHub called under REST_BLOCK')
        g['gh_call_retry'] = _no_github
        gitq.depth = lambda: 13
        msg = cycle()
        c5 = msg.startswith('PAUSED REST_BLOCK') and 'queue 13' in msg \
            and any(isinstance(x, tuple) and x[1] > time.time() for x in logs)
    except AssertionError:
        c5 = False
    finally:
        for k, v in saved.items():
            if v is None: g.pop(k, None)
            else: g[k] = v
        gitq.depth = saved_depth
    ok = c1 and c2 and c3 and c4 and c5
    print('selftest-rest-block', 'PASS' if ok else 'FAIL', c1, c2, c3, c4, c5)
    return 0 if ok else 1


def gh_call_retry(method, path, body=None, attempts=3, sleep=None):
    sleep = sleep or time.sleep
    """A-528 (2026-12-17 18:55:38): gh._raw_call catches only HTTPError, so a
    transient URLError (SSL EOF in violation of protocol) propagated and
    aborted the whole cycle (jobs 0, queue kept, next cycle a minute later;
    on the /rate_limit read it escaped cycle() entirely). Retry transport
    failures only -- URLError/ConnectionError/TimeoutError/EOFError/OSError
    (SSLError is an OSError) -- bounded: 3 attempts, 2s then 4s backoff.
    HTTPError is never retried (403/429 = stop, house rule; gh returns those
    as codes anyway). Retrying a write whose response was lost is safe here:
    blob/tree/commit POSTs create unreferenced objects, and a repeated PATCH
    to the same sha is a no-op fast-forward (422 if the head moved, which
    retry_on_moved already handles). Returns (code, res, attempts_used);
    re-raises the last transport error when attempts run out."""
    last = None
    for attempt in range(1, attempts + 1):
        try:
            code, res = gh.call(method, path, body)
            return code, res, attempt
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, ConnectionError, TimeoutError, EOFError, OSError) as ex:
            last = ex
            if attempt < attempts:
                wait = 2 * 2 ** (attempt - 1)
                log_line(f'TRANSIENT {type(ex).__name__} on {method} {path.split("?")[0]} '
                         f'(attempt {attempt}/{attempts}): {str(ex)[:120]}; retry in {wait}s')
                sleep(wait)
    raise last


def selftest_eof_retry():
    """Planted A-528 replay (no GitHub): gh.call stubbed to raise the exact
    18:55 SSL-EOF URLError, then succeed / never succeed / raise HTTPError."""
    import ssl
    real_call, real_log = gh.call, globals()['log_line']
    sleeps, logs = [], []
    globals()['log_line'] = logs.append
    eof = lambda: urllib.error.URLError(ssl.SSLError(
        'EOF occurred in violation of protocol (_ssl.c:2417)'))
    checks = {}
    try:
        n = [0]
        def flaky(m, p, b=None):
            n[0] += 1
            if n[0] < 3: raise eof()
            return 200, {'ok': True}
        gh.call = flaky
        code, res, used = gh_call_retry('POST', R + '/git/trees', {}, sleep=sleeps.append)
        checks['eof x2 then 200 lands in-cycle'] = (code, used) == (200, 3)
        checks['backoff 2s,4s'] = sleeps == [2, 4]
        checks['each retry logged'] = len(logs) == 2 and 'TRANSIENT URLError' in logs[0]
        sleeps.clear(); n[0] = 0
        def dead(m, p, b=None):
            n[0] += 1; raise eof()
        gh.call = dead
        try:
            gh_call_retry('GET', R + '/git/ref/heads/' + BR, sleep=sleeps.append)
            checks['persistent EOF re-raises after 3'] = False
        except urllib.error.URLError:
            checks['persistent EOF re-raises after 3'] = n[0] == 3 and sleeps == [2, 4]
        n[0] = 0
        def http(m, p, b=None):
            n[0] += 1; raise urllib.error.HTTPError(p, 403, 'rate limit', None, None)
        gh.call = http
        try:
            gh_call_retry('GET', '/rate_limit', sleep=sleeps.append)
            checks['HTTPError never retried'] = False
        except urllib.error.HTTPError:
            checks['HTTPError never retried'] = n[0] == 1
        # API layer: attempts counted against the own cap, 403 still Stop.
        n[0] = 0; gh.call = flaky
        st = {'calls': []}; api = API(st)
        orig_sleep = time.sleep
        try:
            time.sleep = lambda s: None
            code, res = api('POST', R + '/git/commits', {})
        finally:
            time.sleep = orig_sleep
        checks['API counts all 3 attempts'] = code == 200 and api.n == 3 and len(st['calls']) == 3
    finally:
        gh.call = real_call; globals()['log_line'] = real_log
    for name, ok in checks.items():
        print(('ok ' if ok else 'FAIL ') + name)
    ok = all(checks.values())
    print(f'selftest-eof-retry {"PASS" if ok else "FAIL"} {sum(checks.values())}/{len(checks)}')
    return 0 if ok else 1


class API:
    def __init__(self, st): self.st, self.n = st, 0
    def __call__(self, method, path, body=None):
        cap = own_cap(self.st)
        if len([t for t in self.st['calls'] if t > max(time.time() - 3600, REGIME_START)]) >= cap:
            raise Stop(f'own cap {cap}/hr reached')
        code, res, used = gh_call_retry(method, path, body)
        self.n += used; self.st['calls'].extend([time.time()] * used)
        if code in (403, 429):
            # 403-as-budget-0 (tldr0604, agreed r-1005/n-2093): the pool is
            # empty whatever the last /rate_limit read said; zero it so the
            # adaptive interval pauses until reset instead of retrying at
            # full pace into a dead pool.
            rl = dict(self.st.get('rl') or {}); rl['remaining'] = 0; rl['at'] = time.time()
            self.st['rl'] = rl
            if rl.get('reset'): self.st['paused_until'] = rl['reset']
            write_rest_block(code, res, rl.get('reset'))
            raise Stop(f'{code} on {method} {path.split("?")[0]}: {str(res)[:200]}')
        return code, res


def cache_put(data):
    os.makedirs(CACHE, exist_ok=True); s = blob_sha(data)
    p = CACHE + s
    if not os.path.exists(p): open(p, 'wb').write(data)
    return s


def cache_get(api, sha):
    # A-973 (Noema n-2944): a truncated blob fetch must never reach a checker
    # (false REJECTED on asks.jsonl/HQ.json). Verify byte length == the blob
    # size and blob_sha == sha on the fetched bytes AND on a cache hit (a
    # poisoned/truncated cache entry is refetched, never returned); mismatch
    # returns None, which callers already treat as unreadable/skip.
    if not sha: return b''
    p = CACHE + sha
    if os.path.exists(p):
        d = open(p, 'rb').read()
        if blob_sha(d) == sha: return d
    code, b = api('GET', R + '/git/blobs/' + sha)
    if code != 200 or not isinstance(b, dict) or 'content' not in b: return None
    try: d = base64.b64decode(b['content'])
    except Exception: return None
    if isinstance(b.get('size'), int) and len(d) != b['size']: return None
    if blob_sha(d) != sha: return None
    os.makedirs(CACHE, exist_ok=True)
    tmp = p + '.tmp-%d' % os.getpid(); open(tmp, 'wb').write(d); os.replace(tmp, p)
    return d


def selftest_blob_size():
    """Planted (A-973): >512k blob via fake transport returns whole;
    truncated payload (size/sha mismatch) returns None and is not cached;
    small file unchanged; poisoned cache entry refetched, never returned."""
    import tempfile
    global CACHE
    real_cache = CACHE
    big = (b'{"id": "A-851"}\n' * 60000)[:916435]   # asks.jsonl size in n-2944
    small = b'hello checker\n'
    checks = []
    try:
        with tempfile.TemporaryDirectory() as td:
            CACHE = td + '/cache/'
            def api_for(full, cut=None):
                def api(method, path):
                    assert '/git/blobs/' in path, path
                    payload = full if cut is None else full[:cut]
                    return 200, {'sha': blob_sha(full), 'size': len(full),
                                 'encoding': 'base64',
                                 'content': base64.b64encode(payload).decode()}
                return api
            checks.append(('>512k blob returns whole',
                           cache_get(api_for(big), blob_sha(big)) == big))
            checks.append(('truncated >512k blob refused (None)',
                           cache_get(api_for(big, cut=512 * 1024),
                                     blob_sha(big + b'x')) is None))
            checks.append(('small file unchanged',
                           cache_get(api_for(small), blob_sha(small)) == small))
            # poisoned cache: truncated bytes sitting under the full sha
            os.makedirs(CACHE, exist_ok=True)
            open(CACHE + blob_sha(big), 'wb').write(big[:1000])
            checks.append(('poisoned cache entry refetched whole',
                           cache_get(api_for(big), blob_sha(big)) == big))
    finally:
        CACHE = real_cache
    ok = all(v for _, v in checks)
    for name, passed in checks:
        print(f"selftest-blob-size: {'PASS' if passed else 'FAIL'} {name}")
    print(f"selftest-blob-size {'PASS' if ok else 'FAIL'} {sum(v for _, v in checks)}/{len(checks)}")
    return 0 if ok else 1


NOEMA_PULL_RE = re.compile(r'^(jobs/ctx/[^/]+\.md|context/B0(?:4[1-9]|5\d|6\d|7[0-6])\.md)$')


def pull_noema_rows(rem, remaining, get_blob, skip=(), root=None, max_blobs=NOEMA_PULL_MAX_BLOBS):
    """NOEMA-ROW-SYNC-0108: pull teammate (author-noema) flips into local plans/ so
    noema_sync / NOEMA_NEXT / completeness see them. `rem` is the ONE recursive tree GET
    read_branch already made this cycle (no extra tree call, never a contents GET);
    contents come from the blob cache via get_blob (cache hit = 0 calls, miss = 1 blob GET,
    capped at max_blobs/cycle). The tree carries no author, so scope is the filter:
    jobs/ctx/*.md + context/B041-B076.md only -- a superset of Noema's flips.
    Budget guard: refuses outright at core.remaining <= 1500 (0 blob calls).
    Never overwrites: a skip-set path (queued / branchsync push-or-conflict), a locally
    claimed/running row (first claim wins), or a newer local file (jobguard newest-wins
    for rows; beat files pull only when the remote `updated` is strictly newer, or the
    local file is missing -- both-changed beats stay with branchsync's merge)."""
    res = dict(refused=0, considered=0, pulled=0, created=0, unchanged=0, kept_claimed=0,
               kept_newer=0, kept_skip=0, deferred=0, blob_calls=0, pulled_rels=[])
    if remaining is None or remaining <= NOEMA_PULL_FLOOR:
        res['refused'] = 1
        return res
    import jobguard
    root = root or L
    skip = set(skip)
    for rp in sorted(rem):
        if not rp.startswith(PRE):
            continue
        rel = rp[len(PRE):]
        if not NOEMA_PULL_RE.match(rel):
            continue
        res['considered'] += 1
        if rel in skip:
            res['kept_skip'] += 1
            continue
        p = os.path.join(root, rel)
        local = open(p, 'rb').read() if os.path.isfile(p) else None
        if local is not None and blob_sha(local) == rem[rp]:
            res['unchanged'] += 1
            continue
        lt = local.decode(errors='replace') if local is not None else None
        if lt is not None and rel.startswith('jobs/ctx/') and fmval(lt, 'status') in ('claimed', 'running', 'RUNNING'):
            res['kept_claimed'] += 1
            continue
        if res['blob_calls'] >= max_blobs:
            res['deferred'] += 1
            continue
        res['blob_calls'] += 1
        theirs = get_blob(rem[rp])
        if theirs is None:
            res['deferred'] += 1
            continue
        tt = theirs.decode(errors='replace')
        if lt is not None:
            if rel.startswith('jobs/ctx/'):
                if not jobguard.incoming_wins(lt, tt):
                    res['kept_newer'] += 1
                    continue
            else:
                tl, ti = jobguard.ts(lt), jobguard.ts(tt)
                if ti is None or (tl is not None and ti <= tl):
                    res['kept_newer'] += 1
                    continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + '.noema-pull.tmp'
        open(tmp, 'wb').write(theirs)
        os.replace(tmp, p)
        res['created' if local is None else 'pulled'] += 1
        res['pulled_rels'].append(rel)
    return res


def selftest_noema_pull():
    """Planted fixture (no GitHub): a noema-flipped row lands locally, a ravi-claimed row
    and a newer local row are NOT overwritten, B041-B076 scope holds, budget guard refuses
    at remaining<=1500 with 0 blob calls. Prints counts; 0 = pass, 1 = fail."""
    def row(status, owner, updated, body):
        return (f'---\nid: T\nstatus: {status}\nowner: {owner}\nupdated: "{updated}"\n---\n\n'
                f'## OBJECTIVE\n{body}\n').encode()
    local_files = {
        'jobs/ctx/9001.md': row('pending', 'noema', '2026-12-13 06:00', 'flip me'),
        'jobs/ctx/9002.md': row('claimed', 'ravi', '2026-12-13 08:00', 'mine, running'),
        'jobs/ctx/9003.md': row('done-unreviewed', 'ravi', '2026-12-13 09:00', 'newer local'),
        'jobs/ctx/9004.md': row('done', 'noema', '2026-12-13 07:00', 'already in sync'),
        'context/B051.md': b'---\nbeat: B051\nupdated: "2026-12-13 06:00"\n---\nold beat\n',
        'context/B099.md': b'---\nbeat: B099\nupdated: "2026-12-13 06:00"\n---\nout of scope\n',
    }
    remote_files = {
        'jobs/ctx/9001.md': row('done-unreviewed', 'noema', '2026-12-13 07:30', 'flip me'),
        'jobs/ctx/9002.md': row('done-unreviewed', 'noema', '2026-12-13 08:30', 'theirs must not land'),
        'jobs/ctx/9003.md': row('pending', 'noema', '2026-12-13 08:00', 'stale remote'),
        'jobs/ctx/9004.md': local_files['jobs/ctx/9004.md'],
        'context/B050.md': b'---\nbeat: B050\nupdated: "2026-12-13 07:30"\n---\nnoema beat, missing locally\n',
        'context/B051.md': b'---\nbeat: B051\nupdated: "2026-12-13 07:30"\n---\nnewer beat\n',
        'context/B099.md': b'---\nbeat: B099\nupdated: "2026-12-13 07:30"\n---\nout of scope remote\n',
    }
    with tempfile.TemporaryDirectory() as root:
        for rel, data in local_files.items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(data)
        rem = {PRE + rel: blob_sha(data) for rel, data in remote_files.items()}
        blobs = {blob_sha(data): data for data in remote_files.values()}
        calls = [0]

        def fake_get_blob(sha):
            calls[0] += 1
            return blobs.get(sha)

        low = pull_noema_rows(rem, NOEMA_PULL_FLOOR, fake_get_blob, root=root)
        ok_low = (low['refused'] == 1 and low['pulled'] == 0 and low['created'] == 0
                  and low['blob_calls'] == 0 and calls[0] == 0
                  and open(os.path.join(root, 'jobs/ctx/9001.md'), 'rb').read() == local_files['jobs/ctx/9001.md'])
        print(f"budget remaining={NOEMA_PULL_FLOOR}: refused={low['refused']} pulled={low['pulled']} "
              f"created={low['created']} blob_calls={low['blob_calls']} file_unchanged={int(ok_low)}")
        r = pull_noema_rows(rem, NOEMA_PULL_FLOOR + 1, fake_get_blob, root=root)
        after = {rel: open(os.path.join(root, rel), 'rb').read() for rel in remote_files}
        checks = {
            'considered=6': r['considered'] == 6,
            'pulled=2': r['pulled'] == 2,
            'created=1': r['created'] == 1,
            'kept_claimed=1': r['kept_claimed'] == 1,
            'kept_newer=1': r['kept_newer'] == 1,
            'unchanged=1': r['unchanged'] == 1,
            'blob_calls=4': r['blob_calls'] == 4 and calls[0] == 4,
            '9001 flipped locally': after['jobs/ctx/9001.md'] == remote_files['jobs/ctx/9001.md'],
            '9002 claimed kept': after['jobs/ctx/9002.md'] == local_files['jobs/ctx/9002.md'],
            '9003 newer kept': after['jobs/ctx/9003.md'] == local_files['jobs/ctx/9003.md'],
            'B050 created': after['context/B050.md'] == remote_files['context/B050.md'],
            'B051 pulled': after['context/B051.md'] == remote_files['context/B051.md'],
            'B099 out of scope kept': after['context/B099.md'] == local_files['context/B099.md'],
        }
        print(f"budget remaining={NOEMA_PULL_FLOOR + 1}: " +
              ' '.join(f'{k}={r[k]}' for k in ('considered', 'pulled', 'created', 'unchanged',
                                               'kept_claimed', 'kept_newer', 'kept_skip',
                                               'deferred', 'blob_calls')) +
              f" pulled_rels={','.join(r['pulled_rels'])}")
        for name, ok in checks.items():
            print(f"  {'ok' if ok else 'FAIL'} {name}")
        passed = ok_low and all(checks.values())
        print(f"NOEMA-PULL-SELFTEST {'PASS' if passed else 'FAIL'} checks={sum(checks.values()) + int(ok_low)}/{len(checks) + 1}")
        return 0 if passed else 1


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
    if code != 200: raise Stop(f'cannot read head commit ({code})')
    import branchsync   # PUSHER-API-SNAP-1500: truncated recursive tree is walked, not refused
    try: rem = branchsync.read_tree(api, c['tree']['sha'])
    except branchsync.SnapBehind as ex: raise Stop(str(ex))
    BRC.update(head=head, tree=c['tree']['sha'], rem=rem)
    try: atomic_write_json(HID + 'remote_map.json', rem)   # FIX-2235: local map for readers/dry-run
    except Exception: pass
    return head, c['tree']['sha'], rem


def in_scope(rel):
    base = os.path.basename(rel)
    if base.startswith('.') or '__pycache__' in rel or 'bak-corrupt' in rel or base.endswith(('.lock', '.claim', '.files', '.fmtmp', '.tmp')):
        return False
    if rel.startswith('context/gitq/'): return False
    if rel in SHARED_JSONL: return True   # 1858x: shared append ledgers sync (gap stamps read UNINSTRUMENTED locally)
    # SEAL-BINARY-SYNC (TLDR-1737L, 2026-12-17): sealed-instance binary targets
    # (job_instances/<IID>/render-*.png, unit PDFs) must pull down like their
    # checklist/submit text, or seal_guard holds the DONE instance forever:
    # PDF-LEGIBILITY-U12-noema-R18 renders were in git (4428cf187) while EXT
    # excluded .png, so branchsync never created them locally and the DONE
    # flip sat seal-atomic-held 17:38-17:45. Pull-down only: drift() globs
    # FOLDERS (no job_instances), so this never sweeps a local binary up.
    if rel.startswith('job_instances/') and os.path.splitext(base)[1].lower() in ('.png', '.pdf'):
        return True
    # A-666: context/units/**/*.pdf pull down (seal targets); size guard in
    # branchsync materialization, sweep guard in sweepable()/drift().
    if UNIT_PDF_RE.match(rel): return True
    return os.path.splitext(base)[1].lower() in EXT


def sweepable(rel):
    """House rule (context/AGENTS.md): sync never commits job, report or beat files.
    A-666: unit PDFs are pull-down only, never swept up."""
    if UNIT_PDF_RE.match(rel): return False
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
        if UNIT_PDF_RE.match(rel): continue   # A-666 pull-down only: never sweep, never unowned noise
        if not in_scope(rel) or rel in skip: continue
        if rem.get(PRE + rel) == blob_sha(open(p, 'rb').read()): continue
        if nowt - os.path.getmtime(p) < 120: continue
        if sweepable(rel): out.append(rel)
        elif fm_only(rel, rem.get(PRE + rel)): out.append(rel)   # beat front matter recomputed, body unchanged
        else: unowned += 1
    OUTSIDE_DRIFT[:] = outside_drift(rem, skip, nowt)
    return sorted(out), unowned


def outside_drift(rem, skip=(), nowt=None):
    """PLANS-DRIFT-0210: remote-tracked in-scope text files in folders drift() does not sweep, differing locally."""
    nowt = nowt or time.time(); res = []
    for full in rem:
        if not full.startswith(PRE): continue
        rel = full[len(PRE):]
        if '/' not in rel or rel.startswith(OUTSIDE_IGNORE) or any(rel.startswith(f) for f in FOLDERS): continue
        if rel in skip or UNIT_PDF_RE.match(rel) or not in_scope(rel): continue
        p = L + rel
        try: st_ = os.stat(p)
        except OSError: continue
        if st_.st_size > 1_000_000 or nowt - st_.st_mtime < 120: continue
        k = (rel, st_.st_mtime, st_.st_size)
        if k not in _OUT_SHA:
            try: _OUT_SHA[k] = blob_sha(open(p, 'rb').read())
            except OSError: continue
        if _OUT_SHA[k] != rem[full]: res.append(rel)
    return sorted(res)


def selftest_drift_scope():
    """Planted PLANS-DRIFT-0210: a settled local edit under core/ sweeps; an old file under an unswept
    remote-tracked folder is named in OUTSIDE_DRIFT (never swept); jobs/ stays silent; fresh (<2 min) edits wait."""
    global L
    why = []
    if 'core/' not in FOLDERS: why.append('core/ not in FOLDERS')
    with tempfile.TemporaryDirectory(dir=os.path.expanduser('~/workspace/scratch')) as d:
        oldL = L; L = d + '/'
        try:
            old = time.time() - 3600
            def w(rel, body, t=old):
                os.makedirs(os.path.dirname(L + rel), exist_ok=True)
                open(L + rel, 'w').write(body); os.utime(L + rel, (t, t))
            w('core/checks/structure_gate.py', 'local S5 allowance\n')
            w('core/jobs/fresh.py', 'mid-edit\n', time.time())
            w('manifesto/x.md', 'local\n')
            w('jobs/J1/job.md', 'local\n')
            rem = {PRE + r: blob_sha(b'remote\n') for r in
                   ('core/checks/structure_gate.py', 'core/jobs/fresh.py', 'manifesto/x.md', 'jobs/J1/job.md')}
            out, _ = drift(rem, set())
            if 'core/checks/structure_gate.py' not in out: why.append(f'core edit not swept out={out}')
            if 'core/jobs/fresh.py' in out: why.append('fresh core edit swept before 2 min')
            if 'manifesto/x.md' in out: why.append('unswept folder swept')
            if OUTSIDE_DRIFT != ['manifesto/x.md']: why.append(f'OUTSIDE_DRIFT={OUTSIDE_DRIFT}')
            w('core/checks/structure_gate.py', 'remote\n')
            out, _ = drift(rem, set())
            if out: why.append(f'equal core file swept {out}')
            out, _ = drift(rem, {'manifesto/x.md'})
            if OUTSIDE_DRIFT: why.append('queued path flagged outside')
        finally:
            L = oldL
    ok = not why
    print('pusher drift-scope selftest', 'PASS 8/8' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1


def build_commit(api, parent, tree, rem, job_id, msgs, author, rels, overlay, deletes=()):
    """overlay: path->bytes already committed earlier in this chain (acts as remote for diffs).
    deletes: rels queued for deletion -> sha:null tree entries (still missing
    locally and present in rem/overlay only)."""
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
        except UnicodeDecodeError: txt = None   # BINARY-ROUTE: queued binary lands as a base64 blob, never skipped
        # FIX-2136: never GET blobs back for line counts (150 GETs/12 min); local cache or nothing
        old = cur if cur is not None else (open(CACHE + cur_sha, 'rb').read() if cur_sha and os.path.exists(CACHE + cur_sha) else None)
        a, d = (0, 0) if txt is None else counts(old, data) if old is not None else (txt.count('\n'), 0) if cur_sha is None else (0, 0)
        ta += a; td += d; names.append(os.path.basename(rel)); ledger_files.append([rp, a, d])
        if rel.startswith('context/') and rel.endswith('.md'):
            trailers.append(f'beat-bytes: {os.path.basename(rel)} {len(old or b"")}->{len(data)} +{a} -{d}')
        if txt is None:
            code, b = api('POST', R + '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
            if code not in (200, 201): raise Stop(f'binary blob failed {code} {rel}')
            items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
        else:
            items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'content': txt})
        changed[rp] = data
    for rel in deletes:
        rp = PRE + rel
        if os.path.exists(L + rel) or (rp not in rem and rp not in overlay): continue
        old = overlay.get(rp)
        cur_sha = blob_sha(old) if old is not None else rem.get(rp)
        if old is None and cur_sha and os.path.exists(CACHE + cur_sha):
            old = open(CACHE + cur_sha, 'rb').read()
        d = old.decode(errors='replace').count('\n') if old is not None else 0
        td += d; names.append(os.path.basename(rel)); ledger_files.append([rp, 0, d])
        items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': None}); changed[rp] = None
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
    for d in changed.values():
        if d is not None: cache_put(d)
    try:
        with open(HID + 'commits.jsonl', 'a') as lf:
            lf.write(json.dumps({'sha': c['sha'], 'parent': parent, 'msg': msg, 'date': ts, 'author': c['author']['name'],
                                 'files': ledger_files}) + '\n')
    except Exception: pass
    return c['sha'], t['sha'], changed, msg.splitlines()[0], c['author']['name']


PUSH_RETRIES = 3   # source: 19:03-19:12 log, 1 retry lost every cycle; each retry = ref GET + tree/commit POST + PATCH


def retry_on_moved(api, head, items, msg, rem, notes, land_fn, merge_fn, tries=PUSH_RETRIES):
    """Re-read head, moved-merge overlapping files, rebuild the batch on the new tree and PATCH;
    repeat up to `tries` times in this cycle. Returns (ok, head, rem, sha, tree_sha, attempts)."""
    sha = tsha = None
    for k in range(1, tries + 1):
        code, ref = api('GET', R + '/git/ref/heads/' + BR)
        if code != 200: notes.append(f'retry {k}: ref read {code}'); return False, head, rem, None, None, k
        new = ref['object']['sha']
        new_tree, rem_new = merge_fn(api, head, new, [(None, None, [rp[len(PRE):] for rp in items])], rem)
        for rp in list(items):
            if items[rp] is None and rem_new.get(rp) != rem.get(rp):
                # Head moved under a queued deletion: never delete a newer version. Drop it, named.
                del items[rp]
                notes.append(f'queued deletion dropped, head moved under it: {rp[len(PRE):]}')
                continue
            lp = L + rp[len(PRE):]
            if items[rp] is not None and os.path.exists(lp):
                # STAMPREGRESS (A-383): merge_moved may skip an instance
                # conflict (local kept untouched); re-reading that local
                # file into items would push its older review stamp over
                # the moved head. Drop it from this batch, named; the
                # queued entry retries next cycle against the new head.
                _rel = rp[len(PRE):]
                _cur = rem_new.get(rp)
                if _INST_RE.match(_rel) and _cur and os.path.exists(CACHE + _cur):
                    _why = stamp_regression(open(lp, 'rb').read(), open(CACHE + _cur, 'rb').read())
                    if _why:
                        del items[rp]
                        notes.append(f'review-stamp regression dropped on moved head: {_rel} ({_why})')
                        continue
                try: items[rp] = open(lp, 'rb').read().decode()
                except UnicodeDecodeError: pass
        sha, tsha, _ = land_fn(new, new_tree, items, msg)
        code, res = api('PATCH', R + '/git/refs/heads/' + BR, {'sha': sha, 'force': False})
        if code == 200:
            notes.append(f'landed on moved head {new[:7]} ({k} retr{"y" if k == 1 else "ies"})')
            return True, new, rem_new, sha, tsha, k
        notes.append(f'retry {k} non-FF ({code})')
        head, rem = new, rem_new
    return False, head, rem, sha, tsha, tries


def selftest_push_retry():
    """Planted: head moves under the first 2 PATCHes (Noema commits), 3rd lands in-cycle;
    head moving under all 3 returns not-ok after exactly 3 attempts (bounded, no loop)."""
    def mk(fail_n):
        st = {'head': 'h0', 'patch': 0, 'gets': 0}
        def api(m, url, body=None):
            if m == 'GET':
                st['gets'] += 1; return 200, {'object': {'sha': st['head']}}
            st['patch'] += 1
            if st['patch'] <= fail_n:
                st['head'] = f"h{st['patch']}"; return 422, {}
            return 200, {}
        return api, st
    merge = lambda api, o, n, g, rem: ('t-' + n, dict(rem))
    land_fn = lambda n, t, i, m: ('c-' + n, t, None)
    ok = 0
    api, st = mk(2); notes = []
    r = retry_on_moved(api, 'h0', {PRE + 'a.md': 'x'}, 'm', {}, notes, land_fn, merge)
    assert r[0] and r[5] == 3 and st['patch'] == 3 and 'landed on moved head' in notes[-1], (r, notes); ok += 1
    api, st = mk(99); notes = []
    r = retry_on_moved(api, 'h0', {PRE + 'a.md': 'x'}, 'm', {}, notes, land_fn, merge)
    assert not r[0] and r[5] == PUSH_RETRIES and st['patch'] == PUSH_RETRIES, (r, st); ok += 1
    api, st = mk(0); notes = []
    r = retry_on_moved(api, 'h0', {PRE + 'a.md': 'x'}, 'm', {}, notes, land_fn, merge)
    assert r[0] and r[5] == 1 and st['patch'] == 1; ok += 1
    # queued deletion under a moved path is dropped, never deletes the newer blob
    api, st = mk(0); notes = []
    merge2 = lambda api, o, n, g, rem: ('t', {PRE + 'd.md': 'new'})
    it = {PRE + 'd.md': None, PRE + 'a.md': 'x'}
    r = retry_on_moved(api, 'h0', it, 'm', {PRE + 'd.md': 'old'}, notes, land_fn, merge2)
    assert PRE + 'd.md' not in it and any('deletion dropped' in n for n in notes); ok += 1
    print(f'selftest-push-retry PASS {ok}/4'); return 0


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
        # Row 60084: create-only inbox never union-merges; theirs at head
        # stands and plan_batch refuses the local same-id file by name.
        if INBOX_RE.match(rel): continue
        if not os.path.exists(p): continue
        # FIX-2220: fetch by blob sha (known from rem/rem_new), never contents GET (quota pool;
        # blob GETs report the separate pool and usually hit the local cache = 0 calls).
        if not rem_new.get(rp): continue   # they deleted it / never had it: our overlay stands
        theirs = cache_get(api, rem_new.get(rp))
        if theirs is None: continue
        local = open(p, 'rb').read()
        if rel.startswith('jobs/ctx/'):
            rt, lt = theirs.decode(errors='replace'), local.decode(errors='replace')
            import jobguard  # STAMP-LOSS-ROOT: field-wise merge (newer fm, union body) - never drop their stamp lines
            bt = cache_get(api, rem.get(rp))
            out = jobguard.merge_row(lt, rt, bt.decode(errors='replace') if bt else None)
            if out != lt:
                open(p, 'w', encoding='utf-8').write(out)
                log_line(f'MERGED {rel}: moved-head row merged field-wise (theirs {fmval(rt, "owner")}/{fmval(rt, "status")})')
            continue
        base = cache_get(api, rem.get(rp))
        out, why = moved_merge(rel, local, base, theirs)
        if out is None:
            log_line(f'MOVED-MERGE-SKIP {rel}: {why} (local kept untouched)'); continue
        if out != local: open(p, 'wb').write(out)
    return new_tree, rem_new


def _fm_parse_ok(data):
    """A-27 (2026-12-16 18:58): parse-check before write. True when the file has no
    front matter, or its front matter loads with yaml.safe_load and carries at most
    one lifecycle line. The 23:50:56Z union merge of PDF-PANEL-IMAGE-u4p2-P1-ravi-R1
    wrote two lifecycle lines + a broken history list and nothing checked it."""
    m = re.match(rb'^---\n(.*?)\n---\n', data, re.S)
    if not m: return not data.startswith(b'---\n')
    if len(re.findall(rb'^lifecycle:', m.group(1), re.M)) > 1: return False
    try:
        import yaml; yaml.safe_load(m.group(1).decode('utf-8', 'replace')); return True
    except Exception: return False


def moved_merge(rel, local, base, theirs):
    """Pure (selftested). Merge one path the other lead also moved. Job instances go
    through branchsync.instance_resolve (lifecycle-aware, NEVER union) - the moved-head
    path used to --union them, bypassing that rule. Other files keep the 3-way union,
    but any result whose front matter no longer parses is refused (None, why)."""
    import branchsync
    if branchsync._INST_RX.match(rel):
        r = branchsync.instance_resolve(local, base, theirs)
        if r is None: return None, branchsync.instance_conflict_why(local, base, theirs) + ' (no union)'   # MAIN-1958c named reason
        return r[1], 'instance ' + r[0]
    if rel == 'hq/HQ.json':
        # A-68 (2026-12-16 20:27): this path --union-spliced a pretty-printed
        # HQ.json with a compact-appended copy of itself (2,440 identical
        # duplicate messages, stray '},' at line 35017, json.load dead and
        # every hq_append with it). HQ is an append-only id log: merge by
        # id-union only, never textual union; unparseable side -> refuse.
        hu = branchsync.hq_union(theirs, local)
        if hu is None: return None, 'HQ id-union failed (unparseable side or tail shape; no textual union)'
        return hu, 'hq id-union'
    with tempfile.TemporaryDirectory() as d:
        for n, v in (('l', local), ('b', base or b''), ('r', theirs)): open(os.path.join(d, n), 'wb').write(v)
        out = subprocess.run(['git', 'merge-file', '-p', '--union'] + [os.path.join(d, n) for n in 'lbr'], capture_output=True).stdout
    if rel.endswith('.md') and not _fm_parse_ok(out): return None, 'union result front matter unparseable'
    if rel.endswith('.json'):
        try: json.loads(out)
        except Exception: return None, 'union result JSON unparseable'
    return out, 'union'


def selftest_shared_jsonl():
    """Planted 1858x: gap stamps in scope, other jsonl not; both-sides append unions.
    Planted SEAL-BINARY-SYNC (TLDR-1737L): job_instances png/pdf targets pull
    down; binaries elsewhere stay out of scope (never swept)."""
    import branchsync
    why = []
    if not in_scope('hq/gap_stamps.jsonl'): why.append('gap_stamps out of scope')
    if not in_scope('hq/blind_scores.jsonl'): why.append('blind_scores out of scope')
    if not in_scope('hq/asks.jsonl'): why.append('asks out of scope')
    import branchsync as _bs
    if _bs.SHARED_JSONL != SHARED_JSONL: why.append('branchsync SHARED_JSONL != pusher')
    if in_scope('hq/other_local.jsonl'): why.append('arbitrary jsonl swept')
    if not in_scope('job_instances/PDF-LEGIBILITY-U12-noema-R18/render-1.png'): why.append('seal render png out of scope')
    if not in_scope('job_instances/PDF-ASSEMBLE-U12-ravi-REG5/unit-12.pdf'): why.append('seal pdf out of scope')
    if in_scope('context/units/unit-12/render-1.png'): why.append('non-instance png swept')
    if in_scope('hq/blob.pdf'): why.append('non-instance pdf swept')
    base = b'{"ts":"a"}\n'; loc = base + b'{"ts":"L"}\n'; rem = base + b'{"ts":"R"}\n'
    out = branchsync.jsonl_union(rem, loc)
    if out is None or b'"L"' not in out or b'"R"' not in out or out.count(b'"a"') != 1: why.append(f'union wrong {out!r}')
    if branchsync.jsonl_union(rem, b'{broken\n') is not None: why.append('broken local line accepted')
    ok = not why
    print('pusher shared-jsonl selftest', 'PASS 11/11' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1


def selftest_unit_pdf_pull():
    """Planted A-666: context/units/**/*.pdf pulls down (seal target in git,
    missing locally), never sweeps up, size guard caps materialization;
    binaries elsewhere stay out of scope."""
    global L
    import branchsync
    why = []
    if not in_scope('context/units/unit-10/unit-10-APPROVED-v1.pdf'): why.append('unit pdf out of scope')
    if not in_scope('context/units/unit-05/v7work/cand_v7.pdf'): why.append('nested unit pdf out of scope')
    if in_scope('context/units/unit-12/render-1.png'): why.append('unit png swept')
    if in_scope('hq/blob.pdf'): why.append('non-unit pdf swept')
    if sweepable('context/units/unit-10/unit-10-APPROVED-v1.pdf'): why.append('unit pdf sweepable')
    if not unit_pdf_pull_ok('context/units/unit-10/x.pdf', UNIT_PDF_PULL_MAX_BYTES): why.append('at-cap pdf refused')
    if unit_pdf_pull_ok('context/units/unit-10/x.pdf', UNIT_PDF_PULL_MAX_BYTES + 1): why.append('over-cap pdf allowed')
    if not unit_pdf_pull_ok('hq/HQ.json', UNIT_PDF_PULL_MAX_BYTES + 1): why.append('size guard hit non-unit file')
    if branchsync.UNIT_PDF_PULL_MAX_BYTES != UNIT_PDF_PULL_MAX_BYTES: why.append('branchsync cap != pusher cap')
    # drift plant: a small local unit PDF differing from branch is neither
    # swept nor counted unowned (pull-down only)
    with tempfile.TemporaryDirectory(dir=os.path.expanduser('~/workspace/scratch')) as d:
        oldL = L; L = d + '/'
        try:
            os.makedirs(L + 'context/units/unit-01')
            p = L + 'context/units/unit-01/small.pdf'; open(p, 'wb').write(b'%PDF-plant')
            old = time.time() - 3600; os.utime(p, (old, old))
            out, unowned = drift({}, set())
            if out or unowned: why.append(f'drift swept/counted unit pdf out={out} unowned={unowned}')
        finally:
            L = oldL
    ok = not why
    print('pusher unit-pdf-pull selftest', 'PASS 9/9' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1


def selftest_admit_after_conflict():
    """Planted A-1427 replay: oldest group conflict-held, next group oversize
    (HQ.json 2.54 MB > TREE_TEXT_CAP), third small. OLD order (admit, then
    split) gives the held group the first-progress slot and defers the
    oversize group forever; admit_after_split admits the oversize group
    ALONE and defers the small one behind it, held entry stays held."""
    global L
    why = []
    now = time.time()
    with tempfile.TemporaryDirectory(dir=os.path.expanduser('~/workspace/scratch')) as d:
        oldL = L; L = d + '/'
        try:
            def w(rel, data):
                os.makedirs(os.path.dirname(L + rel), exist_ok=True); open(L + rel, 'wb').write(data)
            w('core/jobs/jobs.py', b'x\n'); w('hq/HQ.json', b'h' * 2_540_000); w('hq/small.md', b's\n')
            E = lambda j, files, age: {'job_id': j, 'files': files, 'ts': now - age, 'key': j}
            G = lambda e: (e['job_id'], {'msgs': ['x'], 'author': 'ravi', 'files': set(e['files']),
                                         'deletes': set(), 'entries': [e]}, sorted(e['files']))
            eh = E('TLDR-1105g', ['core/jobs/jobs.py'], 7200)       # conflict-held, oldest
            eo = E('TLDR-OVERSIZE', ['hq/HQ.json'], 3600)           # oversize alone
            es = E('TLDR-SMALL', ['hq/small.md'], 60)
            groups_in = [G(eh), G(eo), G(es)]
            # old order plant: admit first -> held group takes slot, oversize defers
            gd = {j: g for j, g, _ in groups_in}
            og, olater, _ = admit_groups(gd, {}, now=now)
            if [j for j, _, _ in og] != ['TLDR-1105g', 'TLDR-SMALL'] or [e['job_id'] for e in olater] != ['TLDR-OVERSIZE']:
                why.append(f'plant: old order did not starve oversize {[j for j, _, _ in og]} later {[e["job_id"] for e in olater]}')
            groups, later, alarms, held, dropped, notes = admit_after_split(
                groups_in, {'core/jobs/jobs.py'}, {}, now=now)
            if [j for j, _, _ in groups] != ['TLDR-OVERSIZE']:
                why.append(f'oversize not admitted alone {[j for j, _, _ in groups]}')
            if [e['job_id'] for e in later] != ['TLDR-SMALL']: why.append(f'later {[e["job_id"] for e in later]}')
            if [e['job_id'] for e in held] != ['TLDR-1105g'] or dropped: why.append(f'held/dropped {held} {dropped}')
            if not any('CONFLICT-HOLD TLDR-1105g' in n for n in notes): why.append('no hold note')
        finally:
            L = oldL
    ok = not why
    print('pusher admit-after-conflict selftest', 'PASS 5/5' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1

def selftest_moved_merge():
    """Planted A-27 replay: local SUBMITTED vs remote KILLED (moved head) on an instance."""
    def inst(lc, hist):
        return ('---\ninstance_id: X-ravi-R1\nlifecycle: ' + lc + '\nhistory:\n' + ''.join('- ' + h + '\n' for h in hist) + '---\n# body\n').encode()
    h0 = ['t0 PLANNED->PENDING', 't1 CLAIMABLE->CLAIMED by Context-1828']
    base = inst('CLAIMED', h0)
    loc = inst('SUBMITTED', h0 + ['t2 RUNNING->SUBMITTED sealed'])
    rem = inst('KILLED', h0 + ['t3 CLAIMED->KILLED passed kill_at'])
    why = []
    out, w = moved_merge('job_instances/X-ravi-R1.md', loc, base, rem)
    if out != loc: why.append(f'1 sealed local must win over remote KILLED, got {w}')
    if out is not None and not _fm_parse_ok(out): why.append('1b result unparseable')
    # 2. remote further along (DONE) wins
    out, w = moved_merge('job_instances/X-ravi-R1.md', loc, base, inst('DONE', h0 + ['t4 SUBMITTED->DONE']))
    if out is None or b'lifecycle: DONE' not in out: why.append(f'2 remote DONE must win, got {w}')
    # 3. corrupt local (what the old --union produced) -> skip, never written
    bad = b'---\ninstance_id: X\nlifecycle: SUBMITTED\nlifecycle: KILLED\n---\n'
    out, w = moved_merge('job_instances/X-ravi-R1.md', bad, base, rem)
    if out is not None: why.append('3 corrupt local must be skipped')
    # 4. the OLD behaviour really corrupts (proves the plant bites): raw --union of 1
    with tempfile.TemporaryDirectory() as d:
        for n, v in (('l', loc), ('b', base), ('r', rem)): open(os.path.join(d, n), 'wb').write(v)
        raw = subprocess.run(['git', 'merge-file', '-p', '--union'] + [os.path.join(d, n) for n in 'lbr'], capture_output=True).stdout
    if _fm_parse_ok(raw): why.append('4 plant does not bite: raw union stayed parseable')
    # 5. non-instance .md whose union breaks front matter -> refused
    fb = b'---\nk: a\nlist:\n- x\n---\nbody\n'
    fl = b'---\nk: b\nlist:\n- x\n  - y\n---\nbody\n'
    fr = b'---\nk: c\nlist:\n- x\nlifecycle: A\n---\nbody\n'
    out, w = moved_merge('plan/NOTE.md', fl, fb, fr)
    if out is not None and not _fm_parse_ok(out): why.append('5 unparseable union written')
    # 6. plain append-log .md still unions both sides
    out, w = moved_merge('plan/LOG.md', b'a\nb\nL\n', b'a\nb\n', b'a\nb\nR\n')
    if out is None or b'L' not in out or b'R' not in out: why.append(f'6 append log union lost a side ({w})')
    # 7. A-68 replay: HQ.json pretty (theirs) vs compact-appended (local) must
    # id-union, never textual-union splice into duplicate/unparseable shape
    pretty = json.dumps({'messages': [{'id': 'a'}, {'id': 'b'}]}, indent=1).encode()
    compact = b'{\n"messages": [\n{"id": "a"},\n{"id": "b"},\n{"id": "c"}\n ]\n}\n'
    out, w = moved_merge('hq/HQ.json', compact, None, pretty)
    try: ids = [m['id'] for m in json.loads(out)['messages']] if out else []
    except Exception: ids = []
    if ids != ['a', 'b', 'c']: why.append(f'7 HQ merge not id-union {ids} ({w})')
    # 8. A-68 corrupt shape as a side -> refused, never written
    corrupt = pretty[:-3] + b'},\n{"id": "a"}\n]\n  },\n{"id": "d"}\n ]\n}\n'
    out, w = moved_merge('hq/HQ.json', corrupt, None, pretty)
    if out is not None: why.append('8 corrupt HQ side merged instead of refused')
    # 9. other .json whose union breaks parsing -> refused
    out, w = moved_merge('plan/X.json', b'{"a": 1}\n', b'{"a": 0}\n', b'{"a": 2}\n')
    if out is not None:
        try: json.loads(out)
        except Exception: why.append('9 unparseable JSON union written')
    ok = not why
    print('pusher moved-merge selftest', 'PASS 9/9' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1


def log_line(s):
    os.makedirs(HID, exist_ok=True)
    if not os.path.exists(LOGMD):
        open(LOGMD, 'w').write('# gitq pusher log (GITQ-1837) — one line per cycle, EST\n\n')
    open(LOGMD, 'a').write(f'{now_ny():%Y-%m-%d %H:%M:%S} | {s}\n')


def parse_msg(m):
    mm = re.match(r'^([a-z?]+)/([a-z?A-Z-]+):\s*(.*)$', m or '', re.S)
    return (mm.group(1), mm.group(2), mm.group(3).strip()) if mm else ('?', '?', (m or '').strip())


FUTURE_REFUSED = []  # row 10618: job files skipped by plan_batch's future-stamp gate this cycle
REVIEW_REFUSED = []  # row 47437-R: done flips skipped by plan_batch's review-claim gate this cycle
INBOX_REFUSED = []  # row 60084: inbox files skipped by plan_batch's create-only gate this cycle
RESURRECTED_REMOVED = []  # DELETE-LANDING-1250: sync-resurrected queued deletions removed again + landed
DELETES_REFUSED = []  # DELETE-QUEUE: queued deletions skipped this cycle (recreated locally / also queued with content), named in the cycle log
EXPECT = {}  # LANDED-VERIFY-1410: remote path -> blob sha (None = deleted) every gate-passing queued file must have after the push
ALARMS = HID + 'ALARMS.jsonl'

# LANDED-VERIFY-1410 (Hadi 13:54 deviation round 1; Ravi r-1096, Noema n-2209). Diagnosis
# 2026-12-16 14:05: PDF-ASSEMBLE-U13-ravi-R6's pdf/record/panel_map were NOT dropped by the blob
# or tree step (BINARY-ROUTE blobs them fine). The queue entry TLDR-B1325 (4.1 MB unit-13.pdf) sat
# in QUEUE.jsonl from 13:29 with no log line: the per-cycle payload cap counted BINARY bytes
# (which go as separate blob POSTs, never inline in the tree) and file bytes already equal to the
# branch, and the always-requeued conflict-held entries took the first slot, so every group with a
# >2.4 MB file went to `later` every cycle, silently (12 jobs stuck, oldest 11:38). Fix: cap only
# inline text that differs from the last known branch map, binaries on their own budget, oldest
# job first, and a deferral older than DEFER_ALARM_S writes an alarm. After each landed commit the
# new tree is read once and every gate-passing queued path must carry its expected blob sha, else
# its entry stays in the queue and an alarm line is written.
TREE_TEXT_CAP = 2_400_000       # unchanged source: one create-tree <= ~2.4 MB inline (original cap)
BLOB_BYTES_CAP = 40_000_000     # binary bytes per cycle (one base64 blob POST each; GitHub blob limit 100 MB)
DEFER_ALARM_S = 900             # a job deferred by the payload cap for >15 min (5+ cycles) is an alarm, not a wait


def write_alarm(kind, detail, path=None):
    rec = {'at': now_ny().isoformat(), 'kind': kind, **detail}
    try:
        with open(path or ALARMS, 'a') as f: f.write(json.dumps(rec) + '\n')
    except OSError: pass
    return rec


def group_payload(rels, rem_hint, seen=()):
    """(inline_text_bytes, binary_bytes) a group would really send: files equal to the last known
    branch blob send nothing; binaries go as blob POSTs, never inline in the tree. Paths in
    `seen` (already admitted in this batch) send nothing again: plan_batch pushes a path
    touched by several jobs once, so counting it per group (TLDR-1542land, 2026-12-18:
    hq/asks.jsonl 947 KB in ~15 queued groups) charged the 2.4 MB tree cap ~15x for one
    inline file and deferred every asks-bearing group behind the two oldest seal-held ones."""
    text = binb = 0
    for r in rels:
        if r in seen: continue
        p = L + r
        if not os.path.isfile(p): continue
        d = open(p, 'rb').read()
        if rem_hint.get(PRE + r) == blob_sha(d): continue
        try: d.decode(); text += len(d)
        except UnicodeDecodeError: binb += len(d)
    return text, binb


def admit_groups(groups_d, rem_hint, now=None):
    """Pure-ish (reads local files). Oldest job first; the first job is always admitted (progress);
    others wait if inline text or blob bytes would pass their caps. Returns
    (groups, later_entries, defer_alarms) where defer_alarms = [(job_id, age_s, text, bin)]."""
    now = now or time.time()
    order = sorted(groups_d.items(), key=lambda kv: min((e.get('ts', now) for e in kv[1]['entries']), default=now))
    groups, later, alarms, tsz, bsz, seen = [], [], [], 0, 0, set()
    for j, g in order:
        t, b = group_payload(g['files'], rem_hint, seen)
        if groups and (tsz + t > TREE_TEXT_CAP or bsz + b > BLOB_BYTES_CAP):
            later += g['entries']
            age = now - min((e.get('ts', now) for e in g['entries']), default=now)
            if age > DEFER_ALARM_S: alarms.append((j, int(age), t, b))
            continue
        groups.append((j, g, sorted(g['files']))); tsz += t; bsz += b; seen.update(g['files'])
    return groups, later, alarms


def admit_after_split(groups, skip, rem_hint, now=None):
    """A-1427: split conflict-held groups out BEFORE payload admission.

    admit_groups always admits its first group (the progress slot). When
    admission ran before split_conflicted, a permanently conflict-held group
    (TLDR-1105g) took that slot every cycle and every oversize group behind
    it (HQ.json 2.54 MB > TREE_TEXT_CAP) deferred forever: it could never be
    first, and never fit beside the held group. Splitting first means the
    oldest LANDABLE group takes the slot; an oversize group admitted first
    lands alone (everything after it defers on the cap). Returns
    (groups, later_entries, defer_alarms, held_entries, dropped_entries, notes);
    later entries already held for conflict are not duplicated."""
    groups, held, dropped, notes = split_conflicted(groups, skip, now=now)
    groups_d = {j: {**g, 'files': set(rels)} for j, g, rels in groups}
    groups, later, alarms = admit_groups(groups_d, rem_hint, now=now)
    later = [e for e in later if e not in held]
    return groups, later, alarms, held, dropped, notes


def verify_landed(tree_map, expected, batch_entries):
    """Pure. tree_map: remote path -> blob sha read from the NEW tree. expected: path -> sha / None.
    batch_entries: queue entries this batch tried to land. Returns (bad_paths {rp: (want, got)},
    done_entries, bad_entries). An entry is bad if any of its files that passed the gates is
    missing or carries another blob in the new tree."""
    bad = {}
    for rp, want in expected.items():
        got = tree_map.get(rp)
        if got != want: bad[rp] = (want, got)
    done, keep = [], []
    for e in batch_entries:
        rps = [PRE + r for r in e.get('files', []) + e.get('deletes', [])]
        (keep if any(rp in bad for rp in rps) else done).append(e)
    return bad, done, keep
INBOX_RE = re.compile(r'^hq/inbox_(?:ravi|noema)/[^/]+\.md$')
SUBMIT_RE = re.compile(r'^([A-Za-z0-9][A-Za-z0-9._-]*)-submit\.md$')


def inbox_create_only_offender(rel, rem, data):
    """GATE-INBOX-ID-TAIL-1947 (row 60084): lead inbox files are create-only.
    n-1603 was minted twice in one minute (main + liaison); main's commit
    overwrote liaison's file because the id was checked at fetch head, not
    commit head. rem here IS the commit-head map plan_batch pushes onto, so
    a same-id file already at head with different bytes refuses; a fresh id
    (absent at head) and an identical re-push pass. Author renumbers."""
    if not INBOX_RE.match(rel):
        return False
    # SUBMIT-RECORD-1320: <instance_id>-submit.md is that instance's own
    # deliverable (identity-locked in its target_files), not a numbered note.
    # A reseal/redo rewrites it; refusing it stranded ~20 seals per cycle
    # (gitq LOG 13:20). Exempt only when the instance file exists; a stray
    # '-submit.md' with no instance stays create-only.
    m = SUBMIT_RE.match(os.path.basename(rel))
    if m and os.path.exists(L + 'job_instances/' + m.group(1) + '.md'):
        return False
    cur = rem.get(PRE + rel)
    return cur is not None and cur != blob_sha(data)


def selftest_inbox_create_only():
    """Planted (row 60084): duplicate id at commit head refused, fresh id
    passes, identical re-push is a no-op, non-inbox overwrite untouched."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            os.makedirs(L + 'hq/inbox_noema'); os.makedirs(L + 'hq/inbox_ravi')
            open(L + 'hq/inbox_noema/n-9999.md', 'w').write('main duplicate\n')
            open(L + 'hq/inbox_noema/n-10000.md', 'w').write('fresh\n')
            open(L + 'hq/inbox_ravi/r-9999.md', 'w').write('same\n')
            open(L + 'hq/OTHER.md', 'w').write('edited\n')
            os.makedirs(L + 'job_instances')
            open(L + 'job_instances/T-U1-ravi-R2.md', 'w').write('inst\n')
            open(L + 'hq/inbox_ravi/T-U1-ravi-R2-submit.md', 'w').write('reseal\n')
            open(L + 'hq/inbox_ravi/NOINST-submit.md', 'w').write('stray\n')
            rem = {PRE + 'hq/inbox_ravi/T-U1-ravi-R2-submit.md': blob_sha(b'first seal\n'),
                   PRE + 'hq/inbox_ravi/NOINST-submit.md': blob_sha(b'orig\n'),
                   PRE + 'hq/inbox_noema/n-9999.md': blob_sha(b'liaison original\n'),
                   PRE + 'hq/inbox_ravi/r-9999.md': blob_sha(b'same\n'),
                   PRE + 'hq/OTHER.md': blob_sha(b'old\n')}
            rels = ['hq/inbox_noema/n-9999.md', 'hq/inbox_noema/n-10000.md',
                    'hq/inbox_ravi/r-9999.md', 'hq/OTHER.md',
                    'hq/inbox_ravi/T-U1-ravi-R2-submit.md', 'hq/inbox_ravi/NOINST-submit.md']
            items, ledger, _, _ = plan_batch(
                [('GATE-INBOX-ID-TAIL-1947', {'msgs': ['gate/done-unreviewed: t'], 'author': 'ravi', 'entries': []}, rels)],
                [], rem)
            ok = (PRE + 'hq/inbox_noema/n-9999.md' not in items
                  and INBOX_REFUSED == ['hq/inbox_noema/n-9999.md', 'hq/inbox_ravi/NOINST-submit.md']
                  and items.get(PRE + 'hq/inbox_ravi/T-U1-ravi-R2-submit.md') == 'reseal\n'
                  and items.get(PRE + 'hq/inbox_noema/n-10000.md') == 'fresh\n'
                  and PRE + 'hq/inbox_ravi/r-9999.md' not in items
                  and items.get(PRE + 'hq/OTHER.md') == 'edited\n')
            print('pusher inbox-create-only selftest', 'PASS' if ok else f'FAIL items={sorted(items)} refused={INBOX_REFUSED}')
            return 0 if ok else 1
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev


def selftest_stamp_isolate():
    """Planted (PUSHER-STAMP-ISOLATE-0426): one held file carrying a future
    body stamp + one clean job -> clean file is in items (lands same cycle),
    offender skipped + named in FUTURE_REFUSED; old behaviour put both in the
    tree and gh's payload gate refused the whole batch."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            os.makedirs(L + 'jobs/ctx')
            fut = (now_ny() + datetime.timedelta(hours=2)).strftime('%H:%M')
            open(L + 'jobs/ctx/99999.md', 'w').write(f'---\nstatus: done\n---\ndone {fut} PLANTED\n')
            open(L + 'clean.md', 'w').write('clean\n')
            items, ledger, _, _ = plan_batch(
                [('HELD-1', {'msgs': ['x/done: t'], 'author': 'ravi', 'entries': []}, ['jobs/ctx/99999.md']),
                 ('CLEAN-1', {'msgs': ['x/done: t'], 'author': 'ravi', 'entries': []}, ['clean.md'])],
                [], {})
            ok = (items.get(PRE + 'clean.md') == 'clean\n'
                  and PRE + 'jobs/ctx/99999.md' not in items
                  and len(FUTURE_REFUSED) == 1 and '99999' in FUTURE_REFUSED[0]
                  and [e['job_id'] for e in ledger] == ['CLEAN-1'])
            print('pusher stamp-isolate selftest', 'PASS' if ok else f'FAIL items={sorted(items)} refused={FUTURE_REFUSED}')
            return 0 if ok else 1
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev


def selftest_seal_atomic():
    """Planted SEALATOMIC (A-384) replay of the PDF-LEGIBILITY-U10-ravi-R15 split: CLAIM job queued with
    the instance .md only, worker has already sealed it SUBMITTED locally with checklist + render PNG +
    submit.md; seal job not yet queued. (1) targets are pulled into the CLAIM commit beside the instance;
    (2) a target missing locally -> instance HELD, not landed; (3) a non-sealed (CLAIMED) instance lands
    alone, no pulls; (4) a target refused by the future-stamp gate pulls the instance back out;
    (5) targets already equal on the branch are not re-sent. A-474 conditional targets both ways:
    (6) counted_overlays: [] + overlay-spec/record missing -> lands (condition does not apply);
    (7) counted_overlays non-empty + overlay-spec missing -> HELD (condition applies);
    (8) conditional_targets absent outcome proven in evidence + path missing -> lands;
    (9) conditional_targets present outcome + path missing -> HELD;
    (10) conditional_targets neither outcome proven + path missing -> HELD (fail-closed);
    (11) A-977 counted_overlays [] + ref_kind draft_brief + mask/spec/record missing -> lands;
    (12) A-977 ref_kind approved_panel + mask missing -> HELD (mask binds)."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    iid = 'PDF-LEGIBILITY-U10-ravi-R15'
    def inst(lc, extra_targets=(), extra_fm=''):
        return ('---\nid: %s\nlifecycle: %s\ntarget_files:\n- plans/job_instances/%s.md\n'
                '- plans/job_instances/%s/checklist.json\n- plans/job_instances/%s/render-1.png\n'
                '- plans/job_instances/%s.files/submit.md\n%sother: x\n%s---\nbody\n') % (
                    iid, lc, iid, iid, iid, iid,
                    ''.join('- plans/%s\n' % t for t in extra_targets), extra_fm)
    why = []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            os.makedirs(L + 'job_instances/' + iid); os.makedirs(L + 'job_instances/' + iid + '.files')
            ir = 'job_instances/%s.md' % iid
            ck, png, sub = ('job_instances/%s/checklist.json' % iid, 'job_instances/%s/render-1.png' % iid,
                            'job_instances/%s.files/submit.md' % iid)
            open(L + ir, 'w').write(inst('SUBMITTED'))
            open(L + ck, 'w').write('{"pass": 22}\n'); open(L + png, 'wb').write(b'\x89PNG\r\n\x1a\n\xff\xfe')
            open(L + sub, 'w').write('submit\n')
            claim = [('CLAIM-Context-1246', {'msgs': ['catalog/done: claim'], 'author': 'ravi', 'entries': []}, [ir])]
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if not all(PRE + r in items for r in (ir, ck, png, sub)): why.append(f'(1) not atomic: {sorted(items)}')
            if not ledger or set(ledger[0]['files']) != {ir, ck, png, sub}: why.append(f'(1) ledger {ledger}')
            # (5) targets already on branch: nothing re-sent
            rem5 = {PRE + r: blob_sha(open(L + r, 'rb').read()) for r in (ck, png, sub)}
            items, ledger, _, _ = plan_batch(list(claim), [], rem5)
            if sorted(items) != [PRE + ir]: why.append(f'(5) resent {sorted(items)}')
            # (2) target missing -> held
            os.remove(L + png)
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any(ir in x for x in SEAL_HELD): why.append(f'(2) landed without output {sorted(items)} held={SEAL_HELD}')
            open(L + png, 'wb').write(b'\x89PNG\r\n\x1a\n\xff\xfe')
            # (3) CLAIMED instance lands alone
            open(L + ir, 'w').write(inst('CLAIMED'))
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if sorted(items) != [PRE + ir] or SEAL_PULLED: why.append(f'(3) {sorted(items)} pulled={SEAL_PULLED}')
            # (4) target refused by per-file gate -> instance pulled back out
            open(L + ir, 'w').write(inst('DONE'))
            gitq.future_updated_offenders = lambda rels: [r for r in rels if r == ck]
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any('refused' in x for x in SEAL_HELD): why.append(f'(4) {sorted(items)} held={SEAL_HELD}')
            if any(ir in e['files'] for e in ledger): why.append(f'(4) ledger still lists instance {ledger}')
            gitq.future_updated_offenders = lambda rels: []
            # (6) A-474: counted_overlays [] -> overlay-spec/record never produced, must not hold
            spec, rec = ('job_instances/%s/overlay-spec.json' % iid,
                         'job_instances/%s/overlay-record.json' % iid)
            open(L + ir, 'w').write(inst('DONE', (spec, rec),
                'counted_overlays: []\n'
                'overlay_spec_file: plans/%s\noverlay_record_file: plans/%s\n' % (spec, rec)))
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if not all(PRE + r in items for r in (ir, ck, png, sub)) or SEAL_HELD:
                why.append(f'(6) counted-empty held {sorted(items)} held={SEAL_HELD}')
            # (7) A-474: counted_overlays non-empty -> overlay targets bind, missing holds
            open(L + ir, 'w').write(inst('DONE', (spec, rec),
                'counted_overlays:\n- element: arrow\n  count_key: rig_arrow_count\n'
                'overlay_spec_file: plans/%s\noverlay_record_file: plans/%s\n' % (spec, rec)))
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any(spec in x for x in SEAL_HELD):
                why.append(f'(7) counted-nonempty landed without overlay {sorted(items)} held={SEAL_HELD}')
            # (8)-(10) A-474: declared conditional_targets vs evidence outcome
            pack, ev = 'shared/approved_units/unit-06.pdf', 'context/units/unit-06/STAMPS.md'
            os.makedirs(L + 'context/units/unit-06', exist_ok=True)
            cond_fm = ('conditional_targets:\n- path: plans/%s\n  evidence_file: plans/%s\n'
                       '  present_if_regex: \\| 100 \\| 100 \\| FINAL \\|\n'
                       '  absent_if_regex: \\| 100 \\| \\d+ \\| REJECT \\|\n' % (pack, ev))
            open(L + ir, 'w').write(inst('DONE', (pack,), cond_fm))
            open(L + ev, 'w').write('| 100 | 82 | REJECT |\n')
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir not in items or SEAL_HELD:
                why.append(f'(8) conditional-absent held {sorted(items)} held={SEAL_HELD}')
            open(L + ev, 'w').write('| 100 | 100 | FINAL |\n')
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any(pack in x for x in SEAL_HELD):
                why.append(f'(9) conditional-present landed without pack {sorted(items)} held={SEAL_HELD}')
            open(L + ev, 'w').write('| 80 | 80 | STAMP |\n')
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any(pack in x for x in SEAL_HELD):
                why.append(f'(10) conditional-unproven landed {sorted(items)} held={SEAL_HELD}')
            # (11) A-977: counted [] + draft_brief -> mask/spec/record never produced, must not hold (REG11-R)
            mask = 'job_instances/%s/P1-mask.png' % iid
            open(L + ir, 'w').write(inst('IN_REVIEW', (mask, spec, rec),
                'counted_overlays: []\nref_kind: draft_brief\n'
                'overlay_mask_file: plans/%s\noverlay_spec_file: plans/%s\noverlay_record_file: plans/%s\n' % (mask, spec, rec)))
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if not all(PRE + r in items for r in (ir, ck, png, sub)) or SEAL_HELD:
                why.append(f'(11) draft-brief conditional held {sorted(items)} held={SEAL_HELD}')
            # (12) A-977: approved_panel -> mask binds, missing holds (spec/record still dropped)
            open(L + ir, 'w').write(inst('IN_REVIEW', (mask, spec, rec),
                'counted_overlays: []\nref_kind: approved_panel\n'
                'overlay_mask_file: plans/%s\noverlay_spec_file: plans/%s\noverlay_record_file: plans/%s\n' % (mask, spec, rec)))
            items, ledger, _, _ = plan_batch(list(claim), [], {})
            if PRE + ir in items or not any(mask in x for x in SEAL_HELD):
                why.append(f'(12) approved-panel mask landed {sorted(items)} held={SEAL_HELD}')
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev
    print('pusher seal-atomic selftest', 'PASS 12/12' if not why else 'FAIL ' + '; '.join(why))
    return 0 if not why else 1


def selftest_stamp_regress():
    """Planted (STAMPREGRESS A-383/A-367): replay OPS-LANE-WAKEUP-noema-R4 --
    head review.by ravi-Context-agent at 15:26Z, stale local Execute-agent
    15:15Z queued -> refused, named, rest of batch lands. Also: stamp dropped
    refused; same reviewer older at refused; different reviewer with a
    strictly newer at passes (later re-review supersedes); same stamp body
    edit passes; first stamp over an unstamped head passes; head blob cache
    miss on a stamped local refuses; non-instance file untouched."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    def inst(by=None, at=None, lc='DONE', body='body'):
        rev = f"review:\n  by: {by}\n  verdict: 'yes'\n  at: '{at}'\n" if by else ''
        return f"---\ninstance_id: X\nlifecycle: {lc}\n{rev}---\n{body}\n".encode()
    head = inst('ravi-Context-agent', '2026-12-17T15:26:00+00:00')
    cases = [
        ('A-367 replay older+different', inst('Execute-agent', '2026-12-17T15:15:46+00:00'), head, False),
        ('stamp dropped', inst(None, None, lc='SUBMITTED'), head, False),
        ('same by older at', inst('ravi-Context-agent', '2026-12-17T15:00:00+00:00'), head, False),
        ('different by, no at', inst('Execute-agent', ''), head, False),
        ('different by newer at', inst('noema', '2026-12-17T16:00:00+00:00'), head, True),
        ('same stamp body edit', inst('ravi-Context-agent', '2026-12-17T15:26:00+00:00', body='body v2'), head, True),
        ('first stamp, unstamped head', inst('ravi', '2026-12-17T15:26:00+00:00'), inst(None, None, lc='SUBMITTED'), True),
        ('fallback label flip, same stamp',
         inst('ravi-Context-agent', '2026-12-17T15:26:00+00:00').replace(b'lifecycle: DONE\n', b'lifecycle: DONE\nreviewed_by_fallback: execute after ?m deadline\n'),
         head.replace(b'lifecycle: DONE\n', b'lifecycle: DONE\nreviewed_by_fallback: context after ?m deadline\n'), False),
    ]
    why = []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            os.makedirs(L + 'job_instances')
            rel = 'job_instances/OPS-LANE-WAKEUP-noema-R4.md'
            open(L + 'clean.md', 'w').write('clean\n')
            for name, local, remote, should_land in cases:
                open(L + rel, 'wb').write(local)
                rsha = blob_sha(remote); open(CACHE + rsha, 'wb').write(remote)
                g = [('PLANTED-STAMP', {'msgs': ['x/done: y'], 'author': 'ravi', 'entries': []}, [rel, 'clean.md'])]
                items, ledger, _, _ = plan_batch(list(g), [], {PRE + rel: rsha})
                landed = PRE + rel in items
                if landed != should_land: why.append(f'{name}: landed={landed} want={should_land} refused={STAMP_REFUSED}')
                if PRE + 'clean.md' not in items: why.append(f'{name}: clean file held with it')
                if not should_land and not any(rel in x for x in STAMP_REFUSED): why.append(f'{name}: refusal unnamed')
            # cache miss on a stamped local: refuse rather than push blind
            open(L + rel, 'wb').write(inst('Execute-agent', '2026-12-17T15:15:46+00:00'))
            g = [('PLANTED-STAMP', {'msgs': ['x/done: y'], 'author': 'ravi', 'entries': []}, [rel])]
            items, _, _, _ = plan_batch(list(g), [], {PRE + rel: 'f' * 40})
            if PRE + rel in items or not any('not in cache' in x for x in STAMP_REFUSED):
                why.append(f'cache-miss: items={sorted(items)} refused={STAMP_REFUSED}')
            # non-instance path never gated
            if stamp_offender('hq/note.md', {PRE + 'hq/note.md': blob_sha(head)}, inst('Execute-agent', '2026-12-17T15:15:46+00:00')):
                why.append('non-instance gated')
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev
    n = len(cases) + 2
    print('pusher stamp-regress selftest', f'PASS {n}/{n}' if not why else 'FAIL ' + '; '.join(why))
    return 0 if not why else 1


def selftest_delete():
    """Planted (DELETE-QUEUE): queued deletion of a remote path -> items None
    + land() tree entry sha:null (fake api, no GitHub); recreated-locally and
    also-queued-with-content deletions refused by name; already-gone is a
    no-op; normal add unchanged."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            os.makedirs(L + 'job_types/tldr')
            open(L + 'keep.md', 'w').write('# keep v2\n')
            open(L + 'recreated.md', 'w').write('# back\n')
            # DELETE-LANDING-1250 planted: rm + queue, then a sync pull-down wrote the
            # branch bytes back before this cycle (the 12:42 -> 12:45 sequence)
            open(L + 'job_types/tldr/TLDR-LANE.md', 'w').write('# lane draft\n')
            # job_types/tldr/TLDR-MAIN.md and gone.md stay missing locally
            rem = {PRE + 'keep.md': blob_sha(b'# keep v1\n'),
                   PRE + 'job_types/tldr/TLDR-MAIN.md': blob_sha(b'# draft\nline2\n'),
                   PRE + 'recreated.md': blob_sha(b'# old\n'),
                   PRE + 'job_types/tldr/TLDR-LANE.md': blob_sha(b'# lane draft\n')}
            groups = [('PLANTED-DELETE',
                       {'msgs': ['report/done: planted'], 'author': 'ravi', 'entries': [],
                        'deletes': ['job_types/tldr/TLDR-MAIN.md', 'job_types/tldr/TLDR-LANE.md', 'recreated.md', 'gone.md', 'keep.md']},
                       ['keep.md'])]
            items, ledger, (ta, td), _ = plan_batch(groups, [], rem)
            calls = []
            def fake_api(method, path, body=None):
                calls.append((method, path, body))
                if path.endswith('/git/trees'): return 201, {'sha': 'tree-sha'}
                return 201, {'sha': 'commit-sha', 'author': {'name': 'ravi'},
                             'committer': {'name': 'ravi'}}
            land(fake_api, 'head-sha', 'base-tree', items, 'planted')
            tree_entries = {e['path']: e for e in calls[0][2]['tree']}
            del_entry = tree_entries.get(PRE + 'job_types/tldr/TLDR-MAIN.md', {})
            ok = (items.get(PRE + 'job_types/tldr/TLDR-MAIN.md', 'x') is None
                  and del_entry.get('sha') is None and 'content' not in del_entry
                  and items.get(PRE + 'keep.md') == '# keep v2\n'
                  and PRE + 'recreated.md' not in items and PRE + 'gone.md' not in items
                  and items.get(PRE + 'job_types/tldr/TLDR-LANE.md', 'x') is None
                  and tree_entries.get(PRE + 'job_types/tldr/TLDR-LANE.md', {}).get('sha', 'x') is None
                  and not os.path.exists(L + 'job_types/tldr/TLDR-LANE.md')
                  and RESURRECTED_REMOVED == ['job_types/tldr/TLDR-LANE.md']
                  and ledger and ledger[0]['deletes'] == ['job_types/tldr/TLDR-LANE.md', 'job_types/tldr/TLDR-MAIN.md']
                  and any('recreated.md' in r for r in DELETES_REFUSED)
                  and any('keep.md' in r for r in DELETES_REFUSED))
            print('pusher delete selftest', 'PASS' if ok else
                  f'FAIL items={ {k: v for k, v in items.items()} } refused={DELETES_REFUSED} tree={tree_entries}')
            return 0 if ok else 1
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev


SEALED_STATES = ('SUBMITTED', 'IN_REVIEW', 'DONE')
SEAL_HELD = []   # SEALATOMIC (A-384): sealed instance files held this cycle (a target missing locally)
SEAL_PULLED = [] # SEALATOMIC (A-384): target files pulled into the batch beside their sealed instance
STAMP_REFUSED = []  # STAMPREGRESS (A-383/A-367): instance files refused this cycle (review stamp regresses vs head)
_INST_RE = re.compile(r'^job_instances/[^/]+\.md$')


def _review_stamp(data):
    """(by, at_raw, at_dt|None) from the front-matter review: block, or None.
    at_dt is timezone-aware when the stamp parses (ISO, Z, or 'YYYY-MM-DD HH:MM[:SS] [EST|EDT|UTC]';
    naive stamps are read as UTC so both sides compare the same way)."""
    try: t = data.decode()
    except (UnicodeDecodeError, AttributeError): return None
    m = re.search(r'^---\n(.*?)\n---', t, re.S)
    fm = m.group(1) if m else ''
    rm = re.search(r'^review:[ \t]*\n((?:[ \t]+[^\n]*\n?)+)', fm, re.M)
    if not rm: return None
    kv = {}
    for line in rm.group(1).splitlines():
        km = re.match(r'^[ \t]+(by|at|verdict):[ \t]*(.*?)[ \t]*$', line)
        if km and km.group(1) not in kv:
            kv[km.group(1)] = km.group(2).strip('\'"')
    if not kv.get('by') and not kv.get('at'): return None
    at_raw, at_dt = kv.get('at', ''), None
    s = at_raw.replace('Z', '+00:00')
    s = re.sub(r'\s+(EST|EDT|UTC)$', lambda z: {'EST': '-05:00', 'EDT': '-04:00', 'UTC': '+00:00'}[z.group(1)], s)
    try: at_dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
            try: at_dt = datetime.datetime.strptime(s, fmt); break
            except ValueError: pass
    if at_dt is not None and at_dt.tzinfo is None:
        at_dt = at_dt.replace(tzinfo=datetime.timezone.utc)
    return (kv.get('by', ''), at_raw, at_dt)


def stamp_regression(local, remote):
    """STAMPREGRESS (A-383/A-367). Pure. Why pushing `local` over the head
    bytes `remote` would regress a job instance's review stamp, or None.
    Replay: OPS-LANE-WAKEUP-noema-R4 landed review.by ravi-Context-agent
    at 15:26Z, then a stale local copy carrying Execute-agent 15:15Z was
    queued and pushed over it (remote == base, so reconcile let the queued
    file through; star 38->37). Refused: head carries a review stamp and
    local drops it, local review.at is older, or review.by differs without
    a strictly newer local review.at (a later re-review by another lane
    still supersedes; an older-or-undated different reviewer never does)."""
    rs = _review_stamp(remote)
    if rs is None: return None
    ls = _review_stamp(local)
    if ls is None:
        return f'review stamp dropped (head by {rs[0]} at {rs[1]}, local has none)'
    if rs[2] is not None and ls[2] is not None and ls[2] < rs[2]:
        return f'review.at regresses {rs[1]} -> {ls[1]} (by {rs[0]} -> {ls[0]})'
    if ls[0] != rs[0] and not (ls[2] is not None and rs[2] is not None and ls[2] > rs[2]):
        return f'review.by changes on stamped instance {rs[0]} -> {ls[0]} without a newer review.at ({rs[1]} -> {ls[1] or "none"})'
    # A-367 also flipped reviewed_by_fallback (context -> execute) beside the
    # stamp; the label is part of the stamp record, same newer-at exception.
    def _fb(d):
        m = re.search(rb'^reviewed_by_fallback:[ \t]*(.*?)[ \t]*$', d, re.M)
        return m.group(1).decode(errors='replace').strip('\'"') if m else ''
    rfb, lfb = _fb(remote), _fb(local)
    if rfb and lfb != rfb and not (ls[2] is not None and rs[2] is not None and ls[2] > rs[2]):
        return f'reviewed_by_fallback changes {rfb!r} -> {lfb!r} without a newer review.at'
    return None


def stamp_offender(rel, rem, data):
    """STAMPREGRESS gate for plan_batch: the refusal reason for pushing
    local `data` at `rel` onto head map `rem`, or None. Head bytes come
    from the blob cache snapshot() fills each cycle; a cache miss on an
    instance that itself carries a review stamp refuses (cannot prove no
    regression; next cycle's snapshot fetches it) instead of pushing blind."""
    if not _INST_RE.match(rel): return None
    cur = rem.get(PRE + rel)
    if cur is None or cur == blob_sha(data): return None
    if os.path.exists(CACHE + cur):
        return stamp_regression(data, open(CACHE + cur, 'rb').read())
    if _review_stamp(data) is not None:
        return 'head blob not in cache, cannot prove review stamp does not regress'
    return None


LIVE_DELETE_STATES = ('CLAIMED', 'RUNNING', 'SUBMITTED', 'IN_REVIEW')

def delete_live_offender(rel, rem):
    """DELETE-LIVE GATE (W1DEL-1556a/1557a, 2026-12-17): the queued delete
    batch deleted OPS-LANE-WAKEUP-ravi-R6 in batch 8e82184f1 while its head
    lifecycle was CLAIMED by Context-1555 (claim landed one batch earlier);
    the worker's seal then hit FileNotFound. Authoritative half of the gate:
    plan_batch reads the LIVE head map `rem`, so a claim landing between
    queue and push is still caught. Head bytes come from the blob cache
    snapshot() fills each cycle; a cache miss on an instance refuses
    (cannot prove it is not live; snapshot fetches missing-locally blobs,
    so it self-heals next cycle) instead of deleting blind -- the
    stamp_offender precedent. BLOCKED/HELD/CLAIMABLE/PENDING/DONE delete
    normally (batch-flaw rule). Returns the refusal reason or None."""
    if not _INST_RE.match(rel): return None
    cur = rem.get(PRE + rel)
    if cur is None: return None   # already gone on the branch: goal state holds
    if not os.path.exists(CACHE + cur):
        return 'head blob not in cache, cannot prove instance is not live; delete held one cycle'
    t = open(CACHE + cur, errors='ignore').read()
    m = re.search(r'^---\n(.*?)\n---', t, re.S)
    fm = m.group(1) if m else t[:4000]
    lc = re.search(r'^lifecycle:\s*["\']?([A-Z_]+)', fm, re.M)
    if lc and lc.group(1) in LIVE_DELETE_STATES:
        by = re.search(r'^claimed_by:\s*["\']?([^"\'\n]*)', fm, re.M)
        return (f'fresh lifecycle {lc.group(1)} claimed_by {(by.group(1).strip() if by else "") or "?"} '
                f'at head; a live instance is never deleted under its worker (W1DEL-1557a)')
    return None


def selftest_delete_live():
    """Planted both ways (DELETE-LIVE): CLAIMED + cache-miss instance deletes
    refused by name and absent from items/ledger; BLOCKED/CLAIMABLE instance
    and non-instance deletes land as items None."""
    global L, CACHE
    import tempfile as _tf
    old_L, old_CACHE = L, CACHE
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; os.makedirs(CACHE)
            def plant(rel, lc, by='', cache=True):
                data = f"---\ninstance_id: {rel}\nlifecycle: {lc}\nclaimed_by: {by}\n---\nbody\n".encode()
                sha = blob_sha(data)
                if cache: open(CACHE + sha, 'wb').write(data)
                return sha
            rem = {PRE + 'job_instances/LIVE-ravi-R6.md': plant('LIVE-ravi-R6', 'CLAIMED', 'Context-1555'),
                   PRE + 'job_instances/REV-ravi-R1.md': plant('REV-ravi-R1', 'IN_REVIEW', 'TestB-1'),
                   PRE + 'job_instances/MISS-ravi-R1.md': plant('MISS-ravi-R1', 'CLAIMABLE', cache=False),
                   PRE + 'job_instances/DEAD-ravi-R1.md': plant('DEAD-ravi-R1', 'BLOCKED', 'TestB-0'),
                   PRE + 'job_instances/FREE-ravi-R1.md': plant('FREE-ravi-R1', 'CLAIMABLE'),
                   PRE + 'hq/note.md': blob_sha(b'# note\n')}
            dels = ['job_instances/LIVE-ravi-R6.md', 'job_instances/REV-ravi-R1.md',
                    'job_instances/MISS-ravi-R1.md', 'job_instances/DEAD-ravi-R1.md',
                    'job_instances/FREE-ravi-R1.md', 'hq/note.md']
            groups = [('PLANTED-DELETE-LIVE',
                       {'msgs': ['report/done: planted'], 'author': 'ravi', 'entries': [],
                        'deletes': dels}, [])]
            items, ledger, (ta, td), _ = plan_batch(groups, [], rem)
            ok = (PRE + 'job_instances/LIVE-ravi-R6.md' not in items
                  and PRE + 'job_instances/REV-ravi-R1.md' not in items
                  and PRE + 'job_instances/MISS-ravi-R1.md' not in items
                  and items.get(PRE + 'job_instances/DEAD-ravi-R1.md', 'x') is None
                  and items.get(PRE + 'job_instances/FREE-ravi-R1.md', 'x') is None
                  and items.get(PRE + 'hq/note.md', 'x') is None
                  and ledger and ledger[0]['deletes'] == ['hq/note.md',
                      'job_instances/DEAD-ravi-R1.md', 'job_instances/FREE-ravi-R1.md']
                  and any('LIVE-ravi-R6' in r and 'CLAIMED' in r and 'Context-1555' in r
                          for r in DELETES_REFUSED)
                  and any('MISS-ravi-R1' in r and 'not in cache' in r for r in DELETES_REFUSED))
            print('pusher delete-live selftest', 'PASS' if ok else
                  f'FAIL items={list(items)} refused={DELETES_REFUSED} ledger={ledger}')
            return 0 if ok else 1
    finally:
        L, CACHE = old_L, old_CACHE
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev


def _seal_conditional_drops(rel, fm):
    """A-474: target_files entries that bind only under a condition this instance
    proves does NOT apply, as plans-relative rels. Fail-closed: anything unproven
    (non-empty/unparseable condition, missing evidence, neither/both outcomes)
    stays binding, so an applicable-but-missing target still holds the seal.
    (1) PDF-PANEL-IMAGE counted overlay: overlay-spec/record are minted into
    target_files unconditionally, but are only produced when counted_overlays is
    non-empty; with counted_overlays: [] the plate IS the image (v9 path) and no
    spec/record ever exists -- PDF-PANEL-IMAGE-U11S2P4-ravi-REG5 (DONE) was held
    every cycle for the missing overlay-spec.json. The overlay mask is likewise
    conditional: produced only for ref_kind approved_panel (composite step);
    draft_brief (plate, or plate + counted overlay) never makes one --
    PDF-PANEL-IMAGE-U6S1P1-noema-REG11-R (counted_overlays [], draft_brief)
    was held for P1-mask.png + spec/record (A-977).
    (2) Declared conditional_targets [{path, evidence_file, present_if_regex,
    absent_if_regex}] (commit_check outcome-conditional, PDF-FINAL100): drop the
    path only when the local evidence file proves the absent outcome and not the
    present one (REJECT seal: pack/MANIFEST/changelog must stay untouched)."""
    drops = set()
    if re.search(r'^counted_overlays:[ \t]*\[\][ \t]*(?:#.*)?$', fm, re.M):
        for fld in ('overlay_spec_file', 'overlay_record_file'):
            m = re.search(r'^%s:[ \t]*(\S+)' % fld, fm, re.M)
            if m:
                v = m.group(1).strip('"\'')
                if v.startswith('plans/'): drops.add(v[len('plans/'):])
        inst_dir = rel[:-len('.md')] + '/'
        drops |= {inst_dir + n for n in ('overlay-spec.json', 'overlay-record.json')}
    if re.search(r'^ref_kind:[ \t]*draft_brief[ \t]*(?:#.*)?$', fm, re.M):
        m = re.search(r'^overlay_mask_file:[ \t]*(\S+)', fm, re.M)
        if m:
            v = m.group(1).strip('"\'')
            if v.startswith('plans/'): drops.add(v[len('plans/'):])
    block = re.search(r'^conditional_targets:[ \t]*\n((?:[ \t]+[^\n]*\n?|-[^\n]*\n?)+)', fm, re.M)
    if block:
        entries, cur = [], None
        for line in block.group(1).splitlines():
            s = line.strip()
            if s.startswith('-'):
                cur = {}; entries.append(cur); s = s[1:].strip()
            if cur is None: continue
            km = re.match(r'(path|evidence_file|present_if_regex|absent_if_regex):[ \t]*(.*)$', s)
            if km: cur[km.group(1)] = km.group(2).strip().strip('"\'')
        for ct in entries:
            path, ev = ct.get('path', ''), ct.get('evidence_file', '')
            if not path.startswith('plans/') or not ev.startswith('plans/'): continue
            ev_rel = ev[len('plans/'):]
            if '..' in ev_rel.split('/') or not os.path.isfile(L + ev_rel): continue
            try:
                text = open(L + ev_rel, errors='replace').read()
                present = bool(ct.get('present_if_regex')) and bool(re.search(ct['present_if_regex'], text))
                absent = bool(ct.get('absent_if_regex')) and bool(re.search(ct['absent_if_regex'], text))
            except (OSError, re.error):
                continue
            if absent and not present: drops.add(path[len('plans/'):])
    return drops


def seal_targets(rel, data):
    """SEALATOMIC (A-384). For job_instances/<IID>.md whose lifecycle is SUBMITTED/IN_REVIEW/DONE,
    return its own target_files as plans-relative rels (the instance itself excluded); else None.
    Conditional targets whose condition provably does not apply to this instance are excluded
    (A-474, _seal_conditional_drops; that helper reads conditional evidence under L).
    Root cause it guards: plan_batch reads content at push time, so CLAIM-Context-1246 (queued with
    the instance .md only) landed lifecycle SUBMITTED in batch 452c19198 at 17:57Z while the seal
    entry TLDR-1246 carrying checklist/renders/submit.md landed 9 min later in 25b7808bb."""
    if not _INST_RE.match(rel): return None
    try: t = data.decode()
    except UnicodeDecodeError: return None
    m = re.search(r'^---\n(.*?)\n---', t, re.S)
    fm = m.group(1) if m else t[:20000]
    lc = re.search(r'^lifecycle:\s*([A-Z_]+)', fm, re.M)
    if not lc or lc.group(1) not in SEALED_STATES: return None
    tf = re.search(r'^target_files:\s*\n((?:[ \t]*-[^\n]*\n?)+)', fm, re.M)
    drops = _seal_conditional_drops(rel, fm)
    out = []
    for line in (tf.group(1).splitlines() if tf else []):
        v = line.strip()[1:].strip().strip('"\'')
        if v.startswith('path:'): v = v[5:].strip().strip('"\'')
        if not v.startswith('plans/'): continue
        r = v[len('plans/'):]
        if r != rel and r not in drops and '..' not in r.split('/'): out.append(r)
    return out


def seal_guard(todo, rem):
    """SEALATOMIC (A-384). Mutates todo [(job_id, g, rels)]: a sealed instance file that would change on
    the branch rides in the SAME commit as every target that differs from the branch (targets are pulled
    into the job carrying the instance); if any target is missing locally the instance is HELD (removed
    from this batch, named in SEAL_HELD). Returns set of held rels."""
    SEAL_HELD.clear(); SEAL_PULLED.clear()
    content = {r for _, _, rels in todo for r in rels}
    held = set()
    for i, (job_id, g, rels) in enumerate(todo):
        add = []
        for rel in list(rels):
            p = L + rel
            if not os.path.isfile(p): continue
            data = open(p, 'rb').read()
            if rem.get(PRE + rel) == blob_sha(data): continue
            tg = seal_targets(rel, data)
            if not tg: continue
            missing = [t for t in tg if not os.path.isfile(L + t)]
            if missing:
                held.add(rel); SEAL_HELD.append(f'{rel} (target missing locally: {missing[0]})'); continue
            for t in tg:
                if t in content or t in add: continue
                if rem.get(PRE + t) == blob_sha(open(L + t, 'rb').read()): continue
                add.append(t); SEAL_PULLED.append(f'{t} <- {rel}')
        new = [r for r in rels if r not in held] + add
        content.update(add)
        todo[i] = (job_id, g, new)
    return held


def latest_op_ts(todo):
    """DELETE-PRECEDENCE-1510. Pure. todo = [(job_id, g, rels)]. Newest queued timestamp per path for
    content ops (entry 'files') and delete ops (entry 'deletes'). Paths in an entry-less group (sweep,
    SYNC-MERGE) or entries without ts get no timestamp (not a timed queued op)."""
    cts, dts = {}, {}
    for _, g, rels in todo:
        for e in g.get('entries', []) or []:
            ts = e.get('ts')
            if ts is None: continue
            for r in e.get('files', []):
                if r in rels and ts > cts.get(r, float('-inf')): cts[r] = ts
            for r in e.get('deletes', []):
                if ts > dts.get(r, float('-inf')): dts[r] = ts
    return cts, dts


def newest_is_delete(cts, dts):
    """DELETE-PRECEDENCE-1510. Pure. Paths whose newest timed queued op is a deletion (strictly newer
    than any timed content op). Ties and untimed deletes keep the old rule: content wins."""
    return {r for r, t in dts.items() if t > cts.get(r, float('-inf'))}


def selftest_delete_precedence():
    """Planted DELETE-PRECEDENCE-1510 (both ways, fake api, no GitHub):
    (a) content queued 14:40 then delete 14:59 (file gone locally) -> deletion lands (was: 'content wins');
    (b) delete queued 14:40 then content 14:59 (file recreated locally) -> content lands, delete refused;
    (c) delete newer, stale local copy older than the delete -> parked in superseded/, deletion lands;
    (d) untimed same-group content+delete keeps the old rule (content wins)."""
    global L, CACHE, HID
    import tempfile as _tf
    old = (L, CACHE, HID)
    old_fut, old_rev = gitq.future_updated_offenders, gitq.review_claim_flip_offenders
    gitq.future_updated_offenders = lambda rels: []
    gitq.review_claim_flip_offenders = lambda rels, who: []
    why = []
    try:
        with _tf.TemporaryDirectory() as d:
            L = d + '/'; CACHE = d + '/cache/'; HID = d + '/hid/'; os.makedirs(CACHE); os.makedirs(L + 'ji')
            t0 = time.time() - 3600
            rem = {PRE + 'ji/A.md': blob_sha(b'A v1\n'), PRE + 'ji/B.md': blob_sha(b'B v1\n'),
                   PRE + 'ji/C.md': blob_sha(b'C v1\n'), PRE + 'ji/D.md': blob_sha(b'D v1\n')}
            # (a) A: content older, delete newer, removed locally
            # (b) B: delete older, content newer, recreated locally with new bytes
            open(L + 'ji/B.md', 'w').write('B v2 recreated\n')
            # (c) C: content older, delete newer, local copy still present but written before the delete
            open(L + 'ji/C.md', 'w').write('C v2 stale\n'); os.utime(L + 'ji/C.md', (t0 + 100, t0 + 100))
            # (d) D: untimed group with content + delete
            open(L + 'ji/D.md', 'w').write('D v2\n')
            G = lambda j, ents, rels, dels=(): (j, {'msgs': ['x/done: t'], 'author': 'ravi', 'entries': ents,
                                                    'deletes': set(dels)}, rels)
            todo = [G('MINT-1440', [{'ts': t0 + 200, 'job_id': 'MINT-1440', 'files': ['ji/A.md', 'ji/C.md'], 'deletes': []},
                                    {'ts': t0 + 50, 'job_id': 'MINT-1440', 'files': [], 'deletes': ['ji/B.md']}],
                      ['ji/A.md', 'ji/C.md'], ['ji/B.md']),
                    G('DELETE-1459', [{'ts': t0 + 900, 'job_id': 'DELETE-1459', 'files': [], 'deletes': ['ji/A.md', 'ji/C.md']}],
                      [], ['ji/A.md', 'ji/C.md']),
                    G('FIX-1459', [{'ts': t0 + 900, 'job_id': 'FIX-1459', 'files': ['ji/B.md'], 'deletes': []}], ['ji/B.md']),
                    G('UNTIMED', [], ['ji/D.md'], ['ji/D.md'])]
            items, ledger, _, _ = plan_batch(todo, [], rem)
            if items.get(PRE + 'ji/A.md', 'x') is not None: why.append(f'(a) A not deleted: {items.get(PRE + "ji/A.md", "absent")!r}')
            if items.get(PRE + 'ji/B.md') != 'B v2 recreated\n': why.append(f'(b) B content not landed: {items.get(PRE + "ji/B.md", "absent")!r}')
            if not any(r.startswith('ji/B.md') for r in DELETES_REFUSED): why.append('(b) B delete not refused by name')
            if items.get(PRE + 'ji/C.md', 'x') is not None: why.append(f'(c) C not deleted: {items.get(PRE + "ji/C.md", "absent")!r}')
            if os.path.exists(L + 'ji/C.md') or not glob.glob(HID + 'superseded/ji__C.md.*'): why.append('(c) stale C not parked in superseded/')
            if items.get(PRE + 'ji/D.md') != 'D v2\n' or not any(r.startswith('ji/D.md') for r in DELETES_REFUSED):
                why.append('(d) untimed content+delete no longer content-wins')
            if not any('ji/A.md' in e['deletes'] for e in ledger if e['job_id'] == 'DELETE-1459'): why.append('(a) ledger lacks A deletion under DELETE-1459')
    finally:
        L, CACHE, HID = old
        gitq.future_updated_offenders, gitq.review_claim_flip_offenders = old_fut, old_rev
    n = 6
    print('pusher delete-precedence selftest', f'PASS {n}/{n}' if not why else 'FAIL ' + '; '.join(why))
    return 0 if not why else 1


def plan_batch(groups, sweep, rem):
    """FIX-2235: every queued job -> ONE tree / ONE commit. Returns (items, ledger, totals, size).
    items maps remote path -> text, or None for a queued deletion (land() sends
    it as a Trees API sha:null entry). A deletion lands only if the path is
    still missing locally, still on the branch (rem), and not also queued with
    content in this batch; otherwise it is skipped and named in DELETES_REFUSED
    (already-gone on the branch is a silent no-op: the goal state holds).
    A path touched by several jobs is pushed once (content read at push time = latest);
    its lines are credited to the first job listing it, the others list the file with 0 lines.
    Row 10618: content is read at push time, so a job file edited to a future
    updated: after enqueue (or arriving via branchsync extra-push, never
    enqueued) is re-checked here and skipped, never landed; the rest of the
    batch still pushes. Skipped files are named in FUTURE_REFUSED for the log."""
    items, ledger, seen, ta, td, size = {}, [], set(), 0, 0, 0
    FUTURE_REFUSED.clear(); REVIEW_REFUSED.clear(); INBOX_REFUSED.clear(); DELETES_REFUSED.clear(); RESURRECTED_REMOVED.clear(); STAMP_REFUSED.clear()
    EXPECT.clear()
    todo = list(groups)
    if sweep:
        todo.append((f'SWEEP-{now_ny():%H%M}', {'msgs': [f'sync/done: push {len(sweep)} drifted text files'],
                                                'author': 'ravi', 'entries': []}, sweep))
    seal_guard(todo, rem)   # SEALATOMIC (A-384): instance state never lands ahead of its outputs
    content_rels = {rel for _, _, rels in todo for rel in rels}
    # DELETE-PRECEDENCE-1510: newest queued operation per path wins. Before this, any queued content
    # for a path beat a queued deletion of it ("content wins"), even when the content was OLDER than
    # the deletion (14:59 cycle: 105 deletions skipped behind earlier MINTLOOP content, requeued by hand).
    content_ts, delete_ts = latest_op_ts(todo)
    newest_delete = newest_is_delete(content_ts, delete_ts)
    for job_id, g, rels in todo:
        e = {'job_id': job_id, 'author': g.get('author', 'ravi'), 'files': [], 'deletes': [],
             'lines_added': 0, 'lines_removed': 0, 'beat_bytes': {}, 'steps': g['msgs'][:-1]}
        e['stage'], e['status'], e['what'] = parse_msg(g['msgs'][-1] if g['msgs'] else '')
        if g.get('entries'): e['enqueued_at'] = min(x.get('ts', 0) for x in g['entries'])
        for rel in rels:
            p = L + rel
            if not os.path.exists(p): continue
            if rel in newest_delete:
                continue   # DELETE-PRECEDENCE-1510: a later queued deletion supersedes this content
            if gitq.future_updated_offenders([rel]):
                FUTURE_REFUSED.append(rel); continue
            # 47437-R: a direct edit / sweep must not land a status:done
            # flip under another lane's live review claim (43531 shape);
            # flipper identity = this batch job id + fm reviewed_by.
            if gitq.review_claim_flip_offenders([rel], (job_id,)):
                REVIEW_REFUSED.append(rel); continue
            data = open(p, 'rb').read(); rp = PRE + rel
            if rem.get(rp) == blob_sha(data):
                EXPECT.setdefault(rp, rem[rp]); continue   # LANDED-VERIFY-1410: must still be there after
            # PUSHER-STAMP-ISOLATE-0426: gh.future_stamp_gate scans the WHOLE tree
            # payload, so one file carrying a future body stamp (incl. an old
            # row's dateless 'done HH:MM' read as today, swept in as drift)
            # 423-refused every batch from 04:16 and the queue grew 3->35 with
            # nothing landing. Mirror the gate per file here: the offender is
            # skipped + named, the rest of the batch lands the same cycle.
            try: _txt = data.decode()
            except UnicodeDecodeError: _txt = None
            if _txt is not None:
                _bad = gh._future_stamp_offenders(_txt)
                if _bad:
                    FUTURE_REFUSED.append(f'{rel} ({_bad[0]})'); continue
            # GATE-INBOX-ID-TAIL-1947 (row 60084): create-only lead inbox;
            # same-id different bytes at commit head refuses, never overwrites.
            if inbox_create_only_offender(rel, rem, data):
                INBOX_REFUSED.append(rel); continue
            # STAMPREGRESS (A-383/A-367): a queued/swept instance file must
            # never push a review stamp older than, or by a different
            # reviewer than, the stamp already at head (see stamp_regression).
            _stamp_why = stamp_offender(rel, rem, data)
            if _stamp_why:
                STAMP_REFUSED.append(f'{rel} ({_stamp_why})'); continue
            try: txt = data.decode()
            except UnicodeDecodeError: txt = None   # BINARY-ROUTE: items value bytes = binary, land() blobs it
            e['files'].append(rel)
            if rp in seen: continue
            seen.add(rp)
            cur_sha = rem.get(rp)
            old = open(CACHE + cur_sha, 'rb').read() if cur_sha and os.path.exists(CACHE + cur_sha) else None
            a, d = (0, 0) if txt is None else counts(old, data) if old is not None else ((txt.count('\n'), 0) if cur_sha is None else (0, 0))
            e['lines_added'] += a; e['lines_removed'] += d; ta += a; td += d
            if rel.startswith('context/') and rel.endswith('.md'):
                e['beat_bytes'][os.path.basename(rel)] = [len(old or b''), len(data)]
            items[rp] = txt if txt is not None else data; size += len(data)
        for rel in sorted(g.get('deletes', [])):
            rp = PRE + rel
            if rel in content_rels and rel not in newest_delete:
                DELETES_REFUSED.append(rel + ' (newer content queued after the deletion; newest op wins)'); continue
            _live_why = delete_live_offender(rel, rem)   # DELETE-LIVE (W1DEL-1557a): never delete under a live worker
            if _live_why:
                DELETES_REFUSED.append(f'{rel} ({_live_why})'); continue
            if os.path.exists(L + rel) and rel in newest_delete and not (rp in rem and blob_sha(open(L + rel, 'rb').read()) == rem[rp]) \
                    and os.path.getmtime(L + rel) <= delete_ts[rel]:
                # DELETE-PRECEDENCE-1510: a local copy last written BEFORE the newest queued op (a deletion)
                # is stale, not a recreation; park it in gitq/superseded (recoverable) and land the deletion.
                os.makedirs(HID + 'superseded', exist_ok=True)
                shutil.move(L + rel, HID + 'superseded/' + rel.replace('/', '__') + '.%d' % int(time.time()))
                RESURRECTED_REMOVED.append(rel)
            if os.path.exists(L + rel):
                # DELETE-LANDING-1250: a pull-down that ran between enqueue and this
                # cycle (reconcile of an earlier cycle that drained the queue before
                # the deletion was enqueued) writes the BRANCH bytes back locally.
                # Bytes == branch blob -> sync resurrection, not an author's edit:
                # remove it again and land the deletion. Different bytes -> a real
                # recreation -> refuse (content wins).
                if rp in rem and blob_sha(open(L + rel, 'rb').read()) == rem[rp]:
                    os.remove(L + rel); RESURRECTED_REMOVED.append(rel)
                else:
                    DELETES_REFUSED.append(rel + ' (recreated locally since queueing)'); continue
            if rp not in rem:
                continue   # already gone on the branch: goal state holds, no-op
            e['files'].append(rel); e['deletes'].append(rel)
            if rp in seen: continue
            seen.add(rp)
            cur_sha = rem.get(rp)
            old = open(CACHE + cur_sha, 'rb').read() if cur_sha and os.path.exists(CACHE + cur_sha) else None
            d = old.decode(errors='replace').count('\n') if old is not None else 0
            e['lines_removed'] += d; td += d
            items[rp] = None   # deletion sentinel: land() sends sha: null
        if e['files']: ledger.append(e)
    # SEALATOMIC (A-384) post-pass: a target refused by a per-file gate above must not let its sealed
    # instance land alone -- pull the instance back out (held, named) so state never outruns output.
    for rp in [k for k, v in items.items() if v is not None]:
        rel = rp[len(PRE):]
        v = items[rp]
        tg = seal_targets(rel, v if isinstance(v, bytes) else v.encode())
        if not tg: continue
        gap = [t for t in tg if PRE + t not in items and rem.get(PRE + t) != (blob_sha(open(L + t, 'rb').read()) if os.path.isfile(L + t) else None)]
        if gap:
            del items[rp]
            for e in ledger:
                if rel in e['files']: e['files'].remove(rel)
            SEAL_HELD.append(f'{rel} (target refused/absent this batch: {gap[0]})')
    ledger[:] = [e for e in ledger if e['files']]
    for rp, v in items.items():   # LANDED-VERIFY-1410: pushed content is what the tree must carry
        EXPECT[rp] = None if v is None else blob_sha(v if isinstance(v, bytes) else v.encode())
    return items, ledger, (ta, td), size


HOLD_MAX_S = 6 * 3600   # QUEUE-DROP-0400: a conflict-held entry older than this is dropped, logged + alerted
DROPPED = HID + 'DROPPED.jsonl'


def split_conflicted(groups, skip, now=None):
    """QUEUE-DROP-0400. Pure. groups = [(job_id, g, rels)]. Paths in skip (branch conflict) are removed
    from the batch, but every entry touching one is HELD (returned for put_back) so it lands once the
    path reconciles; files of the same job that are not in conflict still land now (re-landing them
    later is a no-op). An entry held longer than HOLD_MAX_S is DROPPED (returned, caller logs why).
    Returns (groups_to_land, held_entries, dropped_entries, notes)."""
    now = now or time.time()
    out, held, dropped, notes = [], [], [], []
    for j, g, rels in groups:
        hit = [r for r in rels if r in skip]
        keep = [r for r in rels if r not in skip]
        if hit:
            for e in g.get('entries', []):
                if not set(e.get('files', [])) & set(hit): continue
                (dropped if now - e.get('ts', now) > HOLD_MAX_S else held).append(e)
            notes.append(f"CONFLICT-HOLD {j}: {', '.join(hit)[:300]} held in queue (branch conflict; see CONFLICT_ALERT.md)")
            if not keep and not g.get('deletes'): continue
        out.append((j, g, keep))
    if dropped:
        notes.append('QUEUE-DROP conflict-held > %dh: ' % (HOLD_MAX_S // 3600) + ', '.join(e['job_id'] for e in dropped))
    return out, held, dropped, notes


def unlanded_groups(groups, ledger):
    """QUEUE-DROP-0400. Pure. Queued groups (with entries) whose job has no ledger row this batch."""
    landed = {e['job_id'] for e in ledger}
    return [(j, g) for j, g, _ in groups if g.get('entries') and j not in landed]


def log_dropped(entries, why, path=None):
    """Append drop records under a lock, deduped by entry key + why.
    ENG-PUSHER-RACE-1955: ENG-1926c was recorded as a no-op drop even
    though its content had landed; callers now classify already-on-branch
    entries as closed (never passed here) and defer this call until the
    cycle outcome is known, so a failed cycle that put_back()s its
    entries cannot leave a misleading drop record behind."""
    if not entries: return 0
    path = path or DROPPED
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    written = 0
    with open(path + '.lock', 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            seen = set()
            if os.path.exists(path):
                for l in open(path):
                    try:
                        r = json.loads(l); seen.add((r.get('key'), r.get('why')))
                    except Exception: pass
            with open(path, 'a') as f:
                for e in entries:
                    k = e.get('key')
                    if k and (k, why) in seen: continue
                    f.write(json.dumps({'at': now_ny().isoformat(), 'job_id': e.get('job_id'),
                                        'key': k, 'files': e.get('files', []),
                                        'enqueued': e.get('ts'), 'why': why}) + '\n')
                    seen.add((k, why)); written += 1
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)
    return written


def classify_noop(entries, rem, local_blob=None):
    """Split no-ledger entries into (already_on_branch, dropped).
    An entry whose every file already equals the branch blob (and every
    delete is already absent) has LANDED, whatever path landed it: it is
    closed, not dropped, and must never reach DROPPED.jsonl
    (ENG-1926c, ENG-PUSHER-RACE-1955). Anything else (missing locally,
    refused by a gate, content differs) is a real drop, logged loud."""
    if local_blob is None:
        def local_blob(rel):
            try: return blob_sha(open(L + rel, 'rb').read())
            except OSError: return None
    landed, dropped = [], []
    for e in entries:
        files_ok = all(local_blob(r) is not None and rem.get(PRE + r) == local_blob(r)
                       for r in e.get('files', []))
        deletes_ok = all(PRE + r not in rem for r in e.get('deletes', []))
        (landed if files_ok and deletes_ok and (e.get('files') or e.get('deletes'))
         else dropped).append(e)
    return landed, dropped


def selftest_queue_drop():
    """Planted (QUEUE-DROP-0400 + CONFLICT-ALERT-0400): replays MAIN-0342a/b. (1) a job whose only file
    is in conflict is held, not vanished; (2) a mixed job lands its clean file and is held for the
    conflicted one; (3) a 7 h old held entry is dropped and the drop is logged with why; (4) a group that
    plan_batch turned into no ledger row is reported; (5) 3 consecutive skipped cycles write one
    CONFLICT_ALERT line, cycle 4 writes none, a landed path writes CLEARED; the OLD strip line would
    have lost (1)."""
    import tempfile, branchsync
    ok, why = True, []
    t = time.time()
    ea = {'job_id': 'MAIN-0342a', 'files': ['core/jobs/lane_wake.py'], 'ts': t - 60, 'key': 'a'}
    eb = {'job_id': 'MAIN-0342b', 'files': ['job_instances/X.md', 'core/ok.py'], 'ts': t - 60, 'key': 'b'}
    eo = {'job_id': 'OLD-1', 'files': ['hq/HQ.json'], 'ts': t - 7 * 3600, 'key': 'o'}
    G = lambda e: (e['job_id'], {'entries': [e], 'msgs': ['x'], 'deletes': set()}, sorted(e['files']))
    skip = {'core/jobs/lane_wake.py', 'job_instances/X.md', 'hq/HQ.json'}
    old = [(j, g, [r for r in rels if r not in skip]) for j, g, rels in map(G, (ea, eb, eo))]
    lost_old = [j for j, g, rels in old if not rels]
    if lost_old != ['MAIN-0342a', 'OLD-1']: ok = False; why.append(f'plant: old strip did not empty {lost_old}')
    out, held, dropped, notes = split_conflicted([G(ea), G(eb), G(eo)], skip, now=t)
    if [j for j, _, _ in out] != ['MAIN-0342b'] or out[0][2] != ['core/ok.py']: ok = False; why.append(f'land set {out}')
    if sorted(e['job_id'] for e in held) != ['MAIN-0342a', 'MAIN-0342b']: ok = False; why.append(f'held {held}')
    if [e['job_id'] for e in dropped] != ['OLD-1']: ok = False; why.append(f'dropped {dropped}')
    if not any('CONFLICT-HOLD MAIN-0342a' in n for n in notes): ok = False; why.append('no hold note')
    with tempfile.TemporaryDirectory() as d:
        log_dropped(dropped, 'conflict-held > 6h', path=d + '/D.jsonl')
        rows = [json.loads(l) for l in open(d + '/D.jsonl')] if os.path.exists(d + '/D.jsonl') else [{}]
        if rows[0].get('job_id') != 'OLD-1' or 'conflict-held' not in rows[0].get('why', ''): ok = False; why.append('drop log missing')
        nl = unlanded_groups([G(ea), G(eb)], [{'job_id': 'MAIN-0342b'}])
        if [j for j, _ in nl] != ['MAIN-0342a']: ok = False; why.append(f'noop {nl}')
        sp, ap = d + '/s.json', d + '/A.md'
        w = {'core/jobs/lane_wake.py': '3-way conflict (8)'}
        r1 = branchsync.note_streaks({'core/jobs/lane_wake.py'}, w, sp, ap, at='c1')
        r2 = branchsync.note_streaks({'core/jobs/lane_wake.py'}, w, sp, ap, at='c2')
        if r1 or r2 or os.path.exists(ap): ok = False; why.append('alerted before cycle 3')
        r3 = branchsync.note_streaks({'core/jobs/lane_wake.py'}, w, sp, ap, at='c3', held={'core/jobs/lane_wake.py': ['MAIN-0342a']})
        r4 = branchsync.note_streaks({'core/jobs/lane_wake.py'}, w, sp, ap, at='c4')
        txt = open(ap).read() if os.path.exists(ap) else ''
        if r3 != ['core/jobs/lane_wake.py'] or r4 or txt.count('| CONFLICT 3 cycles') != 1 or 'MAIN-0342a' not in txt:
            ok = False; why.append(f'alert r3={r3} r4={r4} txt={txt[-300:]!r}')
        branchsync.note_streaks(set(), {}, sp, ap, at='c5')
        if 'CLEARED after 4 cycles | core/jobs/lane_wake.py' not in open(ap).read(): ok = False; why.append('no CLEARED')
        if json.load(open(sp)): ok = False; why.append('streak not reset')
    # (6) HQ.json append-only id-union: both sides appended at the tail (the 3-way always collides there)
    base_hq = '{\n"messages": [\n{"id": "a", "t": 1}\n]\n}\n'
    rem_hq = '{\n"messages": [\n{"id": "a", "t": 1},\n{"id": "n-1", "t": 2}\n]\n}\n'
    loc_hq = '{\n"messages": [\n{"id": "a", "t": 1},\n{"id": "r-1", "t": 3}\n]\n}\n'
    hu = branchsync.hq_union(rem_hq.encode(), loc_hq.encode())
    try: ids = [m['id'] for m in json.loads(hu)['messages']]
    except Exception: ids = None
    if ids != ['a', 'n-1', 'r-1'] or not hu.decode().startswith(rem_hq[:-6]): ok = False; why.append(f'hq_union {ids}')
    if branchsync.hq_union(rem_hq.encode(), b'{broken') is not None: ok = False; why.append('hq_union accepted broken local')
    print('pusher queue-drop + conflict-alert selftest', 'PASS 6/6' if ok else 'FAIL ' + '; '.join(why))
    return 0 if ok else 1


def batch_message(ledger, ta, td, nfiles, ledger_rel):
    jobs = [e for e in ledger]
    head = f'batch {now_ny():%H:%M:%S}: {len(jobs)} jobs (+{ta} -{td} lines, {nfiles} files)'
    lines = []
    for e in jobs:
        fl = ' '.join(os.path.basename(f) for f in e['files'])
        if e.get('deletes'):
            fl += ' DELETE:' + ','.join(os.path.basename(f) for f in e['deletes'])
        lines.append(f"{e['job_id']} {e['stage']}/{e['status']}: {e['what'][:140]} (+{e['lines_added']} -{e['lines_removed']} {fl[:200]})")
    trail = [f'ledger: {PRE}{ledger_rel}', 'pushed-by: gitq-pusher (FIX-2235 one commit per cycle)']
    authors = sorted({e['author'] for e in jobs})
    trail.append('author-agents: ' + ' '.join(authors))
    return head + '\n\n' + '\n'.join(lines + [''] + trail)


def land(api, head, base_tree, items, msg):
    """ONE tree POST + ONE commit POST on head. Returns (commit_sha, tree_sha).
    items value None = deletion (sha: null); bytes = binary (BINARY-ROUTE:
    one base64 blob POST per binary file, tree entry by sha, so a PNG seals
    in the same commit as its instance); str = text content."""
    tree_items = []
    for rp, txt in sorted(items.items()):
        if txt is None:
            tree_items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': None})
        elif isinstance(txt, bytes):
            code, b = api('POST', R + '/git/blobs',
                          {'content': base64.b64encode(txt).decode(), 'encoding': 'base64'})
            if code not in (200, 201): raise Stop(f'binary blob failed {code} {rp}')
            tree_items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
        else:
            tree_items.append({'path': rp, 'mode': '100644', 'type': 'blob', 'content': txt})
    code, t = api('POST', R + '/git/trees', {'base_tree': base_tree, 'tree': tree_items})
    if code not in (200, 201): raise Stop(f'tree failed {code} {str(t)[:200]}')
    ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    who = {'name': SWEEP_NAME[0], 'email': SWEEP_NAME[1], 'date': ts}
    code, c = api('POST', R + '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head],
                                               'author': who, 'committer': who})
    if code not in (200, 201): raise Stop(f'commit failed {code}')
    if 'hadi' in (c['author']['name'] + c['committer']['name']).lower(): raise Stop('AUTHOR WRONG - refusing')
    return c['sha'], t['sha'], ts


def _cycle(dry=False):
    st = load_state()
    if os.path.exists(STOP) and not dry: return 'stopped (STOP file present)'
    # A-986 (2026-12-18 14:16-14:21: pusher dead, watchdog restart held by
    # REST_BLOCK_UNTIL, queue peaked 13): the block gates REST calls, never the
    # local process. A restarted loop heartbeats and recovers in-flight entries
    # at once; cycle() refuses every GitHub call (even the free /rate_limit)
    # until the block passes, so the restart cannot re-hit or extend it.
    # Pure-git transport spends no REST, so it is exempt.
    if not dry and globals().get('TRANSPORT', 'rest') != 'git':
        until = rest_block_until()
        if until:
            st['rl'] = {'remaining': 0, 'reset': until, 'at': time.time()}
            st['paused_until'] = until; save_state(st)
            msg = (f'PAUSED REST_BLOCK until '
                   f'{datetime.datetime.fromtimestamp(until, NY):%H:%M:%S} | queue {gitq.depth()}')
            log_line(msg); return msg
    if dry:
        remaining, reset = 5000, 0
    else:
        code, rl, _used = gh_call_retry('GET', '/rate_limit')   # free; A-528: EOF here escaped cycle()
        core = (rl or {}).get('resources', {}).get('core', {}) if code == 200 else {}
        remaining, reset = core.get('remaining', 0), core.get('reset', 0)
        if code == 200: st['rl'] = {'remaining': remaining, 'reset': reset, 'at': time.time()}
        if code != 200 or remaining < FLOOR:
            st['paused_until'] = reset; save_state(st)
            msg = f'PAUSED remaining {remaining} < {FLOOR}, reset {datetime.datetime.fromtimestamp(reset, NY):%H:%M:%S} | queue {gitq.depth()}'
            log_line(msg); return msg
    api = API(st)
    hist = [h for h in st.get('rem_hist', []) if h[0] > time.time() - 600] + [[time.time(), remaining]]
    st['rem_hist'] = hist
    drop = max(h[1] for h in hist) - remaining
    if not dry and drop > 600 and time.time() - st.get('last_burn_cycle', 0) < 180:
        msg = f'BURN-GUARD token fell {drop} in 10 min (remaining {remaining}); batching every 3 min, cycle skipped | queue {gitq.depth()}'
        log_line(msg); save_state(st); return msg
    st['last_burn_cycle'] = time.time()
    if not dry:                                         # MAIN-1958c: GitHub secondary content limits
        okp, whyp = content_pace(content_times(), time.time())
        if not okp:
            msg = f'{whyp}; cycle deferred, queue kept | queue {gitq.depth()}'
            log_line(msg); save_state(st); return msg
    if dry:
        raw = [json.loads(l) for l in open(gitq.QUEUE)] if os.path.exists(gitq.QUEUE) else []
    else:
        raw = gitq.take_all()
    entries, held = [], []
    for e in raw:   # one commit per job at its end: hold entries of jobs still running
        jf = next((L + f for f in e.get('files', []) if f.startswith('jobs/ctx/')), None)
        stt = fmval(open(jf).read(3000), 'status') if jf and os.path.exists(jf) else ''
        if stt in ('claimed', 'running', 'RUNNING') and time.time() - e.get('ts', 0) < 1800 and not e['job_id'].startswith(('SWEEP', 'MERGE', 'HUB', 'GITQ', 'ACT', 'CONVERGE')):
            held.append(e)
        else:
            entries.append(e)
    if not dry: gitq.put_back(held)
    groups_d = {}
    for e in entries:
        g = groups_d.setdefault(e['job_id'], {'msgs': [], 'author': e.get('author', 'ravi'),
                                              'files': set(), 'deletes': set(), 'entries': []})
        g['msgs'].append(e.get('msg', '')); g['files'].update(e.get('files', []))
        g['deletes'].update(e.get('deletes', [])); g['entries'].append(e)
        g['author'] = e.get('author', g['author'])
    # payload cap (LANDED-VERIFY-1410): inline text that differs from the last known branch map
    # <= ~2.4 MB per create-tree, binaries on their own blob budget, oldest job first; a job deferred
    # longer than DEFER_ALARM_S is an alarm (it used to wait silently forever behind held entries).
    # A-1427: admission runs AFTER split_conflicted (below, once reconcile names the
    # conflict paths), so a conflict-held group never takes the first-progress slot
    # and an oversize landable group can be admitted alone. Until then every group
    # rides along for the pull-down priority + reconcile.
    rem_hint = BRC.get('rem')
    if rem_hint is None:
        try: rem_hint = json.load(open(HID + 'remote_map.json'))
        except Exception: rem_hint = {}
    groups = [(j, g, sorted(g['files'])) for j, g in groups_d.items()]
    later, defer_alarms = [], []
    notes, landed, ledger, sha = [], 0, [], None
    def note_defer(alarms):
        if not alarms: return
        notes.append('ALARM DEFERRED by payload cap > %ds: ' % DEFER_ALARM_S
                     + ', '.join(f'{j} {a // 60}m (text {t // 1024} KB, bin {b // 1024} KB)' for j, a, t, b in alarms)[:400])
        if not dry:
            for j, a, t, b in alarms:
                write_alarm('deferred', {'job_id': j, 'age_s': a, 'text_bytes': t, 'bin_bytes': b})
    sweep, unowned = [], 0
    pending_drops, cycle_completed = [], False
    behind = set()          # A-628: unpulled paths this cycle (partial sync)
    held_conf = []
    try:
        if dry:
            rem = dict(BRC.get('rem') or {})
            try:
                rem = json.load(open(HID + 'remote_map.json'))
            except Exception: pass
            head, tree = 'DRYRUN', 'DRYRUN'
            groups, later, defer_alarms = admit_groups(groups_d, rem)   # dry: no reconcile, no split
            note_defer(defer_alarms)
        else:
            head, tree, rem = read_branch(api)
            # SYNC-0231 (DIAGNOSIS-0226): merge-before-push + pull-down. Never upload a stale local
            # file over a teammate's newer branch edit.
            import branchsync
            queued_rels = {r for _, _, rels in groups for r in rels}
            # A-628: queued paths pull first; a >budget remote chunk-syncs over
            # cycles (branchsync LAST['behind_paths']) instead of refusing the
            # whole cycle. Behind paths are held below, everything else lands.
            nsnap = snap_pull(branchsync, head, rem, api=api, scope=in_scope,
                              priority=frozenset(queued_rels))   # GATE-PUSHER-EOF-1045: refuse, never silent pulled-0
            behind = set(getattr(branchsync, 'LAST', {}).get('behind_paths') or [])
            behind_shas = set(getattr(branchsync, 'LAST', {}).get('behind_shas') or set())
            if behind:
                notes.append(f"sync partial (A-628): {len(behind)} paths behind budget, "
                             f"landing the rest, chunk continues next cycle")
            gets = [0]
            def _gb(s):
                if os.path.exists(CACHE + (s or '')): return open(CACHE + s, 'rb').read()
                if s in behind_shas: return None       # A-628: budget spent; no extra REST GETs
                if gets[0] >= 20: return None          # snapshot missed it: at most 20 blob GETs/cycle
                gets[0] += 1; return cache_get(api, s)
            queued_deletes = {r for _, g, _ in groups for r in g.get('deletes', [])}
            # DELETE-LANDING-1250: deletions enqueued after this cycle drained the queue
            # must also be protected from pull-down resurrection.
            queued_deletes |= gitq.queued_deletes()
            sy = branchsync.reconcile(rem, queued_rels, _gb, in_scope, deletes=queued_deletes)
            # QUEUE-DROP-0400 (MAIN-0342a/b vanished 03:43): this line used to strip conflicted paths from
            # queued jobs and the emptied jobs fell out of plan_batch with no ledger row, no log line and no
            # put_back. Now conflicted entries stay in the queue (named), age out only with a logged drop.
            # A-628: entries touching an unpulled (behind) path hold this cycle;
            # behind deletions strip out too (never delete newer unpulled remote).
            behind_deletes = behind & queued_deletes
            held_behind_del = []
            if behind_deletes:
                for _j, _g, _rels in groups:
                    held_behind_del += [e for e in _g.get('entries', [])
                                        if set(e.get('deletes', [])) & behind_deletes]
                    _g['deletes'] = [d for d in _g.get('deletes', []) if d not in behind_deletes]
            # A-1427: split first, then admit, so the conflict-held group never
            # takes the first-progress slot (see admit_after_split). Admission
            # payloads are measured against the fresh branch map, not the hint.
            groups, later, defer_alarms, held_conf, dropped_conf, cnotes = admit_after_split(
                groups, sy['skip'] | (behind & queued_rels), rem)
            note_defer(defer_alarms)
            held_conf += [e for e in held_behind_del if e not in held_conf]
            notes += cnotes
            log_dropped(dropped_conf, 'conflict-held > %dh, path never reconciled' % (HOLD_MAX_S // 3600))
            try:
                hj = {}
                for e in held_conf + dropped_conf:
                    for r in e.get('files', []):
                        if r in sy['skip']: hj.setdefault(r, []).append(e['job_id'])
                alerted = branchsync.note_streaks(sy['skip'], sy.get('why'), held=hj)
                if alerted: notes.append(f'CONFLICT-ALERT {len(alerted)} paths skipped >{branchsync.ALERT_AFTER} cycles -> CONFLICT_ALERT.md: ' + ', '.join(alerted)[:400])
            except Exception as ex: notes.append(f'conflict-alert failed {type(ex).__name__}: {ex}')
            extra = sorted(sy['push'] - queued_rels - sy['skip'])[:300]   # payload cap: rest next cycle
            if extra:
                groups.append((f'SYNC-MERGE-{now_ny():%H%M}', {'msgs': [f'sync/done: merge-before-push {len(extra)} files (branch+local merged / newest job state)'],
                                                             'author': 'ravi', 'entries': []}, extra))
            notes.append(f"snapapi {getattr(branchsync, 'LAST', {})}")
            notes.append(f"sync snap {nsnap} pulled {sy['pulled']} created {sy['created']} merged {sy['merged']} "
                         f"localwins {sy['local_wins']} conflicts {sy['conflicts']} skipped {len(sy['skip'])} blobGET {gets[0]}")
            # NOEMA-ROW-SYNC-0108: branchsync's blob fallback caps at 20 GETs/cycle, so a burst of
            # Noema flips can stay invisible locally for cycles. When budget is healthy
            # (core.remaining > 1500, guard inside pull_noema_rows) pull the remaining
            # jobs/ctx/*.md + context/B041-B076.md flips from the SAME tree map + blob cache.
            # Skip = queued + branchsync push/conflict paths, so merges are never overwritten.
            npull = pull_noema_rows(rem, remaining, lambda s: cache_get(api, s),
                                    skip=queued_rels | queued_deletes | sy['push'] | sy['skip'] | behind,
                                    # PUSHFIX-1429: local-object blob reads cost 0 pool; cap only REST.
                                    # A-628: behind>0 means local objects are missing (fetch down),
                                    # so cache_get would spend REST uncapped: cap it then.
                                    max_blobs=100000 if getattr(api, 'local_blob_free', False) and not behind else NOEMA_PULL_MAX_BLOBS)
            if npull['refused']:
                notes.append(f"noema-pull refused remaining {remaining} <= {NOEMA_PULL_FLOOR}")
            elif npull['pulled'] or npull['created'] or npull['deferred']:
                notes.append(f"noema-pull pulled {npull['pulled']} created {npull['created']} "
                             f"kept_claimed {npull['kept_claimed']} kept_newer {npull['kept_newer']} "
                             f"deferred {npull['deferred']} blob_calls {npull['blob_calls']}")
            # STAGE-INBOX (2026-12-12 15:25): teammates' JSON lands via plans/stage_inbox/ (pulled down just
            # above). Detached + flock'd so the validator (~1 min) never delays this cycle; 0 GitHub calls.
            try:
                if any(not n.startswith(('_', '.')) and os.path.isdir(L + 'stage_inbox/' + n) for n in os.listdir(L + 'stage_inbox')):
                    subprocess.Popen(['flock', '-n', HID + 'stage_inbox.lock', sys.executable, HERE + '/stage_inbox.py', '--once'],
                                     stdout=open(HID + 'stage_inbox.out', 'a'), stderr=subprocess.STDOUT, start_new_session=True)
                    notes.append('stage_inbox tick')
            except FileNotFoundError: pass
            except Exception as ex: notes.append(f'stage_inbox fail {type(ex).__name__}')
        skip = gitq.queued_paths() | {r for _, _, rels in groups for r in rels} \
            | {r for _, g, _ in groups for r in g.get('deletes', [])}
        # A-628: never sweep a stale local file over an unpulled remote change
        sweep, unowned = drift(rem, skip | behind) if not dry else ([], 0)
        items, ledger, (ta, td), psize = plan_batch(groups, sweep, rem)
        if SEAL_HELD:   # SEALATOMIC (A-384): held sealed instances stay queued until their targets ride along
            _sh = {x.split(' ', 1)[0] for x in SEAL_HELD}
            _seal_keep = [e for _, g, _ in groups for e in g.get('entries', []) if set(e.get('files', [])) & _sh]
            held_conf = held_conf + [e for e in _seal_keep if e not in held_conf]
            notes.append('seal-atomic hold (A-384, instance state never lands ahead of its outputs): ' + ', '.join(SEAL_HELD)[:400])
        if SEAL_PULLED:
            notes.append('seal-atomic pulled targets beside sealed instance: ' + ', '.join(SEAL_PULLED)[:400])
        if STAMP_REFUSED:   # STAMPREGRESS (A-383): held, not dropped -- retries once local carries the head stamp (or a newer review)
            _stamp_rels = {x.split(' ', 1)[0] for x in STAMP_REFUSED}
            _stamp_keep = [e for _, g, _ in groups for e in g.get('entries', []) if set(e.get('files', [])) & _stamp_rels]
            held_conf = held_conf + [e for e in _stamp_keep if e not in held_conf]
            notes.append('review-stamp regression gate refused (A-383, restore head review stamp or land a newer review; entry held): '
                         + ', '.join(sorted(set(STAMP_REFUSED)))[:400])
        _held_ids = {e['job_id'] for e in held_conf}
        noop = [(j, g) for j, g in unlanded_groups(groups, ledger) if j not in _held_ids]   # held != dropped
        if noop:   # QUEUE-DROP-0400 + ENG-PUSHER-RACE-1955: already-on-branch = closed, never DROPPED
            _noop_entries = [e for _, g in noop for e in g.get('entries', [])]
            _closed, _dropped_noop = classify_noop(_noop_entries, rem)
            if _closed:
                notes.append('QUEUE-CLOSED (content already on branch, landed by an earlier/concurrent path; not a drop): '
                             + ', '.join(sorted({e['job_id'] for e in _closed}))[:400])
            if _dropped_noop:
                notes.append('QUEUE-NOOP (entry closed, nothing to land: missing locally or refused above): '
                             + ', '.join(sorted({e['job_id'] for e in _dropped_noop}))[:400])
                # Deferred: only recorded once the cycle outcome is known
                # (a failed cycle put_back()s entries; recording now would
                # leave a misleading drop for work still queued).
                pending_drops.extend(_dropped_noop)
        if FUTURE_REFUSED:
            notes.append('future-stamp gate refused (row 10618, fix stamp + re-enqueue): '
                         + ', '.join(sorted(set(FUTURE_REFUSED))))
        if REVIEW_REFUSED:
            notes.append('review-claim gate refused (row 47437-R, claim holder flips or wait 40m): '
                         + ', '.join(sorted(set(REVIEW_REFUSED))))
        if INBOX_REFUSED:
            notes.append('inbox create-only gate refused (row 60084, id already at commit head; renumber to next free id, never overwrite): '
                         + ', '.join(sorted(set(INBOX_REFUSED))))
        if RESURRECTED_REMOVED:
            notes.append('queued deletion re-removed after sync resurrection (bytes == branch blob): '
                         + ', '.join(sorted(set(RESURRECTED_REMOVED))))
        if DELETES_REFUSED:
            notes.append('queued deletion skipped (recreated locally or newer content queued after it; requeue if still wanted): '
                         + ', '.join(sorted(set(DELETES_REFUSED))))
        if not items:
            notes.append('nothing changed vs branch')
        else:
            stamp = now_ny().strftime('%Y%m%d-%H%M%S')
            ledger_rel = f'jobs/ledger/{stamp}.json'
            lj = json.dumps(ledger, indent=1) + '\n'
            if dry:
                msg = batch_message(ledger, ta, td, len(items) + 1, ledger_rel)
                _ndel = sum(1 for v in items.values() if v is None)
                return (f'DRY-RUN: {len(raw)} queued, {len(held)} held, {len(groups)} jobs + sweep {len(sweep)} -> ONE commit, '
                        f'{len(items) + 1} files ({_ndel} deletions, {psize // 1024} KB), {len(ledger)} ledger entries; later {len(later)}; '
                        f'quota calls this cycle = 1 ref GET (+2 GETs if head moved) + 1 tree POST + 1 commit POST + 1 ref GET + 1 PATCH\n---\n{msg[:1500]}')
            os.makedirs(L + 'jobs/ledger', exist_ok=True)
            open(L + ledger_rel, 'w').write(lj)
            items[PRE + ledger_rel] = lj
            msg = batch_message(ledger, ta, td, len(items), ledger_rel)
            sha, tsha, ts = land(api, head, tree, items, msg)
            code, ref = api('GET', R + '/git/ref/heads/' + BR)
            ok = False
            if ref['object']['sha'] == head:
                code, res = api('PATCH', R + '/git/refs/heads/' + BR, {'sha': sha, 'force': False})
                ok = code == 200
                if not ok: notes.append(f'non-FF ({code})')
            else:
                notes.append('head moved before PATCH')
            if not ok:
                # PUSH-RACE-1915 (MAIN-1915p): bounded in-cycle retry. One retry lost the race to
                # Noema's commits every cycle 19:03-19:12 (0 batches, queue 15->22): refetch head,
                # moved-merge, rebuild, PATCH, up to PUSH_RETRIES times inside the same cycle.
                rok, rhead, rrem, rsha, rtsha, tries = retry_on_moved(
                    api, head, items, msg, rem, notes, lambda n, t, i, m: land(api, n, t, i, m), merge_moved)
                ok = rok
                if ok:
                    sha, tsha = rsha, rtsha
                    head, rem_new = rhead, rrem
                    rem = rem_new
                    for rp in list(EXPECT):   # unchanged-by-us paths: the moved head's blob is the landed state
                        if rp not in items and rp in rem_new: EXPECT[rp] = rem_new[rp]
                else:
                    notes.append(f'retry non-FF x{tries} - batch back in queue, next cycle')
            verified_rem, vbad, vkeep = None, {}, []
            if ok:
                # LANDED-VERIFY-1410: queued != landed. Read the NEW tree once (1 call unless the
                # recursive listing is truncated) and check every gate-passing queued path.
                for rp, v in items.items():
                    EXPECT[rp] = None if v is None else blob_sha(v if isinstance(v, bytes) else v.encode())
                batch_entries = [e for _, g, _ in groups for e in g.get('entries', [])
                                 if e.get('key') not in {h.get('key') for h in held_conf}]
                try:
                    import branchsync
                    verified_rem = branchsync.read_tree(api, tsha)
                    vbad, _vdone, vkeep = verify_landed(verified_rem, EXPECT, batch_entries)
                except Exception as ex:
                    vbad = {'<tree unread>': (None, f'{type(ex).__name__}: {str(ex)[:120]}')}
                    vkeep = batch_entries
                if vbad:
                    gitq.put_back(vkeep)
                    write_alarm('not-landed', {'commit': sha, 'tree': tsha,
                                               'paths': {rp: list(w) for rp, w in list(vbad.items())[:50]},
                                               'kept_in_queue': sorted({e.get('job_id') for e in vkeep})})
                    notes.append(f'ALARM NOT-LANDED {len(vbad)} queued paths missing/mismatched in tree {tsha[:7]} '
                                 f'(commit {sha[:7]}): ' + ', '.join(rp[len(PRE):] if rp.startswith(PRE) else rp for rp in vbad)[:300]
                                 + f' | entries kept in queue: ' + ', '.join(sorted({e.get('job_id', '?') for e in vkeep}))[:200]
                                 + ' -> ALARMS.jsonl')
                else:
                    notes.append(f'verified {len(EXPECT)} queued paths in tree {tsha[:7]}')
            if ok:
                landed_items = {rp: v for rp, v in items.items() if rp not in vbad}   # LANDED-VERIFY-1410
                for rp, txt in landed_items.items():
                    if txt is None:
                        rem.pop(rp, None)   # landed deletion
                        continue
                    d = txt if isinstance(txt, bytes) else txt.encode(); rem[rp] = blob_sha(d); cache_put(d)
                if verified_rem is not None: rem = verified_rem   # the tree we read beats the prediction
                try:
                    import branchsync; branchsync.mark_pushed(landed_items)
                except Exception as ex: notes.append(f'base update failed {ex}')
                if vbad and verified_rem is None: BRC.clear()   # unverified: next cycle re-reads the branch
                else: BRC.update(head=sha, tree=tsha, rem=rem)
                try: atomic_write_json(HID + 'remote_map.json', rem)
                except Exception: pass
                _kept = {e.get('job_id') for e in vkeep}
                landed = len([e for e in ledger if e['job_id'] not in _kept])   # LANDED-VERIFY-1410
                try:
                    with open(HID + 'commits.jsonl', 'a') as lf:
                        lf.write(json.dumps({'sha': sha, 'parent': head, 'msg': msg, 'date': ts, 'author': SWEEP_NAME[0],
                                             'batch': True, 'ledger': ledger_rel, 'jobs': ledger,
                                             'files': [[rp, 0, 0] for rp in sorted(items)]}) + '\n')
                except Exception: pass
            else:
                gitq.put_back(entries); ledger = []; sha = None
                try: os.remove(L + ledger_rel)
                except OSError: pass
        gitq.put_back(later)
        gitq.put_back(held_conf)
        cycle_completed = True
    except Stop as s:
        if not dry: gitq.put_back(entries)
        ledger = []; sha = None
        notes.append(f'STOP: {s}')
    except Exception as ex:
        if not dry: gitq.put_back(entries)
        ledger = []; sha = None
        notes.append(f'ERROR {type(ex).__name__}: {str(ex)[:200]}')
    if dry: return 'DRY-RUN: ' + '; '.join(notes)
    if cycle_completed and pending_drops:
        log_dropped(pending_drops, 'no-op: missing locally or refused by a gate named in LOG.md')
    gitq.done_inflight()
    st['last'] = {'at': now_ny().isoformat(), 'commits': 1 if sha else 0, 'jobs': landed, 'calls': api.n, 'sha': sha}
    if api.n: st['cpc_hist'] = (st.get('cpc_hist', []) + [api.n])[-10:]   # ADAPT-1905: calls per cycle
    save_state(st)
    hour = len([t for t in st['calls'] if t > max(time.time() - 3600, REGIME_START)])
    summary = (f'BATCH {sha[:7] if sha else "-"} jobs {landed} ({", ".join(e["job_id"] for e in ledger)[:500]}) | calls {api.n} | '
               f'own last hr {hour}/{own_cap(st)} | remaining ~{remaining - api.n} | queue {gitq.depth()} | unowned drift {unowned}'
               + (f' | OUT-OF-SCOPE DRIFT {len(OUTSIDE_DRIFT)} (PLANS-DRIFT-0210, not swept): {", ".join(OUTSIDE_DRIFT[:8])}' if OUTSIDE_DRIFT else '')
               + (f' | {"; ".join(notes)}' if notes else ''))
    if sha or notes or entries: log_line(summary)
    return summary


CYCLE_LOCK = HID + 'pusher-cycle.lock'
LOOP_LOCK = HID + 'pusher-loop.lock'

# PUSHER-REEXEC-0228 (2026-12-21): the loop only picked up its own code fixes when an agent turn ran
# pusher_supervise.sh restart_if_stale; the 15 s watchdog never compares code mtime, so a landed fix could stay
# unloaded for hours (same class as the train's TG-1 05:28 miss). Like pubtrain.code_changed(): between cycles
# (cycle() returned, nothing in flight) the loop re-execs itself on fresh code with the same argv.
_HERE = os.path.dirname(os.path.realpath(__file__))
CODE_FILES = [os.path.join(_HERE, f) for f in ('pusher.py', 'pusher_git.py', 'gittransport.py', 'branchsync.py', 'gitq.py', 'gh.py')]
LOOP_STARTED = time.time()

def code_changed(files=None, started=None):
    """Pure-ish (selftested): list of code files whose mtime is newer than the loop start (+1 s margin)."""
    files = CODE_FILES if files is None else files
    started = LOOP_STARTED if started is None else started
    return [f for f in files if os.path.exists(f) and os.path.getmtime(f) > started + 1]

def reexec_if_code_changed(execv=None):
    """Called only between cycles. Releases the loop lock, then execv with the same interpreter + argv."""
    ch = code_changed()
    if not ch: return False
    log_line('REEXEC code changed on disk (' + ','.join(os.path.basename(f) for f in ch) + '): re-exec between cycles, nothing in flight')
    if execv is not None: execv(ch); return True
    try:
        fd = globals().get('_LOOP_FD')
        if fd: fcntl.flock(fd, fcntl.LOCK_UN); fd.close()
    except Exception: pass
    os.execv(sys.executable, [sys.executable, '-u'] + sys.argv)

def selftest_reexec():
    """Planted PUSHER-REEXEC-0228: fresh code -> no re-exec; touched file -> re-exec once, named; missing file ignored."""
    ok, why = True, []
    d = tempfile.mkdtemp(prefix='pusher-reexec-', dir=os.path.join(HID, 'tmp') if os.path.isdir(os.path.join(HID, 'tmp')) else None)
    try:
        a, b = os.path.join(d, 'a.py'), os.path.join(d, 'b.py')
        for p in (a, b): open(p, 'w').write('x')
        t0 = time.time()
        os.utime(a, (t0 - 10, t0 - 10)); os.utime(b, (t0 - 10, t0 - 10))
        if code_changed([a, b, os.path.join(d, 'gone.py')], t0) != []: ok = False; why.append('fresh code flagged')
        os.utime(b, (t0 + 5, t0 + 5))
        if code_changed([a, b], t0) != [b]: ok = False; why.append('touched file not flagged')
        os.utime(b, (t0 + 0.5, t0 + 0.5))
        if code_changed([a, b], t0) != []: ok = False; why.append('1 s margin not honoured')
        global CODE_FILES, LOOP_STARTED
        saved = (CODE_FILES, LOOP_STARTED, globals()['log_line'])
        calls = []
        try:
            globals()['log_line'] = lambda s: None
            CODE_FILES, LOOP_STARTED = [a, b], t0
            if reexec_if_code_changed(execv=lambda ch: calls.append(ch)) is not False or calls: ok = False; why.append('re-exec on fresh code')
            os.utime(a, (t0 + 9, t0 + 9))
            if reexec_if_code_changed(execv=lambda ch: calls.append(ch)) is not True or calls != [[a]]: ok = False; why.append(f're-exec not fired {calls}')
        finally:
            CODE_FILES, LOOP_STARTED, globals()['log_line'] = saved
        real = code_changed(CODE_FILES, time.time() + 3600)
        if real: ok = False; why.append(f'real code files future-dated {real}')
        if not all(os.path.exists(f) for f in CODE_FILES[:2]): ok = False; why.append('real CODE_FILES missing pusher.py/pusher_git.py')
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print('pusher reexec selftest', 'PASS 7/7' if ok else 'FAIL ' + '; '.join(why)); return 0 if ok else 1
_LOOP_FD = None   # held for the whole --loop lifetime (singleton loop)


@contextlib.contextmanager
def _try_lock(path):
    """Non-blocking flock; yields True if acquired. The fd closes (and the
    lock releases) on exit or process death, so a killed pusher never
    wedges its successor."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    lf = open(path, 'a')
    try:
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False; return
        lf.seek(0); lf.truncate(); lf.write(str(os.getpid())); lf.flush()
        yield True
        fcntl.flock(lf, fcntl.LOCK_UN)
    finally:
        lf.close()


def cycle(dry=False):
    """ENG-PUSHER-RACE-1955: ONE cycle at a time, process-wide. Two loops
    started 1s apart at 19:39 (supervisor wake + watchdog both saw a dead
    pidfile) and their cycles raced on base.json.tmp/state/INFLIGHT,
    losing ENG-1926a. A second cycle now skips loud and touches nothing;
    the queue, inflight copies and state stay the owner's."""
    if dry: return _cycle(dry=True)
    with _try_lock(CYCLE_LOCK) as got:
        if not got:
            msg = f'SKIPPED concurrent pusher cycle (another cycle holds {CYCLE_LOCK}); queue {gitq.depth()} untouched'
            log_line(msg); return msg
        return _cycle(dry=False)


def selftest_pusher_race():
    """Planted ENG-PUSHER-RACE-1955: (1) a held cycle lock makes cycle()
    skip without touching the queue; (2) classify_noop puts
    already-on-branch entries in closed, never dropped (ENG-1926c
    shape); (3) log_dropped dedupes by key+why and records the key;
    (4) concurrent save_state never raises and state always parses."""
    global HID, LOGMD, CYCLE_LOCK, STATE
    import threading
    _HID, _LOG, _CL, _ST = HID, LOGMD, CYCLE_LOCK, STATE
    tmp = tempfile.mkdtemp(); HID = tmp + '/'; LOGMD = HID + 'LOG.md'
    CYCLE_LOCK = HID + 'pusher-cycle.lock'; STATE = HID + 'state.json'
    ok, why = True, []
    try:
        with _try_lock(CYCLE_LOCK) as got:
            if not got: ok = False; why.append('could not take free cycle lock')
            out = cycle()
            if not out.startswith('SKIPPED concurrent pusher cycle'):
                ok = False; why.append(f'concurrent cycle not skipped: {out[:120]}')
        rem = {PRE + 'context/pusher.py': 'aaa', PRE + 'core/jobs/lane_wake.py': 'bbb'}
        landed_e = {'job_id': 'ENG-1926c', 'key': 'k1', 'files': ['context/pusher.py', 'core/jobs/lane_wake.py']}
        dropped_e = {'job_id': 'GONE-1', 'key': 'k2', 'files': ['context/missing.py']}
        blobs = {'context/pusher.py': 'aaa', 'core/jobs/lane_wake.py': 'bbb'}
        closed, dropped = classify_noop([landed_e, dropped_e], rem, local_blob=lambda r: blobs.get(r))
        if closed != [landed_e] or dropped != [dropped_e]:
            ok = False; why.append(f'classify closed={[e["job_id"] for e in closed]} dropped={[e["job_id"] for e in dropped]}')
        dp = HID + 'DROPPED.jsonl'
        n1 = log_dropped(dropped, 'no-op: test', path=dp)
        n2 = log_dropped(dropped, 'no-op: test', path=dp)
        rows = [json.loads(l) for l in open(dp)]
        if (n1, n2) != (1, 0) or len(rows) != 1 or rows[0].get('key') != 'k2':
            ok = False; why.append(f'log_dropped dedupe n1={n1} n2={n2} rows={rows}')
        if any(r.get('job_id') == 'ENG-1926c' for r in rows):
            ok = False; why.append('landed entry recorded in DROPPED')
        errs = []
        def saver(n):
            try:
                for i in range(30): save_state({'calls': [time.time()], 'n': n, 'i': i})
            except Exception as ex: errs.append(repr(ex))
        ts = [threading.Thread(target=saver, args=(n,)) for n in range(6)]
        [t.start() for t in ts]; [t.join() for t in ts]
        if errs: ok = False; why.append(f'save_state errors {errs[:3]}')
        if not isinstance(load_state(), dict): ok = False; why.append('state unparseable')
        leftovers = [f for f in os.listdir(tmp) if '.tmp-' in f]
        if leftovers: ok = False; why.append(f'tmp leftovers {leftovers}')
    finally:
        HID, LOGMD, CYCLE_LOCK, STATE = _HID, _LOG, _CL, _ST
        shutil.rmtree(tmp, ignore_errors=True)
    print('pusher race selftest', 'PASS' if ok else 'FAIL ' + '; '.join(why))
    return 0 if ok else 1


def selftest_binary_route():
    """Planted (BINARY-ROUTE, Noema n-2017): land() with a bytes item POSTs
    one base64 blob and puts its sha in the tree beside text content and a
    deletion; the old decode-skip would have dropped the PNG silently."""
    calls = []
    png = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xff\xd8'
    def fake(method, path, body=None):
        calls.append((method, path, body))
        if path.endswith('/git/blobs'):
            assert base64.b64decode(body['content']) == png and body['encoding'] == 'base64'
            return 201, {'sha': blob_sha(png)}
        if path.endswith('/git/trees'): return 201, {'sha': 'tree1'}
        if path.endswith('/git/commits'):
            return 201, {'sha': 'commit1', 'author': {'name': 'ravi'}, 'committer': {'name': 'ravi'}}
        return 404, {}
    items = {'x/P1.png': png, 'x/a.md': 'text\n', 'x/gone.md': None}
    sha, tsha, _ = land(fake, 'head1', 'base1', items, 'planted')
    tree = next(b for m, p, b in calls if p.endswith('/git/trees'))['tree']
    by = {e['path']: e for e in tree}
    ok = (sha == 'commit1' and by['x/P1.png'].get('sha') == blob_sha(png)
          and 'content' not in by['x/P1.png'] and by['x/a.md'].get('content') == 'text\n'
          and by['x/gone.md'].get('sha') is None
          and sum(1 for m, p, b in calls if p.endswith('/git/blobs')) == 1)
    print('pusher binary-route selftest', 'PASS' if ok else f'FAIL tree={tree}')
    return 0 if ok else 1


def selftest_verify():
    """Planted (LANDED-VERIFY-1410, replay of PDF-ASSEMBLE-U13-ravi-R6 / TLDR-B1325 13:29).
    (1) admission: conflict-held small entries first + a 4.1 MB PDF job -> the OLD raw-size cap defers
    the PDF job (the silent stall), the new cap admits it (binary is a blob POST, not tree payload);
    a job whose big text equals the branch counts 0; a >2.4 MB changed-text job aged 20 min is
    deferred WITH an alarm. (2) verify: land() with a fake API whose tree drops the binary ->
    NOT-LANDED, entry kept, alarm line written; complete tree -> done, no alarm."""
    global L
    ok, why = True, []
    now = time.time()
    pdf = b'%PDF-1.7\n\xe2\xe3\xcf\xd3\n' + bytes(range(256)) * 16100   # ~4.1 MB, not utf-8
    with tempfile.TemporaryDirectory() as d:
        oldL = L; L = d + '/'
        try:
            def w(rel, data):
                os.makedirs(os.path.dirname(L + rel), exist_ok=True); open(L + rel, 'wb').write(data)
            w('job_instances/X/unit-13.pdf', pdf); w('job_instances/X/record.txt', b'rec\n')
            w('job_instances/X.md', b'---\nstatus: submitted\n---\n'); w('hq/held.md', b'held\n')
            w('hq/big_same.log', b'a' * 2_500_000); w('hq/big_new.log', b'b' * 2_500_000)
            rem_hint = {PRE + 'hq/big_same.log': blob_sha(b'a' * 2_500_000)}
            E = lambda j, files, age: {'job_id': j, 'files': files, 'ts': now - age, 'key': j}
            G = lambda e: {'msgs': ['x'], 'author': 'ravi', 'files': set(e['files']), 'deletes': set(), 'entries': [e]}
            eh = E('TLDR-1106a', ['hq/held.md'], 9000)
            ep = E('TLDR-B1325', ['job_instances/X/unit-13.pdf', 'job_instances/X/record.txt', 'job_instances/X.md'], 1800)
            es = E('LIAISON-1143', ['hq/big_same.log'], 1500)
            en = E('TLDR-BIG', ['hq/big_new.log'], 1200)
            gd = {e['job_id']: G(e) for e in (eh, ep, es, en)}
            # old rule (planted): raw os.path.getsize sum, insertion order
            og, size = [], 0
            for j, g in gd.items():
                sz = sum(os.path.getsize(L + r) for r in g['files'] if os.path.exists(L + r))
                if og and size + sz > 2_400_000: continue
                og.append(j); size += sz
            if 'TLDR-B1325' in og: ok = False; why.append(f'plant: old cap admitted the PDF job {og}')
            groups, later, alarms = admit_groups(gd, rem_hint, now=now)
            got = [j for j, _, _ in groups]
            if got != ['TLDR-1106a', 'TLDR-B1325', 'LIAISON-1143']: ok = False; why.append(f'admitted {got}')
            if [e['job_id'] for e in later] != ['TLDR-BIG']: ok = False; why.append(f'later {later}')
            if [a[0] for a in alarms] != ['TLDR-BIG']: ok = False; why.append(f'defer alarms {alarms}')
            # TLDR-1542land plant: 3 groups sharing one 970 KB text file (asks.jsonl shape)
            # send it once (~970 KB inline), so all 3 admit; a 4th group with 1.6 MB of
            # DISTINCT text still defers (970+1600 > 2400 cap: cap enforced on real bytes).
            w('hq/shared.jsonl', b's' * 970_000); w('hq/distinct.log', b'd' * 1_600_000)
            for i in range(3): w(f'hq/own{i}.md', b'x\n')
            gd2 = {}
            for i in range(3):
                e = E(f'TLDR-SH{i}', ['hq/shared.jsonl', f'hq/own{i}.md'], 3000 - i * 100)
                gd2[e['job_id']] = G(e)
            ed = E('TLDR-DISTINCT', ['hq/distinct.log'], 1000); gd2[ed['job_id']] = G(ed)
            g2, l2, _a2 = admit_groups(gd2, {}, now=now)
            if [j for j, _, _ in g2] != ['TLDR-SH0', 'TLDR-SH1', 'TLDR-SH2'] or [e['job_id'] for e in l2] != ['TLDR-DISTINCT']:
                ok = False; why.append(f'shared-file admission {[j for j, _, _ in g2]} later {[e["job_id"] for e in l2]}')
            # (2) verify after a fake land
            items = {PRE + 'job_instances/X/unit-13.pdf': pdf, PRE + 'job_instances/X/record.txt': 'rec\n',
                     PRE + 'job_instances/X.md': '---\nstatus: submitted\n---\n'}
            def fake(method, path, body=None):
                if path.endswith('/git/blobs'): return 201, {'sha': blob_sha(base64.b64decode(body['content']))}
                if path.endswith('/git/trees'): return 201, {'sha': 'tree1', 'sent': body['tree']}
                if path.endswith('/git/commits'): return 201, {'sha': 'c1', 'author': {'name': 'ravi'}, 'committer': {'name': 'ravi'}}
                return 404, {}
            land(fake, 'h', 'b', items, 'planted')
            expected = {rp: blob_sha(v if isinstance(v, bytes) else v.encode()) for rp, v in items.items()}
            full = dict(expected); full[PRE + 'other.md'] = 'f' * 40
            dropped = {k: v for k, v in full.items() if not k.endswith('.pdf')}   # the split seal
            bad, done, keep = verify_landed(dropped, expected, [ep, eh])
            ap = d + '/ALARMS.jsonl'
            if bad: write_alarm('not-landed', {'commit': 'c1', 'paths': {k: list(v) for k, v in bad.items()},
                                               'kept_in_queue': [e['job_id'] for e in keep]}, path=ap)
            rows = [json.loads(l) for l in open(ap)] if os.path.exists(ap) else []
            if list(bad) != [PRE + 'job_instances/X/unit-13.pdf'] or bad[PRE + 'job_instances/X/unit-13.pdf'][1] is not None:
                ok = False; why.append(f'bad {bad}')
            if [e['job_id'] for e in keep] != ['TLDR-B1325'] or [e['job_id'] for e in done] != ['TLDR-1106a']:
                ok = False; why.append(f'keep {keep} done {done}')
            if len(rows) != 1 or rows[0]['kind'] != 'not-landed' or rows[0]['kept_in_queue'] != ['TLDR-B1325']:
                ok = False; why.append(f'alarm rows {rows}')
            mism = dict(full); mism[PRE + 'job_instances/X/record.txt'] = 'e' * 40
            bad2, _, keep2 = verify_landed(mism, expected, [ep])
            if list(bad2) != [PRE + 'job_instances/X/record.txt'] or len(keep2) != 1: ok = False; why.append(f'mismatch {bad2}')
            bad3, done3, keep3 = verify_landed(full, expected, [ep, eh])
            if bad3 or keep3 or len(done3) != 2: ok = False; why.append(f'complete batch not done {bad3} {keep3}')
            dl = {PRE + 'gone.md': None}
            if verify_landed(full, dl, [])[0] or not verify_landed({**full, PRE + 'gone.md': 'x'}, dl, [])[0]:
                ok = False; why.append('deletion verify')
        finally:
            L = oldL
    print('pusher landed-verify selftest', 'PASS 8/8' if ok else 'FAIL ' + '; '.join(why))
    return 0 if ok else 1


def main(a):
    if '--status' in a:
        st = load_state(); hour = len([t for t in st['calls'] if t > max(time.time() - 3600, REGIME_START)])
        print(json.dumps({'queue': gitq.depth(), 'own_calls_last_hour': hour, 'last': st.get('last'),
                          'paused_until': st.get('paused_until'), 'stop_file': os.path.exists(STOP)}, indent=1)); return 0
    if '--loop' in a:
        i = a.index('--loop'); arg = a[i + 1] if len(a) > i + 1 else '60'
        adaptive = arg == 'adaptive'                       # ADAPT-1905
        every = int(arg) if arg.isdigit() else 60
        # ENG-PUSHER-RACE-1955: singleton loop. Supervisor wake + watchdog
        # both started a loop 1s apart at 19:39; the duplicate raced every
        # cycle. The loop lock is held for the process lifetime; a second
        # loop exits loud and the watchdog keeps watching the real pidfile.
        global _LOOP_FD
        os.makedirs(HID, exist_ok=True)
        _LOOP_FD = open(LOOP_LOCK, 'a')
        try:
            fcntl.flock(_LOOP_FD, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            log_line(f'START REFUSED duplicate pusher loop (pid {os.getpid()}): {LOOP_LOCK} held by the running loop; exiting')
            print('duplicate pusher loop refused: another loop holds ' + LOOP_LOCK)
            return 0
        _LOOP_FD.seek(0); _LOOP_FD.truncate(); _LOOP_FD.write(str(os.getpid())); _LOOP_FD.flush()
        open(HID + 'pusher.pid', 'w').write(str(os.getpid()))
        # A-628: heartbeat at startup, not only after the first cycle. The old
        # order left the previous pusher's stale heartbeat in place while the
        # first cycle blocked in fetch, so the watchdog killed the new pusher
        # every 15 s poll and each restart spawned another contending fetch
        # (2026-12-17 23:33-23:35, heartbeat 3565s+ on a seconds-old pid).
        open(HID + 'heartbeat', 'w').write(now_ny().isoformat())
        with _try_lock(CYCLE_LOCK) as _got:
            # Never steal a live cycle's recovery copy: recover only when
            # no cycle is running (per-owner live files are also skipped
            # inside recover_inflight itself).
            n = gitq.recover_inflight() if _got else 0
            if not _got: log_line('START: cycle lock held by a live cycle; inflight recovery skipped this start')
        if n: log_line(f'START: {n} in-flight entries from a killed cycle put back in the queue')
        if adaptive: log_line(f'START adaptive interval: share {BUDGET_SHARE:.0%}, floor {INTERVAL_MIN}s, ceiling {INTERVAL_MAX}s, idle {INTERVAL_IDLE}s, pause under {FLOOR}')
        while True:
            t0 = time.time()
            # ENG-PUSHER-RACE-1955: pidfile self-heal. A concurrent
            # restart_if_stale rm deleted the new loop's pidfile, so the
            # watchdog saw 'none' and spawned refused duplicates every poll.
            try:
                if open(HID + 'pusher.pid').read().strip() != str(os.getpid()):
                    open(HID + 'pusher.pid', 'w').write(str(os.getpid()))
            except OSError:
                open(HID + 'pusher.pid', 'w').write(str(os.getpid()))
            open(HID + 'heartbeat', 'w').write(now_ny().isoformat())   # A-628: cycle start = alive
            try: cycle()
            except Exception as ex: log_line(f'LOOP ERROR {type(ex).__name__}: {ex}')
            open(HID + 'heartbeat', 'w').write(now_ny().isoformat())
            reexec_if_code_changed()   # PUSHER-REEXEC-0228: cycle() returned, nothing in flight
            st = load_state(); pu = st.get('paused_until') or 0
            if adaptive:
                rl = st.get('rl') or {}
                h = sorted(st.get('cpc_hist') or [10]); cpc = h[len(h) // 2]
                secs, why = adaptive_interval(rl.get('remaining'), rl.get('reset'), time.time(), cpc, gitq.depth())
                wait = max(5, secs - (time.time() - t0))
                line = f'{now_ny():%Y-%m-%d %H:%M:%S} | INTERVAL {secs}s | remaining {rl.get("remaining")} | queue {gitq.depth()} | {why}'
                try:
                    with open(HID + 'interval.log', 'a') as f: f.write(line + '\n')
                except OSError: pass
                if st.get('last_interval') != (secs, why.split(':')[0]):
                    log_line(line.split(' | ', 1)[1]); st['last_interval'] = (secs, why.split(':')[0]); save_state(st)
                end = time.time() + wait
                while time.time() < end:                    # idle: local queue check every 60 s, no API
                    time.sleep(min(IDLE_TICK, max(1, end - time.time())))
                    # A-986: a REST_BLOCK/pause wait can exceed the watchdog's
                    # 1200s heartbeat bound; heartbeat through the wait so the
                    # watchdog never kill-restarts a correctly paused loop.
                    open(HID + 'heartbeat', 'w').write(now_ny().isoformat())
                    reexec_if_code_changed()   # PUSHER-REEXEC-0228: idle wait between cycles, nothing in flight
                    if why.startswith('idle') and gitq.depth() > 0: break
                continue
            wait = max(5, every - (time.time() - t0))
            if pu and pu > time.time(): wait = max(wait, min(pu - time.time() + 5, 900))
            time.sleep(wait)
            reexec_if_code_changed()   # PUSHER-REEXEC-0228: fixed-interval loop, between cycles
    if '--selftest-reexec' in a: return selftest_reexec()
    if '--selftest-adaptive' in a: return selftest_adaptive()
    if '--selftest-content-pace' in a: return selftest_content_pace()
    if '--selftest-push-retry' in a: return selftest_push_retry()
    if '--selftest-moved-merge' in a: return selftest_moved_merge()
    if '--selftest-shared-jsonl' in a: return selftest_shared_jsonl()
    if '--selftest-noema-pull' in a: return selftest_noema_pull()
    if '--selftest-inbox-create-only' in a: return selftest_inbox_create_only()
    if '--selftest-delete-precedence' in a: return selftest_delete_precedence()
    if '--selftest-delete-live' in a: return selftest_delete_live()
    if '--selftest-delete' in a: return selftest_delete()
    if '--selftest-binary' in a: return selftest_binary_route()
    if '--selftest-verify' in a: return selftest_verify()
    if '--selftest-queue-drop' in a: return selftest_queue_drop()
    if '--selftest-pusher-race' in a: return selftest_pusher_race()
    if '--selftest-stamp-isolate' in a: return selftest_stamp_isolate()
    if '--selftest-seal-atomic' in a: return selftest_seal_atomic()
    if '--selftest-stamp-regress' in a: return selftest_stamp_regress()
    if '--selftest-rest-block' in a: return selftest_rest_block()
    if '--selftest-eof-retry' in a: return selftest_eof_retry()
    if '--selftest-blob-size' in a: return selftest_blob_size()
    if '--selftest-unit-pdf-pull' in a: return selftest_unit_pdf_pull()
    if '--selftest-admit-after-conflict' in a: return selftest_admit_after_conflict()
    if '--selftest-drift-scope' in a: return selftest_drift_scope()
    if '--dry-run' in a: print(cycle(dry=True)); return 0
    print(cycle()); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
