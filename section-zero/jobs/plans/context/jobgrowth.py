#!/usr/bin/env python3
"""Per-job productivity from git history of muse/sz-jobs (Hadi 15:44: a job is judged by its commits).

  jobgrowth.py            table: last finished jobs + running jobs flagged
  jobgrowth.py --json     machine output (also merged into jobstats.py --json under "growth")
  jobgrowth.py --job ID   one job's commits

Per job id (first token of a commit message written by jobcommit.py, `job:` trailer wins):
  commits, lines added/removed, files touched, beat-file bytes before->after (from the
  `beat-bytes:` trailers), first/last commit time, minutes since last commit.
Flags: running/claimed job whose last commit (or claim time) is older than its FAMILY'S
expected time = measured median minutes of reviewed jobs of that family (review blocks in
job files; global median when a family has <3 reviewed). Flag = investigate the worker,
not kill (kill only if lost with no commit at 10 min - AGENTS.md 15:44).
A job whose status is done/done-unreviewed with 0 commits or 0 added lines = NOT DONE.
Commit details are cached (commits never change): context/.jobgrowth_cache.json
"""
import sys, os, re, json, glob, statistics, datetime, collections
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
from zoneinfo import ZoneInfo

R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
CACHE = L + 'context/.jobgrowth_cache.json'
SINCE = '2026-12-11T20:47:00Z'   # jobcommit.py went live 15:48 EST (4cf91ac); earlier commits are batch mirrors
EST = ZoneInfo('America/New_York')
JOBRE = re.compile(r'^([A-Z][A-Za-z0-9_.-]*[A-Za-z0-9])\s+([a-z?]+)/([a-z?-]+):')
STAGING_BATCH_RE = re.compile(r'^staging batch \d\d:\d\d:\d\d: \d+ jobs, \d+ files$')
JOBS_BATCH_RE = re.compile(r'^batch \d\d:\d\d:\d\d: \d+ jobs \(\+\d+ -\d+ lines, \d+ files\)$')
BATCH_LINE_RE = re.compile(r'^([A-Z][A-Za-z0-9_.-]*[A-Za-z0-9])\s')


def parse_batch_message_ids(msg):
    """Row 5451 TOOLS-SKEL-CREDIT-SZNEXT: job ids credited by a batch commit message.

    Staging (muse/sz-next, stage_writer.py): header 'staging batch HH:MM:SS: N jobs, M files',
    then one '<JOB-ID> <msg> (<files>)' line per landed job. Presence in that batch = files
    landed on sz-next, so every listed id is credited (the original 85 SKEL beats landed this
    way and read as done-no-growth because only sz-jobs solo commits were parsed).
    Jobs (muse/sz-jobs, pusher): header 'batch HH:MM:SS: N jobs (+A -B lines, F files)', then
    '<JOB-ID> <stage>/<status>: ... (+a -b <files>)' lines; credit only a>0, so a +0/-0 flip
    line never counts as growth. Strict header required: a prose mention credits nothing.
    Pure function of the message text: no GitHub call."""
    lines = (msg or '').splitlines()
    if not lines:
        return set()
    staging = bool(STAGING_BATCH_RE.match(lines[0]))
    if not staging and not JOBS_BATCH_RE.match(lines[0]):
        return set()
    out = set()
    for ln in lines[1:]:
        if not ln.strip():
            if out:
                break
            continue
        m = BATCH_LINE_RE.match(ln)
        if not m or ln.startswith(('ledger:', 'written-by:', 'job:')):
            break
        if staging or re.search(r'\(\+[1-9]\d* -', ln):
            out.add(m.group(1))
    return out


NONBATCH_SIGNAL_RE = re.compile(r'\b(done|done-unreviewed|claim|claimed|observe|closed|appends|owner:|review|fail|pass|producers?|rows?\s?\d|\d+ jobs)\b', re.I)
NONBATCH_ID_RE = re.compile(r'\b([A-Z][A-Z0-9]*(?:[-_][A-Za-z0-9]+)+(?:>[A-Za-z0-9]+)?)\b')
NONBATCH_EXCLUDE_RE = re.compile(r'^(GITQ-MERGE|SWEEP\b|CTX sync\b|HQ\b|batch \d|staging batch \d)', re.I)


