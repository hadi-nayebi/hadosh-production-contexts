#!/usr/bin/env python3
"""Rolling 10 for the deviation focus — D37 settled (Noema n-2217 counters accepted r-1152); wired into
sz-tldr-5min (refill check every wake) and sz-deviation-top10 (re-rank cadence band).

Hadi 2026-12-16 15:02: "When the 10 gaps are completed you always have to add 10 gaps... all the gaps
you're focusing on should always be 10 until it finishes... The five hours shouldn't be arbitrary, it
should be based on how long it takes to finish the existing gaps in the order that they matter."

State = an append-only history json list of events {t, event: open|close|refuse, cid, ...}. The focus is
derived (opened minus closed), seeded once from plan/DEVIATION_TOP10.md.

Commands
  seed [--at T]                     open every C### row of DEVIATION_TOP10.md not already open
  close <Cid> <kind> <evidence>     kind = gate|skill|type|hadi|record (n-2210; record = both-leads decision, n-2235);
                                    evidence = commit sha reachable in the mirror, or r-####/n-#### note
                                    that is a real inbox file (glossary_tools.note_exists). Else REFUSED.
  refill --by ravi|noema [--write]  fill every free slot (focus < 10) with the next-ranked open glossary
                                    gap; entries are 'proposed by <lead>' (merge rule r-1101: the other
                                    lead may contest in one exchange). Exhausted list -> fewer than 10,
                                    said honestly.
  status                            current focus with open times
  estimate                          measured close times (only real close events) -> projected time to
                                    finish the current focus in order -> proposed re-rank cadence
  selftest                          planted tests

Ranking of refills (in order): plan/deviation_queue.json if present (merged list both leads agreed,
ids in priority order); else heuristic DESCRIBED-ONLY before PARTIAL, then upstream level first
(Hadi 2026-12-16 04:08 "upstream layers first"), then id. Hadi-gated concepts (C223, C018) never enter
the worker focus: they need his decision, not a worker.

Cadence (estimate, D37 band): refill runs every sprint wake (5 min, the sz-tldr-5min schedule) so a
closed slot is never idle. Re-rank interval = measured median closure time of prior gaps, clamped to
[floor = wake interval (5 min), ceiling = measured sum of the current focus in priority order
(median x open count)]. With fewer than MIN_SAMPLES measured closures there is no measurement:
hourly fallback, labelled fallback. No other number is used.
Closure is gate-verified in files, not claimed (n-2217): gate|skill|type closures need a commit sha
reachable in the mirror; a note claiming closure refuses. Only a Hadi decision closes on a note.
"""
import json, os, re, sys, subprocess, datetime, statistics, tempfile, shutil
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
P = os.path.expanduser('~/workspace/section-zero/polish/plans')
TOP = P + '/plan/DEVIATION_TOP10.md'
GJ = P + '/plan/glossary.json'
QUEUE = P + '/plan/deviation_queue.json'
HIST = P + '/plan/drafts/deviation_history.json'  # JSON list (plan/*.json rides jobcommit rowless)
MIRROR = os.path.expanduser('~/workspace/section-zero/repo')
FOCUS = 10                      # Hadi 13:54 "We go 10 at a time"
SPRINT_MIN = 5                  # sz-tldr-5min schedule (refill check cadence)
RERANK_FLOOR_MIN = SPRINT_MIN   # D37 floor = wake interval; shorter thrashes (n-2217)
FALLBACK_MIN = 60               # hourly fallback until MIN_SAMPLES measured closures, labelled fallback
MIN_SAMPLES = 3                 # median of <3 closures is not a measurement worth a schedule
HADI_GATED = {'C223', 'C018'}   # DEVIATION_TOP10.md "Not workers' items (need Hadi)"
KINDS = {'gate', 'skill', 'type', 'hadi', 'record'}  # record: both-leads decision in a real note (n-2235, C083)
LEVEL_ORDER = ['STORY', 'FILM DATA', 'JOB', 'SYSTEM', 'TEAM', 'REPORTING']
OPEN_ST = {'DESCRIBED-ONLY': 0, 'PARTIAL': 1}
FMT = '%Y-%m-%dT%H:%M'
sys.path.insert(0, P + '/plan')


def now():
    return datetime.datetime.now(NY).strftime(FMT)


def parse(t):
    return datetime.datetime.strptime(t, FMT)


def read_hist(h=HIST):
    if not os.path.exists(h):
        return []
    return json.load(open(h))


def append(ev, h=HIST):
    os.makedirs(os.path.dirname(h), exist_ok=True)
    hist = read_hist(h) + [ev]
    with open(h + '.tmp', 'w') as f:
        json.dump(hist, f, indent=0)
    os.replace(h + '.tmp', h)


