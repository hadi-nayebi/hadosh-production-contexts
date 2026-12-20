#!/usr/bin/env python3
"""Five-star time ledger (Hadi 2026-12-15 21:45/21:46; five stars 22:55/23:00).

Recomputes, from git only, how many runs, reviews and fix versions each
first-run test job needs to reach five stars (unit of five: 3 atomic jobs
+ OPS-LANE-TLDR + OPS-LANE-RESPOND; earned stars stand, graduation at 5), and projects the phase end
from measured throughput (stars per wall-hour across the open jobs together),
never by adding minutes up.

Source: the sz-jobs mirror after `git fetch --depth 1500 origin muse/sz-jobs`;
everything is read with `git show FETCH_HEAD:<path>` / `git log FETCH_HEAD`.
Nothing from the fetched tree is executed.

Usage:
  python3 star_ledger.py            # write STAR_LEDGER.md + star_ledger.json beside this file
  python3 star_ledger.py --selftest # planted cases
  python3 star_ledger.py --repo DIR --ref FETCH_HEAD --print
  python3 star_ledger.py --holds PATH --print   # alternate holds file (temp-copy release check)

Star holds (star_holds.json beside this file): a round both leads agreed
does not count yet (e.g. PDF-ASSEMBLE R5, r-1082: caption font left open,
sides diverged) is listed HELD with its reason and excluded from star,
confirmation and graduation totals. Releasing a hold = deleting its entry,
with both leads' agreement recorded in the commit message. A malformed
holds file fails loud; it never silently counts a held star.
"""
import hashlib, json, os, re, subprocess, sys
from datetime import datetime, timezone

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
HOLDS_PATH = os.path.join(HERE, 'star_holds.json')
REPO = os.path.expanduser('~/workspace/section-zero/repo')
PREFIX = 'section-zero/jobs/plans/'
# Open jobs in first-run order (Hadi 21:43 three jobs; 22:55 test unit of five = 3 jobs + 2 TLDR types).
JOBS = [('1', 'PDF-SEGMENT', 'pdf'), ('2', 'PDF-SEG-CONTEXT', 'pdf'), ('3', 'PDF-SEG-DRAFT', 'pdf'),
        ('4', 'PDF-PANEL-IMAGE', 'pdf'),
        # Test-unit TLDR types (Hadi 22:55): stars come from Context TLDR+response
        # pairs in hq/lane_tldr/Context/ once cross-reviewed; no complete pair yet = 0.
        ('5', 'OPS-LANE-WAKEUP', 'ops'), ('6', 'OPS-LANE-RESPOND', 'ops'),  # 5 renamed from OPS-LANE-TLDR (WAKEUP rename, D61)
        # D21 five-in-test (Hadi 03:13): next link after PANEL-IMAGE, R1 minted both sides queueR170
        ('7', 'PDF-SEG-IMAGE', 'pdf'),
        # ASSEMBLE R1 U12 both DONE 2026-12-16, star 1; R2 U9 minted TLDR-1021
        ('8', 'PDF-ASSEMBLE', 'pdf')]

# WAKEUP rename (Hadi 2026-12-16 22:19-22:22, D61): legacy id -> current id. Instances,
# version history and review files filed under the legacy id count for the renamed type.
LEGACY = {'OPS-LANE-TLDR': 'OPS-LANE-WAKEUP'}


def canon_type(t):
    return LEGACY.get(t, t)


def legacy_ids(typ):
    return [o for o, n in LEGACY.items() if n == typ]


def untracked_test_types(instance_names, jobs=None):
    """Types with test-round instances (<TYPE>-...-(ravi|noema)-R<n>[-R]) that JOBS does not list:
    a type in testing whose stars the ledger silently never counts (SEG-IMAGE R1 ran 03:30 unlisted)."""
    known = {t for _, t, _ in (jobs or JOBS)}
    known |= {o for o in LEGACY if LEGACY[o] in known}
    out = set()
    for n in instance_names:
        m = re.match(r'^(.+?)-[A-Z0-9]+-(?:ravi|noema)-R\d+(?:-R)*(?:\.md)?$', n)
        if m and m.group(1) not in known and not any(m.group(1).startswith(k + '-') for k in known):
            out.add(m.group(1))
    return sorted(out)
def derive_jobs(instance_names, type_paths, jobs=None):
    """JOBS + every type with test-round instances not yet listed (n-2211 agreement:
    derive from untracked_test_types instead of a hand list, or the next slot type's
    stars silently never count). Group from the type file path; unknown group = 'pdf'
    fallback only affects version-history lookup, never star counting."""
    jobs = list(jobs or JOBS)
    grp = {}
    for path in type_paths:
        m = re.search(r'job_types/([^/]+)/([A-Z0-9-]+)\.md$', path)
        if m:
            grp[m.group(2)] = m.group(1)
    n = max(int(j[0]) for j in jobs)
    for typ in untracked_test_types(instance_names, jobs):
        n += 1
        jobs.append((str(n), typ, grp.get(typ, 'pdf')))
    return jobs


TOTAL_JOBS = 100  # fallback only; main() derives the denominator from ASSIGNMENT.md at the pinned ref
# (wake0008: the hardcoded 98 went stale when rows 99/100 OPS-LANE-TLDR/RESPOND were ratified,
# undercounting remaining stars by 10; a constant denominator will drift again, so count the rows)


def count_assignment_rows(text):
    """Denominator = numbered ASSIGNMENT.md table rows, exactly 1..N with no gap or duplicate."""
    nums = [int(m.group(1)) for m in re.finditer(r'^\|\s*(\d+)\s*\|', text, re.M)]
    if not nums or nums != list(range(1, len(nums) + 1)):
        raise ValueError(f'ASSIGNMENT.md rows are not exactly 1..N: {nums[:5]}...{nums[-3:] if nums else []}')
    return len(nums)


def catalog_denominator(assignment_text, review_names, type_names):
    """Denominator rule (Ravi 2026-12-16): counted = ASSIGNMENT row AND
    canonical cross-review; other written files are unlisted drafts
    (TLDR-NOEMA), so 101 counted -> 505 stars until it is listed+reviewed."""
    count_assignment_rows(assignment_text)  # gap/duplicate guard stands
    assigned = set(re.findall(r'^\|\s*\d+\s*\|\s*([A-Z0-9-]+)\s*\|', assignment_text, re.M))
    reviewed = {m.group(1) for n in review_names
                if (m := re.match(r'(.+)-(?:ravi|noema)-r\d+\.md$', n))}
    reviewed |= {canon_type(r) for r in reviewed}  # WAKEUP rename: legacy-id reviews count for the renamed type
    counted = assigned & reviewed
    drafts = sorted(set(type_names) - counted)
    phrase = f"{len(counted)} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return len(counted), drafts, phrase


def catalog_info(repo, ref):
    text = git(repo, 'show', f'{ref}:{PREFIX}job_types/ASSIGNMENT.md')
    names = git(repo, 'ls-tree', '-r', '--name-only', ref, f'{PREFIX}job_types/').split()
    reviews = [os.path.basename(n) for n in names if '/_reviews/' in n]
    types = [os.path.basename(n)[:-3] for n in names
             if re.search(r'/job_types/[^_/][^/]*/[A-Z][A-Z0-9]*-[A-Z0-9-]*\.md$', n)]
    return catalog_denominator(text, reviews, types)


def total_jobs(repo, ref):
    return catalog_info(repo, ref)[0]
def load_holds(path=None):
    """Star holds: [{type, round, reason, release_condition, agreed_by, date}].
    Missing file = no holds. Malformed = ValueError (fail loud: a broken
    holds file must never silently count a held star)."""
    path = path or HOLDS_PATH
    if not os.path.exists(path):
        return []
    holds = json.load(open(path))
    if not isinstance(holds, list):
        raise ValueError(f'{path}: holds must be a list')
    for h in holds:
        if not isinstance(h, dict) or not all(
                h.get(k) for k in ('type', 'round', 'reason', 'release_condition', 'agreed_by', 'date')):
            raise ValueError(f'{path}: hold missing a required field: {h!r}')
    return holds


def round_label(instance_id):
    """'PDF-ASSEMBLE-U8-ravi-R5' -> 'R5'; redo suffix '-R5-R' -> 'R5'."""
    found = re.findall(r'-R(\d+)(?=-|$)', str(instance_id))
    return f'R{int(found[-1])}' if found else None


def _norm_round(v):
    v = str(v).strip().upper()
    if v.isdigit():
        return f'R{int(v)}'
    m = re.fullmatch(r'R(\d+)', v)
    return f'R{int(m.group(1))}' if m else v


def hold_matches(hold, typ, rnd):
    return (hold.get('type') == typ and _norm_round(hold.get('round', '')) in
            {round_label(rnd[side]['instance']) for side in ('ravi', 'noema')} - {None})


STARS_TO_GRADUATE = 5  # Hadi 2026-12-15 22:55/23:00, r-910 (was 3)
# Same-input rule since Hadi 19:49 EST (one job, same input both sides); Ravi decision 21:50:
# a different-input or different-version pair is a FAILED round regardless of date. No legacy stars.
MIN_STARS_FOR_PROJECTION = 3
NO_LOOPS_SECTION = '''
## No star loops (round_check.py)

Rule (Hadi 2026-12-15 21:53, ~/AGENTS.md "No star loops / feature creep"): a job must never loop improve → rerun → improve with no star.
- The star belongs to the round that passed on the version it ran; later improvements never take it back.
- Between two rounds at most ONE version bump, holding only run-exposed lines (`run_evidence:` citing a job_instances/ path or output diff, L×I ≥ 9); everything else goes to `_later/<TYPE>.md`.
- Owner-first: the other lead can call a line creep; minor needs both leads.
- Stop signal: when the most obvious remaining improvement is minor, no bump; the next round runs the same version and still earns its star.
- A round runs the version + input SHA pinned at its mint; versions landing mid-round wait for the next round.
- Two failed rounds in a row → diagnose and park the job, run another open job; a third goes to Hadi in one line.
Command: `python3 job_types/_plan_jobs/round_check.py` (exit 0 clean, 1 = (a) bumps/(b) evidence/(c) pin refused, 2 = (d) creep alarm only); `--selftest` for planted cases.
'''
LOAD_CEILING = 0.80


# ---------------------------------------------------------------- helpers
def ts(s):
    if not s:
        return None
    s = str(s).strip().strip("'\"")
    if not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def mins(a, b):
    return None if (a is None or b is None) else round((b - a).total_seconds() / 60, 1)


def est(d):
    if d is None:
        return '-'
    import zoneinfo
    return d.astimezone(zoneinfo.ZoneInfo('America/New_York')).strftime('%H:%M')


# Parallel fetch in the shared mirror rewrites FETCH_HEAD and holds
# shallow.lock mid-run (r-910: round_check ls-tree exit 128, ledger crash
# r-909). Two defences: pin the ref to a sha once (pin_ref, called in main
# of both scripts) so a landing fetch cannot mix heads inside one run, and
# retry only the transient lock/FETCH_HEAD errors, never a genuine miss
# (a missing path at a pinned sha stays missing; callers catch it).
TRANSIENT = ('shallow.lock', 'cannot lock ref', 'FETCH_HEAD')


def _run_git(repo, args):
    # errors='replace': git show on a binary file in a commit (explainer
    # PNG/mp3) must not crash evidence scans (round_check 2026-12-16 00:03).
    return subprocess.run(['git', '-C', repo, *args], capture_output=True,
                          text=True, errors='replace')


_GIT_CACHE = {}


def git(repo, *args, _sleep=None):
    # TLDR-1249g: 4 tries / ~3s of backoff lost to a concurrent depth-1500
    # fetch holding FETCH_HEAD (12:49 wake demand_stat crash; this ledger
    # crashed the same way minutes later in pin_ref). 10 tries, capped
    # 1.5s sleeps = ~12s window; genuine misses still raise at once.
    # A-1582: read-only calls at a pinned sha are immutable, so cache them
    # in-process -- main/load_git/catalog_info each re-walked the same
    # ls-tree/log under load. FETCH_HEAD is mutable, never cached.
    cacheable = args and args[0] in ('ls-tree', 'log', 'show', 'rev-parse') \
        and not any('FETCH_HEAD' in str(a) for a in args)
    key = (repo, args)
    if cacheable and key in _GIT_CACHE:
        return _GIT_CACHE[key]
    import time
    _sleep = _sleep or time.sleep
    for attempt in range(10):
        r = _run_git(repo, args)
        if r.returncode == 0:
            if cacheable:
                _GIT_CACHE[key] = r.stdout
            return r.stdout
        if attempt < 9 and any(t in (r.stderr or '') for t in TRANSIENT):
            _sleep(min(0.5 * (attempt + 1), 1.5))
            continue
        raise subprocess.CalledProcessError(r.returncode, ['git', *args], r.stdout, r.stderr)