def parse_nonbatch_message(msg):
    """Row 5673 NOEMA-CREDIT-PARSE-0015 (L-035): credit from a non-batch sz-jobs commit.

    Noema's direct commits (a426f41 'noema U5 12 jobs B041-B048 cumulative 72/100',
    b971208 'noema ultimatum U8 12 jobs cumulative 108/100 B041-B048') are neither
    pusher batch-ledger commits nor solo 'job:' commits, so their work read as
    0-commit. Parse what the message actually names, nothing invented:
      job_ids  id tokens / comma lists, slash chains (CTX-C-B080/B081 -> both,
               bare B082b/B082d inherits the last prefix), id ranges
               (CTX-W-B051..B059); caller intersects with known job ids.
      rows     comma row lists and row ranges; a range wider than the claimed
               job count credits only the parity subset when that matches the
               claim exactly ('27 done rows 3062-3110,5125,5127' = evens + 2),
               else the range credits nothing (rows0328-0339 for 9 claims).
      beats + jobs_claimed  'N jobs ... B041-B048' names no ids, so the commit
               is credited at commit level (beats + claimed count), never as
               invented per-job credit.
    kind='claim' commits are named in the output but never count as growth.
    No work signal in the first line, a batch/staging header (row 5451 owns
    those), GITQ-MERGE/SWEEP/CTX-sync/HQ-stats -> credit nothing.
    Pure function of the message text: no GitHub call."""
    empty = {'job_ids': set(), 'rows': set(), 'beats': [], 'jobs_claimed': None, 'kind': 'work'}
    lines = (msg or '').splitlines()
    if not lines or NONBATCH_EXCLUDE_RE.match(lines[0]) or not NONBATCH_SIGNAL_RE.search(lines[0]):
        return empty
    text = '\n'.join(l for l in lines if not l.startswith(('author-agent:', 'ledger:', 'written-by:')))
    kind = 'claim' if re.match(r'claim\b', lines[0], re.I) else 'work'
    m = re.search(r'(?<![\d-])(\d+) jobs\b', text) or re.search(r'(?<![\d-])(\d+) done', text) or re.match(r'CLAIM (\d+)\b', lines[0])
    claimed = int(m.group(1)) if m else None
    ids, last_prefix = set(), ''
    for rm in re.finditer(r'\b([A-Z][A-Z0-9]*(?:[-_][A-Za-z0-9]+)*[-_])B(\d{3})\.\.B(\d{3})\b', text):
        pre, a, b = rm.group(1), int(rm.group(2)), int(rm.group(3))
        if 0 <= b - a <= 40:
            ids.update(f'{pre}B{n:03d}' for n in range(a, b + 1)); last_prefix = pre
    for chain in re.finditer(r'\b([A-Z][A-Za-z0-9_.-]*?(?:/[A-Za-z0-9]+)+)\b', text):
        parts = chain.group(1).split('/')
        head = parts[0]
        if '-' in head and not re.fullmatch(r'B\d{3}[a-z]?', head):
            ids.add(head); last_prefix = head.rsplit('-', 1)[0] + '-'
            ids.update(last_prefix + p for p in parts[1:])
        elif last_prefix and all(re.fullmatch(r'B\d{3}[a-z]?', p) for p in parts):
            ids.update(last_prefix + p for p in parts)
    for tm in NONBATCH_ID_RE.finditer(text):
        tok = tm.group(1)
        if re.fullmatch(r'B\d{3}[a-z]?-B\d{3}[a-z]?', tok) or tok.startswith(('owner', 'plan')):
            continue
        ids.add(tok)
        if '-' in tok:
            last_prefix = tok.rsplit('-', 1)[0] + '-'
    rows = set()
    for lm in re.finditer(r'(?<![A-Za-z0-9-])(\d{3,5}(?:,\s?\d{3,5})+)', text):
        rows.update(int(x) for x in lm.group(1).split(','))
    singles = [int(x) for x in re.findall(r'\b(?:rows?|claim|producers?|rev)\s?(\d{3,5})(?![\d-])', text, re.I)]
    rows.update(singles)
    for rm in re.finditer(r'(?<![A-Za-z0-9-])(\d{3,5})-(\d{3,5})(?![\d-])', text):
        a, b = int(rm.group(1)), int(rm.group(2))
        if not (0 < b - a <= 200):
            continue
        full = set(range(a, b + 1))
        if claimed is None or len(full) + len(rows) == claimed:
            rows |= full
        else:  # parity subset only when it makes the claimed count exact
            for par in (0, 1):
                sub = {n for n in full if n % 2 == par}
                if len(sub) + len(rows) == claimed:
                    rows |= sub; break
    beats = []
    bm = re.search(r'\bB(\d{3})-B(\d{3})\b', text)
    if bm and claimed and 0 <= int(bm.group(2)) - int(bm.group(1)) <= 40:
        beats = [f'B{n:03d}' for n in range(int(bm.group(1)), int(bm.group(2)) + 1)]
    return {'job_ids': ids, 'rows': rows, 'beats': beats, 'jobs_claimed': claimed, 'kind': kind}