def focus(hist):
    """Ordered open items: cid -> open event."""
    cur = {}
    for e in hist:
        if e['event'] == 'open':
            cur.setdefault(e['cid'], e)
        elif e['event'] == 'close':
            cur.pop(e['cid'], None)
    return cur


def closed_ids(hist):
    return {e['cid'] for e in hist if e['event'] == 'close'}


def top10_ids(path=TOP):
    ids = []
    for line in open(path):
        m = re.match(r'^\|\s*(\d+)\s*\|\s*(.*?)\|', line)
        if not m:
            continue
        c = re.search(r'\bC\d{3}\b', m.group(2))
        ids.append(c.group(0) if c else 'ROW' + m.group(1) + ':' + m.group(2).strip()[:40])
    return ids


def commit_exists(sha, repo=MIRROR):
    if not re.match(r'^[0-9a-f]{7,40}$', sha or ''):
        return False
    r = subprocess.run(['git', '-C', repo, 'cat-file', '-e', sha + '^{commit}'], capture_output=True)
    return r.returncode == 0


def evidence_ok(ev, note_check=None, commit_check=None):
    if re.match(r'^[rn]-\d+$', ev or ''):
        if note_check is None:
            from glossary_tools import note_exists as note_check
        return note_check(ev)
    return (commit_check or commit_exists)(ev)


def close(hist, cid, kind, ev, t=None, by='ravi', note_check=None, commit_check=None, h=HIST):
    if cid not in focus(hist):
        raise SystemExit(f'refused: {cid} is not in the focus')
    if kind not in KINDS:
        raise SystemExit(f'refused: {cid} kind {kind!r} not in {sorted(KINDS)} (closure rule n-2210)')
    if kind not in ('hadi','record') and re.match(r'^[rn]-\d+$', ev or ''):
        append(dict(t=t or now(), event='refuse', cid=cid, kind=kind, evidence=ev, by=by), h)
        raise SystemExit(f'refused: {cid} closure claimed in note {ev!r} is not gate-verified in files '
                         f'— {kind} closure needs the landed commit sha (D37 n-2217)')
    if not evidence_ok(ev, note_check, commit_check):
        append(dict(t=t or now(), event='refuse', cid=cid, kind=kind, evidence=ev, by=by), h)
        raise SystemExit(f'refused: {cid} evidence {ev!r} is neither a commit in the mirror nor a real '
                         f'inbox note — a closure without landed evidence does not close')
    ev_ = dict(t=t or now(), event='close', cid=cid, kind=kind, evidence=ev, by=by)
    append(ev_, h)
    return ev_


def load_queue(path=QUEUE):
    """deviation_queue.json is {t, source, queue:[ids]}; a bare list also works.
    Bug 2026-12-16 16:15: main passed the whole dict, iteration yielded its keys,
    no id matched, refill reported 'exhausted' at focus 8/10 with 234 queued."""
    if not os.path.exists(path):
        return None
    q = json.load(open(path))
    return q.get('queue') if isinstance(q, dict) else q


def ranked_candidates(g, hist, queue=None):
    cur, done = focus(hist), closed_ids(hist)
    by_id = {c['id']: c for c in g['concepts']}
    open_c = [c for c in g['concepts'] if c['status'] in OPEN_ST and c['id'] not in cur
              and c['id'] not in done and c['id'] not in HADI_GATED]
    if queue:
        ok = {c['id'] for c in open_c}
        return [by_id[i] for i in queue if i in ok], 'agreed queue'
    lv = lambda c: LEVEL_ORDER.index(c['level']) if c.get('level') in LEVEL_ORDER else len(LEVEL_ORDER)
    return sorted(open_c, key=lambda c: (OPEN_ST[c['status']], lv(c), c['id'])), 'heuristic'


def refill(hist, g, by, t=None, write=False, queue=None, h=HIST):
    cur = focus(hist)
    free = FOCUS - len(cur)
    cands, source = ranked_candidates(g, hist, queue)
    added = []
    for c in cands[:max(free, 0)]:
        ev = dict(t=t or now(), event='open', cid=c['id'], term=c.get('term', ''),
                  status=c['status'], proposed_by=by, rank_source=source,
                  contest='other lead may contest in one exchange (r-1101)')
        added.append(ev)
        if write:
            append(ev, h)
    size = len(cur) + len(added)
    msg = f'focus {size}/{FOCUS}'
    if size < FOCUS:
        msg += f' — list exhausted: only {len(cands)} open worker gaps remained (honest, not padded)'
    return added, msg