def batch_show(repo, specs, runner=None, raw=False):
    """STARCDL timeout fix (sprint 00:35 killed at 100 s): one `git show` subprocess
    per instance/submit note/type version cost ~130 ms each on this cell (measured
    685 shows = 88.6 s of a run that never finished in 280 s). One
    `git cat-file --batch` process reads every `<rev>:<path>` spec instead.
    Returns {spec: text or None (missing)}; same bytes `git show` printed."""
    specs = list(dict.fromkeys(specs))
    if not specs:
        return {}
    if runner is None:
        # blob:none mirror: a fresh FETCH_HEAD's blobs are not local, and cat-file
        # lazy-fetches each one in its own round trip (measured: 88.8 s for one
        # batch). cat-file --batch-check resolves <rev>:<path> through trees
        # only (no blob fetch) and, unlike one rev-parse for all specs, a
        # single missing path does not fail the whole batch into the lazy
        # path (A-1582: _refbytes paths that moved did exactly that).
        # A-1582 profile (2026-12-19 23:29 EST, load ~6-12): the old code
        # also re-fetched every sha over the network and re-scanned every
        # local object (~3 s) on EVERY batch_show call -- 16 scans = 44.7 s
        # and 14 fetches = 31 s of the first 92 subprocesses, before the
        # per-type version histories even finished; run killed at 240 s.
        # Local-first instead: cached object set, prefetch only the shas
        # actually missing, refresh the cache only after a prefetch.
        # A-1582 root cause (2026-12-19 23:49 EST): --batch-check WITHOUT
        # GIT_NO_LAZY_FETCH lazy-fetches promised blobs spec by spec in
        # this blob:none mirror (child burned 29 s CPU in 4 min on the
        # 1,340 instance specs, all already local; same batch with
        # GIT_NO_LAZY_FETCH=1: 2.3 s wall). Every cat-file read here is
        # local-only; prefetch_blobs is the one explicit network path.
        # Bare sha specs are their own resolution -- batch-check on a
        # missing bare sha would answer 'missing' and skip the prefetch.
        env = {**os.environ, 'GIT_NO_LAZY_FETCH': '1'}
        pspecs = [x for x in specs if not re.fullmatch(r'[0-9a-f]{40}', x)]
        bc = subprocess.run(['git', '-C', repo, 'cat-file', '--batch-check=%(objectname)'],
                            input='\n'.join(pspecs) + '\n' if pspecs else '',
                            capture_output=True, text=True, errors='replace', env=env)
        if bc.returncode == 0 and len(bc.stdout.splitlines()) == len(pspecs):
            shas = {x: x for x in specs if re.fullmatch(r'[0-9a-f]{40}', x)}
            for x, ln in zip(pspecs, bc.stdout.splitlines()):
                tok = ln.split()
                shas[x] = tok[0] if tok and re.fullmatch(r'[0-9a-f]{40}', tok[0]) else None
            have = local_objects(repo)
            if have is not None:
                missing = [v for v in shas.values()
                           if v and v not in have and v not in _PREFETCH_TRIED]
                if missing:
                    # Mark tried only when the fetch machinery worked
                    # (rc >= 0: bisect isolated any bad pins); a lock or
                    # network failure must retry on the next batch, never
                    # answer a good blob None for the rest of the run.
                    if prefetch_blobs(repo, missing) >= 0:
                        _PREFETCH_TRIED.update(missing)
                    have = local_objects(repo, refresh=True) or have
                # A sha still absent (a pin to a blob that never reached
                # origin, e.g. an unlanded local edit) costs ~20 s of CPU
                # per lookup here: git scans every pack then lazy-fetches.
                # Answer those None without asking.
                gone = [x for x in specs if not shas.get(x) or shas[x] not in have]
                keep = [x for x in specs if x not in gone]
                miss = {x: None for x in gone}
                return {**miss, **batch_show(repo, keep, runner=lambda inp: subprocess.run(
                    ['git', '-C', repo, 'cat-file', '--batch'], input=inp, capture_output=True,
                    env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'}), raw=raw)} if keep else miss
    run = runner or (lambda inp: subprocess.run(['git', '-C', repo, 'cat-file', '--batch'],
                                                input=inp, capture_output=True,
                                                env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'}))
    r = run(('\n'.join(specs) + '\n').encode())
    if r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, ['git', 'cat-file', '--batch'], r.stdout, r.stderr)
    out, i, got = r.stdout, 0, {}
    for spec in specs:
        nl = out.index(b'\n', i)
        head = out[i:nl].decode(errors='replace').split()
        i = nl + 1
        if len(head) == 3 and head[1] in ('blob', 'tree', 'commit', 'tag'):
            size = int(head[2])
            got[spec] = out[i:i + size] if raw else out[i:i + size].decode(errors='replace')
            i += size + 1   # trailing LF after each object
        else:               # '<spec> missing' / ambiguous
            got[spec] = None
    return got


_LOCAL_OBJECTS = {}
_PREFETCH_TRIED = set()  # shas already prefetched this run: a pin that never
# reached origin stays missing, and re-asking every batch would re-run the
# bisect fetches + all-objects rescan it was meant to avoid (A-1582).


def local_objects(repo, runner=None, refresh=False):
    """Every object id present in the mirror's packs/loose store, without any
    lazy fetch. None if git cannot list them. Cached per repo for the run
    (A-1582: the scan measured 1.2-5.0 s under load, not ~0.1 s, and
    batch_show called it once per batch); refresh=True after a prefetch
    that may have added objects. A stale cache only ever costs one
    redundant prefetch of a sha an external fetch already landed, never a
    wrong answer: batch_show refreshes after prefetching its missing set
    before classifying anything gone."""
    if runner is None and not refresh and repo in _LOCAL_OBJECTS:
        return _LOCAL_OBJECTS[repo]
    run = runner or (lambda: subprocess.run(['git', '-C', repo, 'cat-file', '--batch-all-objects',
                                              '--batch-check=%(objectname)'], capture_output=True, text=True,
                                             env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'}))
    try:
        r = run()
        have = set(r.stdout.split()) if r.returncode == 0 else None
    except Exception:
        have = None
    if runner is None and have is not None:
        _LOCAL_OBJECTS[repo] = have
    return have


def prefetch_blobs(repo, shas, runner=None):
    """STARCDL: the mirror is a blob:none partial clone, so each unseen blob read
    lazy-fetches from origin in its own round trip (measured 12 resolves = 32.5 s,
    ~2.7 s each, longer when the network is slow: the 00:35 100 s kill). One
    `git fetch` of every needed blob sha first (git transport, no API token), then
    reads are local. Best effort: a failed prefetch leaves the old lazy path."""
    shas = sorted({x for x in shas if re.fullmatch(r'[0-9a-f]{40}', x or '')})
    if not shas:
        return 0
    run = runner or (lambda cmd: subprocess.run(cmd, capture_output=True, timeout=60))
    try:
        r = run(['git', '-C', repo, '-c', 'fetch.negotiationAlgorithm=noop', 'fetch', '-q', '--no-tags',
                 '--no-write-fetch-head', '--recurse-submodules=no', 'origin', *shas])  # no --filter: blob:none drops explicitly wanted blobs too (measured: cat-file still lazy-fetched)
        if r.returncode == 0:
            return len(shas)
        # A-1582: one pin sha that never reached origin fails the WHOLE
        # fetch (rc128, measured twice in one run), so every good blob in
        # the batch stayed missing and batch_show answered None for it.
        # Bisect only on that exact error -- never on a lock/network
        # failure, where splitting would multiply fetches under load.
        err = (r.stderr or b'').decode(errors='replace') if isinstance(r.stderr, bytes) else str(r.stderr or '')
        if len(shas) > 1 and ("couldn't find remote ref" in err or 'not our ref' in err):
            mid = len(shas) // 2
            return (max(prefetch_blobs(repo, shas[:mid], runner=runner), 0)
                    + max(prefetch_blobs(repo, shas[mid:], runner=runner), 0))
        return -1
    except Exception:
        return -1


def pin_ref(repo, ref):
    # Resolve ref (usually FETCH_HEAD) to a commit sha once, with retry.
    # TLDR-1249g: a concurrent fetch can leave FETCH_HEAD empty (0 bytes,
    # measured 12:53) -- rev-parse then fails 'Needed a single revision'
    # (no TRANSIENT token, no retry) and stays broken until the next
    # fetch. Refetch once ourselves and retry, as demand_stat.pin_ref.
    try:
        return git(repo, 'rev-parse', '--verify', f'{ref}^{{commit}}').strip()
    except subprocess.CalledProcessError:
        if ref != 'FETCH_HEAD':
            raise
        _run_git(repo, ('fetch', '-q', '--depth', '1500', 'origin', 'muse/sz-jobs'))
        return git(repo, 'rev-parse', '--verify', f'{ref}^{{commit}}').strip()


def front_matter(text):
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    body = m.group(1) if m else text
    try:
        # A-1582: pure-Python safe_load of 1,340 instance front matters
        # measured 72.8 s under load; CSafeLoader 11.8 s with identical
        # results on every instance (repr-compared). Fall back where
        # libyaml is absent.
        d = yaml.load(body, Loader=yaml.CSafeLoader) if getattr(yaml, '__with_libyaml__', False) \
            else yaml.safe_load(body)
        if isinstance(d, dict):
            return d
    except yaml.YAMLError:
        pass
    d = {}  # fallback: top-level scalars only
    for line in body.splitlines():
        mm = re.match(r'^([a-z_]+):\s*(.*)$', line)
        if mm:
            d[mm.group(1)] = mm.group(2).strip().strip("'\"")
    d['_history_lines'] = [l for l in body.splitlines() if re.match(r"^- '?\d{4}-", l)]
    return d


# ---------------------------------------------------------------- attempts
def side_of(inst_id):
    # redo suffixes stack (-ravi-R1-R, -ravi-PROD-R): one optional group made
    # side_of return None and the SEG-IMAGE R1 star never paired (2026-12-16 04:12)
    m = re.search(r'-(ravi|noema)(-[A-Za-z0-9]+)*$', inst_id)
    return m.group(1) if m else None


def verdict_str(v):
    # A-497 (2026-12-17): a hand-written stamp `verdict: yes` unquoted parses
    # as YAML boolean True (PDF-LEGIBILITY-U13-ravi-R19, by
    # noema-pipeline-next1554); engine stamps are quoted 'yes'/'no' by
    # yaml.safe_dump. The boolean IS the yes/no the reviewer wrote, so
    # normalize it at parse instead of rewriting history stamps.
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    return str(v)

def parse_attempt(fm):
    inst = str(fm.get('instance_id', ''))
    hist = fm.get('history') or fm.get('_history_lines') or []
    hist = [str(h) for h in hist]
    reviews = []
    rv = fm.get('review')
    if isinstance(rv, dict) and rv.get('by'):
        reviews.append({'by': str(rv.get('by')), 'verdict': verdict_str(rv.get('verdict', '')),
                        'at': ts(rv.get('at'))})
    # GAPS-2036 C137 (Hadi 2026-12-16 19:51: a hand-off leaves a gated mark on
    # the instance or it did not happen): a hand-written history line
    # 'cross-review by X PASS' is NOT a review. Only the engine-written
    # `review` stamp (jobs.py review / _review_gate) counts toward a star.
    # The one legacy history-only instance (PDF-SEG-CONTEXT-U6S1-noema) was
    # transcribed into a review stamp in the same commit. History reviews
    # stay census-visible (queueR326, r-1332 census ask), never countable.
    history_reviews = []
    for h in hist:
        m = re.match(r"^'?(\S+) cross-review by (\w+) (PASS|FAIL)", h)
        if m:
            history_reviews.append({'by': m.group(2).lower(),
                                    'verdict': 'yes' if m.group(3) == 'PASS' else 'no',
                                    'at': ts(m.group(1))})
    minted = None
    for h in hist:
        m = re.match(r"^'?(\S+) PLANNED->", h)
        if m:
            minted = ts(m.group(1)); break
    src = fm.get('source') or []
    if isinstance(src, str):
        src = [src] if src.strip() else []
    # Per-side test registries (ASSET-ADOPT v5 design, both leads agreed):
    # registry-test-ravi.json vs registry-test-noema.json is the same input
    # slot by construction; neither the path side token nor that pin's sha
    # is input identity (each side appends its own entries, so the copies
    # diverge by design -- C143/queueR310 in jobs.py mint gate). C092
    # (2026-12-18): keeping the sha here while rewriting the path to
    # registry-test-<side>.json defeated norm_side_input's sha-drop (its
    # ravi|noema token no longer matched), so every ASSET-ADOPT pair whose
    # test registries had diverged read same_input=False and never starred
    # (R5/R7 both cross-reviewed yes, 1/5 stars, canonical registry empty).
    # A-629 (2026-12-18): source also arrives as list[str] 'path @sha'
    # (all 71 PDF-FRESH-CHECK instances). Dict-only parsing made input ()
    # on both copies, so same-input was vacuous: a pair judging different
    # PDF shas would still star. Parse the string form into the same
    # (path, sha) pins; a bare string pins the path with sha ''.
    def _pin(s):
        if isinstance(s, dict):
            return (str(s.get('path')), str(s.get('sha') or ''))
        m = re.match(r'^(.*?)\s+@([0-9a-fA-F]+)$', str(s).strip())
        return (m.group(1), m.group(2)) if m else (str(s).strip(), '')
    inp = tuple(sorted(
        (re.sub(r'registry-test-(ravi|noema)\.json$', 'registry-test-<side>.json', p),
         '' if re.search(r'registry-test-(ravi|noema)\.json$', p) else sha)
        for p, sha in (_pin(s) for s in src if isinstance(s, (dict, str)) and str(s).strip())))
    own = fm.get('own_minutes')
    try:
        own = float(own)
    except (TypeError, ValueError):
        own = None
    seal = str(fm.get('seal_verdict') or fm.get('verdict') or '').strip().lower()
    if not seal and fm.get('fail_count') is not None:
        try: seal = 'fail' if int(fm['fail_count']) > 0 else 'pass'
        except (TypeError, ValueError): seal = ''
    # DONE stamp fallback (2026-12-16 ADOPT U1T/U3T ravi copies): lifecycle
    # DONE with done_at '' was silently excluded from rounds_for, so a
    # completed cross-reviewed pair never starred. The history transition
    # line carries the same instant; use it when done_at is missing.
    done = ts(fm.get('done_at'))
    if done is None:
        for h in hist:
            m = re.match(r"^'?(\S+) \S+->DONE\b", h)
            if m:
                done = ts(m.group(1))
    return {
        'seal_verdict': seal or None,
        'instance': inst, 'side': side_of(inst), 'type': str(fm.get('type_id', '')),
        'version': str(fm.get('type_version', '')), 'lifecycle': str(fm.get('lifecycle', '')),
        'input': inp, 'own_minutes': own,
        'minted': minted, 'claimed': ts(fm.get('claimed_at')), 'done': done,
        'claimed_by': str(fm.get('claimed_by') or ''), 'skill_sha': str(fm.get('skill_sha') or ''),
        # D64 (Hadi 2026-12-17 00:40 claim deadline, CLAIMDL-0041): an idle lane
        # of the OTHER side ran this copy after the 30m claim deadline; the
        # side field is unchanged but the run is not this side's evidence.
        'run_by_other_side': str(fm.get('run_by_other_side') or ''),
        'reviews': reviews, 'history_reviews': history_reviews,
        # D59 deadline drain (r-1376/r-1382, n-2354/n-2356 split):
        # deterministic check-review counts toward a star only with the
        # recorded guards (check_review_ok + pair guards in rounds_for);
        # judgment fallback drains lifecycle, star stays other-side.
        'deadline_drain': (
            {'from': str(fm.get('reassigned_from')), 'to': str(fm.get('reassigned_to') or ''),
             'reason': str(fm.get('reassign_reason') or ''),
             'at': str(fm.get('reassigned_at') or ''),
             'evidence': [str(x) for x in (fm.get('reassign_check_evidence') or [])]}
            if fm.get('reassigned_from') else None),
        # MAIN-1950r: the side chat's own review (side_review.py stamp) — shown, never a star:
        # only an other-side review in `reviews` (review_ok) closes a round.
        'side_review': (lambda sr: {'by': str(sr.get('by')), 'verdict': verdict_str(sr.get('verdict', '')), 'at': ts(sr.get('at')),
                                     'independent': sr.get('independent')}  # A-1591: maker-lane stamp is non-independent, never star evidence
                        if isinstance(sr, dict) and sr.get('by') else None)(fm.get('side_review')),
        # D64 claim-deadline (r-1476): who actually MADE this copy.
        # paired_makers is the evidence field; run_by_other_side marks a
        # copy an idle other-side lane ran after the claim deadline.
        'paired_makers': fm.get('paired_makers'),
        'run_by_other_side': fm.get('run_by_other_side'),
    }


# sprint0206: TestB is a live Ravi test lane (lanes.ravi.yaml, Hadi
# 2026-12-16 03:41) but was missing here, so a TestB-claimed confirmation
# copy (PDF-FRESH-CHECK-U6-ravi-R33, TestB-0055) could never count as
# lane-pair. Noema's pipeline-next is NOT in lanes.noema.yaml, so it is
# deliberately not added: that side still owes a lane claim.
LANE_NAMES = ('execute', 'forward', 'reviews', 'learning', 'context', 'testb')
MAIN_STREAM = re.compile(r'(wake|queue|tldr)', re.I)
def lane_pair_run(a):
    """D19 (Hadi 2026-12-16 01:27): a run counts as lane-pair only when a
    side-chat lane claimed it — claimed_by names a lane (Execute-0121,
    ravi-context, Context-0120) and no main stream (wake/queue/tldr)."""
    by = (a.get('claimed_by') or '').lower()
    # wake0133 attack: substring matching counted 'mycontextual-main' and a
    # bare 'context'/'reviews' as lane-pair. A lane claim is a whole token
    # (Context-0120, ravi-context, Execute-0121) plus another token naming
    # the stream; a lane word inside another word, or standing alone, is not
    # evidence a side-chat pair ran it.
    toks = [t for t in re.split(r'[^a-z0-9]+', by) if t]
    return (len(toks) >= 2 and not MAIN_STREAM.search(by)
            and any(t in LANE_NAMES for t in toks))
def confirmation_round(r):
    """D19: both sides lane-pair, same skill_sha pinned (non-empty, equal)."""
    x, y = r['ravi'], r['noema']
    return (lane_pair_run(x) and lane_pair_run(y)
            and bool(x.get('skill_sha')) and x.get('skill_sha') == y.get('skill_sha'))
REVIEW_BY = re.compile(r'^(ravi|noema)(-[a-z0-9]+)*$')
REVIEW_VERDICTS = ('yes', 'no', 'pass', 'fail')
# D59 closed deterministic set, mirror of review_deadline.DETERMINISTIC
# (core/jobs/review_deadline.py). Unknown/judgment types never count a
# check-review stamp: sampled verdicts are not complete proofs.
DETERMINISTIC_TYPES = {
    'PDF-SEGMENT', 'PDF-SEG-CONTEXT', 'PDF-ASSEMBLE',
    'ASSET-ADOPT', 'ASSET-PLAN', 'ASSET-REGISTRY',
}
def check_review_ok(a):
    """D59: a by=check-review stamp counts only when every guard is
    recorded on the instance: deterministic type, reassignment from the
    named other-side cross-review to check-review, and check evidence
    with at least one check rerun exit 0, no nonzero exit, no skipped
    (env-dependent) check -- a skip is not a complete proof. Pair
    guards (both lane-claimed, equal non-empty skill_sha) bind in
    rounds_for, where the pair exists."""
    d = a.get('deadline_drain') or {}
    other = 'noema' if a['side'] == 'ravi' else 'ravi'
    if a.get('type') not in DETERMINISTIC_TYPES:
        return False
    if d.get('from') != f'{other}-cross-review' or d.get('to') != 'check-review':
        return False
    ev = d.get('evidence') or []
    checks = [x for x in ev if x.startswith('check ')]
    if not checks or any(x.startswith('skip ') for x in ev):
        return False
    if not all(re.search(r' exit 0$', x) for x in checks):
        return False
    return any(r['by'].lower().strip() == 'check-review'
               and r['verdict'].lower().strip() in ('yes', 'pass')
               for r in a['reviews'])
LANE_SIDE = {'context': 'ravi', 'testb': 'ravi', 'teamwork': 'ravi',
             'production': 'ravi', 'execute': 'noema', 'forward': 'noema'}
def other_side_ok(a):
    other = 'noema' if a['side'] == 'ravi' else 'ravi'
    def valid(r):
        by = r['by'].lower().strip()
        # REG53: a bare side-unique lane agent (TestB-agent = ravi,
        # Execute-agent = noema) proves its side like the prefixed form
        # (jobs.reviewer_side / side_review.by_side A-1428).
        bare = bool(re.match(r'^[a-z]+-agent$', by)) and LANE_SIDE.get(by.split('-')[0]) == other
        return ((bool(REVIEW_BY.match(by)) and by.split('-')[0] == other) or bare) \
            and r['verdict'].lower().strip() in REVIEW_VERDICTS
    return any(valid(r) and r['verdict'].lower().strip() in ('yes', 'pass')
               for r in a['reviews'])
def _stream_tok(x):
    # jobs._lane_tok mirror: Context-1655 / ravi-context-agent -> 'context'
    t = [q for q in str(x or '').lower().split('-') if q]
    if len(t) > 1 and t[0] in ('ravi', 'noema'):
        t = t[1:]
    return t[0] if t else ''
def maker_lane(a):
    """Lane/stream that MADE this copy: claimed_by token, else the lane
    named in run_by_other_side ('ravi-Context ...'). '' = unproven."""
    tok = _stream_tok(a.get('claimed_by'))
    if tok and tok not in ('ravi', 'noema'):
        return tok
    m = re.match(r'\s*(?:ravi|noema)-([a-z]+)', str(a.get('run_by_other_side') or '').lower())
    return m.group(1) if m else ''
# A-1505: the Ravi-only reinterpretation is prospective only. Applied
# retroactively it manufactured 5 OPS-LANE-RESPOND stars (58 -> 63, no new
# star_at): R8's ravi copy was reviewed by its own side
# (ravi-sprint1804-sidereview) and R12/R13/R15/R16's noema-labelled copies
# were claim-deadline drains run by Ravi lanes -- one side made both copies
# under the D64 rule then in force. Rounds completed before the ruling keep
# the rules they ran under; earned stars stand, unearned ones never appear.
RAVI_ONLY_CUTOFF = ts('2026-12-19T21:42:00Z')  # 2026-12-19 16:42 EST


def lane_cross_ok(a):
    """RAVI-ONLY cross-review (Hadi 2026-12-19 16:42 Noema stopped;
    Context=A, Reviews/TestB=B): a ravi-side copy closes by an
    independent Ravi stream -- by=ravi-<stream>... or a bare Ravi-unique
    '<Lane>-agent' (Context/TestB/Production, REG53) whose stream is
    neither the maker lane nor the side-review lane (mirror of
    jobs._review_gate single-lead stamp). Bare 'ravi' and bare ambiguous
    lanes (Reviews/Learning) prove no distinct stream and never count;
    maker unproven never counts. The stamp must postdate RAVI_ONLY_CUTOFF
    (A-1505): before it, only the other side's stamp closed a copy."""
    if a.get('side') != 'ravi':
        return False
    maker = maker_lane(a)
    if not maker:
        return False
    sr = a.get('side_review') or {}
    sr_tok = _stream_tok(sr.get('by')) if isinstance(sr, dict) else ''
    for r in a['reviews']:
        by = r['by'].lower().strip()
        if not (re.match(r'^ravi-[a-z0-9]+(-[a-z0-9]+)*$', by)
                or (re.match(r'^[a-z]+-agent$', by)
                    and LANE_SIDE.get(by.split('-')[0]) == 'ravi')):
            continue
        tok = _stream_tok(by)
        if tok in (maker, sr_tok) or not tok:
            continue
        if not r.get('at') or r['at'] < RAVI_ONLY_CUTOFF:
            continue  # A-1505: pre-ruling own-side stamp is not a cross-review
        if r['verdict'].lower().strip() in ('yes', 'pass'):
            return True
    return False
def review_ok(a):
    # A-76 by-vocabulary (r-1332): stamp `by` must name a lead or lead
    # stream ('ravi', 'ravi-tldr2156') of the other side and verdict must
    # be in yes/no/pass/fail; anything else is not a countable stamp.
    # RAVI-ONLY: an independent Ravi stream's stamp on a ravi copy counts
    # the same way (lane_cross_ok) -- Noema's stamp is no longer required.
    return other_side_ok(a) or lane_cross_ok(a) or check_review_ok(a)


def review_at(a):
    t = [r['at'] for r in a['reviews'] if r['at']]
    return max(t) if t else None


def start_of(a):
    return a['minted'] or a['claimed'] or a['done']


# ---------------------------------------------------------------- rounds/stars
def round_number(inst_id):
    # objquest8 (n-2285): test rounds are named -T<n> as well as -R<n>
    # (ASSET-ADOPT U2-T1/U4-T2). Unrecognized, T1 paired cross-unit with
    # T2 and manufactured a failed round hiding earned pairs. Family is
    # part of the key: R3 and T3 are different named rounds.
    m = re.search(r'-(?:ravi|noema)-([RT])(\d+)', str(inst_id or ''))
    return (m.group(1), int(m.group(2))) if m else None


def round_key(inst_id):
    """STARPAIR (Hadi 01:37 "how many test minted jobs resulted in stars"):
    a round is the named round -- the instance id with its side token
    removed. PDF-SEG-CONTEXT-U10S1-ravi-REG2 paired with
    PDF-SEG-CONTEXT-U6S1-noema-* and PANEL-IMAGE-U14S2P5-ravi-REG4 with three
    different noema instances, each listed as a 'failed' round: 215 failed
    rounds, ~95% of them two unrelated jobs. Copies pair only within one
    key; a copy whose other side has not run is pending, never failed.
    Redo suffixes (-R, R1-R) and variant letters/versions (R4C, R4B, R4V2,
    R4-V2) stay inside their round; round<n>/r<n> read as R<n>. Ids with
    no side token key on the whole id."""
    s = str(inst_id or '')
    m = re.match(r'^(.*?)-(ravi|noema)(?:-(.*))?$', s)
    if not m:
        return s
    prefix, suf = m.group(1), (m.group(3) or '')
    suf = re.sub(r'(?i)(?:-?(?<![a-z])R)+$', '', suf) if re.search(r'(?i)(^|-)R$', suf) else suf
    suf = suf.strip('-')
    mm = re.match(r'(?i)^(?:round|r)(\d+)', suf)
    if mm:
        suf = 'R' + mm.group(1)
    else:
        mm = re.match(r'^([A-Za-z]+?)(\d+)', suf)
        if mm:
            suf = mm.group(1).upper() + mm.group(2)
        else:
            suf = re.sub(r'(?i)(-R)+$', '', suf).upper()
    return prefix + '|' + suf


def ravi_lane_pair(a, b):
    """A-1582: two -ravi- copies are a two-sided round when two different
    proven Ravi maker lanes made them (Context=A, Reviews/TestB=B) and
    both completed at/after RAVI_ONLY_CUTOFF. Before the ruling, or with
    one maker lane / an unproven maker, ravi+ravi never pairs -- the old
    pairing required a noema-labelled second copy, so a genuine
    Context-vs-TestB round could never star."""
    if a.get('side') != 'ravi' or b.get('side') != 'ravi':
        return False
    if not (a.get('done') and b.get('done')
            and min(a['done'], b['done']) >= RAVI_ONLY_CUTOFF):
        return False
    la, lb = maker_lane(a), maker_lane(b)
    return bool(la and lb and la != lb)


def pending_other_side(attempts):
    """STARPAIR: DONE copies whose round key has no DONE copy on the other
    side yet -- waiting for the other side, not failed."""
    live = [a for a in attempts if a['lifecycle'] == 'DONE' and a['done']]
    def partner(a, b):
        return (b['side'] != a['side'] or ravi_lane_pair(a, b)) and (
            round_key(b['instance']) == round_key(a['instance'])
            or (norm_side_input(b['input']) == norm_side_input(a['input']) and b['version'] == a['version']))
    return [a['instance'] for a in live if not any(partner(a, b) for b in live)]


def norm_side_input(inp):
    """objquest8 (n-2285): a per-side container path (registry-test-ravi
    vs registry-test-noema, inbox_ravi vs inbox_noema) is where a side
    writes, not what the round is about; its sha differs by construction
    (each side appends its own entries). Normalize the side token in the
    path and drop that pin's sha, so same substantive input pairs. A
    substantive pin (pdf/evidence/standards) still binds exactly."""
    out = []
    for path, sha in inp:
        norm = re.sub(r'(?<![a-z])(ravi|noema)(?![a-z])', '{side}', str(path))
        out.append((norm, '' if norm != str(path) else sha))
    return tuple(sorted(out))


def maker_side(a):
    """D64 paired_makers side tokens only. Bare lane names
    (['Production','TestB']) are pair evidence, never guessed."""
    pm = a.get('paired_makers')
    toks = set(re.findall(r'(?<![a-z])(ravi|noema)(?![a-z])',
                          json.dumps(pm).lower())) if pm else set()
    if len(toks) == 1:
        return toks.pop()
    return a.get('side')


def _rbo(x):
    r = x.get('run_by_other_side')
    return r not in (None, False, '') and str(r).strip().lower() not in ('false', 'no', '0', 'none', '')


def one_sided(a, pair=None):
    """One maker made both copies -> one-sided, never a star.
    RAVI-ONLY (Hadi 2026-12-19 16:42): two-sided now means two different
    LANES made the copies (Context=A, Reviews/TestB=B; a noema-labelled
    copy run by a Ravi lane as second copy, run_by_other_side recorded,
    pairs with the ravi copy the other lane made). Pair rule: both maker
    lanes proven -> one-sided iff the SAME lane made both. Maker lane
    unproven on either copy -> legacy D64 evidence decides, fail closed:
    run_by_other_side present, claimed_by leading side token != instance
    side, or paired_makers naming one maker side for both.
    Single-copy (pair=None, pairing preference only): legacy evidence.
    The lane-pair reading applies only to rounds both copies completed
    at/after RAVI_ONLY_CUTOFF (A-1505): a pre-ruling claim-deadline drain
    was one side running both copies, whatever lanes it used."""
    if pair is not None and a.get('done') and pair.get('done') \
            and min(a['done'], pair['done']) >= RAVI_ONLY_CUTOFF:
        la, lb = maker_lane(a), maker_lane(pair)
        if la and lb:
            return la == lb
    for x in ((a,) if pair is None else (a, pair)):
        if _rbo(x):
            return True
        m = re.match(r'\s*(ravi|noema)(?![a-z])', str(x.get('claimed_by') or '').lower())
        if m and x.get('side') and m.group(1) != x.get('side'):
            return True
    if pair is None:
        return False
    return bool(maker_side(a) and maker_side(a) == maker_side(pair)
                and (a.get('paired_makers') or pair.get('paired_makers')))



def rounds_for(attempts):
    """Pair attempts into rounds. Rules (planted in --selftest):
    - INVALIDATED/CANCELLED attempts are runs (cost) but never part of a round;
    - an arriving DONE attempt pairs with an unused DONE attempt of the other side
      on the same input and version -> round; star if both cross-reviews pass;
    - if only differing-input/version attempts exist on the other side: a FAILED
      round (any date) that does not consume the other side's attempt."""
    live = sorted([a for a in attempts if a['lifecycle'] == 'DONE' and a['done']], key=lambda a: a['done'])
    used, rounds = set(), []
    for a in live:
        # watchdog1613 (r-1184): a round is the named round. When both ids carry
        # -R<n>, different numbers are different rounds and never pair: ASSET-PLAN
        # star 4 paired ravi-R13 with noema-R8 (same input+version, both cross-
        # reviewed) while noema-R13 sat CLAIMABLE and ravi-R8's only review was
        # same-side. Number only, so redo/variant suffixes (R1-R, R4C) still pair
        # within their round; ids with no round number pair as before.
        opp = [b for b in live if (b['side'] != a['side'] or ravi_lane_pair(a, b))
               and b['instance'] not in used
               and b['done'] <= a['done'] and b['instance'] != a['instance']
               and not (round_number(a['instance']) and round_number(b['instance'])
                        and round_number(a['instance']) != round_number(b['instance']))]
        if a['instance'] in used or not opp:
            continue
        same = [b for b in opp if norm_side_input(b['input']) == norm_side_input(a['input']) and b['version'] == a['version']]
        # D64: prefer a copy its own side ran, so a claim-deadline copy never
        # hides a genuine two-sided partner.
        same.sort(key=lambda b: not one_sided(b))   # stable: genuine copies last
        # STARPAIR: among same-input copies prefer the same named round
        # (u4p2-P1 with P1, not P4); same input+version is the pairing
        # evidence itself, so a differently-labelled copy (U9 R6 with CONF)
        # still pairs. A differing-input copy is a failed round only within
        # the same named round; otherwise it is another job, and this copy
        # stays pending the other side (counted by pending_other_side).
        # a cross-label pair never steals a copy whose own named round has
        # a same-input partner on this side (u4p2 P4-noema must not take
        # P1-ravi while P1-noema exists).
        same = [b for b in same if round_key(b['instance']) == round_key(a['instance'])
                or not any(c['side'] == a['side'] and c['instance'] not in used
                           and c['instance'] not in (a['instance'], b['instance'])
                           and round_key(c['instance']) == round_key(b['instance'])
                           and norm_side_input(c['input']) == norm_side_input(b['input'])
                           and c['version'] == b['version'] for c in live)]
        same.sort(key=lambda b: round_key(b['instance']) == round_key(a['instance']))
        keyed = [b for b in opp if round_key(b['instance']) == round_key(a['instance'])]
        if not same and not keyed:
            continue
        pair = same[-1] if same else keyed[-1]
        end_t = max([t for t in (review_at(a), review_at(pair), a['done'], pair['done']) if t])
        ok = review_ok(a) and review_ok(pair)
        # D59 pair guards: a round relying on a check-review stamp (no
        # other-side stamp on that attempt) stars only as a confirmation
        # round -- both sides lane-claimed, equal non-empty skill_sha.
        if ok and any(check_review_ok(x) and not other_side_ok(x)
                      for x in (a, pair)):
            _r = {'ravi': a if a['side'] == 'ravi' else pair,
                  'noema': a if a['side'] == 'noema' else pair}
            ok = confirmation_round(_r)
        r = {'ravi': a if a['side'] == 'ravi' else pair, 'noema': a if a['side'] == 'noema' else pair,
             'same_input': norm_side_input(pair['input']) == norm_side_input(a['input']), 'same_version': pair['version'] == a['version'],
             'end': end_t, 'reviews_ok': ok}
        # C145 divergent-pair gate (Noema n-2222/n-2223, Ravi r-1178): divergence
        # binds the seal verdict each type emits (verdict token / fail_count sign),
        # never content spread inside a pass. Both verdicts present and different
        # on the same input+version -> divergent, no star, attempts not consumed.
        sv = (a.get('seal_verdict'), pair.get('seal_verdict'))
        # Two-sided means two different makers MADE the copies (two leads
        # pre-16:42; two Ravi lanes since). One maker running both drains
        # lifecycle but never stars; attempts stay unconsumed so a later
        # copy by another lane can still complete the round.
        if same and one_sided(a, pair):
            r['result'] = 'one-sided'
        elif same and sv[0] and sv[1] and sv[0] != sv[1]:
            r['result'] = 'divergent'
        elif same and one_sided(a, pair):
            # Same lane made both copies (or maker unproven with D64
            # evidence). Counted as runs, never a two-sided star; attempts
            # not consumed, so a copy another lane runs can still pair.
            r['result'] = 'one-sided'
        elif same and ok:
            r['result'] = 'star'
        elif same:
            r['result'] = 'pending-review'
        else:
            r['result'] = 'failed'
        rounds.append(r)
        if r['result'] in ('star', 'divergent'):
            # divergent consumes both runs: the finding stands once, the same
            # pair never re-lists or re-pairs into a later star (C145 draft rule)
            used.update({a['instance'], pair['instance']})
    return rounds


def version_history(repo, ref, typ, group, bodies=None, rows_by_path=None):
    hist = []
    for _id in [typ] + legacy_ids(typ):
        _version_history_path(repo, ref, f'{PREFIX}job_types/{group}/{_id}.md', hist,
                              bodies=bodies, rows_by_path=rows_by_path)
    hist.sort()
    first = {}
    for t, v in hist:
        first.setdefault(v, t)
    return first  # version -> first time seen in git (legacy-id file history included)


def _version_rows(repo, ref, path):
    out = git(repo, 'log', ref, '--format=%H %cI', '--', path)
    return [line.split(' ', 1) for line in out.splitlines() if ' ' in line]


def parse_version_log(out, wanted):
    """{path: [(commit, time, blob_sha)]} from one `git log --raw` over
    the wanted type-file paths (A-1582: 18 per-path history walks -> one,
    and --raw carries the new blob sha, so bodies fetch by bare sha with
    no <commit>:<path> resolution -- batch-check resolving thousands of
    historical specs against ~495 packs burned 35 s CPU and stalled a
    rerun past 6 min under load). Deletions (new sha all-zero) skipped."""
    rows = {path: [] for path in wanted}
    cur = None
    for line in out.splitlines():
        if line.startswith('@@'):
            cur = line[2:].split(' ', 1)
        elif cur and line.startswith(':'):
            meta, _, path = line.partition('\t')
            parts = meta.split()
            if len(parts) >= 4 and path.strip() in rows \
                    and re.fullmatch(r'[0-9a-f]{40}', parts[3]) \
                    and set(parts[3]) != {'0'}:
                row = (cur[0], cur[1], parts[3])
                if row not in rows[path.strip()]:
                    rows[path.strip()].append(row)
    return rows


def _version_history_path(repo, ref, path, hist, bodies=None, rows_by_path=None):
    rows = (rows_by_path or {}).get(path)
    if rows is None:
        rows = _version_rows(repo, ref, path)
    if bodies is None:
        bodies = batch_show(repo, [r[2] if len(r) > 2 else f'{r[0]}:{path}' for r in rows])
    for row in rows:
        h, t = row[0], row[1]
        key = row[2] if len(row) > 2 else f'{h}:{path}'
        body = bodies.get(key)
        if body is None:
            continue
        m = re.search(r'^version:\s*(\d+)', body, re.M)
        if m:
            hist.append((ts(t), int(m.group(1))))


def parse_review_log(out, typ, since):
    """Review-file first-seen times for one type from a --name-only log
    over _reviews/. Prefix is '<TYPE>-' (or a legacy id), so PDF-SEGMENT
    never captures PDF-SEG-CONTEXT files and vice versa."""
    prefixes = tuple(f'{_id}-' for _id in [typ] + legacy_ids(typ))
    seen, t = {}, None
    for line in out.splitlines():
        if line.startswith('@@'):
            # '@@<time>' (review-only log) or '@@<hash> <time>' (shared walk)
            t = ts(line[2:].split()[-1]); continue
        name = line.strip().split('/')[-1].split('\t')[-1]
        if name.startswith(prefixes):
            seen[name] = t  # log is newest first -> last write is oldest
    return sorted((n, t) for n, t in seen.items() if t and (since is None or t >= since))


def review_files(repo, ref, typ, since):
    out = git(repo, 'log', ref, '--name-only', '--format=@@%cI', '--',
              *[f'{PREFIX}job_types/_reviews/{_id}-*' for _id in [typ] + legacy_ids(typ)])
    return parse_review_log(out, typ, since)


# ---------------------------------------------------------------- ledger
def build(attempts_by_job, versions_by_job, reviews_by_job, now, load=None, total=TOTAL_JOBS, holds=None, pinned_head=None):
    holds = [dict(h, matched=False) for h in (holds or [])]
    jobs, all_stars, all_runs = [], [], []
    for num, typ, _ in JOBS:
        atts = sorted(attempts_by_job.get(typ, []), key=lambda a: start_of(a) or now)
        rds = rounds_for(atts)
        first_mint = min([start_of(a) for a in atts if start_of(a)], default=None)
        vfirst = versions_by_job.get(typ, {})
        stars, held, prev_t, prev_cost_idx = [], [], first_mint, 0
        for i, r in enumerate(rds):
            if r['result'] != 'star':
                continue
            hold = next((h for h in holds if hold_matches(h, typ, r)), None)
            if hold is not None:
                # HELD by lead agreement (star_holds.json): listed, never
                # counted as a star, confirmation or graduation. prev_t
                # stays at the last counted star, so the releasing round
                # carries the held round's runs in its cost.
                hold['matched'] = True
                held.append({'type': typ, 'round': _norm_round(hold['round']),
                             'reason': hold['reason'],
                             'release_condition': hold['release_condition'],
                             'agreed_by': hold['agreed_by'], 'date': hold['date'],
                             'ravi_run': r['ravi']['instance'],
                             'noema_run': r['noema']['instance'],
                             'version_ravi': r['ravi']['version'],
                             'version_noema': r['noema']['version'],
                             'end': r['end'].isoformat()})
                continue
            if len(stars) >= STARS_TO_GRADUATE:
                # D19 confirmation round: graduates, never a sixth star
                # (wake0207: SEGMENT U9 CONF counted 6/5, 19 stars).
                prev_t = r['end']; continue
            # cost = every run of this job finished since the previous star, up to this star
            runs = [a for a in atts if a['done'] and prev_t and prev_t <= (a['done']) <= r['end']] if stars else \
                   [a for a in atts if a['done'] and a['done'] <= r['end']]
            worker = sum(a['own_minutes'] or 0 for a in runs)
            untimed = [a['instance'] for a in runs if a['own_minutes'] is None]
            failed = [x for x in rds[:i] if x['result'] == 'failed' and (not stars or x['end'] > prev_t)]
            vers = sorted(v for v, t in vfirst.items() if t and prev_t and prev_t < t <= r['end']) if stars else \
                   sorted(v for v, t in vfirst.items() if t and first_mint and first_mint < t <= r['end'])
            rstart = min(start_of(r['ravi']), start_of(r['noema']))
            s = {'job': num, 'type': typ, 'star': len(stars) + 1, 'result': r['result'],
                 'version_ravi': r['ravi']['version'], 'version_noema': r['noema']['version'],
                 'same_input': r['same_input'], 'same_version': r['same_version'],
                 'ravi_run': r['ravi']['instance'], 'ravi_min': r['ravi']['own_minutes'],
                 'noema_run': r['noema']['instance'], 'noema_min': r['noema']['own_minutes'],
                 'reviews': [{'by': rv['by'], 'verdict': rv['verdict'], 'at': rv['at'].isoformat() if rv['at'] else None}
                             for a in (r['ravi'], r['noema']) for rv in a['reviews']],
                 'review_minutes': None,  # no review start stamps exist yet
                 'runs_used': len(runs), 'runs_untimed': untimed, 'failed_rounds': len(failed),
                 'fix_versions': vers, 'worker_min': round(worker, 1),
                 'round_start': rstart.isoformat(), 'star_at': r['end'].isoformat(),
                 'wall_round_min': mins(rstart, r['end']),
                 'wall_since_prev_min': mins(prev_t, r['end'])}
            stars.append(s); prev_t = r['end']
        cur_v = max(vfirst) if vfirst else None
        # A version a star/confirmation round ran is proven, never "since last star":
        # vfirst is first-seen-in-git, so a type file landing late put the confirmation
        # version itself in this list (SEGMENT [16], DRAFT [14] at 2026-12-16 03:44)
        # and the production gate refused every graduated job.
        counted = [r for r in rds if r['result'] == 'star'
                   and not any(hold_matches(h, typ, r) for h in holds)]
        proven_v = {int(r[side]['version']) for r in counted
                    for side in ('ravi', 'noema') if str(r[side]['version']).isdigit()}
        # TLDR-0022a (PDF-ASSEMBLE v13): pending is a VERSION fact, not a
        # first-seen-time fact. v13 landed 2026-12-16T18:38Z, before the v12
        # confirmation round ended 18:57Z, so t > prev_t dropped it:
        # versions_since_last_star=[] and PIPELINE printed "v13 stars 5/5"
        # with no post-star flag while lane_wake correctly refused v13
        # production (graduated v12). Any version above the highest proven
        # version is unproven whenever it landed; proven and superseded
        # (<= highest proven) versions never list.
        pending_v = sorted(v for v in vfirst if proven_v and v > max(proven_v)) \
            if proven_v else sorted(v for v, t in vfirst.items()
                                    if prev_t and t and t > prev_t)
        # A-1505 graduated_version: the highest version a counted both-pass
        # round proved (confirmation/regression rounds included), NOT the
        # 5th star's version -- stars[] caps at five, so stars[-1] lagged
        # the type files' graduated_version stamp on 7 of 11 graduated
        # types (CONTEXT stamp 12 vs 5th star v9, ASSEMBLE 16 vs v11, ...).
        # Emitted explicitly so consumers stop re-deriving it from stars[].
        graduated_v = max(proven_v) if proven_v else None
        is_graduated = len(stars) >= STARS_TO_GRADUATE and any(
            confirmation_round(r) for r in counted)
        jobs.append({'job': num, 'type': typ, 'first_mint': first_mint.isoformat() if first_mint else None,
                     'runs': [{'instance': a['instance'], 'side': a['side'], 'version': a['version'],
                               'lifecycle': a['lifecycle'], 'own_minutes': a['own_minutes'],
                               'input_sha': ','.join(s[:8] for _, s in a['input'] if s),
                               'done': a['done'].isoformat() if a['done'] else None,
                               'reviews': [r['by'] + ':' + r['verdict'] for r in a['reviews']],
                               'side_review': (a['side_review']['by'] + ':' + a['side_review']['verdict']) if a.get('side_review') else None} for a in atts],
                     'rounds': [{'ravi': r['ravi']['instance'], 'noema': r['noema']['instance'],
                                 'result': r['result'], 'same_input': r['same_input'],
                                 'held': any(hold_matches(h, typ, r) for h in holds),
                                 'same_version': r['same_version'], 'end': r['end'].isoformat()} for r in rds],
                     'stars': stars, 'held': held,
                     'pending_other_side': pending_other_side(atts),
                     # D19: five stars alone no longer graduate; at least one star
                     # round must be a lane-pair confirmation with skill pinned.
                     # A HELD round confirms nothing.
                     'confirmation': any(confirmation_round(r) for r in counted),
                     'graduated': is_graduated,
                     'graduated_version': graduated_v if is_graduated else None,
                     'proven_version': graduated_v,
                     'current_version': cur_v, 'versions_since_last_star': pending_v,
                     'review_files': [(n, t.isoformat()) for n, t in reviews_by_job.get(typ, [])]})
        all_stars += stars; all_runs += atts
    # pinned_head (n-3137/n-3138, REG29 class): the pin_ref sha this run
    # read, beside generated in JSON and in the md header, so a stale
    # ledger is distinguishable from a fresh one by head, not just time.
    return {'generated': now.isoformat(), 'pinned_head': pinned_head,
            'jobs': jobs, 'holds': holds,
            'totals': totals(jobs, all_stars, all_runs, now, load, total)}


def busy_union(intervals):
    iv = sorted((a, b) for a, b in intervals if a and b and b > a)
    total, cur = 0.0, None
    for a, b in iv:
        if cur and a <= cur[1]:
            cur = (cur[0], max(cur[1], b))
        else:
            if cur:
                total += (cur[1] - cur[0]).total_seconds()
            cur = (a, b)
    if cur:
        total += (cur[1] - cur[0]).total_seconds()
    return total / 60


def peak_concurrency(atts):
    ev = []
    for a in atts:
        if a['claimed'] and a['done'] and a['done'] >= a['claimed']:
            ev += [(a['claimed'], 1), (a['done'], -1)]
    peak = cur = 0
    for _, d in sorted(ev, key=lambda e: (e[0], e[1])):
        cur += d; peak = max(peak, cur)
    return peak


def totals(jobs, stars, runs, now, load, total=TOTAL_JOBS):
    n = len(stars)
    graduated = sum(1 for j in jobs if j['graduated'])
    remaining = total * STARS_TO_GRADUATE - n
    t = {'stars': n, 'graduated': graduated, 'total_jobs': total, 'remaining_stars': remaining,
         'held_rounds': sum(len(j.get('held', [])) for j in jobs),
         'divergent_rounds': sum(1 for j in jobs for r in j['rounds'] if r['result'] == 'divergent'),
         'runs_total': len(runs), 'runs_untimed': sum(1 for a in runs if a['own_minutes'] is None),
         'failed_rounds': sum(1 for j in jobs for r in j['rounds'] if r['result'] == 'failed'),
         'one_sided_rounds': sum(1 for j in jobs for r in j['rounds'] if r['result'] == 'one-sided'),
         'pending_other_side': sum(len(j.get('pending_other_side', [])) for j in jobs),
         'worker_min_total': round(sum(a['own_minutes'] or 0 for a in runs), 1),
         'peak_concurrent_runs': peak_concurrency(runs)}
    if n:
        t['worker_min_per_star'] = round(t['worker_min_total'] / n, 2)
        t['runs_per_star'] = round(len(runs) / n, 2)
        t['fix_versions_per_star'] = round(sum(len(s['fix_versions']) for s in stars) / n, 2)
        walls = [s['wall_since_prev_min'] for s in stars if s['wall_since_prev_min'] is not None]
        t['wall_min_per_star_mean'] = round(sum(walls) / len(walls), 1) if walls else None
    starts = [ts(j['first_mint']) for j in jobs if j['first_mint']]
    ends = sorted(ts(s['star_at']) for s in stars)
    proj = {'shown': False, 'reason': f'needs >= {MIN_STARS_FOR_PROJECTION} measured stars (have {n})'}
    if n >= MIN_STARS_FOR_PROJECTION and starts:
        t0 = min(starts)
        # stars per wall-hour across the open jobs together; overlapping rounds count once in time
        window_now = (now - t0).total_seconds() / 3600           # includes the current wait
        window_last = (ends[-1] - t0).total_seconds() / 3600     # first mint -> last star
        rate_low = n / window_now if window_now > 0 else None
        rate_mid = n / window_last if window_last > 0 else None
        rate_high = ((n - 1) / ((ends[-1] - ends[0]).total_seconds() / 3600)
                     if n > 1 and ends[-1] > ends[0] else None)
        rates = sorted(r for r in (rate_low, rate_mid, rate_high) if r)
        rate_low, rate_high = rates[0], rates[-1]
        walls = [x['wall_since_prev_min'] for x in stars if x['wall_since_prev_min']]
        per_job = 60 / (sum(walls) / len(walls)) if walls else None  # one job alone, stars/h
        def hrs(r):
            return round(remaining / r, 1) if r else None
        proj = {'shown': True, 'window_start': t0.isoformat(),
                'rate_low': round(rate_low, 2) if rate_low else None,
                'rate_mid': round(rate_mid, 2) if rate_mid else None,
                'rate_high': round(rate_high, 2) if rate_high else None,
                'hours_low_rate': hrs(rate_low), 'hours_mid_rate': hrs(rate_mid), 'hours_high_rate': hrs(rate_high),
                'ceiling_rate_3_open': round(3 * per_job, 2) if per_job else None,
                'hours_ceiling': hrs(3 * per_job) if per_job else None,
                'busy_run_min': round(busy_union([(a['claimed'], a['done']) for a in runs]), 1)}
    t['projection'] = proj
    # capacity: 3 open jobs x (2 runs + 2 cross-reviews) at most concurrently
    cap = {'max_concurrent_workers_model': 3 * 4, 'peak_concurrent_runs_measured': t['peak_concurrent_runs']}
    if load:
        cap.update(load)
        cap['under_ceiling'] = load['load_ratio'] <= LOAD_CEILING
    t['capacity'] = cap
    return t


def machine_load():
    try:
        l1 = float(open('/proc/loadavg').read().split()[0])
        cpus = os.cpu_count() or 1
        try:  # cgroup quota (cell shares CPUs)
            q, p = open('/sys/fs/cgroup/cpu.max').read().split()
            if q != 'max':
                cpus = int(q) / int(p)
        except Exception:
            pass
        return {'load1': l1, 'cpus': round(cpus, 2), 'load_ratio': round(l1 / cpus, 2)}
    except Exception:
        return None


# ---------------------------------------------------------------- render
def fmt(x, unit=''):
    return '-' if x is None else f'{x}{unit}'


def render(L):
    T = L['totals']; P = T['projection']
    o = [f"# Star ledger — {STARS_TO_GRADUATE} stars to graduate", '',
         f"Generated {L['generated']} from git (`muse/sz-jobs`"
         + (f" @ `{L['pinned_head']}`" if L.get('pinned_head') else '')
         + "), by `_plan_jobs/star_ledger.py`. "
         f"Stars {T['stars']} · graduated {T['graduated']}/{T.get('total_jobs', TOTAL_JOBS)} · {T['remaining_stars']} stars to go"
         + (f" · {T['held_rounds']} held (not counted)" if T.get('held_rounds') else '')
         + (f" · {T['divergent_rounds']} divergent (not counted, C145)" if T.get('divergent_rounds') else '') + '.'
         + (f" Catalog: {L['catalog_phrase']}; star denominator {T.get('total_jobs', TOTAL_JOBS) * STARS_TO_GRADUATE}." if L.get('catalog_phrase') else ''), '',
         '## Stars', '',
         '| Job | Type | ★ | Result | Versions R/N | Same input | Ravi min | Noema min | Runs used | Failed rounds | Versions landed in round | Worker min | Wall (round) | Wall since prev ★ |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for j in L['jobs']:
        for s in j['stars']:
            o.append(f"| {s['job']} | {s['type']} | {s['star']} | {s['result']} | v{s['version_ravi']}/v{s['version_noema']} | "
                     f"{'yes' if s['same_input'] else 'no'} | {fmt(s['ravi_min'])} | {fmt(s['noema_min'], '') if s['noema_min'] is not None else 'untimed'} | "
                     f"{s['runs_used']} | {s['failed_rounds']} | {', '.join('v'+str(v) for v in s['fix_versions']) or 'none'} | "
                     f"{s['worker_min']} | {fmt(s['wall_round_min'])} | {fmt(s['wall_since_prev_min'])} |")
    if L.get('holds'):
        esc = lambda s: str(s).replace('|', '\\|')
        o += ['', '## Held rounds (HELD — not counted)', '',
              '| Type | Round | Runs R/N | Versions R/N | Reason | Release condition | Agreed by | Date |',
              '|---|---|---|---|---|---|---|---|']
        for j in L['jobs']:
            for h in j.get('held', []):
                o.append(f"| {h['type']} | {h['round']} HELD | {h['ravi_run']} / {h['noema_run']} | "
                         f"v{h['version_ravi']}/v{h['version_noema']} | {esc(h['reason'])} | "
                         f"{esc(h['release_condition'])} | {esc(', '.join(h['agreed_by']) if isinstance(h['agreed_by'], list) else h['agreed_by'])} | {h['date']} |")
        for h in L['holds']:
            if not h.get('matched'):
                o.append(f"| {h['type']} | {_norm_round(h['round'])} HELD (no matching star round yet) | - | - | "
                         f"{esc(h['reason'])} | {esc(h['release_condition'])} | "
                         f"{esc(', '.join(h['agreed_by']) if isinstance(h['agreed_by'], list) else h['agreed_by'])} | {h['date']} |")
    # A-629: 5/5 stars alone is NOT graduation (D19 confirmation owed);
    # the dashboard read PDF-FRESH-CHECK 5/5 as a 9th graduation. The
    # table must carry graduated/confirmation beside the star count so
    # no reader has to infer graduation from stars.
    o += ['', '## Open jobs now', '', '| Job | Type | Stars | Graduated | Confirmation (lane-pair + skill pin) | Runs (all) | Rounds failed | Current version | Versions since last ★ | Review/resp files since first mint |', '|---|---|---|---|---|---|---|---|---|---|']
    for j in L['jobs']:
        grad = 'yes' if j.get('graduated') else ('NO — confirmation owed' if len(j['stars']) >= STARS_TO_GRADUATE else 'no')
        o.append(f"| {j['job']} | {j['type']} | {len(j['stars'])}/{STARS_TO_GRADUATE} | {grad} | "
                 f"{'yes' if j.get('confirmation') else 'no'} | {len(j['runs'])} | "
                 f"{sum(1 for r in j['rounds'] if r['result']=='failed')} | v{j['current_version']} | "
                 f"{', '.join('v'+str(v) for v in j['versions_since_last_star']) or 'none'} | {len(j['review_files'])} |")
    o += ['', '## Every run', '', '| Instance | Version | Lifecycle | Own min | Input (sha8) | Done (EST) | Reviews |', '|---|---|---|---|---|---|---|']
    for j in L['jobs']:
        for a in j['runs']:
            o.append(f"| {a['instance']} | v{a['version']} | {a['lifecycle']} | {fmt(a['own_minutes']) if a['own_minutes'] is not None else 'untimed'} | "
                     f"{a['input_sha'] or '-'} | {est(ts(a['done']))} | {', '.join(a['reviews']) or '-'} |")
    o += ['', '## Totals', '',
          f"- Runs: {T['runs_total']} ({T['runs_untimed']} untimed) · failed rounds {T['failed_rounds']} · copies pending other side {T.get('pending_other_side', 0)}",
          f"- Cost: worker-minutes per star {fmt(T.get('worker_min_per_star'))} (runs only; cross-reviews and owner fixes carry no start stamp yet, so they are not in this number)",
          f"- Runs per star {fmt(T.get('runs_per_star'))} · fix versions per star {fmt(T.get('fix_versions_per_star'))}",
          f"- Duration: mean wall-minutes per star {fmt(T.get('wall_min_per_star_mean'))} (round start or previous star → star, waits included)",
          f"- Peak concurrent runs measured {T['peak_concurrent_runs']}", '',
          '## Projection (estimate)', '']
    if P['shown']:
        o += [f"- Throughput across open jobs together: {fmt(P['rate_low'])}–{fmt(P['rate_high'])} stars per wall-hour (middle {fmt(P['rate_mid'])}).",
              f"- {T['remaining_stars']} stars to go → about {fmt(P['hours_high_rate'])}–{fmt(P['hours_low_rate'])} wall-hours (middle {fmt(P['hours_mid_rate'])}), if the rate holds. An estimate, not a commitment.",
              f"- Ceiling if all three open jobs keep one round in flight at the measured per-star pace: {fmt(P.get('ceiling_rate_3_open'))} stars/h → about {fmt(P.get('hours_ceiling'))} wall-hours. Not reached yet: rounds have mostly waited on reviews and fixes, not run side by side.",
              f"- Based on {T['stars']} stars, {T['runs_untimed']} untimed run(s); first rounds of easy PDF jobs, so later jobs may be slower."]
    else:
        o.append(f"- Not shown: {P['reason']}.")
    C = T['capacity']
    o += ['', '## Capacity check', '',
          f"- Model: 3 open jobs × (2 runs + 2 cross-reviews) = up to {C['max_concurrent_workers_model']} concurrent workers; measured peak concurrent runs {C['peak_concurrent_runs_measured']}."]
    if 'load_ratio' in C:
        o.append(f"- Machine now: load {C['load1']} on {C['cpus']} CPUs = {int(C['load_ratio']*100)}% (ceiling {int(LOAD_CEILING*100)}%) → {'room' if C['under_ceiling'] else 'over ceiling'}.")
    o += ['', '## How the estimate is computed', '',
          '- A star = one round: both sides DONE on the same input and version, and both cross-reviews say yes. Copies of the same named round (id minus side token) on different inputs or versions are a failed round and earn nothing, whatever its date (same-input rule since 19:49; Ravi 21:50); copies of different named rounds never pair, a copy whose other side has not run is pending the other side (STARPAIR, Hadi 01:37).',
          '- A HELD round (`star_holds.json`, both leads agreed) is listed with its reason and excluded from star, confirmation and graduation totals until its release condition is met and the entry is deleted, with both leads\' agreement recorded in the commit.',
          '- Graduation = 5 stars AND a confirmation round (both sides lane-pair claimed, same non-empty skill_sha pinned; D19). 5/5 stars with no confirmation is NOT graduated \u2014 the Open jobs table says so in the Graduated column (A-629: PDF-FRESH-CHECK 5/5 was read as a 9th graduation). Hand/main runs earn stars, never graduation. Judgment fallback and check-review stamps never star a judgment type; one lane running both copies never counts two-sided (Ravi-only since 2026-12-19 16:42: two different Ravi lanes, Context=A / Reviews-TestB=B, are the two sides; a noema-labelled second copy run by the other lane counts).',
          '- Cost (worker-minutes) sums every run of that job since its previous star, invalidated and failed runs included. Reviews and fixes add nothing until they carry start stamps.',
          '- Duration (wall-minutes) comes from git/instance timestamps: round start (first mint of the pair) or previous star → the later of both DONE and both reviews.',
          '- Throughput is stars per wall-hour of the whole phase (three windows: first mint of any open job → now, → last star, and first star → last star; the lowest and highest give the range, first mint → last star is the middle). Overlapping rounds of different jobs count once in time, so parallel work raises the rate instead of adding minutes. Phase end = stars to go ÷ rate.',
          '- Shown only once 3 or more stars are measured. Rerun after every star.']
    o += NO_LOOPS_SECTION.splitlines()
    return '\n'.join(o) + '\n'


def canon_pin(pin, data):
    """watchdog1203 (Noema, r-1051/n-2182; merged in DEV-1605a to resolve the
    pusher 3-way conflict on this file): a 64-hex sha256 source pin naming
    the same bytes as the 40-hex git-blob pin canonicalises to the blob
    form, verified against the actual bytes. Her landed copy hashed
    b'blob %d\\\\0' (literal backslash-zero), which never equals a real git
    blob sha; fixed to a real NUL here, planted below."""
    pin = str(pin or '')
    if data is not None and len(pin) == 64 and hashlib.sha256(data).hexdigest() == pin:
        return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
    return pin


def canonicalise_inputs(attempts, fetch):
    cache = {}
    for a in attempts:
        out = []
        for path, pin in a['input']:
            if len(str(pin)) == 64:
                if path not in cache:
                    try:
                        cache[path] = fetch(path)
                    except Exception:
                        cache[path] = None
                pin = canon_pin(pin, cache[path])
            out.append((path, pin))
        a['input'] = tuple(sorted(out))
    return attempts


# ---------------------------------------------------------------- io

def normalize_input(inp, resolve_blob):
    """Source pins arrive in two hash formats for the same bytes: sha256
    (64 hex, ravi mints) and git blob sha1 (40 hex, noema mints). ASSEMBLE
    R3 U14 both sides DONE v10 on identical files, but the tuple compare
    saw different inputs and the round never starred (tldr1202). A 40-hex
    pin is resolved to the sha256 of its blob content; an unresolvable pin
    is left as-is, so a genuinely different input still fails the round."""
    out = []
    for path, sha in inp:
        if re.fullmatch(r'[0-9a-f]{40}', sha or ''):
            resolved = resolve_blob(sha)
            if resolved:
                sha = resolved
        out.append((path, sha))
    return tuple(out)


def blob_sha256(repo, cache):
    def resolve(sha):
        if sha not in cache:
            r = subprocess.run(['git', '-C', repo, 'cat-file', 'blob', sha],
                               capture_output=True,
                               env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'})
            cache[sha] = hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else None
        return cache[sha]
    return resolve

def ls_tree_blobs(repo, ref, path):
    """{path: blob_sha} for one tree level. A-1582: bodies then fetch by
    bare sha; resolving <ref>:<path> per file in batch-check is the stall."""
    out = {}
    for ln in git(repo, 'ls-tree', ref, path).splitlines():
        meta, _, pth = ln.partition('\t')
        parts = meta.split()
        if len(parts) >= 3 and parts[1] == 'blob':
            out[pth] = parts[2]
    return out


def load_git(repo, ref):
    _inst = ls_tree_blobs(repo, ref, f'{PREFIX}job_instances/')
    names = sorted(_inst)
    by = {}
    types = {t for _, t, _ in JOBS}
    _bodies = batch_show(repo, [_inst[p] for p in names if p.endswith('.md')])
    for p in names:
        if not p.endswith('.md'):
            continue
        _txt = _bodies.get(_inst[p])
        if _txt is None:
            raise subprocess.CalledProcessError(128, ['git', 'show', f'{ref}:{p}'], '', 'missing in batch')
        fm = front_matter(_txt)
        a = parse_attempt(fm)
        a['type'] = canon_type(a['type'])
        if a['type'] in types and a['side']:
            by.setdefault(a['type'], []).append(a)
    # C145: seal verdicts live in submit notes (judge types: verdict/fail_count).
    for inbox in ('hq/inbox_ravi/', 'hq/inbox_noema/'):
        try: _notes = ls_tree_blobs(repo, ref, PREFIX + inbox)
        except Exception: _notes = {}
        notes = sorted(_notes)
        _nb = batch_show(repo, [_notes[x] for x in notes if x.endswith('-submit.md')])
        for np_ in notes:
            if not np_.endswith('-submit.md'): continue
            body = _nb.get(_notes[np_])
            if body is None: continue
            mi = re.search(r'^instance:\s*(\S+)', body, re.M)
            mv = re.search(r'^verdict:\s*(\S+)', body, re.M)
            mf = re.search(r'^fail_count:\s*(\d+)', body, re.M)
            if not mi: continue
            seal = mv.group(1).strip().lower() if mv else ('fail' if mf and int(mf.group(1)) > 0 else 'pass' if mf else None)
            if not seal: continue
            for atts in by.values():
                for a in atts:
                    if a['instance'] == mi.group(1) and not a.get('seal_verdict'):
                        a['seal_verdict'] = seal
    # Resolve a 40-hex pin only where the same type+path also carries a
    # 64-hex pin on some attempt: resolving every blob pin lazy-fetches
    # each missing blob (incl. PNGs) from origin in the partial mirror
    # and the ledger ran >5 min (tldr1202). Pairing only ever compares
    # attempts of one type, so targeted resolution loses nothing.
    _cache = {}
    _need = {sha for typ, atts in by.items()
             for sp in [{path for a in atts for path, sha in a['input'] if re.fullmatch(r'[0-9a-f]{64}', sha or '')}]
             for a in atts for path, sha in a['input']
             if re.fullmatch(r'[0-9a-f]{40}', sha or '') and path in sp}   # exactly the shas resolve() is asked for below
    _p64 = sorted({f'section-zero/jobs/{path}' for atts in by.values() for a in atts
                   for path, pin in a['input'] if len(str(pin)) == 64})
    _refblobs = {}
    if _p64:
        try:
            for ln in git(repo, 'ls-tree', ref, '--', *_p64).splitlines():
                meta, pth = ln.split('\t', 1)
                _refblobs[pth] = meta.split()[2]
        except Exception:
            pass
    prefetch_blobs(repo, _need | set(_refblobs.values()))
    for _sha, _b in batch_show(repo, sorted(_need), raw=True).items():
        _cache[_sha] = hashlib.sha256(_b).hexdigest() if _b is not None else None
    resolve = blob_sha256(repo, _cache)
    for typ, atts in by.items():
        sha256_paths = {path for a in atts for path, sha in a['input']
                        if re.fullmatch(r'[0-9a-f]{64}', sha or '')}
        for a in atts:
            a['input'] = normalize_input(
                a['input'],
                lambda sha, a=a: resolve(sha) if any(
                    path in sha256_paths and pin == sha
                    for path, pin in a['input']) else None)
    _refbytes = batch_show(repo, sorted(set(_refblobs.values())), raw=True)
    def _fetch(path):
        # Bytes at the pinned ref via its ls-tree blob sha; a path absent
        # at ref answers None (never a lazy-fetching git show: A-1582).
        return _refbytes.get(_refblobs.get(f'section-zero/jobs/{path}'))
    for atts in by.values():
        canonicalise_inputs(atts, _fetch)
    # A-1582: per-type version histories each ran their own batch_show
    # (fetch + all-objects scan apiece) and per-type review logs each
    # walked the full history -- 18 types x ~5-9 s under load. Collect
    # every type-file row first, fetch all bodies in ONE batch, and walk
    # the _reviews history once. Per-path git log semantics unchanged.
    wanted = []
    for _, typ, grp in JOBS:
        for _id in [typ] + legacy_ids(typ):
            path = f'{PREFIX}job_types/{grp}/{_id}.md'
            if path not in wanted:
                wanted.append(path)
    # --diff-merges=first-parent: a version introduced by a merge commit
    # still shows (plain --raw omits merge diffs); on this linear
    # history (0 merges in the 1500-deep mirror) it changes nothing.
    # One history walk for both version rows and review files (A-1582:
    # each walk is minutes of wall under load, seconds of CPU).
    history_log = git(repo, 'log', ref, '--diff-merges=first-parent', '-m',
                      '--raw', '--format=@@%H %cI', '--',
                      *wanted, f'{PREFIX}job_types/_reviews/')
    rows_by_path = parse_version_log(history_log, wanted)
    specs = [sha for rows in rows_by_path.values() for _, _, sha in rows]
    bodies = batch_show(repo, specs)
    review_log = history_log
    vers, revs = {}, {}
    for _, typ, grp in JOBS:
        vers[typ] = version_history(repo, ref, typ, grp,
                                    bodies=bodies, rows_by_path=rows_by_path)
        first = min([start_of(a) for a in by.get(typ, []) if start_of(a)], default=None)
        revs[typ] = parse_review_log(review_log, typ, first)
    return by, vers, revs


def ledger_age_minutes(text, now):
    m = re.search(r'Generated ([0-9T:.+-]+) from git', text)
    if not m: return None
    try: gen = datetime.fromisoformat(m.group(1))
    except ValueError: return None
    if gen.tzinfo is None: gen = gen.replace(tzinfo=timezone.utc)
    return (now - gen).total_seconds() / 60.0

def graduated_stamps(L):
    """A-1221: {type: (graduated_version, graduated_at)} for graduated types.
    graduated_version = highest version a counted both-pass (star) round
    proved, confirmation/regression rounds included — the same derivation
    jobs.graduated_versions / check_types.ledger_graduated gate on, so the
    type-file stamp can never drift from the ledger. graduated_at = end of
    the latest star round that proved that version. A ledger entry carrying
    graduated_version (A-1505) wins for the version."""
    out = {}
    for j in L.get('jobs') or []:
        if j.get('graduated') is not True:
            continue
        runs = {r.get('instance'): str(r.get('version')) for r in j.get('runs') or []}
        proving = []  # (version int, round end) per counted star round
        for r in j.get('rounds') or []:
            if r.get('result') != 'star' or r.get('held'):
                continue
            vers = {runs[i] for i in (r.get('ravi'), r.get('noema')) if i in runs}
            if len(vers) == 1 and vers.copy().pop().isdigit():
                proving.append((int(vers.pop()), r.get('end') or ''))
        if not proving:
            continue
        gv = j.get('graduated_version')
        gv = int(gv) if str(gv).isdigit() else max(v for v, _ in proving)
        at = max([e for v, e in proving if v == gv] or [e for _, e in proving])
        out[j['type']] = (gv, at)
    return out


def stamp_type_text(text, version, at):
    """Set graduated_version/at in type front matter, in place, exactly once
    each (duplicate keys collapsed, never appended). No version bump: the
    stamp records the proven version, it is not a type change."""
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not m:
        raise ValueError('type file has no front matter to stamp')
    _gv = re.findall(r'^graduated_version:\s*(\S+)', m.group(1), re.M)
    _ga = re.findall(r'^graduated_at:\s*"?([^"\n]+)"?\s*$', m.group(1), re.M)
    if _gv == [str(version)] and _ga == [at]:
        return text  # already stamped correctly, wherever it sits: no churn
    lines = [l for l in m.group(1).split('\n')
             if not re.match(r'graduated_(version|at):', l)]
    stamp = [f'graduated_version: {version}', f'graduated_at: "{at}"']
    for i, l in enumerate(lines):
        if re.match(r'version:', l):
            lines[i + 1:i + 1] = stamp
            break
    else:
        lines += stamp
    return '---\n' + '\n'.join(lines) + '\n---\n' + text[m.end():]


def stamp_graduated_types(L, types_root=None):
    """A-1221: stamp every graduated type's file in the same run that writes
    the ledger, so check_types graduated-mark defects cannot recur (WAKEUP
    v15 + RAISE10 v10 graduated unstamped). Returns changed paths; a
    graduated type with no unique type file fails loud, never silent."""
    root = types_root or os.path.normpath(os.path.join(HERE, '..'))
    changed = []
    for typ, (version, at) in sorted(graduated_stamps(L).items()):
        cands = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if not d.startswith('_')]
            if f'{typ}.md' in filenames:
                cands.append(os.path.join(dirpath, f'{typ}.md'))
        if len(cands) != 1:
            raise SystemExit(f'star_ledger stamp: {typ} graduated at v{version} '
                             f'but {len(cands)} type files found under {root} — '
                             f'stamp refused, fix the type file location')
        text = open(cands[0]).read()
        new = stamp_type_text(text, version, at)
        if new != text:
            open(cands[0], 'w').write(new)
            changed.append(cands[0])
    return changed


def main(argv):
    if '--selftest' in argv:
        return selftest()
    if '--stamp-types' in argv:
        # A-1221 backfill/repair: stamp graduated type files from the
        # existing ledger JSON, without regenerating the ledger from git.
        _lp = argv[argv.index('--ledger') + 1] if '--ledger' in argv \
            else os.path.join(HERE, 'star_ledger.json')
        _root = argv[argv.index('--types-root') + 1] if '--types-root' in argv else None
        _changed = stamp_graduated_types(json.load(open(_lp)), _root)
        print(f"graduated stamps: {len(_changed)} type files updated"
              + (': ' + ', '.join(os.path.basename(c) for c in _changed) if _changed else ''))
        return 0
    if '--check-fresh' in argv:
        limit = float(argv[argv.index('--check-fresh') + 1])
        path = argv[argv.index('--ledger') + 1] if '--ledger' in argv else os.path.join(HERE, 'STAR_LEDGER.md')
        age = ledger_age_minutes(open(path).read(), datetime.now(timezone.utc))
        if age is None:
            print(f'STALE-LEDGER unparseable Generated line in {path}'); return 3
        print(f'ledger age {age:.1f}m limit {limit:g}m')
        return 0 if age <= limit else 3
    repo = argv[argv.index('--repo') + 1] if '--repo' in argv else REPO
    ref = argv[argv.index('--ref') + 1] if '--ref' in argv else 'FETCH_HEAD'
    ref = pin_ref(repo, ref)  # one head for the whole run (r-910 fetch race)
    global JOBS
    _names = [os.path.basename(x) for x in git(repo, 'ls-tree', '--name-only', ref, PREFIX + 'job_instances/').split()]
    _types = git(repo, 'ls-tree', '-r', '--name-only', ref, PREFIX + 'job_types/').split()
    JOBS = derive_jobs(_names, _types)
    by, vers, revs = load_git(repo, ref)
    _total, _drafts, _phrase = catalog_info(repo, ref)
    holds = load_holds(argv[argv.index('--holds') + 1] if '--holds' in argv else None)
    L = build(by, vers, revs, datetime.now(timezone.utc), machine_load(), _total, holds=holds, pinned_head=ref)
    L['catalog_phrase'] = _phrase
    L['unlisted_drafts'] = _drafts
    L['totals']['catalog_phrase'] = _phrase
    L['totals']['star_denominator'] = _total * STARS_TO_GRADUATE
    L['git_ref'] = git(repo, 'rev-parse', '--short', ref).strip()
    names = [os.path.basename(x) for x in git(repo, 'ls-tree', '--name-only', ref, PREFIX + 'job_instances/').split()]
    L['untracked_test_types'] = untracked_test_types(names)
    if L['untracked_test_types']:
        print('WARNING types in test not in JOBS (stars uncounted):', ', '.join(L['untracked_test_types']))
    md = render(L)
    if '--print' in argv:
        print(md); return 0
    open(os.path.join(HERE, 'STAR_LEDGER.md'), 'w').write(md)
    json.dump(L, open(os.path.join(HERE, 'star_ledger.json'), 'w'), indent=1, default=str)
    # A-1221: graduation stamps land with the ledger, same run/commit.
    _stamped = stamp_graduated_types(L)
    print(f"stars {L['totals']['stars']} graduated {L['totals']['graduated']} "
          f"held {L['totals'].get('held_rounds', 0)} -> STAR_LEDGER.md, star_ledger.json"
          f"; graduated stamps updated {len(_stamped)} type files")
    return 0


# ---------------------------------------------------------------- selftest
def selftest():
    global JOBS
    def A(inst, ver, inp, done, rv_by=None, life='DONE', own=1.0, claimed=None, by='', skill='', seal=None):
        d = ts(done)
        return {'seal_verdict': seal, 'instance': inst, 'side': side_of(inst), 'type': 'T', 'version': ver, 'lifecycle': life,
                'input': (('in', inp),), 'own_minutes': own, 'minted': ts(claimed) or d, 'claimed': ts(claimed) or d,
                'done': d, 'claimed_by': by, 'skill_sha': skill, 'reviews': ([{'by': rv_by, 'verdict': 'yes', 'at': d}] if rv_by else [])}
    cases, fails = [], 0
    def check(name, got, want):
        nonlocal fails
        ok = got == want
        fails += not ok
        cases.append(f"{'PASS' if ok else 'FAIL'} {name}: got {got} want {want}")
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('same input+version, both reviewed -> star', [x['result'] for x in r], ['star'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'y', '2026-12-16T03:01:00Z', 'ravi')])
    check('diverged input after 21:07 -> failed', [x['result'] for x in r], ['failed'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T01:00:00Z', 'noema'), A('T-noema', '1', 'y', '2026-12-16T01:01:00Z', 'ravi')])
    check('diverged input before 21:07 -> failed (no legacy star)', [x['result'] for x in r], ['failed'])
    r = rounds_for([A('T-ravi', '8', 'x', '2026-12-16T01:00:00Z', 'noema'), A('T-noema', '7', 'y', '2026-12-16T01:30:00Z', 'ravi')])
    check('job2 shape: early round, different input+version, both reviewed -> failed', [x['result'] for x in r], ['failed'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'y', '2026-12-16T03:01:00Z', 'ravi'),
                    A('T-ravi-R', '1', 'y', '2026-12-16T03:05:00Z', 'noema')])
    check('failed round does not consume; -R on same input -> star', [x['result'] for x in r], ['failed', 'star'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema', life='INVALIDATED'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('INVALIDATED never pairs', len(r), 0)
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('missing cross-review -> pending, no star', [x['result'] for x in r], ['pending-review'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema', seal='pass'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi', seal='fail')])
    check('C145 divergent seal verdicts -> divergent, no star', [x['result'] for x in r], ['divergent'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema', seal='fail'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi', seal='fail')])
    check('C145 same seal verdict (both fail) -> star path unchanged', [x['result'] for x in r], ['star'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi', seal='fail')])
    check('C145 one verdict missing (builder type) -> no divergence invented', [x['result'] for x in r], ['star'])
    check('C145 parse_attempt fail_count>0 -> seal fail', parse_attempt({'instance_id': 'T-ravi', 'fail_count': 16})['seal_verdict'], 'fail')
    check('C145 parse_attempt fail_count=0 -> seal pass', parse_attempt({'instance_id': 'T-ravi', 'fail_count': 0})['seal_verdict'], 'pass')
    _pd = parse_attempt({'instance_id': 'T-U1-ravi-R3', 'lifecycle': 'DONE', 'done_at': '',
                         'history': ['2026-12-16T23:25:27+00:00 IN_REVIEW->DONE']})
    check('DONE with empty done_at falls back to history transition (ADOPT U1T plant)',
          _pd['done'], ts('2026-12-16T23:25:27+00:00'))
    check('per-side test registry path+sha are not input identity (C092 plant)',
          parse_attempt({'instance_id': 'T-ravi', 'source': [{'path': 'plans/context/assets/registry-test-ravi.json', 'sha': 'a'}]})['input'],
          parse_attempt({'instance_id': 'T-noema', 'source': [{'path': 'plans/context/assets/registry-test-noema.json', 'sha': 'b'}]})['input'])
    # C092 end-to-end plant (real ASSET-ADOPT U8T R7 shape): parse_attempt ->
    # rounds_for with diverged per-side registry shas must star; the old
    # objquest8 plant fed raw paths to rounds_for and missed parse_attempt
    # rewriting the path to registry-test-<side>.json before norm_side_input.
    def _adopt(side, reg_sha, pdf_sha, reviewer, done):
        return parse_attempt({'instance_id': f'ASSET-ADOPT-U8T-{side}-R7', 'type_id': 'ASSET-ADOPT',
            'type_version': 7, 'lifecycle': 'DONE', 'done_at': done,
            'source': [{'path': 'plans/context/units/unit-08/unit-08-storyboard-v2.pdf', 'sha': pdf_sha},
                       {'path': f'plans/context/assets/registry-test-{side}.json', 'sha': reg_sha}],
            'review': {'by': reviewer, 'verdict': 'yes', 'at': done}})
    check('C092 diverged test registries, same asset pin -> star',
          [x['result'] for x in rounds_for([_adopt('ravi', '1a16c799', '72de1d94', 'noema-Execute-agent', '2026-12-17T03:00:00Z'),
                                            _adopt('noema', '1c800725', '72de1d94', 'ravi-Context-agent', '2026-12-17T03:05:00Z')])],
          ['star'])
    check('C092 diverged test registries, different asset pin -> failed, never star',
          [x['result'] for x in rounds_for([_adopt('ravi', '1a16c799', '72de1d94', 'noema-Execute-agent', '2026-12-17T03:00:00Z'),
                                            _adopt('noema', '1c800725', 'deadbeef', 'ravi-Context-agent', '2026-12-17T03:05:00Z')])],
          ['failed'])
    # A-629 plants: string-form source pins must bind input identity
    _sr = parse_attempt({'instance_id': 'T-U9-ravi-R28', 'type_id': 'PDF-FRESH-CHECK', 'type_version': 13,
                         'lifecycle': 'DONE', 'done_at': '2026-12-18T03:28:07+00:00',
                         'source': ['plans/unit-09.pdf @' + 'a' * 64, 'plans/TRANSCRIPT_LOCKED.md @' + 'b' * 64],
                         'review': {'by': 'noema-pipeline-next2250', 'verdict': 'yes', 'at': '2026-12-18T03:41:59+00:00'}})
    _sn = parse_attempt({'instance_id': 'T-U9-noema-R28', 'type_id': 'PDF-FRESH-CHECK', 'type_version': 13,
                         'lifecycle': 'DONE', 'done_at': '2026-12-18T03:19:22+00:00',
                         'source': ['plans/unit-09.pdf @' + 'a' * 64, 'plans/TRANSCRIPT_LOCKED.md @' + 'b' * 64],
                         'review': {'by': 'ravi-TestB-agent', 'verdict': 'yes', 'at': '2026-12-18T04:43:13+00:00'}})
    check('A-629 string source pins parsed, not vacuous ()', _sr['input'],
          (('plans/TRANSCRIPT_LOCKED.md', 'b' * 64), ('plans/unit-09.pdf', 'a' * 64)))
    check('A-629 string source same pins -> star', [x['result'] for x in rounds_for([_sr, _sn])], ['star'])
    _sn2 = dict(_sn); _sn2['input'] = parse_attempt({'instance_id': 'T-U9-noema-R28',
        'source': ['plans/unit-09.pdf @' + 'c' * 64, 'plans/TRANSCRIPT_LOCKED.md @' + 'b' * 64]})['input']
    check('A-629 string source different pdf sha -> failed, never star',
          [x['result'] for x in rounds_for([_sr, _sn2])], ['failed'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema', seal='pass'),
                    A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi', seal='fail'),
                    A('T-ravi-R2', '1', 'x', '2026-12-16T03:02:00Z', 'noema', seal='fail')])
    check('C145 divergent pair consumed, never re-paired into a star', [x['result'] for x in r], ['divergent'])
    _data = b'abc'; _sha256 = hashlib.sha256(_data).hexdigest()
    _blob = hashlib.sha1(b'blob %d\0' % len(_data) + _data).hexdigest()
    check('canon_pin sha256 of same bytes -> real git blob sha (watchdog1203, NUL fix)',
          canon_pin(_sha256, _data), _blob)
    check('canon_pin sha256 of other bytes stays raw (watchdog1203)',
          canon_pin(_sha256, b'other'), _sha256)
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '2', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('different version after rule -> failed', [x['result'] for x in r], ['failed'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'ravi'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'noema')])
    check('self-review never counts', [x['result'] for x in r], ['pending-review'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi-tldr2156')])
    check('stream-named reviewer (ravi-tldr2156) counts as ravi', [x['result'] for x in r], ['star'])
    r = rounds_for([A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'ravi-ctx'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('stream-named self-review still never counts', [x['result'] for x in r], ['pending-review'])
    check('side_of stacked redo suffix', side_of('PDF-SEG-IMAGE-U7S1-ravi-R1-R'), 'ravi')
    check('side_of prod redo suffix', side_of('PDF-SEGMENT-U7-noema-PROD-R'), 'noema')
    r = rounds_for([A('T-U7-ravi-R1-R', '1', 'x', '2026-12-16T03:05:00Z', 'noema'), A('T-U7-noema-R1', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('redo-named run pairs -> star', [x['result'] for x in r], ['star'])
    r = rounds_for([A('T-U3-ravi-R13', '1', 'x', '2026-12-16T03:05:00Z', 'noema'),
                    A('T-U3-noema-R8', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')])
    check('watchdog1613 cross-round same input+version never pairs (r-1184)', [x['result'] for x in r], [])
    r = rounds_for([A('T-U3-ravi-R13', '1', 'x', '2026-12-16T03:05:00Z', 'noema'),
                    A('T-U3-noema-R8', '1', 'x', '2026-12-16T03:01:00Z', 'ravi'),
                    A('T-U3-noema-R13', '1', 'x', '2026-12-16T03:09:00Z', 'ravi')])
    check('watchdog1613 true R13 pair still stars after cross-round refusal', [x['result'] for x in r], ['star'])
    r = rounds_for([A('T-U4-ravi-T2', '4', 'u4', '2026-12-16T03:05:00Z', 'noema'),
                    A('T-U2-noema-T1', '4', 'u2', '2026-12-16T03:01:00Z', 'ravi')])
    check('objquest8 cross-unit T rounds never pair (n-2285)', [x['result'] for x in r], [])
    _ra = A('T-U2-ravi-T1', '4', 'x', '2026-12-16T03:01:00Z', 'noema')
    _ra['input'] = (('plans/context/assets/registry-test-ravi.json', 'aaa'), ('unit.pdf', 'ppp'))
    _nb = A('T-U2-noema-T1', '4', 'x', '2026-12-16T03:05:00Z', 'ravi')
    _nb['input'] = (('plans/context/assets/registry-test-noema.json', 'bbb'), ('unit.pdf', 'ppp'))
    r = rounds_for([_ra, _nb])
    check('objquest8 per-side registry container is not input identity -> star', [x['result'] for x in r], ['star'])
    _nb2 = dict(_nb); _nb2['input'] = (('plans/context/assets/registry-test-noema.json', 'bbb'), ('unit.pdf', 'qqq'))
    r = rounds_for([_ra, _nb2])
    check('objquest8 substantive pin still binds -> failed', [x['result'] for x in r], ['failed'])
    _now = datetime(2026,12,16,22,30,tzinfo=timezone.utc)
    check('fresh ledger age parses', round(ledger_age_minutes('Generated 2026-12-16T22:24:40+00:00 from git', _now),1), 5.3)
    check('stale ledger age >60 (r-1227 false zero-star class)', ledger_age_minutes('Generated 2026-12-16T21:26:00+00:00 from git', _now) > 60, True)
    check('unparseable ledger -> None refuses', ledger_age_minutes('no stamp', _now), None)
    # n-3137/n-3138 plant: header + JSON carry the pinned head beside
    # Generated, and the Generated prefix stays age-parseable.
    _head = '0123456789abcdef0123456789abcdef01234567'
    _Lh = build({}, {}, {}, _now, pinned_head=_head)
    _hdr = render(_Lh).splitlines()[2]
    check('header prints pinned head sha (n-3137)',
          f"from git (`muse/sz-jobs` @ `{_head}`)" in _hdr, True)
    check('pinned-head header still age-parseable', ledger_age_minutes(_hdr, _now), 0.0)
    check('json pinned_head beside generated',
          (list(_Lh)[:2], _Lh['pinned_head']), (['generated', 'pinned_head'], _head))
    check('no pinned head -> header unchanged, no bare @',
          ' @ `' in render(build({}, {}, {}, _now)).splitlines()[2], False)
    blob = {'a' * 40: 'b' * 64}
    check('sha1 pin normalizes to sha256 of same bytes',
          normalize_input((('in', 'a' * 40),), blob.get), (('in', 'b' * 64),))
    check('unresolvable sha1 pin left as-is (still fails pairing)',
          normalize_input((('in', 'c' * 40),), blob.get), (('in', 'c' * 40),))
    check('sha256 pin untouched', normalize_input((('in', 'b' * 64),), blob.get), (('in', 'b' * 64),))
    check('PDF-SEG-IMAGE tracked (D21 five-in-test)', 'PDF-SEG-IMAGE' in [t for _, t, _ in globals()['JOBS']], True)
    check('untracked test type flagged, tracked + -R redo not', untracked_test_types(
        ['PDF-SEG-IMAGE-U7S1-ravi-R1.md', 'PDF-SEG-IMAGE-U7S1-ravi-R1-R.md', 'NEW-TYPE-U8-noema-R2.md', 'PDF-SEGMENT-U11-ravi-PROD.md']),
        ['NEW-TYPE'])
    check('derive_jobs appends untracked test type with its group, numbered next',
          derive_jobs(['NEW-TYPE-U8-noema-R2.md'], ['x/job_types/asset/NEW-TYPE.md'])[-1],
          (str(max(int(j[0]) for j in JOBS) + 1), 'NEW-TYPE', 'asset'))
    check('derive_jobs is a no-op when every test type is tracked',
          derive_jobs(['PDF-SEGMENT-U7-ravi-R4.md'], []), list(JOBS))
    # projection gating
    saved = JOBS
    JOBS = [('1', 'T', 'g')]
    atts = [A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema', claimed='2026-12-16T02:50:00Z'),
            A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi', claimed='2026-12-16T02:55:00Z')]
    L = build({'T': atts}, {'T': {}}, {}, ts('2026-12-16T04:00:00Z'))
    check('projection hidden below 3 stars', L['totals']['projection']['shown'], False)
    check('worker minutes summed', L['totals']['worker_min_total'], 2.0)
    check('peak concurrency of overlapping runs', L['totals']['peak_concurrent_runs'], 2)
    more = atts + [A('T-ravi-r2', '2', 'z', '2026-12-16T03:30:00Z', 'noema'), A('T-noema-r2', '2', 'z', '2026-12-16T03:31:00Z', 'ravi'),
                   A('T-ravi-r3', '3', 'w', '2026-12-16T03:50:00Z', 'noema'), A('T-noema-r3', '3', 'w', '2026-12-16T03:51:00Z', 'ravi')]
    L = build({'T': more}, {'T': {}}, {}, ts('2026-12-16T04:00:00Z'))
    check('three stars -> NOT graduated (five-star ruler)', (L['totals']['stars'], L['totals']['graduated']), (3, 0))
    five = more + [A('T-ravi-r4', '4', 'q', '2026-12-16T04:10:00Z', 'noema'), A('T-noema-r4', '4', 'q', '2026-12-16T04:11:00Z', 'ravi'),
                   A('T-ravi-r5', '5', 'u', '2026-12-16T04:30:00Z', 'noema'), A('T-noema-r5', '5', 'u', '2026-12-16T04:31:00Z', 'ravi')]
    L5 = build({'T': five}, {'T': {}}, {}, ts('2026-12-16T05:00:00Z'))
    check('D19 five main-run stars -> NOT graduated', (L5['totals']['stars'], L5['totals']['graduated']), (5, 0))
    conf = five + [A('T-ravi-c1', '5', 'c', '2026-12-16T04:50:00Z', 'noema', by='Context-0450', skill='abc'),
                   A('T-noema-c1', '5', 'c', '2026-12-16T04:51:00Z', 'ravi', by='Execute-0450', skill='abc')]
    Lc = build({'T': conf}, {'T': {}}, {}, ts('2026-12-16T05:00:00Z'))
    check('D19 lane-pair skill confirmation -> graduated', Lc['totals']['graduated'], 1)
    check('D19 confirmation is not a sixth star (wake0207)',
          (Lc['totals']['stars'], len(Lc['jobs'][0]['stars'])), (5, 5))
    # confirmation version first seen in git AFTER the round (type file landed late,
    # SEGMENT v16 2026-12-16 03:44) is proven, not pending; a later bump still is
    Lp = build({'T': conf}, {'T': {5: ts('2026-12-16T04:55:00Z'), 6: ts('2026-12-16T04:56:00Z')}},
               {}, ts('2026-12-16T05:00:00Z'))
    check('confirmation version never versions_since_last_star; bump is',
          Lp['jobs'][0]['versions_since_last_star'], [6])
    # TLDR-0022a plant (PDF-ASSEMBLE shape): bump v6 first seen BEFORE the
    # confirmation round ends (conf runs done 04:50/04:51) is still the
    # unproven post-graduation version; the old t > prev_t filter hid it.
    Lp2 = build({'T': conf}, {'T': {5: ts('2026-12-16T04:40:00Z'), 6: ts('2026-12-16T04:49:00Z')}},
                {}, ts('2026-12-16T05:00:00Z'))
    check('bump landed before confirmation end still versions_since_last_star (TLDR-0022a)',
          Lp2['jobs'][0]['versions_since_last_star'], [6])
    bad = five + [A('T-ravi-c1', '5', 'c', '2026-12-16T04:50:00Z', 'noema', by='Context-0450', skill='abc'),
                  A('T-noema-c1', '5', 'c', '2026-12-16T04:51:00Z', 'ravi', by='noema-queueR142', skill='abc')]
    check('D19 main-claimed confirmation refused', build({'T': bad}, {'T': {}}, {}, ts('2026-12-16T05:00:00Z'))['totals']['graduated'], 0)
    bad2 = five + [A('T-ravi-c1', '5', 'c', '2026-12-16T04:50:00Z', 'noema', by='Context-0450', skill='abc'),
                   A('T-noema-c1', '5', 'c', '2026-12-16T04:51:00Z', 'ravi', by='Execute-0450', skill='xyz')]
    check('D19 unequal skill_sha refused', build({'T': bad2}, {'T': {}}, {}, ts('2026-12-16T05:00:00Z'))['totals']['graduated'], 0)
    check('D19 lane word inside another word refused (wake0133)',
          lane_pair_run({'claimed_by': 'mycontextual-main'}), False)
    check('D19 bare lane word alone refused (wake0133)',
          [lane_pair_run({'claimed_by': b}) for b in ('context', 'reviews')], [False, False])
    check('D19 real lane claim shapes still count (wake0133)',
          [lane_pair_run({'claimed_by': b}) for b in ('Context-0120', 'ravi-context', 'Execute-0121')],
          [True, True, True])
    check('D19 TestB lane counts, pipeline-next does not (sprint0206)',
          [lane_pair_run({'claimed_by': b}) for b in ('TestB-0055', 'noema-pipeline-next0145')],
          [True, False])
    check('render shows /5', '/5' in render(L5) and '/3' not in render(L5).split('Open jobs now')[1].split('Every run')[0], True)
    check('A-629 render 5/5 no confirmation says NOT graduated (confirmation owed)',
          'NO \u2014 confirmation owed' in render(L5).split('Open jobs now')[1].split('Every run')[0], True)
    check('three stars -> NOT graduated (five-star frame)', (L['totals']['stars'], L['totals']['graduated']), (3, 0))
    check('remaining counts five per job', L['totals']['remaining_stars'], TOTAL_JOBS * 5 - 3)
    five = more + [A('T-ravi-r4', '4', 'q', '2026-12-16T03:55:00Z', 'noema'), A('T-noema-r4', '4', 'q', '2026-12-16T03:56:00Z', 'ravi'),
                   A('T-ravi-r5', '5', 'u', '2026-12-16T03:58:00Z', 'noema'), A('T-noema-r5', '5', 'u', '2026-12-16T03:59:00Z', 'ravi')]
    L5 = build({'T': five}, {'T': {}}, {}, ts('2026-12-16T04:00:00Z'))
    check('D19 five main stars held (2nd plant)', (L5['totals']['stars'], L5['totals']['graduated']), (5, 0))
    check('render prints /5, never /3', ('/5 |' in render(L5), '/3 |' in render(L5)), (True, False))
    check('render has exactly one title (parallel-merge duplicate plant, wake2318)', render(L5).count('# Star ledger'), 1)
    check('projection shown at 3 stars', L['totals']['projection']['shown'], True)
    check('busy union counts overlap once', round(busy_union([(ts('2026-12-16T03:00:00Z'), ts('2026-12-16T03:10:00Z')),
                                                            (ts('2026-12-16T03:05:00Z'), ts('2026-12-16T03:15:00Z'))]), 1), 15.0)
    check('assignment rows counted', count_assignment_rows('| # | Type |\n|---|---|\n| 1 | A |\n| 2 | B |\n| 3 | C |\n'), 3)
    for bad in ('| 1 | A |\n| 2 | B |\n| 2 | B2 |\n', '| 1 | A |\n| 3 | C |\n', 'no rows\n'):
        try:
            count_assignment_rows(bad); got = 'no raise'
        except ValueError:
            got = 'ValueError'
        check('assignment gap/duplicate/empty refused', got, 'ValueError')
    L7 = build({'T': more}, {'T': {}}, {}, ts('2026-12-16T04:00:00Z'), total=7)
    check('denominator from assignment, not constant', (L7['totals']['total_jobs'], L7['totals']['remaining_stars']), (7, 32))
    check('render denominator from totals', 'graduated 0/7' in render(L7), True)
    _cd = catalog_denominator('| 1 | A | pdf |\n| 2 | B | pdf |\n',
                              ['A-noema-r1.md'], ['A', 'B', 'TLDR-NOEMA'])
    check('denominator counted+draft plant', _cd,
          (1, ['B', 'TLDR-NOEMA'], '1 counted + 2 unlisted drafts (B, TLDR-NOEMA)'))
    # star-hold plant (PDF-ASSEMBLE R5 held, r-1082): six types x five
    # lane-confirmed stars = 30 stars / 6 graduated; holding ASSEMBLE R5
    # must give ASSEMBLE 4/5 and totals 29/5, removing it (temp copy) 30/6.
    hold_types = ['PDF-ASSEMBLE', 'T-A', 'T-B', 'T-C', 'T-D', 'T-E']
    JOBS = [(str(i + 1), t, 'g') for i, t in enumerate(hold_types)]
    by_hold = {}
    for t in hold_types:
        atts = []
        for rn in range(1, 6):
            atts += [A(f'{t}-U{rn}-ravi-R{rn}', '11', f'in{rn}', f'2026-12-16T0{rn}:00:00Z',
                       'noema', by='Context-0100', skill='abc'),
                     A(f'{t}-U{rn}-noema-R{rn}', '11', f'in{rn}', f'2026-12-16T0{rn}:01:00Z',
                       'ravi', by='Execute-0100', skill='abc')]
        by_hold[t] = atts
    hold = [{'type': 'PDF-ASSEMBLE', 'round': 'R5', 'reason': 'caption font open, sides diverged',
             'release_condition': 'v12 round with font pinned agrees on both sides',
             'agreed_by': ['ravi', 'noema'], 'date': '2026-12-16'}]
    Lh = build(by_hold, {}, {}, ts('2026-12-16T07:00:00Z'), total=101, holds=hold)
    check('hold present: ASSEMBLE 4/5, totals 29 stars / 5 graduated, 1 held',
          (len(Lh['jobs'][0]['stars']), Lh['totals']['stars'],
           Lh['totals']['graduated'], Lh['totals']['held_rounds']), (4, 29, 5, 1))
    check('held round listed HELD with reason in render',
          'R5 HELD' in render(Lh) and 'caption font open' in render(Lh), True)
    Lr = build(by_hold, {}, {}, ts('2026-12-16T07:00:00Z'), total=101, holds=[])
    check('hold removed (temp copy): ASSEMBLE 5/5, totals 30 stars / 6 graduated',
          (len(Lr['jobs'][0]['stars']), Lr['totals']['stars'], Lr['totals']['graduated']),
          (5, 30, 6))
    check('round label from instance id', round_label('PDF-ASSEMBLE-U8-ravi-R5'), 'R5')
    check('round label redo suffix', round_label('PDF-ASSEMBLE-U8-ravi-R5-R'), 'R5')
    import tempfile as _tf
    with _tf.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
        json.dump([{'type': 'X', 'round': 'R1'}], fh); bad_holds = fh.name
    try:
        load_holds(bad_holds); got = 'no raise'
    except ValueError:
        got = 'ValueError'
    check('malformed holds file fails loud, never silently counts', got, 'ValueError')
    check('missing holds file = no holds', load_holds('/nonexistent/star_holds.json'), [])
    JOBS = saved
    # fetch-race plants: transient lock retries, genuine miss does not
    global _run_git
    real_run, calls = _run_git, []
    class R:
        def __init__(self, rc, out='', err=''):
            self.returncode, self.stdout, self.stderr = rc, out, err
    def flaky(repo, args):
        calls.append(args)
        return R(128, err='fatal: Unable to create shallow.lock: File exists') if len(calls) < 3 else R(0, out='ok\n')
    _run_git = flaky
    check('shallow.lock retries then succeeds', (git('.', 'ls-tree', 'FETCH_HEAD'), len(calls)), ('ok\n', 3))
    calls.clear()
    _run_git = lambda repo, args: (calls.append(args), R(128, err="fatal: path 'x' does not exist in 'abc'"))[1]
    try:
        git('.', 'show', 'abc:x'); got = 'no raise'
    except subprocess.CalledProcessError as e:
        got = e.returncode
    check('genuine miss raises at once, no retry', (got, len(calls)), (128, 1))
    calls.clear()  # TLDR-1249g plant: FETCH_HEAD transient past old 4-try cap
    _run_git = lambda repo, args: (calls.append(args),
        R(128, err="fatal: ambiguous argument 'FETCH_HEAD^{commit}'") if len(calls) < 7
        else R(0, out='sha\n'))[1]
    check('FETCH_HEAD transient rides out long fetch',
          (git('.', 'rev-parse', 'FETCH_HEAD', _sleep=lambda s: None), len(calls)),
          ('sha\n', 7))
    calls.clear()  # TLDR-1249g plant: empty FETCH_HEAD heals via own refetch
    state = {'fetched': False}
    def empty_fh(repo, args):
        calls.append(args)
        if args[0] == 'fetch':
            state['fetched'] = True; return R(0)
        return R(0, out='abc123\n') if state['fetched'] else R(128, err='fatal: Needed a single revision')
    _run_git = empty_fh
    check('empty FETCH_HEAD refetch heals pin_ref',
          (pin_ref('.', 'FETCH_HEAD'), [c[0] for c in calls]),
          ('abc123', ['rev-parse', 'fetch', 'rev-parse']))
    _run_git = real_run
    # binary blob in a commit must decode with replacement, never crash
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(['git', 'init', '-q', td], check=True)
        with open(os.path.join(td, 'bin.dat'), 'wb') as fh:
            fh.write(bytes([0xbe, 0xff, 0x00]) + b'run_evidence: none')
        subprocess.run(['git', '-C', td, 'add', '.'], check=True)
        subprocess.run(['git', '-C', td, '-c', 'user.email=t@t', '-c',
                        'user.name=t', 'commit', '-qm', 'bin'], check=True)
        out = git(td, 'show', 'HEAD:bin.dat')
        # A-1582: real batch_show path (no runner): rev:path + bare sha
        # resolve local-only, missing path/sha answer None, never lazy-fetch.
        _blob = git(td, 'rev-parse', 'HEAD:bin.dat').strip()
        _bs = batch_show(td, ['HEAD:bin.dat', _blob, 'HEAD:nope.md', 'f' * 40])
    check('binary blob git show decodes, no crash',
          'run_evidence: none' in out, True)
    check('A-1582 batch_show rev:path + bare sha, missing -> None',
          ('run_evidence: none' in (_bs['HEAD:bin.dat'] or ''),
           'run_evidence: none' in (_bs[_blob] or ''),
           _bs['HEAD:nope.md'], _bs['f' * 40]),
          (True, True, None, None))
    fm = front_matter("---\ninstance_id: X-ravi\ntype_id: T\nhistory:\n- '2026-12-16T01:33:00+00:00 cross-review by Noema PASS: ok'\n---\n")
    _pa = parse_attempt(fm)
    check('history-only cross-review NOT counted (C137 gated mark)', review_ok(_pa), False)
    check('C137 history review kept for census', len(_pa['history_reviews']), 1)
    for _by, _v, _want, _name in [
            ('Noema', 'yes', True, 'engine stamp counts'),
            ('noema-queueR326', 'pass', True, 'lead stream stamp counts'),
            ('Noema', 'no', False, 'verdict-no never counts'),
            ('Noema', 'maybe', False, 'verdict outside vocabulary refused'),
            ('mallory', 'yes', False, 'by outside vocabulary refused'),
            ('noemaoli', 'yes', False, 'by prefix lookalike refused')]:
        fm = front_matter("---\ninstance_id: X-ravi-R1\ntype_id: T\nreview: {by: %s, verdict: '%s', at: '2026-12-16T23:00:00+00:00'}\n---\n" % (_by, _v))
        check('A-76 ' + _name, review_ok(parse_attempt(fm)), _want)
    # A-497: unquoted YAML yes/no in a hand-written stamp parses as bool
    for _v, _want in [('yes', True), ('no', False), ('true', True), ('false', False)]:
        fm = front_matter("---\ninstance_id: X-ravi-R1\ntype_id: T\nreview: {by: Noema, verdict: %s, at: '2026-12-16T23:00:00+00:00'}\n---\n" % _v)
        check('A-497 unquoted verdict ' + _v, review_ok(parse_attempt(fm)), _want)
    # MAIN-1950r: side chat's own review is shown, never counts as the cross-review
    fm = front_matter("---\ninstance_id: X-ravi-R1\ntype_id: T\nlifecycle: SUBMITTED\nside_review: {by: Context-agent, verdict: 'yes', at: '2026-12-16T23:00:00+00:00'}\n---\n")
    _pa = parse_attempt(fm)
    check('side_review parsed', (_pa['side_review'] or {}).get('by'), 'Context-agent')
    check('side_review never a cross-review', review_ok(_pa), False)
    _pa['side_review'] = {'by': 'Production-agent', 'verdict': 'yes', 'at': None, 'independent': False}
    _pa['claimed_by'] = 'Production-2331'
    check('A-1591 non-independent maker-lane side_review never a cross-review', review_ok(_pa), False)
    # D59 deadline drain plants: reassigned stamps census-visible, never star
    for _by, _to in [('check-review', 'check-review'), ('ravi-fallback', 'fallback-lane')]:
        fm = front_matter("---\ninstance_id: X-ravi-R1\ntype_id: T\nlifecycle: DONE\n"
                          "reassigned_from: noema-cross-review\nreassigned_to: %s\n"
                          "reassign_reason: 'review deadline 30m exceeded'\n"
                          "review: {by: %s, verdict: 'yes', at: '2026-12-16T23:00:00+00:00'}\n---\n" % (_to, _by))
        _pa = parse_attempt(fm)
        check('D59 deadline drain census ' + _to,
              (_pa['deadline_drain'] or {}).get('to'), _to)
        check('D59 deadline drain never star ' + _to, review_ok(_pa), False)
    fm = front_matter("---\ninstance_id: X-ravi-R1\ntype_id: T\nreview: {by: Noema, verdict: 'yes', at: '2026-12-16T23:00:00+00:00'}\n---\n")
    check('D59 no reassignment no drain', parse_attempt(fm)['deadline_drain'], None)
    # D59 counting (queueR330): deterministic check-review with recorded
    # guards counts; every missing guard refuses.
    def _d59(typ='ASSET-ADOPT', frm='noema-cross-review', to='check-review',
             ev=("check deliverable exit 0",), by='check-review'):
        lines = ["---", "instance_id: X-ravi-R1", f"type_id: {typ}",
                 "lifecycle: DONE"]
        if frm:
            lines += [f"reassigned_from: {frm}", f"reassigned_to: {to}",
                      "reassign_check_evidence:"] + [f"- '{x}'" for x in ev]
        lines += [f"review: {{by: {by}, verdict: 'yes', at: '2026-12-16T23:00:00+00:00'}}", "---", ""]
        return parse_attempt(front_matter("\n".join(lines)))
    check('D59 deterministic check-review counts', review_ok(_d59()), True)
    check('D59 judgment check-review never counts',
          review_ok(_d59(typ='PDF-FRESH-CHECK')), False)
    check('D59 unknown type check-review never counts',
          review_ok(_d59(typ='T')), False)
    check('D59 check-review no reassignment never counts',
          review_ok(_d59(frm='')), False)
    check('D59 check-review wrong origin never counts',
          review_ok(_d59(frm='ravi-cross-review')), False)
    check('D59 fallback stamp never counts',
          review_ok(_d59(to='fallback-lane', by='ravi-fallback')), False)
    check('D59 check evidence nonzero exit refuses',
          review_ok(_d59(ev=('check deliverable exit 1',))), False)
    check('D59 check evidence skip refuses (incomplete proof)',
          review_ok(_d59(ev=('check deliverable exit 0',
                            'skip diff: needs before/after dirs'))), False)
    check('D59 check evidence empty refuses', review_ok(_d59(ev=())), False)
    def _pair(skill_b):
        def mk(side, by, skill, claimed):
            fm = front_matter(
                "---\ninstance_id: X-%s-R1\ntype_id: ASSET-ADOPT\n"
                "type_version: '7'\nlifecycle: DONE\n"
                "done_at: '2026-12-16T23:00:00+00:00'\n"
                "claimed_by: %s\nskill_sha: %s\n"
                "source: [{path: in.pdf, sha: abc}]\n"
                "reassigned_from: noema-cross-review\n"
                "reassigned_to: check-review\n"
                "reassign_check_evidence: ['check deliverable exit 0']\n"
                "review: {by: %s, verdict: 'yes', at: '2026-12-16T23:05:00+00:00'}\n---\n"
                % (side, claimed, skill, by))
            return parse_attempt(fm)
        return rounds_for([mk('ravi', 'check-review', 's1', 'Context-2300'),
                           mk('noema', 'ravi', skill_b, 'Execute-2300')])
    check('D59 pair guards met stars', _pair('s1')[0]['result'], 'star')
    check('D59 pair unequal skill no star',
          _pair('s2')[0]['result'], 'pending-review')
    # D64 claim-deadline plants: one side ran both copies -> one-sided, never a star
    _os = A('T-noema-R1', '1', 'x', '2026-12-17T05:55:00Z', 'ravi'); _os['run_by_other_side'] = 'ravi-Production after 50m claim deadline'
    r = rounds_for([A('T-ravi-R1', '1', 'x', '2026-12-17T05:50:00Z', 'noema'), _os])
    check('D64 other-side-run copy -> one-sided, no star', [x['result'] for x in r], ['one-sided'])
    _os2 = A('T-noema-R1', '1', 'x', '2026-12-17T05:52:00Z', 'ravi'); _os2['run_by_other_side'] = 'ravi-Production after 50m claim deadline'
    r = rounds_for([A('T-ravi-R1', '1', 'x', '2026-12-17T05:50:00Z', 'noema'), _os2,
                    A('T-noema-R1-R', '1', 'x', '2026-12-17T05:54:00Z', 'ravi')])
    check('D64 genuine other-side copy still pairs into star', [x['result'] for x in r][-1:], ['star'])
    _os3 = A('T-noema-R1', '1', 'x', '2026-12-17T05:55:00Z', 'ravi'); _os3['run_by_other_side'] = '  '
    r = rounds_for([A('T-ravi-R1', '1', 'x', '2026-12-17T05:50:00Z', 'noema'), _os3])
    check('D64 blank run_by_other_side is not one-sided', [x['result'] for x in r], ['star'])
    _fm = front_matter("---\ninstance_id: X-noema-R1\ntype_id: T\nrun_by_other_side: ravi-Production after 50m claim deadline\n---\n")
    check('D64 parse_attempt carries run_by_other_side', one_sided(parse_attempt(_fm)), True)
    # n-2380 shape plants: claimed_by explicit other-side token, no field
    _os4 = A('T-noema-R1', '1', 'x', '2026-12-17T05:55:00Z', 'ravi'); _os4['claimed_by'] = 'ravi-Context-0057'
    r = rounds_for([A('T-ravi-R1', '1', 'x', '2026-12-17T05:50:00Z', 'noema'), _os4])
    check('D64 claimed_by other-side token -> one-sided, no star', [x['result'] for x in r], ['one-sided'])
    _os5 = A('T-noema-R1', '1', 'x', '2026-12-17T05:55:00Z', 'ravi'); _os5['claimed_by'] = 'Execute-0106'
    r = rounds_for([A('T-ravi-R1', '1', 'x', '2026-12-17T05:50:00Z', 'noema'), _os5])
    check('D64 bare lane claimed_by is not one-sided evidence', [x['result'] for x in r], ['star'])
    # A-1582 plants: prefetch bisect isolates a bad pin sha; review/version
    # log parsers; CSafeLoader front matter; ravi+ravi lane pair.
    class _FR:
        def __init__(self, rc, err=b''): self.returncode, self.stdout, self.stderr = rc, b'', err
    _bad = 'f' * 40
    def _fetch_runner(cmd):
        return _FR(128, b"fatal: couldn't find remote ref " + _bad.encode()) if _bad in cmd else _FR(0)
    check('A-1582 prefetch bisect fetches good shas around a bad pin',
          prefetch_blobs('.', ['a' * 40, _bad, 'b' * 40], runner=_fetch_runner), 2)
    check('A-1582 prefetch lock failure never bisects',
          prefetch_blobs('.', ['a' * 40, 'b' * 40],
                         runner=lambda c: _FR(128, b'fatal: cannot lock ref')), -1)
    _rlog = ('@@2026-12-19T10:00:00+00:00\n\n'
             'section-zero/jobs/plans/job_types/_reviews/PDF-SEGMENT-ravi-r1.md\n'
             'section-zero/jobs/plans/job_types/_reviews/PDF-SEG-CONTEXT-ravi-r1.md\n'
             '@@2026-12-18T10:00:00+00:00\n\n'
             'section-zero/jobs/plans/job_types/_reviews/PDF-SEGMENT-ravi-r1.md\n')
    check('A-1582 review log prefix + oldest wins',
          parse_review_log(_rlog, 'PDF-SEGMENT', None),
          [('PDF-SEGMENT-ravi-r1.md', ts('2026-12-18T10:00:00+00:00'))])
    _vlog = ('@@aaa 2026-12-19T10:00:00+00:00\n\n'
             ':100644 100644 ' + '1' * 40 + ' ' + '2' * 40 + ' M\tplans/job_types/pdf/T.md\n'
             '@@bbb 2026-12-18T10:00:00+00:00\n\n'
             ':100644 100644 ' + '3' * 40 + ' ' + '4' * 40 + ' M\tplans/job_types/pdf/T.md\n'
             ':100644 000000 ' + '5' * 40 + ' ' + '0' * 40 + ' D\tplans/job_types/pdf/T.md\n'
             ':100644 100644 ' + '6' * 40 + ' ' + '7' * 40 + ' M\tplans/job_types/pdf/U.md\n')
    check('A-1582 version log raw rows carry blob sha, deletion skipped',
          parse_version_log(_vlog, ['plans/job_types/pdf/T.md']),
          {'plans/job_types/pdf/T.md': [('aaa', '2026-12-19T10:00:00+00:00', '2' * 40),
                                         ('bbb', '2026-12-18T10:00:00+00:00', '4' * 40)]})
    check('A-1582 front_matter nested + bool verdict parse',
          parse_attempt(front_matter(
              "---\ninstance_id: T-ravi-R1\ntype_id: T\nlifecycle: DONE\n"
              "review: {by: ravi-context-agent, verdict: yes, at: '2026-12-19T22:00:00+00:00'}\n"
              "source: [{path: in.md, sha: abc}]\nhistory:\n"
              "- '2026-12-19T21:00:00+00:00 PLANNED->CLAIMABLE'\n---\n"))['reviews'][0]['verdict'],
          'yes')
    # Ravi+Ravi: Context copy + TestB copy, both -ravi-, post-cutoff,
    # each cross-reviewed by the other lane -> star, no noema copy.
    _la = A('T-ravi-R1', '1', 'x', '2026-12-19T22:05:00Z', 'ravi-testb-agent', by='Context-2300')
    _lb = A('T-ravi-R1B', '1', 'x', '2026-12-19T22:06:00Z', 'ravi-context-agent', by='TestB-2301')
    check('A-1582 ravi Context + ravi TestB -> star',
          [x['result'] for x in rounds_for([_la, _lb])], ['star'])
    _lb_same = A('T-ravi-R1B', '1', 'x', '2026-12-19T22:06:00Z', 'ravi-reviews-agent', by='Context-2301')
    check('A-1582 ravi+ravi same maker lane -> no star',
          [x['result'] for x in rounds_for([_la, _lb_same])], [])
    _la_pre = A('T-ravi-R1', '1', 'x', '2026-12-19T20:05:00Z', 'ravi-testb-agent', by='Context-2000')
    _lb_pre = A('T-ravi-R1B', '1', 'x', '2026-12-19T20:06:00Z', 'ravi-context-agent', by='TestB-2001')
    check('A-1582 ravi+ravi pre-cutoff -> no star (A-1505)',
          [x['result'] for x in rounds_for([_la_pre, _lb_pre])], [])
    _lb_self = A('T-ravi-R1B', '1', 'x', '2026-12-19T22:06:00Z', 'ravi-testb-agent', by='TestB-2301')
    check('A-1582 ravi+ravi maker-lane review -> pending-review',
          [x['result'] for x in rounds_for([_la, _lb_self])], ['pending-review'])
    check('A-1582 ravi lane pair not pending other side',
          pending_other_side([_la, _lb]), [])
    # STARCDL batch_show plants: parses cat-file --batch framing, missing specs -> None, order kept
    class _R:
        def __init__(self, out): self.returncode, self.stdout, self.stderr = 0, out, b''
    _bo = b'aa blob 5\nhello\nx:missing missing\nbb blob 0\n\n'
    _g = batch_show('.', ['a:p', 'x:missing', 'b:q'], runner=lambda inp: _R(_bo))
    check('STARCDL batch_show framing + missing', _g, {'a:p': 'hello', 'x:missing': None, 'b:q': ''})
    check('STARCDL batch_show raw bytes', batch_show('.', ['a:p'], runner=lambda inp: _R(b'aa blob 2\n\xff\x00\n'), raw=True), {'a:p': b'\xff\x00'})
    _seen = []
    check('STARCDL prefetch one fetch for all shas', (prefetch_blobs('.', ['a' * 40, 'b' * 40, 'a' * 40, 'short'], runner=lambda c: (_seen.append(c), _R(b''))[1]), len(_seen), _seen[0][-2:]), (2, 1, ['a' * 40, 'b' * 40]))
    check('STARCDL prefetch failure is best-effort', prefetch_blobs('.', ['c' * 40], runner=lambda c: 1 / 0), -1)
    _lo = type('R', (), {'returncode': 0, 'stdout': 'a1\nb2\n'})()
    check('STARCDL local_objects lists ids', local_objects('.', runner=lambda: _lo), {'a1', 'b2'})
    check('STARCDL local_objects failure -> None (old path kept)', local_objects('.', runner=lambda: 1 / 0), None)
    check('STARCDL batch_show empty specs no process', batch_show('.', [], runner=lambda inp: 1 / 0), {})
    # D64 plants (r-1476): one side made both copies -> one-sided, no star
    def _d64(pm_a=None, rbo_b=None):
        x = A('T-ravi-R1', '1', 'x', '2026-12-17T01:00:00Z', 'noema')
        y = A('T-noema-R1', '1', 'x', '2026-12-17T01:01:00Z', 'ravi')
        x['paired_makers'] = y['paired_makers'] = pm_a
        y['run_by_other_side'] = rbo_b
        return rounds_for([x, y])[0]['result']
    check('D64 run_by_other_side both copies one maker -> one-sided',
          _d64(rbo_b=True), 'one-sided')
    check('D64 paired_makers same side both -> one-sided',
          _d64(pm_a=['ravi-Context-0056']), 'one-sided')
    check('D64 paired_makers two sides -> star',
          _d64(pm_a=['ravi-Context-0056', 'noema-Execute-0056']), 'star')
    check('D64 no maker evidence legacy -> star', _d64(), 'star')
    # D64 presence plants (n-2386 verbatim shapes, queueR379)
    def _d64b(**kw):
        x = A('T-ravi-R1', '1', 'x', '2026-12-17T01:00:00Z', 'noema')
        y = A('T-noema-R1', '1', 'x', '2026-12-17T01:01:00Z', 'ravi')
        for k, v in kw.items(): y[k] = v
        return rounds_for([x, y])[0]['result']
    check('D64 REG2 free-string run_by_other_side -> one-sided',
          _d64b(paired_makers=['Production', 'TestB'],
                run_by_other_side='ravi-Production after 53m claim deadline'),
          'one-sided')
    check('D64 claimed_by other-side token -> one-sided',
          _d64b(claimed_by='ravi-Context-0057'), 'one-sided')
    check('D64 bare lane paired_makers -> star',
          _d64b(paired_makers=['Execute-0106']), 'star')
    check('D64 parse paired_makers/run_by_other_side carried',
          (lambda pa: (pa['paired_makers'], pa['run_by_other_side']))(
              parse_attempt({'instance_id': 'T-noema-R1',
                             'paired_makers': ['ravi-Context-0056'],
                             'run_by_other_side': True})),
          (['ravi-Context-0056'], True))
    # RAVI-ONLY plants (Hadi 2026-12-19 16:42, A-1482/A-1487): Context=A runs
    # the noema-labelled second copy, TestB=B ran the ravi copy; each copy
    # cross-reviewed by a non-maker Ravi stream -> star, no Noema stamp.
    _rx = A('T-U7S5-ravi-REG48', '20', 'x', '2026-12-19T22:05:00Z', 'ravi-context-agent')
    _rx['claimed_by'] = 'TestB-1655'
    _rx['side_review'] = {'by': 'TestB-agent', 'verdict': 'yes', 'at': None}
    _ry = A('T-U7S5-noema-REG48', '20', 'x', '2026-12-19T22:06:00Z', 'ravi-reviews-agent')
    _ry['claimed_by'] = 'Context-1703'
    _ry['run_by_other_side'] = 'ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 4m'
    _ry['paired_makers'] = ['Context', 'TestB']
    check('RAVI-ONLY two Ravi lanes -> star', [x['result'] for x in rounds_for([_rx, _ry])], ['star'])
    _ry_same = dict(_ry, claimed_by='TestB-1704',
                    run_by_other_side='ravi-TestB Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 4m')
    check('RAVI-ONLY one lane both copies -> one-sided',
          [x['result'] for x in rounds_for([_rx, _ry_same])], ['one-sided'])
    _rx_self = A('T-U7S5-ravi-REG48', '20', 'x', '2026-12-19T22:05:00Z', 'ravi-testb-agent')
    _rx_self['claimed_by'] = 'TestB-1655'
    _rx_self['side_review'] = {'by': 'TestB-agent', 'verdict': 'yes', 'at': None}
    check('RAVI-ONLY maker-lane review never stars',
          [x['result'] for x in rounds_for([_rx_self, _ry])], ['pending-review'])
    _rx_bare = A('T-U7S5-ravi-REG48', '20', 'x', '2026-12-19T22:05:00Z', 'Context-agent')
    _rx_bare['claimed_by'] = 'TestB-1655'
    _rx_bare['side_review'] = {'by': 'TestB-agent', 'verdict': 'yes', 'at': None}
    check('REG53 bare Ravi-unique lane-agent cross-review counts',
          [x['result'] for x in rounds_for([_rx_bare, _ry])], ['star'])
    _rx_bare_maker = A('T-U7S5-ravi-REG48', '20', 'x', '2026-12-19T22:05:00Z', 'TestB-agent')
    _rx_bare_maker['claimed_by'] = 'TestB-1655'
    _rx_bare_maker['side_review'] = {'by': 'TestB-agent', 'verdict': 'yes', 'at': None}
    check('REG53 bare maker lane-agent stamp never counts',
          [x['result'] for x in rounds_for([_rx_bare_maker, _ry])], ['pending-review'])
    # A-1505 plants: the same shapes BEFORE the 2026-12-19 16:42 EST ruling
    # earn nothing (OPS-LANE-RESPOND R8/R12/R13/R15/R16, 58 -> 63 recount).
    _px = A('T-ravi-R8', '15', 'x', '2026-12-17T22:30:00Z', 'ravi-sprint1804-sidereview')
    _px['claimed_by'] = 'Context-1727'
    _px['side_review'] = {'by': 'Context-agent', 'verdict': 'yes', 'at': None}
    _py = A('T-noema-R8', '15', 'x', '2026-12-18T01:54:00Z', 'ravi-Production-agent')
    _py['claimed_by'] = 'noema-pipeline-next2300'
    check('A-1505 pre-ruling own-side review never stars (RESPOND R8)',
          [x['result'] for x in rounds_for([_px, _py])], ['pending-review'])
    _qx = A('T-ravi-R12', '15', 'x', '2026-12-17T22:38:00Z', 'noema-pipeline-exec-next12')
    _qx['claimed_by'] = 'Context-1733'
    _qy = A('T-noema-R12', '15', 'x', '2026-12-18T05:52:00Z', 'ravi-TestB-agent')
    _qy['claimed_by'] = 'Production-0050'
    _qy['run_by_other_side'] = 'ravi-Production after 30m claim deadline'
    _qy['paired_makers'] = ['Production', 'Context']
    check('A-1505 pre-ruling claim-deadline drain is one-sided (RESPOND R12)',
          [x['result'] for x in rounds_for([_qx, _qy])], ['one-sided'])
    # A-1505 graduated_version plant: 5th star v5, confirmation proves v6;
    # graduated_version is the highest proven version, never stars[-1].
    _saved_jobs = JOBS
    JOBS = [('1', 'T', 'g')]
    _gv_atts = []
    for _rn in range(1, 6):
        _gv_atts += [A(f'T-ravi-r{_rn}', '5', f'i{_rn}', f'2026-12-16T0{_rn}:00:00Z', 'noema'),
                     A(f'T-noema-r{_rn}', '5', f'i{_rn}', f'2026-12-16T0{_rn}:01:00Z', 'ravi')]
    _gv_atts += [A('T-ravi-c1', '6', 'c', '2026-12-16T06:00:00Z', 'noema',
                   by='Context-0600', skill='abc'),
                 A('T-noema-c1', '6', 'c', '2026-12-16T06:01:00Z', 'ravi',
                   by='Execute-0600', skill='abc')]
    _Lgv = build({'T': _gv_atts}, {'T': {5: ts('2026-12-16T00:00:00Z'),
                                         6: ts('2026-12-16T05:30:00Z'),
                                         7: ts('2026-12-16T06:30:00Z')}},
                 {}, ts('2026-12-16T07:00:00Z'))
    check('A-1505 graduated_version = highest proven, not 5th star',
          (_Lgv['jobs'][0]['graduated'], _Lgv['jobs'][0]['graduated_version'],
           _Lgv['jobs'][0]['stars'][-1]['version_ravi'],
           _Lgv['jobs'][0]['versions_since_last_star']),
          (True, 6, '5', [7]))
    JOBS = _saved_jobs
    # WAKEUP rename plants (D61): legacy id canonicalises, is never 'untracked', and its reviews keep the type counted
    check('WAKEUP canon legacy id', canon_type('OPS-LANE-TLDR'), 'OPS-LANE-WAKEUP')
    check('WAKEUP canon other id unchanged', canon_type('PDF-SEGMENT'), 'PDF-SEGMENT')
    check('WAKEUP legacy instance not untracked',
          untracked_test_types(['OPS-LANE-TLDR-CTX-ravi-R1.md'], [('5', 'OPS-LANE-WAKEUP', 'ops')]), [])
    _n, _dr, _ph = catalog_denominator('| 1 | OPS-LANE-WAKEUP | ops | Ravi | Noema | w |\n',
                                       ['OPS-LANE-TLDR-noema-r12.md'], ['OPS-LANE-WAKEUP', 'OPS-LANE-TLDR'])
    check('WAKEUP renamed type counted on legacy review', (_n, _dr), (1, ['OPS-LANE-TLDR']))
    # STARPAIR planted cases (Hadi 01:37): unrelated copies never make a failed round
    r = rounds_for([A('C-U10S1-ravi-REG2', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
                    A('C-U6S1-noema-REG2', '1', 'y', '2026-12-17T03:01:00Z', 'ravi')])
    check('STARPAIR different named round + different input -> no round (pending)', [x['result'] for x in r], [])
    _p = [A('C-U10S1-ravi-REG2', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
          A('C-U6S1-noema-REG2', '1', 'y', '2026-12-17T03:01:00Z', 'ravi')]
    check('STARPAIR unpaired copies counted pending_other_side', sorted(pending_other_side(_p)),
          ['C-U10S1-ravi-REG2', 'C-U6S1-noema-REG2'])
    r = rounds_for([A('P-U14-ravi-REG4', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
                    A('P-U7-noema-REG2', '1', 'a', '2026-12-17T03:01:00Z', 'ravi'),
                    A('P-U8-noema-REG3', '1', 'b', '2026-12-17T03:02:00Z', 'ravi'),
                    A('P-U9-noema-R5', '1', 'c', '2026-12-17T03:03:00Z', 'ravi')])
    check('STARPAIR one copy vs three unrelated other-side jobs -> 0 failed rounds', [x['result'] for x in r], [])
    r = rounds_for([A('Q-U9-ravi-R2', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
                    A('Q-U9-noema-R2', '1', 'y', '2026-12-17T03:01:00Z', 'ravi')])
    check('STARPAIR same named round, different input -> failed (mint fault stays visible)', [x['result'] for x in r], ['failed'])
    r = rounds_for([A('S-U4-P1-ravi-R1', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
                    A('S-U4-P4-noema-R1', '1', 'x', '2026-12-17T03:01:00Z', 'ravi'),
                    A('S-U4-P1-noema-R1', '1', 'x', '2026-12-17T03:02:00Z', 'ravi')])
    check('STARPAIR same input: same named round preferred (P1 with P1)',
          [(x['result'], x['noema']['instance']) for x in r if x['ravi']['instance'] == 'S-U4-P1-ravi-R1'][-1:],
          [('star', 'S-U4-P1-noema-R1')])
    r = rounds_for([A('U-U9-ravi-R6', '1', 'x', '2026-12-17T03:00:00Z', 'noema'),
                    A('U-U9-noema-CONF', '1', 'x', '2026-12-17T03:01:00Z', 'ravi')])
    check('STARPAIR same input+version, different label (R6 vs CONF) still stars', [x['result'] for x in r], ['star'])
    check('STARPAIR round_key strips side, redo, variant', [round_key(i) for i in
          ('X-U6-ravi-R1-R', 'X-U6-noema-R1', 'X-ravi-R4C', 'X-noema-round4', 'Y-ravi-REG3-R', 'Y-noema-REG3')],
          ['X-U6|R1', 'X-U6|R1', 'X|R4', 'X|R4', 'Y|REG3', 'Y|REG3'])
    # A-1221 plants: graduated stamp derivation + type-file stamping
    _Lg = {'jobs': [
        {'type': 'T-GRAD', 'graduated': True,
         'runs': [{'instance': 'T-GRAD-ravi-R5', 'version': '9'},
                  {'instance': 'T-GRAD-noema-R5', 'version': '9'},
                  {'instance': 'T-GRAD-ravi-REG1', 'version': '12'},
                  {'instance': 'T-GRAD-noema-REG1', 'version': '12'},
                  {'instance': 'T-GRAD-ravi-REG2', 'version': '99'},
                  {'instance': 'T-GRAD-noema-REG2', 'version': '99'}],
         'rounds': [{'ravi': 'T-GRAD-ravi-R5', 'noema': 'T-GRAD-noema-R5',
                     'result': 'star', 'held': False, 'end': '2026-12-16T08:00:00+00:00'},
                    {'ravi': 'T-GRAD-ravi-REG1', 'noema': 'T-GRAD-noema-REG1',
                     'result': 'star', 'held': False, 'end': '2026-12-19T09:00:00+00:00'},
                    {'ravi': 'T-GRAD-ravi-REG2', 'noema': 'T-GRAD-noema-REG2',
                     'result': 'star', 'held': True, 'end': '2026-12-19T10:00:00+00:00'}]},
        {'type': 'T-OPEN', 'graduated': False, 'runs': [], 'rounds': []}]}
    check('A-1221 stamp = highest proven version + its round end, held excluded',
          graduated_stamps(_Lg), {'T-GRAD': (12, '2026-12-19T09:00:00+00:00')})
    _txt = '---\ntype_id: T-GRAD\nversion: 12\nstatus: x\n---\nbody\n'
    _st = stamp_type_text(_txt, 12, '2026-12-19T09:00:00+00:00')
    check('A-1221 stamp inserted once after version',
          (_st.count('graduated_version: 12'), _st.count('graduated_at:')), (1, 1))
    check('A-1221 stamp idempotent', stamp_type_text(_st, 12, '2026-12-19T09:00:00+00:00'), _st)
    _dup = _txt.replace('status: x', 'graduated_version: 9\ngraduated_version: 10\nstatus: x')
    check('A-1221 stale duplicate stamps collapsed to one',
          stamp_type_text(_dup, 12, '2026-12-19T09:00:00+00:00').count('graduated_version:'), 1)
    import tempfile as _tf
    _td = _tf.mkdtemp(dir=os.path.expanduser('~/workspace/scratch'))
    os.makedirs(os.path.join(_td, 'pdf'))
    open(os.path.join(_td, 'pdf', 'T-GRAD.md'), 'w').write(_txt)
    check('A-1221 backfill stamps unstamped graduated type',
          [os.path.basename(c) for c in stamp_graduated_types(_Lg, _td)], ['T-GRAD.md'])
    check('A-1221 backfill second run changes nothing',
          stamp_graduated_types(_Lg, _td), [])
    check('A-1221 stamped file carries the pair',
          'graduated_version: 12' in open(os.path.join(_td, 'pdf', 'T-GRAD.md')).read()
          and 'graduated_at: "2026-12-19T09:00:00+00:00"' in open(os.path.join(_td, 'pdf', 'T-GRAD.md')).read(), True)
    try:
        stamp_graduated_types({'jobs': [dict(_Lg['jobs'][0], type='T-MISSING')]}, _td)
        check('A-1221 missing type file fails loud', 'stamped', 'refused')
    except SystemExit:
        check('A-1221 missing type file fails loud', 'refused', 'refused')
    print('\n'.join(cases))
    print(f"selftest {len(cases) - fails}/{len(cases)}")
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