def self_test():
    """Planted batch-message test (row 5451): parses ids, credits no prose, no GitHub."""
    staging = ('staging batch 21:12:03: 3 jobs, 9 files\n\n'
               'SKEL-B040 execute/done: skeleton unit (b040.json B040_ravi.wav)\n'
               'SKEL-B041 execute/done: skeleton unit (b041.json B041_ravi.wav)\n'
               'LAYER-B042-1 execute/done: pulse (b042.json)\n\n'
               'written-by: stage_writer.py (FIX-2235, the one staging writer)')
    assert parse_batch_message_ids(staging) == {'SKEL-B040', 'SKEL-B041', 'LAYER-B042-1'}, parse_batch_message_ids(staging)
    jobs = ('batch 21:12:03: 2 jobs (+10 -1 lines, 3 files)\n\n'
            'CTX-A-B001 observe/done: rows (+9 -1 B001.md)\n'
            'CTX-A-B002 observe/done: flip only (+0 -0 0123.md)\n\n'
            'ledger: section-zero/jobs/plans/jobs/ledger/x.json')
    assert parse_batch_message_ids(jobs) == {'CTX-A-B001'}, parse_batch_message_ids(jobs)
    assert parse_batch_message_ids('SKEL-B040 mentioned in prose, no batch header') == set()
    assert parse_batch_message_ids('staging batch soon: SKEL-B040 SKEL-B041') == set()
    assert parse_batch_message_ids('') == set()
    # Row 5673 planted non-batch messages: the two named Noema commits name beats +
    # a job count, no ids -> commit-level credit, no invented job ids.
    for msg in ('noema U5 12 jobs B041-B048 cumulative 72/100',          # a426f41
                'noema ultimatum U8 12 jobs cumulative 108/100 B041-B048'):  # b971208
        p = parse_nonbatch_message(msg)
        assert p['jobs_claimed'] == 12 and p['beats'] == [f'B{n:03d}' for n in range(41, 49)] and not p['job_ids'], (msg, p)
    p = parse_nonbatch_message('W/CODE 22:14 done-unreviewed CTX-ASSET-B041,CTX-ASSET-B042 appends (noema)')
    assert p['job_ids'] == {'CTX-ASSET-B041', 'CTX-ASSET-B042'} and p['kind'] == 'work', p
    p = parse_nonbatch_message('CLAIM CTX-W-B051..B059 owner:noema running (9 workers)')
    assert p['kind'] == 'claim' and len(p['job_ids']) == 9 and 'CTX-W-B059' in p['job_ids'], p
    p = parse_nonbatch_message('DONE CTX-C-B080/B081/B082 gaps[1] CLOSED + B082b/B082d BLOCKED rows0328-0339 done-unreviewed')
    assert {'CTX-C-B080', 'CTX-C-B081', 'CTX-C-B082', 'CTX-C-B082b', 'CTX-C-B082d'} <= p['job_ids'] and not p['rows'], p
    p = parse_nonbatch_message('RECIPE+TX 27 done-unreviewed rows 3062-3110,5125,5127 appends+HQ stats')
    assert len(p['rows']) == 27 and 3062 in p['rows'] and 3063 not in p['rows'] and 5127 in p['rows'], p
    assert parse_nonbatch_message('notes about CTX-W-B051 tomorrow')['job_ids'] == set()
    assert parse_nonbatch_message('GITQ-MERGE land 41 job commits on moved head 703bf2c')['jobs_claimed'] is None
    assert parse_nonbatch_message('CTX sync context/B060.md')['beats'] == []
    assert parse_nonbatch_message(jobs)['job_ids'] == set()   # batch header: row 5451 owns it
    print('jobgrowth self-test OK: staging batch ids parsed (SKEL-B040, SKEL-B041, LAYER-B042-1); '
          'sz-jobs +0/-0 line not credited; prose/bad-header credit nothing; '
          'non-batch a426f41/b971208 shape = 12 jobs claimed over B041-B048, named ids/rows credited, claims named not growth')
    return 0