def estimate(hist, t=None):
    opens = {}
    for e in hist:
        if e['event'] == 'open':
            opens.setdefault(e['cid'], e['t'])
    durs = []
    for e in hist:
        if e['event'] == 'close' and e['cid'] in opens:
            durs.append((e['cid'], (parse(e['t']) - parse(opens[e['cid']])).total_seconds() / 60))
    cur = focus(hist)
    out = dict(measured=[dict(cid=c, minutes=round(m, 1)) for c, m in durs], n=len(durs),
               open=len(cur))
    if len(durs) < MIN_SAMPLES:
        out.update(median_min=round(statistics.median([m for _, m in durs]), 1) if durs else None,
                   projection=None, rerank_min=FALLBACK_MIN, floor_min=RERANK_FLOOR_MIN,
                   ceiling_min=None,
                   cadence_source=f'fallback (hourly): only {len(durs)} measured closures '
                                  f'(<{MIN_SAMPLES}); band floor = wake interval {RERANK_FLOOR_MIN} min')
        return out
    t0 = parse(min(opens.values()))
    tn = parse(t or now())
    hours = max((tn - t0).total_seconds() / 3600, 1e-9)
    rate = len(durs) / hours                         # measured closures per wall hour (parallel lanes)
    proj = [dict(cid=c, eta_min=round((i + 1) / rate * 60)) for i, c in enumerate(cur)]
    finish = proj[-1]['eta_min'] if proj else 0
    med = statistics.median([m for _, m in durs])
    ceiling = round(med * max(len(cur), 1))          # measured sum of current focus, priority order
    out.update(median_min=round(med, 1),
               rate_per_h=round(rate, 2), projection=proj, finish_min=finish,
               floor_min=RERANK_FLOOR_MIN, ceiling_min=ceiling,
               rerank_min=min(max(RERANK_FLOOR_MIN, round(med)), ceiling),
               cadence_source='measured median closure, clamped to [wake-interval floor, '
                              'measured sum of current focus ceiling] (D37 band)')
    return out