def fm(path):
    t = open(path).read()
    m = re.match(r'^---\n(.*?)\n---', t, re.S)
    out, cur = {}, None
    for l in (m.group(1).splitlines() if m else []):
        if l.startswith('  ') and cur:
            k, _, v = l.strip().partition(':'); out[cur][k] = v.strip().strip('"')
        else:
            k, _, v = l.partition(':'); v = v.strip().strip('"')
            if v == '': out[k] = {}; cur = k
            else: out[k] = v; cur = None
    return out


LIST_TTL = 900      # FIX-2235: commit list fetched at most once per 15 min, whoever calls (was 10)
MAX_NEW = 60        # at most 60 per-commit detail calls per run; the rest next run
LISTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.jobgrowth_list.json')
GITQ_STATE = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/state.json')


LEDGER = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/commits.jsonl')
LOCKF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.jobgrowth.lock')


def seed_from_ledger(cache):
    """Pusher writes every commit it makes (sha, msg, files with +/-) to commits.jsonl: no GET needed."""
    n = 0
    try:
        for l in open(LEDGER):
            try: r = json.loads(l)
            except Exception: continue
            if r['sha'] not in cache:
                cache[r['sha']] = {'msg': r['msg'], 'date': r['date'], 'author': r['author'], 'files': r['files']}; n += 1
                if r.get('jobs'): cache[r['sha']]['jobs'] = r['jobs']   # FIX-2235 batch commit: per-job ledger
    except FileNotFoundError: pass
    return n


def with_ledger(shas):
    seen = set(shas); extra = []
    try:
        for l in open(LEDGER):
            try: s = json.loads(l)['sha']
            except Exception: continue
            if s not in seen: extra.append(s); seen.add(s)
    except FileNotFoundError: pass
    return extra[::-1] + list(shas)


def fetch(cache):
    """GHBUDGET-1849: machine-wide, file-locked, at most ONE GitHub refresh per LIST_TTL whoever calls.
    Inside the window every caller reads the shared cache (0 calls). Pusher commits come from its ledger."""
    import gh, time, fcntl
    lk = open(LOCKF, 'w')
    t0 = time.time()
    while True:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except BlockingIOError:
            if time.time() - t0 > 90: return [], 0          # someone else is refreshing; use cache
            time.sleep(1)
    try:
        try: cache.update(json.load(open(CACHE)))            # what other callers already fetched
        except Exception: pass
        seeded = seed_from_ledger(cache)
        try: L = json.load(open(LISTF))
        except Exception: L = {'ts': 0, 'shas': []}
        paused = False
        try: paused = json.load(open(GITQ_STATE)).get('paused_until', 0) > time.time()
        except Exception: pass
        if paused or time.time() - L['ts'] < LIST_TTL:
            if seeded: json.dump(cache, open(CACHE + '.tmp', 'w')); os.replace(CACHE + '.tmp', CACHE)
            return with_ledger(L['shas']), 0
        # FIX-2235: reader budget (ghbudget, jobgrowth 12/h), incremental list (stop at the first
        # known sha), and NO per-commit detail GETs (they were 191 of jobstats' 275 calls/h).
        # Commits not in the pusher ledger (Noema's direct route) are kept from the list data:
        # message/author/date, files unknown (never counted as zero growth).
        import ghbudget
        ghbudget.install('jobgrowth')
        known = set(L['shas']) | set(cache)
        new_shas, page, new = [], 1, 0
        while page <= 5:
            st, cs = gh.call('GET', R + f'/commits?sha={BR}&since={SINCE}&per_page=100&page={page}')
            if st != 200 or not cs: break
            hit = False
            for c in cs:
                if c['sha'] in known: hit = True; break
                new_shas.append(c['sha'])
                if c['sha'] not in cache:
                    cm = c.get('commit', {})
                    cache[c['sha']] = {'msg': cm.get('message', ''), 'date': cm.get('author', {}).get('date', ''),
                                       'author': cm.get('author', {}).get('name', ''), 'files': None}
                    new += 1
            if hit or len(cs) < 100: break
            page += 1
        if st != 200 and not new_shas:
            return with_ledger(L['shas']), 0
        shas = new_shas + [s for s in L['shas'] if s not in set(new_shas)]
        json.dump(cache, open(CACHE + '.tmp', 'w')); os.replace(CACHE + '.tmp', CACHE)
        json.dump({'ts': time.time(), 'shas': shas}, open(LISTF + '.tmp', 'w')); os.replace(LISTF + '.tmp', LISTF)
        return with_ledger(shas), new
    finally:
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()


def family_expected(jobs):
    fam = collections.defaultdict(list); allm = []
    for j in jobs:
        r = j.get('review')
        if isinstance(r, dict) and re.match(r'^[\d.]+$', r.get('minutes', '') or ''):
            m = float(r['minutes']); fam[j.get('family') or '?'].append(m); allm.append(m)
    g = statistics.median(allm) if allm else 2.0
    return {f: round(statistics.median(v), 1) for f, v in fam.items() if len(v) >= 3}, round(g, 1)


def fam_key(f):  # CTX-C-B038 family names vary; collapse to the pass letter group
    return f