def selftest():
    ok = 0
    tmp = tempfile.mkdtemp(prefix='devrefill', dir=os.path.expanduser('~/workspace/scratch'))
    try:
        h = tmp + '/h.json'
        g = dict(concepts=[dict(id=f'C{i:03d}', term=f't{i}', level='JOB',
                                status='PARTIAL' if i % 3 else 'DESCRIBED-ONLY') for i in range(1, 15)]
                 + [dict(id='C223', term='plan', level='TEAM', status='DESCRIBED-ONLY'),
                    dict(id='C200', term='done', level='JOB', status='IMPLEMENTED')])
        for i in range(1, 11):
            append(dict(t='2026-12-16T13:57', event='open', cid=f'C{i:03d}'), h)
        hist = read_hist(h)
        good_commit = lambda s: s == 'abc1234'
        no_note = lambda n: n == 'r-1'
        # 1. closed item refilled same run
        close(hist, 'C001', 'type', 'abc1234', t='2026-12-16T14:08', commit_check=good_commit,
              note_check=no_note, h=h)
        hist = read_hist(h)
        added, msg = refill(hist, g, 'ravi', t='2026-12-16T14:08', write=True, h=h)
        hist = read_hist(h)
        assert len(added) == 1 and len(focus(hist)) == 10 and added[0]['proposed_by'] == 'ravi', msg
        assert added[0]['cid'] not in {'C223', 'C200'}; ok += 1
        # 2. unevidenced closure refused, focus unchanged
        try:
            close(hist, 'C002', 'gate', 'deadbee', commit_check=good_commit, note_check=no_note, h=h)
            raise AssertionError('unevidenced close accepted')
        except SystemExit as e:
            assert 'refused' in str(e)
        try:
            close(hist, 'C002', 'gate', 'r-999', commit_check=good_commit, note_check=no_note, h=h)
            raise AssertionError('missing note accepted')
        except SystemExit:
            pass
        try:  # claimed-not-verified: a real note claiming closure, no landed commit (D37 plant)
            close(hist, 'C002', 'gate', 'r-1', commit_check=good_commit, note_check=no_note, h=h)
            raise AssertionError('claimed-not-verified close accepted')
        except SystemExit as e:
            assert 'not gate-verified' in str(e)
        try:
            close(hist, 'C002', 'vibes', 'abc1234', commit_check=good_commit, h=h)
            raise AssertionError('bad kind accepted')
        except SystemExit:
            pass
        try:  # record kind: fake note refuses, real note closes (n-2235 plant)
            close(hist, 'C002', 'record', 'r-999', commit_check=good_commit, note_check=no_note, h=h)
            raise AssertionError('record fake-note close accepted')
        except SystemExit:
            pass
        close(hist, 'C002', 'record', 'r-1', commit_check=good_commit, note_check=no_note, h=h)
        hist = read_hist(h); assert 'C002' not in focus(hist); ok += 1
        hist = read_hist(h)
        assert 'C002' not in focus(hist) and len(focus(hist)) == 9; ok += 1
        # 3. exhausted list -> fewer than 10 reported honestly; Hadi-gated never enters
        for i, c in enumerate(list(focus(hist))):
            close(hist, c, 'gate', 'abc1234', t=f'2026-12-16T15:{i:02d}', commit_check=good_commit, h=h)
            hist = read_hist(h)
        added, msg = refill(hist, g, 'noema', t='2026-12-16T15:30', write=True, h=h)
        hist = read_hist(h)
        assert len(focus(hist)) < 10 and 'exhausted' in msg and 'C223' not in focus(hist), msg; ok += 1
        # 4. estimate uses only measured closures (refusals and opens don't count)
        h2 = tmp + '/h2.json'
        for c in ('C001', 'C002', 'C003', 'C004'):
            append(dict(t='2026-12-16T14:00', event='open', cid=c), h2)
        append(dict(t='2026-12-16T14:30', event='close', cid='C001'), h2)
        append(dict(t='2026-12-16T14:31', event='refuse', cid='C002'), h2)
        e = estimate(read_hist(h2), t='2026-12-16T15:00')
        assert e['n'] == 1 and e['projection'] is None and e['rerank_min'] == FALLBACK_MIN and 'fallback' in e['cadence_source']; ok += 1
        append(dict(t='2026-12-16T14:40', event='close', cid='C002'), h2)
        append(dict(t='2026-12-16T15:00', event='close', cid='C003'), h2)
        e = estimate(read_hist(h2), t='2026-12-16T15:00')
        assert e['n'] == 3 and e['median_min'] == 40 and e['rate_per_h'] == 3.0
        assert e['projection'] == [dict(cid='C004', eta_min=20)] and e['floor_min'] == 5 and e['ceiling_min'] == 40 and e['rerank_min'] == 40; ok += 1
        # 5. agreed queue overrides heuristic order
        h3 = tmp + '/h3.json'
        append(dict(t='2026-12-16T14:00', event='open', cid='C001'), h3)
        added, _ = refill(read_hist(h3), g, 'ravi', queue=['C014', 'C223', 'C005'], h=h3)
        assert [a['cid'] for a in added] == ['C014', 'C005'] and added[0]['rank_source'] == 'agreed queue'; ok += 1
        # 6. top10 parser reads the real table ids
        ids = top10_ids()
        assert ids[0] == 'C173' and 'C092' in ids, ids; ok += 1
        # 7. queue file dict shape loads its id list, not its keys (16:15 bug plant)
        qp = tmp + '/q.json'
        json.dump(dict(t='x', source='y', queue=['C014', 'C005']), open(qp, 'w'))
        assert load_queue(qp) == ['C014', 'C005']
        json.dump(['C003'], open(qp, 'w'))
        assert load_queue(qp) == ['C003'] and load_queue(tmp + '/missing.json') is None; ok += 1
    finally:
        shutil.rmtree(tmp)
    print(f'selftest {ok}/8 OK')


def main(a):
    if not a or a[0] == 'selftest':
        return selftest()
    cmd = a[0]
    hist = read_hist()
    if cmd == 'seed':
        t = a[a.index('--at') + 1] if '--at' in a else now()
        cur = focus(hist)
        for cid in top10_ids():
            if cid not in cur and cid not in closed_ids(hist):
                append(dict(t=t, event='open', cid=cid, source='DEVIATION_TOP10.md'))
        print(f'seeded; focus {len(focus(read_hist()))}')
    elif cmd == 'close':
        print(json.dumps(close(hist, a[1], a[2], a[3])))
    elif cmd == 'refill':
        by = a[a.index('--by') + 1]
        q = load_queue()
        added, msg = refill(hist, json.load(open(GJ)), by, write='--write' in a, queue=q)
        for e in added:
            print(f"+ {e['cid']} {e['term']} [{e['status']}] proposed by {by} ({e['rank_source']})")
        print(msg)
    elif cmd == 'status':
        for cid, e in focus(hist).items():
            print(cid, 'open since', e['t'])
    elif cmd == 'estimate':
        print(json.dumps(estimate(hist), indent=1))
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