def build(offline=False):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    err = None
    try:
        shas, new = ([], 0) if offline else fetch(cache)
    except Exception as e:
        shas, new, err = [], 0, str(e)
    if not shas: shas = sorted(cache, key=lambda s: cache[s]['date'], reverse=True)
    now = datetime.datetime.now(datetime.timezone.utc)
    per = collections.defaultdict(lambda: {'commits': 0, 'added': 0, 'removed': 0, 'files': set(),
                                           'beat_bytes': {}, 'first': None, 'last': None, 'authors': set(), 'steps': [], 'shas': []})
    # Row 5673: non-batch commits (Noema direct) parsed from cached messages only.
    nonbatch_by_sha = {}
    for s, c in cache.items():
        if c.get('jobs') or JOBRE.match(c.get('msg', '')) or re.search(r'^job: (\S+)', c.get('msg', ''), re.M):
            continue
        p = parse_nonbatch_message(c.get('msg', ''))
        if p['job_ids'] or p['rows'] or p['beats']:
            nonbatch_by_sha[s] = p
    unattributed = 0
    for s in shas:
        c = cache.get(s)
        if not c: continue
        jobs_in = c.get('jobs')
        if not jobs_in and c['msg'].startswith('batch '):      # FIX-2235: read the ledger file the commit names
            lm = re.search(r'^ledger: section-zero/jobs/plans/(\S+)', c['msg'], re.M)
            try: jobs_in = json.load(open(L + lm.group(1))) if lm else None
            except Exception: jobs_in = None
        if jobs_in:
            for e in jobs_in:
                p = per[e['job_id']]; p['commits'] += 1; p['authors'].add(e.get('author', c['author']))
                p['shas'].append(s[:7] + ' ' + c['date'] + ' ' + (e['job_id'] + ' ' + e.get('stage', '?') + '/' + e.get('status', '?') + ': ' + e.get('what', ''))[:80])
                for fn in e.get('files', []): p['files'].add(fn.split('/')[-1])
                p['added'] += e.get('lines_added', 0); p['removed'] += e.get('lines_removed', 0)
                for f, (b0, b1) in (e.get('beat_bytes') or {}).items():
                    cur = p['beat_bytes'].get(f)
                    p['beat_bytes'][f] = [min(b0, cur[0]) if cur else b0, max(b1, cur[1]) if cur else b1]
                t = c['date']; p['first'] = min(p['first'] or t, t); p['last'] = max(p['last'] or t, t)
                p['steps'].append(f"{e.get('stage', '?')}/{e.get('status', '?')}")
            continue
        m = JOBRE.match(c['msg']); tr = re.search(r'^job: (\S+)', c['msg'], re.M)
        jid = tr.group(1) if tr else (m.group(1) if m else None)
        if not jid:
            if s not in nonbatch_by_sha: unattributed += 1
            continue
        p = per[jid]; p['commits'] += 1; p['authors'].add(c['author']); p['shas'].append(s[:7] + ' ' + c['date'] + ' ' + c['msg'].splitlines()[0][:80])
        if c['files'] is None: p['unknown'] = True        # list-only commit (other writer): lines unknown
        for fn, a, d in (c['files'] or []):
            p['files'].add(fn.split('/')[-1]); p['added'] += a; p['removed'] += d
        for bb in re.findall(r'^beat-bytes: (\S+) (\d+)->(\d+)', c['msg'], re.M):
            f, b0, b1 = bb[0], int(bb[1]), int(bb[2])
            cur = p['beat_bytes'].get(f)
            p['beat_bytes'][f] = [min(b0, cur[0]) if cur else b0, max(b1, cur[1]) if cur else b1]
        t = c['date']; p['first'] = min(p['first'] or t, t); p['last'] = max(p['last'] or t, t)
        if m: p['steps'].append(f'{m.group(2)}/{m.group(3)}')
    jobs = {}
    for path in glob.glob(L + 'jobs/ctx/*.md'):
        j = fm(path); jobs[j.get('id') or os.path.basename(path)] = j
    fexp, gexp = family_expected(jobs.values())
    out = {}
    for jid, p in per.items():
        last = datetime.datetime.strptime(p['last'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
        j = jobs.get(jid, {})
        out[jid] = {'commits': p['commits'], 'added': p['added'], 'removed': p['removed'],
                    'files': sorted(p['files']), 'beat_bytes': p['beat_bytes'],
                    'beat_growth': sum(b1 - b0 for b0, b1 in p['beat_bytes'].values()),
                    'first': p['first'], 'last': p['last'], 'min_since_last': round((now - last).total_seconds() / 60, 1),
                    'authors': sorted(p['authors']), 'status': j.get('status'), 'family': j.get('family'), 'lines_unknown': bool(p.get('unknown')),
                    'shas': sorted(p['shas'], key=lambda x: x.split(' ')[1])}  # FIX-1906: --job prints commit shas
    # FIX-0140 (Reviews, Hadi 01:36 "identify every objectively incorrect way"): since FIX-2235 (22:35) jobs
    # land in BATCH commits whose per-job credit lives in plans/jobs/ledger/*.json (pusher + stage ledgers);
    # this function only parsed solo 'job:' commits, so every batch job read 0 growth and done_but_no_growth
    # was ~200 false flags (165 'unattributed' batch commits). Credit ledger entries; jobs still in the
    # pusher queue are 'queued' (landing owed), not 'no growth'.
    ledger_credit, queued = {}, set()
    for lf in glob.glob(L + 'jobs/ledger/*.json'):
        try:
            for e in json.load(open(lf)):
                jid = e.get('job_id')
                if not jid: continue
                c = ledger_credit.setdefault(jid, {'added': 0, 'files': 0, 'staging': False})
                c['added'] += int(e.get('lines_added') or 0) + sum(max(0, b[1] - b[0]) for b in (e.get('beat_bytes') or {}).values() if isinstance(b, list) and len(b) == 2)
                c['files'] += len(e.get('files') or [])
                if e.get('status') == 'landed-staging': c['staging'] = True
        except Exception: pass
    try:
        for ln in open(L + 'context/gitq/QUEUE.jsonl'):
            if ln.strip():
                try: queued.add(json.loads(ln).get('job_id'))
                except Exception: pass
    except Exception: pass
    flags, notdone = [], []
    nowest = datetime.datetime.now(EST).replace(tzinfo=None)
    for jid, j in jobs.items():
        st = j.get('status'); fam = j.get('family') or '?'
        exp = fexp.get(fam, gexp)
        g = out.get(jid)
        if st in ('running', 'claimed'):
            if g: age = g['min_since_last']
            else:
                try: age = round((nowest - datetime.datetime.strptime(j.get('updated', '')[:16], '%Y-%m-%d %H:%M')).total_seconds() / 60, 1)
                except Exception: age = None
            if age is None or age > exp:
                flags.append({'job': jid, 'family': fam, 'owner': j.get('owner') if isinstance(j.get('owner'), str) else '', 'status': st,
                              'min_no_commit': age, 'expected_min': exp, 'commits': g['commits'] if g else 0,
                              'action': 'kill+write cause' if (age or 99) >= 10 and not g else 'investigate/steer'})
        if st in ('done', 'done-unreviewed') and g is not None and g['added'] == 0 and not g['lines_unknown']:
            notdone.append(jid)
    # done jobs since jobcommit went live with 0 commits
    for jid, j in jobs.items():
        if j.get('status') in ('done', 'done-unreviewed') and jid not in out:
            u = j.get('updated', '')
            if u >= '2026-12-11 15:48': notdone.append(jid)
    # Row 5451: ids named in a batch commit message (staging batch on muse/sz-next, or a
    # pusher batch line with added lines) are credited even when no ledger entry / branch+
    # commit field exists for them. Messages come from the local commit cache + pusher
    # ledger seed only; no GitHub call.
    batch_credited = set()
    for c in cache.values():
        batch_credited |= parse_batch_message_ids(c.get('msg', ''))
    # Row 5673: work-kind non-batch commits credit the jobs/rows they name (known
    # ids only); beat-range commits with no named ids are listed per commit below
    # with their claimed count, so that work is counted, not read as 0-commit.
    row_to_id = {}
    for jid, j in jobs.items():
        try: row_to_id[int(j.get('row'))] = jid
        except (TypeError, ValueError): pass
    nonbatch_credited, nonbatch_commits = set(), []
    for s, p in sorted(nonbatch_by_sha.items(), key=lambda kv: cache[kv[0]].get('date', '')):
        named = sorted(i for i in p['job_ids'] if i in jobs)
        named_rows = sorted(r for r in p['rows'] if r in row_to_id)
        if p['kind'] == 'work':
            nonbatch_credited.update(named)
            nonbatch_credited.update(row_to_id[r] for r in named_rows)
        nonbatch_commits.append({'sha': s[:7], 'date': cache[s].get('date'), 'author': cache[s].get('author'),
                                 'kind': p['kind'], 'jobs_claimed': p['jobs_claimed'], 'beats': p['beats'],
                                 'job_ids': named, 'rows': named_rows})
    def _credited(jid):
        if jid in batch_credited or jid in nonbatch_credited: return True
        c = ledger_credit.get(jid)
        if c and (c['added'] > 0 or c['staging']): return True
        j = jobs.get(jid, {})   # SKEL/EXEC built directly on staging carry branch: muse/sz-next + commit: <sha>
        if str(j.get('branch', '')).strip() == 'muse/sz-next' and len(str(j.get('commit', '')).strip()) >= 7: return True
        rp = str(j.get('report') or '').strip().strip('"').split(' ')[0]   # report file that exists = real artifact
        for cand in (rp, 'plans/' + rp if rp and not rp.startswith('plans/') else ''):
            if cand.endswith('.md') and os.path.isfile(os.path.join(os.path.dirname(L.rstrip('/')), cand)): return True
        return False
    queued_owed = sorted(set(j for j in notdone if j in queued and not _credited(j)))
    notdone = [j for j in notdone if not _credited(j) and j not in queued]
    fin = sorted([(v['last'], k) for k, v in out.items() if v['status'] in ('done', 'done-unreviewed')], reverse=True)
    return {'since': SINCE, 'commits_seen': len(shas), 'new_fetched': new, 'unattributed_commits': unattributed,
            'jobs_with_commits': len(out), 'family_expected_min': fexp, 'global_expected_min': gexp,
            'running_no_commit_flags': flags, 'done_but_no_growth': sorted(set(notdone)), 'done_queued_not_pushed': queued_owed,
            'ledger_credited_jobs': len(ledger_credit), 'batch_message_credited_jobs': len(batch_credited),
            'nonbatch_credited_jobs': len(nonbatch_credited), 'nonbatch_credited_commits': nonbatch_commits,
            'nonbatch_jobs_claimed_unnamed': sum(c['jobs_claimed'] or 0 for c in nonbatch_commits
                                                 if c['kind'] == 'work' and not c['job_ids'] and not c['rows']),
            'last_finished': [dict(job=k, **out[k]) for _, k in fin[:5]], 'per_job': out, 'error': err}


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        sys.exit(self_test())
    res = build('--offline' in sys.argv)
    if '--job' in sys.argv:
        print(json.dumps(res['per_job'].get(sys.argv[sys.argv.index('--job') + 1]), indent=1)); sys.exit()
    if '--json' in sys.argv:
        print(json.dumps(res, indent=1, default=list)); sys.exit()
    print(f"commits since {res['since']}: {res['commits_seen']} ({res['unattributed_commits']} without a job id)")
    print('family expected minutes (measured medians):', res['family_expected_min'], 'global', res['global_expected_min'])
    print('LAST FINISHED (git):')
    for r in res['last_finished']:
        print(f"  {r['job']:<28} {r['commits']} commits +{r['added']} -{r['removed']} beat +{r['beat_growth']} B  {','.join(r['files'])[:60]}")
    print('RUNNING WITH NO COMMIT PAST FAMILY TIME:')
    for f in res['running_no_commit_flags']:
        print(f"  {f['job']:<28} {f['owner']} {f['status']} {f['min_no_commit']} min (expected {f['expected_min']}) -> {f['action']}")
    print(f"NON-BATCH CREDITED: {len(res['nonbatch_credited_commits'])} commits, {res['nonbatch_credited_jobs']} named jobs, "
          f"{res['nonbatch_jobs_claimed_unnamed']} jobs claimed unnamed (beat-range commits):")
    for c in res['nonbatch_credited_commits']:
        if c['beats'] and not c['job_ids'] and not c['rows']:
            print(f"  {c['sha']} {c['author']} {c['kind']}: {c['jobs_claimed']} jobs over {c['beats'][0]}-{c['beats'][-1]}")
    print('DONE BUT NO GROWTH (= not done):', res['done_but_no_growth'])
    if res['error']: print('ERROR:', res['error'])
