#!/usr/bin/env python3
"""strategy.py — Ravi's DYNAMIC supervision strategy (Hadi 2026-12-13 22:26:
"your strategy cannot be fixed… adjust before a bottleneck becomes a real bottleneck…
every TLDR reason whether your supervising strategy is effective and what you change").

Reads the live row files, measures leading indicators, picks a MODE per problem with
hysteresis (so it does not flap), and writes the allocation every lane and the dispatcher obey:
  plans/hq/STRATEGY.json  (machine: lane_queue.py + dispatcher read it)
  plans/hq/STRATEGY.md    (human: modes, why, what changed vs last run)
  <goal>/hidden_files/strategy/HISTORY.jsonl (one line per run → trend + effectiveness)

Problems watched (each has thresholds UP and DOWN, and a projection one hour ahead):
  REVIEW   backlog of done-unreviewed rows, its slope/h, oldest age
  STARVE   a lane with < 2 claimable rows (main must mint for it)
  FLOOD    a lane with far more claimable than it can eat in 2 h (stop minting there)
  LOAD     load5 / CPUs (spawn cap; heavy renders serialized)
  ESC      escalation rows past deadline
Effectiveness: the previous run's decisions are judged by whether the indicator moved the
right way since; a mode held 3 runs with the indicator still worsening ESCALATES one step.

Usage: strategy.py            (measure, decide, write, print summary)
       strategy.py --dry      (print only)
       strategy.py --test     (planted cases for the mode logic)
"""
import os, sys, json, re, time, datetime
os.environ['TZ'] = 'America/New_York'; __import__('time').tzset()  # 22:35 fix: run without TZ wrote a UTC history line (finished 0/h, oldest 9.9 h) and reset stuck_runs
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
HQ = os.path.join(HERE, '..', 'hq')
HIST = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/strategy/HISTORY.jsonl')
CPUS = 1.5
LEASE = {'context': 3, 'learning': 2, 'reviews': 3, 'noema': 6, 'teamwork': 1, 'dispatcher': 8}
# allocation per review mode
REVIEW_ALLOC = {
    'NORMAL':   {'dispatcher_review_slots': 1, 'lane_min_reviews': 0, 'learning_teamwork_review_share': 0.0,
                 'mint_production': 'normal'},
    'ELEVATED': {'dispatcher_review_slots': 2, 'lane_min_reviews': 1, 'learning_teamwork_review_share': 0.5,
                 'mint_production': 'normal'},
    'SURGE':    {'dispatcher_review_slots': 3, 'lane_min_reviews': 2, 'learning_teamwork_review_share': 1.0,
                 'mint_production': 'paused except ESC/T0/F5/PDF-approval'},
}
ORDER = ['NORMAL', 'ELEVATED', 'SURGE']

# ESC-STRATEGY-AGE-0330 (row 35528, n-1203): lanes burned wakes auditing a 39-min-old
# STRATEGY. BOTH fixes, neither alone: regen on TLDR cadence AND this age gate.
STRATEGY_AGE_RULE = ("AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, "
    "do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already "
    "be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read "
    "the newest header, then act only on that. Age <=15 min: act on it as written.")
# ESC-GH-PREFETCH-0340 (row 35710, n-1207/n-1208): review wake shape
# fetch+row+verify-branch+commit+postgrep = 5 GH calls left zero stale
# reserve (STALE x2 in one hour). Batch the row fetch into GH1: the
# STRATEGY oldest10 prefetch below carries each row's fm and excludes
# frozen B041-B048, so no separate row fetch / verify-branch is needed.
GH_BUDGET_SHAPE = ("GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — "
    "(1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/"
    "target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), "
    "(2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one "
    "retry; the old 5-call shape left none.")
# ESC-STALE-ALLOC-1240 (row 50047, n-1534, recurrence x3): allocation asks
# (oldest10 / ESC-UNCLAIMED / TLDR actions) raced the rows they named —
# r-587 Unit7 already met, STRATEGY oldest 6450/6471 already flipped,
# r-582 3593. DECIDED stamp-at-generation over a tighter age gate (age
# still races): every entry carries generated_at + the row status/updated
# read at generation + flipped_since/landed_since (False at generation);
# a consumer re-checks with annotate_stale_allocations() against fresh
# rows before claiming, so staleness is visible, not discovered by acting.
STALE_ALLOC_RULE = ("STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / "
    "ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus "
    "flipped_since/landed_since and state_at_generation (row status@updated read "
    "at generation, both False then). Before claiming/acting, re-read the row: "
    "status or updated differing from state_at_generation = flipped-since (skip / "
    "re-run strategy.py); status done or effective/settled present = landed-since. "
    "annotate_stale_allocations(entries, fresh_rows) computes both.")
def _stamp_entry(entry, now):
    entry['generated_at'] = now.strftime('%Y-%m-%d %H:%M EST')
    entry['flipped_since'] = False
    entry['landed_since'] = False
    entry['state_at_generation'] = f"{entry.get('status')}@{entry.get('updated') or ''}"
    # ESC-FLIP-UPDATED-2147 (row 62927): a review claim/flip landing in the
    # generation minute leaves status+updated unchanged, so stamp the review
    # fields too; annotate compares them (same-minute blind spot).
    entry['review_state_at_generation'] = '|'.join(
        str(entry.get(k) or '') for k in
        ('reviewed_by', 'review_claimed_by', 'review_claimed_at'))
    return entry
def annotate_stale_allocations(entries, fresh_rows, exclude_flipped=False):
    """Re-check a stamped snapshot against fresh row dicts (ESC-STALE-ALLOC-1240).
    flipped_since: fresh status/updated differs from state_at_generation
    (or row missing); landed_since: fresh status done or effective/verdict/
    settled present. Returns copies; exclude_flipped drops flipped entries."""
    fresh = {str(d.get('row')): d for d in fresh_rows}
    out = []
    for e in entries or []:
        e = dict(e); d = fresh.get(str(e.get('row')))
        if d is None:
            e['flipped_since'] = True; e['landed_since'] = False
            e['current_status'] = None; e['current_updated'] = None
            e['stale_reason'] = 'row missing at re-check'
        else:
            e['current_status'] = d.get('status')
            e['current_updated'] = str(d.get('updated') or '')
            _rev_now = '|'.join(str(d.get(k) or '') for k in
                ('reviewed_by', 'review_claimed_by', 'review_claimed_at'))
            _rev_gen = e.get('review_state_at_generation')
            if _rev_gen is None:  # pre-62927 snapshot: entry fields or empty
                _rev_gen = '|'.join(str(e.get(k) or '') for k in
                    ('reviewed_by', 'review_claimed_by', 'review_claimed_at'))
            e['current_review_state'] = _rev_now
            e['flipped_since'] = (d.get('status') != e.get('status')
                or (bool(e.get('updated')) and e['current_updated'] != str(e.get('updated')))
                or _rev_now != _rev_gen)
            e['landed_since'] = (d.get('status') == 'done' or any(
                str(d.get(k) or '').strip() for k in ('effective', 'verdict', 'settled')))
            if e['flipped_since']:
                e['stale_reason'] = (f"flipped-since {e.get('generated_at')}: "
                    f"{e.get('state_at_generation')} -> {e['current_status']}@{e['current_updated']}")
        if exclude_flipped and e['flipped_since']: continue
        out.append(e)
    return out
def strategy_age_action(header_t, now):
    """header_t/now: 'YYYY-MM-DD HH:MM' strings or datetimes. >15m -> do-not-audit."""
    import datetime as _dt
    f=lambda x: x if isinstance(x,_dt.datetime) else _dt.datetime.strptime(str(x)[:16],'%Y-%m-%d %H:%M')
    age_min=(f(now)-f(header_t)).total_seconds()/60
    return ('do-not-audit-dead-list: re-run strategy.py / read newest header' if age_min>15
            else 'act-on-it'), age_min

def parse_t(s):
    s = str(s or '').strip().strip('"')
    for f in ('%Y-%m-%d %H:%M EST', '%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S'):
        try: return datetime.datetime.strptime(s[:len(datetime.datetime.now().strftime(f))] if 'EST' not in f else s, f)
        except Exception: pass
    m = re.match(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', s)
    if m:
        try: return datetime.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M')
        except Exception: return None
    return None

def review_mode(prev, B, slope, oldest_h, stuck_runs, finished_1h=0, reviewed_1h=0):
    """hysteresis + projection + escalation when holding fails.
    GATE-STRATEGY-INFLOW-0213 (row 34145): flow matters at the band edge —
    backlog>=35 with inflow (finished/h) above reviewed/h is at least
    ELEVATED, and the 1 h projection uses max(slope, finished-reviewed),
    so exactly-40 with 88 in / 53 out can no longer sit NORMAL share-0."""
    flow = finished_1h - reviewed_1h
    proj = B + max(slope, flow, 0)  # one hour ahead, flow-aware
    i = ORDER.index(prev) if prev in ORDER else 0
    # step up early (before it is a bottleneck)
    # TLDR-0742: age alone never SURGEs a tiny flat backlog (backlog 7,
    # slope 0, oldest 4.2h flipped ELEVATED→SURGE while lanes paused);
    # oldest>4 needs a real pile or worsening flow, else ELEVATED below.
    # TLDR-0812: slope/flow>0 on a tiny pile leaked the same way (backlog 8,
    # slope +2, oldest 4.7h → SURGE, lanes paused). SURGE by age needs the
    # pile itself (B>=35); a rising tiny pile is ELEVATED via oldest>2.
    if B > 90 or proj > 120 or (oldest_h > 4 and B >= 35): target = 2
    elif B > 40 or proj > 60 or oldest_h > 2 or (B >= 35 and flow > 0): target = 1  # GATE-STRATEGY-INFLOW-0213
    else: target = 0
    if target < i:  # step down only when clearly below the lower band and not rising
        # TLDR-0812: a tiny pile (B<35) cannot hold SURGE by hysteresis either.
        if i == 2 and B >= 35 and not (B < 70 and slope <= 0): target = 2
        elif i == 2: target = 1
        elif i == 1 and not (B < 30 and slope <= 0 and flow <= 0): target = 1
    # TLDR-0627: stuck escalation needs a real pile or worsening flow —
    # backlog 7, slope 0, flow 0 escalated ELEVATED→SURGE on oldest>2h alone
    # while lanes paused, ordering review slots no lane could fill.
    if target == i and stuck_runs >= 3 and i < 2 and B >= 35 and (slope > 0 or flow > 0): target = i + 1
    return ORDER[target], proj

def backlog_rows(allr):
    # ONE denominator (main 22:47): ALL done-unreviewed rows. A target_file
    # subset would fake improvement; grep overcounts (body mentions of the
    # status string). Reviewable subset is reported separately, never swapped in.
    return [d for d in allr if d.get('status') == 'done-unreviewed']

def flippable_backlog(allr):
    """ESC-QUEUE-REGEN-0240 (n-1178 curiosity adopted): frozen (B041-B048, via
    lane_queue._frozen_beat, ranges count) and already-settled (fm effective/
    verdict/settled present, or waiting_for HELD) done-unreviewed rows cannot
    be flipped by any reviewer, so they inflate the backlog denominator.
    Report flippable separately; review_mode still keys on TOTAL backlog
    (one denominator, 22:47) -- the split is reporting, never a swap-in."""
    du = backlog_rows(allr); frozen = settled = 0
    for d in du:
        r = _unflippable(d)
        if r == 'frozen': frozen += 1
        elif r == 'settled': settled += 1
    return {'backlog_flippable': len(du) - frozen - settled,
            'backlog_frozen': frozen, 'backlog_settled': settled}

def _unflippable(d):
    """'frozen' (B041-B048, lane_queue._frozen_beat, ranges count), 'settled'
    (fm effective/verdict/settled present, or waiting_for HELD), else ''.
    One rule for flippable counts AND the oldest10 prefetch list
    (ESC-GH-PREFETCH-0340: oldest10 head was frozen 13168/B045, which
    Learning prepped eff-yes n-1207 while Reviews correctly skipped n-1208)."""
    import lane_queue as lq
    if lq._frozen_beat(d) is not None: return 'frozen'
    if any(str(d.get(k) or '').strip() for k in ('effective', 'verdict', 'settled')) \
            or 'HELD' in str(d.get('waiting_for') or '').upper(): return 'settled'
    return ''

def review_eligible_by_lane(allr, lanes=None, now=None):
    """GATE-REVIEW-ALLOC-0113 (2026-12-14): backlog counts per REVIEWER lane,
    excluding rows that lane produced (lane_queue._review_skip_reason: producer
    lane/owner/claimer, no target_file, live review claim). Allocating review
    slots to a lane with 0 eligible rows silently turned SURGE/ELEVATED slots
    into overflow production (dispatcher LOG 01:03-01:13 review 0/4).
    GATE-ELIGIBLE-DENOM-1243 (row 50708): this IS the claim-review denominator
    -- same predicate, same rows, same `now` instant claim-review stamps
    against, so eligible[lane] == rows claim-review can hand that lane on
    the same tree. Never a second predicate."""
    import lane_queue as lq
    lanes = lanes or list(LEASE)
    du = backlog_rows(allr)
    return {l: sum(1 for d in du if not lq._review_skip_reason(d, l, now)) for l in lanes}

def review_alloc(mode, eligible, backlog):
    """Base mode alloc, zeroed for lanes with no eligible rows; names who must
    take producer-lane backlog instead. Returns (alloc, actions)."""
    alloc = dict(REVIEW_ALLOC[mode]); acts = []
    alloc['review_eligible'] = dict(eligible)
    takers = sorted((l for l, n in eligible.items() if n > 0), key=lambda l: -eligible[l])
    alloc['review_lanes'] = takers
    if backlog and not eligible.get('dispatcher'):
        alloc['dispatcher_review_slots'] = 0
        acts.append('REVIEW-ALLOC dispatcher eligible 0/' + str(backlog) +
                    ' (producer-lane backlog) → dispatcher review slots 0, overflow only; ' +
                    ('/'.join(l for l in ('reviews', 'context', 'learning', 'teamwork', 'noema') if l in takers) or 'NO lane') +
                    ' must take the producer-lane backlog oldest-first (claim-review)')
    if backlog and not eligible.get('learning') and not eligible.get('teamwork'):
        alloc['learning_teamwork_review_share'] = 0.0
    return alloc, acts

def oldest_done_unreviewed(allr, now, n=10):
    """ESC-STRATEGY-OLDEST-2250 (n-1127): publish oldest ids+age so lanes take
    top-down; without ids lanes flip recent GAPCLOSEs and oldest age never falls.
    Sorted oldest first by `updated`; unparseable timestamps rank last (age None).
    ESC-GH-PREFETCH-0340 (row 35710): flippable rows ONLY — frozen B041-B048
    and settled/held rows are excluded (same _unflippable rule as the
    flippable count), and each entry prefetches the row fm a review wake
    needs (beat/status/lane/producer/target_file) so GH1=STRATEGY fetch
    replaces the separate row fetch (see GH_BUDGET_SHAPE)."""
    import lane_queue as lq
    out = []
    for d in backlog_rows(allr):
        if _unflippable(d): continue
        t = parse_t(d.get('updated'))
        out.append(_stamp_entry({'row': d.get('row'), 'id': d.get('id'), 'lane': d.get('lane'),
                    'beat': d.get('beat'), 'status': d.get('status'),
                    'family': d.get('family'), 'owner': d.get('owner'),
                    'claimed_by': d.get('claimed_by'),
                    'reviewed_by': d.get('reviewed_by'),
                    'review_claimed_by': d.get('review_claimed_by'),
                    'review_claimed_at': d.get('review_claimed_at'),
                    'producer': sorted(x for x in lq._producer_lane(d) if x),
                    'target_file': d.get('target_file'),
                    'updated': str(d.get('updated') or ''),
                    'age_h': round((now - t).total_seconds() / 3600, 1) if t else None,
                    '_t': t}, now))  # ESC-STALE-ALLOC-1240 stamp
    out.sort(key=lambda x: (x['_t'] is None, x['_t'] or now))
    for x in out[:n]: x.pop('_t', None)
    return out[:n]

def deadline_of(d):
    """ESC-CLAIM-BEFORE-DL-0235 (row 34392): the LATEST of fm deadline: and
    every 'dl YYYY-MM-DD HH:MM' in waiting_for. A re-own written only in
    body/waiting_for never moved fm deadline:, so preferring fm left the
    machine deadline stale-past (10398/10512/10618: fm 19:30/19:45/20:00,
    re-owned dl01:13/01:30/01:55) and esc_overdue/esc_unclaimed misreported.
    Re-own wins, whichever field carries the later time."""
    cand = [parse_t(d.get('deadline'))] + [parse_t(x) for x in
            re.findall(r'dl (\d{4}-\d\d-\d\d \d\d:\d\d)', str(d.get('waiting_for') or ''))]
    cand = [c for c in cand if c]
    return max(cand) if cand else None

def _frozen_proof(d):
    """GATE-ESC-FROZEN-PROOF-1213 (row 49760): a frozen/not-released row whose
    deadline is a main proof/release decision, not a claim. Row 2400 (B041
    frozen, do-not-claim) was listed ESC-UNCLAIMED at 10:05/11:01/12:15 with
    the action 'claim or re-lane' — the opposite of its waiting_for."""
    w = str(d.get('waiting_for') or '').lower()
    return 'frozen' in w and any(s in w for s in ('do not claim', 'not released', 'release only'))

def _deadline_rows(allr, now, window_min, frozen):
    out = []
    for d in allr:
        if d.get('status') != 'pending' or str(d.get('claimed_by') or '').strip(): continue
        if _frozen_proof(d) != frozen: continue
        dl = deadline_of(d)
        if dl and (dl - now).total_seconds() <= window_min * 60:
            out.append(_stamp_entry({'row': d.get('row'), 'id': d.get('id'), 'lane': d.get('lane'), 'dl': dl.strftime('%H:%M'),
                        'status': d.get('status'), 'updated': str(d.get('updated') or ''),
                        'claimed_by': d.get('claimed_by'),
                        'mins': round((dl - now).total_seconds() / 60)}, now))  # ESC-STALE-ALLOC-1240
    return sorted(out, key=lambda x: x['mins'])

def unclaimed_deadlines(allr, now, window_min=30):
    """M-04 (RAVI_MISTAKES): a deadline row due within 30 min (or past) that nobody claimed.
    Tonight: 23:00 live push promised on row 30552, pending + unclaimed at 22:40.
    Deadline = deadline_of (latest of fm deadline: vs waiting_for dl).
    Frozen proof rows are excluded here and reported by frozen_deadlines()."""
    return _deadline_rows(allr, now, window_min, frozen=False)

def frozen_deadlines(allr, now, window_min=30):
    """Frozen/not-released rows due <=30 min: main owes proof/release decision
    by dl; nobody claims the row itself (GATE-ESC-FROZEN-PROOF-1213)."""
    return _deadline_rows(allr, now, window_min, frozen=True)

def review_eligible(allr, now=None):
    # GATE-REVIEW-ALLOC-0113 row33618 (L-710) + GATE-ELIGIBLE-DENOM-1243
    # row50708: ONE denominator. The old import-failure fallback predicate
    # omitted frozen-beat / live-claim / learning-own-id skips, so it could
    # disagree with claim-review on the same tree; a failed import must
    # surface, never silently publish a different eligible count.
    return review_eligible_by_lane(allr, now=now)

def bottlenecks_summary(res=None):
    """BOTTLENECK-LIST-1309 (Hadi 2026-12-14 13:09/13:13/13:16): the TLDR investigates bottlenecks every run.
    Compact view of bottleneck_audit.audit() for STRATEGY.json/NUMBERS.json + action lines."""
    try:
        if res is None:
            import bottleneck_audit as ba
            res = ba.audit()
        bl = res.get('blockers', [])
        def brief(b): return {'blocker': b['blocker'], 'class': b['class'], 'fanout': b['fanout'], 'transitive': b.get('transitive'),
                              'owner': b.get('owner'), 'age_h': b.get('age_h'), 'rows': b['rows'][:12]}
        dep = res.get('dep_faults', [])
        return {'generated_at': res.get('generated_at'), 'held_rows': res.get('held_rows'), 'blockers': len(bl), 'faults': res.get('faults'),
                'fake_gates': [brief(b) for b in bl if b.get('fault') == 'FAKE-GATE'],
                'unclassified': [brief(b) for b in bl if b.get('fault') == 'UNCLASSIFIED'],
                'stale_holds': [brief(b) for b in bl if b.get('fault') == 'STALE-HOLD'],
                'order_only': [x['row'] for x in dep if x['fault'] == 'ORDER-ONLY'][:20],
                'atomic_dep': [x['row'] for x in dep if x['fault'] == 'ATOMIC-DEP'][:20],
                'source_gates': [brief(b) for b in sorted((b for b in bl if b['class'] == 'SOURCE'), key=lambda b: -b['transitive'])][:3],
                'structural_over_2h': [brief(b) for b in bl if b['class'] == 'STRUCTURAL' and (b.get('age_h') or 0) > 2],
                'tool': 'python3 plans/context/bottleneck_audit.py (exit 1 = fault; --release applies)', 'registry': 'plans/hq/BOTTLENECKS.md'}
    except Exception as e:
        return {'error': f'{type(e).__name__}: {e}'}


def bottleneck_actions(bn):
    acts = []
    if not bn:
        return acts
    if bn.get('error'):
        return [f"BOTTLENECK-AUDIT-ERROR {bn['error']} → fix plans/context/bottleneck_audit.py this run"]
    for b in bn.get('fake_gates', []):
        acts.append(f"FAKE-GATE {b['blocker']} holds {b['fanout']} rows → release (python3 plans/context/bottleneck_audit.py --release; ATOMIC never holds, gets its own parallel fix row) rows {' '.join(b['rows'])}")
    for b in bn.get('unclassified', []):
        acts.append(f"UNCLASSIFIED-GATE {b['blocker']} {b['fanout']} rows → classify in BOTTLENECKS.md (rows {' '.join(b['rows'])})")
    for b in bn.get('stale_holds', []):
        acts.append(f"STALE-HOLD {b['blocker']} gate done, {b['fanout']} rows still held → release (rows {' '.join(b['rows'])})")
    if bn.get('order_only'):
        acts.append(f"ORDER-ONLY {len(bn['order_only'])} held rows name no consumed input (depends_on) → release or name it (Hadi 13:16): {' '.join(bn['order_only'])}")
    if bn.get('atomic_dep'):
        acts.append(f"ATOMIC-DEP {len(bn['atomic_dep'])} rows depend only on an ATOMIC item → release: {' '.join(bn['atomic_dep'])}")
    for b in bn.get('source_gates', []):
        acts.append(f"SOURCE-GATE {b['blocker']} fan-out {b['fanout']} owner {b['owner']} age {b['age_h']}h → push to Hadi (80%/99%)")
    for b in bn.get('structural_over_2h', []):
        acts.append(f"STRUCTURAL-OLD {b['blocker']} fan-out {b['fanout']} age {b['age_h']}h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open")
    return acts


def measure():
    import lane_queue as lq
    now = datetime.datetime.now()
    allr = list(lq.rows())
    du = backlog_rows(allr)
    ages = [(now - t).total_seconds() / 3600 for t in (parse_t(d.get('updated')) for d in du) if t]
    hour = now - datetime.timedelta(hours=1)
    fin = sum(1 for d in allr if d.get('status') in ('done', 'done-unreviewed') and (parse_t(d.get('updated')) or now - datetime.timedelta(days=9)) > hour)
    rev = sum(1 for d in allr if d.get('status') == 'done' and (parse_t(d.get('updated')) or now - datetime.timedelta(days=9)) > hour)
    claim = {l: len(lq.claimable(l)) for l in LEASE}
    esc_over = 0
    for d in allr:
        if str(d.get('id', '')).upper().startswith('ESC-') and d.get('status') in ('pending', 'claimed', 'running'):
            dl = deadline_of(d)  # ESC-CLAIM-BEFORE-DL-0235: re-own (latest) wins, not first dl
            if dl and dl < now: esc_over += 1
    esc_unclaimed = unclaimed_deadlines(allr, now); esc_frozen = frozen_deadlines(allr, now)
    try: load5 = float(open('/proc/loadavg').read().split()[1])
    except Exception: load5 = 0.0
    return {'t': now.strftime('%Y-%m-%d %H:%M'), 'generated_at': now.strftime('%Y-%m-%d %H:%M EST'), 'backlog': len(du), 'backlog_with_target': sum(1 for d in du if d.get('target_file')), 'oldest_h': round(max(ages) if ages else 0, 1),
            'finished_1h': fin, 'reviewed_1h': rev, 'claimable': claim, 'esc_overdue': esc_over, 'esc_unclaimed': esc_unclaimed, 'esc_frozen_proof': esc_frozen, 'oldest10': oldest_done_unreviewed(allr, now),
            'review_eligible': review_eligible_by_lane(allr, now=now), **flippable_backlog(allr), 'load_ratio': round(load5 / CPUS, 2),
            'bottlenecks': bottlenecks_summary()}

def decide(m, hist):
    prev = hist[-1] if hist else {}
    prev_mode = prev.get('review_mode', 'NORMAL')
    # slope from the snapshot ~1 h back (or the oldest available)
    past = [h for h in hist if h.get('t') and parse_t(h['t']) and (parse_t(m['t']) - parse_t(h['t'])).total_seconds() >= 1800]
    slope = 0.0
    if past:
        h = past[-1]; dt = (parse_t(m['t']) - parse_t(h['t'])).total_seconds() / 3600
        slope = round((m['backlog'] - h.get('backlog', m['backlog'])) / max(dt, 0.25), 1)
    if not past:  # no hour of history yet → use the flow: finishes in minus reviews out
        slope = float(m['finished_1h'] - m['reviewed_1h'])
    stuck = prev.get('stuck_runs', 0) + 1 if (prev and m['backlog'] >= prev.get('backlog', 0) and prev_mode != 'NORMAL') else 0
    mode, proj = review_mode(prev_mode, m['backlog'], slope, m['oldest_h'], stuck, m.get('finished_1h',0), m.get('reviewed_1h',0))
    acts = []
    # TLDR-0357: while FOCUS.md carries LANES PAUSED (Hadi 2026-12-14 23:44),
    # paused lanes get no STARVE mint ask — minting into a paused lane is waste.
    try:
        _paused = 'LANES PAUSED' in open(os.path.join(HQ, 'FOCUS.md')).read()
    except OSError:
        _paused = False
    _paused_lanes = {'context', 'learning', 'teamwork', 'reviews', 'dispatcher'} if _paused else set()
    starve = [l for l, n in m['claimable'].items() if l != 'reviews' and l not in _paused_lanes and n < 2]
    flood = [l for l, n in m['claimable'].items() if n > LEASE[l] * 4 * 2]
    for l in starve: acts.append(f'STARVE {l}: claimable {m["claimable"][l]} → main mints ≥{LEASE[l]*2} atomic rows for {l} this run, or points {l} at reviews')
    for l in flood: acts.append(f'FLOOD {l}: claimable {m["claimable"][l]} > 2 h of work → no new {l} rows; dispatcher overflow takes oldest')
    if m['load_ratio'] > 3: acts.append(f'LOAD {m["load_ratio"]}× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds')
    elif m['load_ratio'] < 1.5: acts.append(f'LOAD {m["load_ratio"]}× CPUs → headroom: scale.py may add workers')
    eu = m.get('esc_unclaimed') or []
    if eu: acts.append(f'ESC-UNCLAIMED {len(eu)} deadline rows due ≤30 min with no claim: ' + ', '.join(f"{x['row']}({x['lane']} dl{x['dl']})" for x in eu[:10]) + ' → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)')
    ef = m.get('esc_frozen_proof') or []
    if ef: acts.append(f'ESC-FROZEN-PROOF {len(ef)} frozen/not-released rows due ≤30 min: ' + ', '.join(f"{x['row']}({x['lane']} dl{x['dl']})" for x in ef[:10]) + ' → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213)')
    if m['esc_overdue']: acts.append(f'ESC {m["esc_overdue"]} escalation rows past deadline → dispatcher takes them first; main checks why same run')
    # GATE-ELIGIBLE-DENOM-1243 row50708: keep review_alloc's alloc -- the old
    # `alloc = dict(REVIEW_ALLOC[mode])` overwrite discarded review_lanes
    # (printed 'review lanes None' beside eligible>0) and the learning/
    # teamwork share zeroing, so the published allocation contradicted the
    # eligible denominator it was derived from.
    alloc, alloc_acts = review_alloc(mode, m.get('review_eligible') or {}, m['backlog']); acts += alloc_acts
    elig = m.get('review_eligible') or {}
    if elig:
        alloc['review_eligible'] = elig
        want = REVIEW_ALLOC[mode]['dispatcher_review_slots']
        alloc['dispatcher_review_slots'] = min(want, elig.get('dispatcher', 0))
        if 0 < elig.get('dispatcher', 0) < want:
            takers = [l for l in ('reviews', 'context', 'learning', 'teamwork', 'noema') if elig.get(l, 0) > 0]
            acts.append(f"REVIEW-ALLOC dispatcher eligible {elig.get('dispatcher',0)} < slots {want} (producer-lane backlog, L-710) → dispatcher review alloc {alloc['dispatcher_review_slots']}; {'/'.join(takers) or 'no lane'} must take producer-lane backlog (eligible " + ', '.join(f"{l}:{elig.get(l,0)}" for l in LEASE) + '); dispatcher slots fill production, named not silent')
    effective = None
    if prev:
        if prev_mode == 'NORMAL': effective = m['backlog'] <= max(40, prev.get('backlog', 0))
        else: effective = m['backlog'] < prev.get('backlog', 0)
    changed = [f'initial strategy: review {mode}'] if not prev else [f'review mode {prev_mode} → {mode}'] if mode != prev_mode else []
    acts += bottleneck_actions(m.get('bottlenecks'))
    # ESC-STALE-ALLOC-1240: TLDR allocation asks carry the same stamp as
    # oldest10/ESC entries (generated_at + flipped/landed-since at generation).
    gen = m.get('generated_at') or ((m.get('t') + ' EST') if m.get('t') else '')
    asks = [{'ask': a, 'generated_at': gen, 'flipped_since': False, 'landed_since': False,
             'state_at_generation': f"backlog={m.get('backlog')} esc_unclaimed={[x.get('row') for x in (m.get('esc_unclaimed') or [])]} oldest10={[x.get('row') for x in (m.get('oldest10') or [])]}"}
            for a in acts]
    return {**m, 'generated_at': gen, 'review_mode': mode, 'slope_per_h': slope, 'projected_1h': proj, 'stuck_runs': stuck if mode == prev_mode else 0,
            'alloc': alloc, 'actions': acts, 'allocation_asks': asks, 'prev_effective': effective, 'changed': changed}

def recs(hours=1.0):
    # side-chat strategy recommendations (Hadi 22:30): HQ.json kind 'strategy-rec' from Dashboard/Reviews/Teamwork
    import datetime as dt
    try: msgs = json.load(open(os.path.join(HQ, 'HQ.json')))['messages']
    except Exception: return []
    # HQ 'at' stamps are America/New_York; the VM clock is UTC (fix 22:34: naive now() hid every rec)
    from zoneinfo import ZoneInfo
    now = dt.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None); out = []
    for x in msgs[-400:]:
        if x.get('kind') != 'strategy-rec': continue
        try: t = dt.datetime.strptime(str(x.get('at', ''))[:16], '%Y-%m-%d %H:%M')
        except Exception: continue
        if (now - t).total_seconds() <= hours * 3600:
            b = x.get('body'); b = b.get('summary', b) if isinstance(b, dict) else b
            out.append(f"{x.get('from','?')} @{str(x.get('at'))[11:16]}: {str(b)[:240]}")
    return out

def write(s):
    s['age_rule']=STRATEGY_AGE_RULE
    s['gh_budget_shape']=GH_BUDGET_SHAPE
    s['stale_alloc_rule']=STALE_ALLOC_RULE
    json.dump(s, open(os.path.join(HQ, 'STRATEGY.json'), 'w'), indent=1)
    a = s['alloc']
    md = [f"# STRATEGY — {s['t']} (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)", '', '> '+STRATEGY_AGE_RULE, '', '> '+GH_BUDGET_SHAPE, '', '> '+STALE_ALLOC_RULE, '',
          f"**Review mode: {s['review_mode']}** — flow in {s['finished_1h']}/h vs reviewed {s['reviewed_1h']}/h · backlog {s['backlog']} (ALL done-unreviewed rows, one denominator; {s.get('backlog_with_target', '?')} of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope {s['slope_per_h']:+}/h, projected 1 h {s['projected_1h']}, oldest {s['oldest_h']} h",
          f"- flippable backlog {s.get('backlog_flippable', '?')} of {s['backlog']} total (frozen B041-B048 {s.get('backlog_frozen', '?')} + settled/held {s.get('backlog_settled', '?')} cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)",
          f"- dispatcher: {a['dispatcher_review_slots']} of 4 slots on oldest reviews",
          f"- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {a.get('review_eligible', {})} → review lanes {a.get('review_lanes', [])}",
          f"- review-eligible per lane (producer excluded, L-710): " + ', '.join(f"{l}:{n}" for l, n in (a.get('review_eligible') or {}).items()),
          f"- every lane: ≥{a['lane_min_reviews']} oldest reviews per run (rows it did not produce)",
          f"- learning + teamwork: {int(a['learning_teamwork_review_share']*100)}% of their lease on reviews",
          f"- production minting: {a['mint_production']}",
          f"- previous decision effective: {s['prev_effective']}" + (f" · held {s['stuck_runs']} runs without improving" if s['stuck_runs'] else ''),
          '', f"## Other problems → actions (allocation asks generated_at {s.get('generated_at')}, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)"] + [f"- {x} [generated_at {s.get('generated_at')} flipped_since=False landed_since=False]" for x in (s['actions'] or ['none'])] + \
         ['', '## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)'] + \
         ([f"- row {x.get('row')} {x.get('id')} beat {x.get('beat')} status {x.get('status')} lane {x.get('lane')} producer {','.join(x.get('producer') or [])} target {x.get('target_file')} age {x.get('age_h')}h updated {x.get('updated')} generated_at {x.get('generated_at')} flipped_since={x.get('flipped_since')} landed_since={x.get('landed_since')} state_at_generation {x.get('state_at_generation')}" for x in (s.get('oldest10') or [])] or ['- none']) + \
         ['', '## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)'] + \
         [f"- held {(s.get('bottlenecks') or {}).get('held_rows')} · blockers {(s.get('bottlenecks') or {}).get('blockers')} · faults {(s.get('bottlenecks') or {}).get('faults')}"] + \
         [f"- SOURCE {b['blocker']} fan-out {b['fanout']} owner {b['owner']} age {b['age_h']}h" for b in (s.get('bottlenecks') or {}).get('source_gates', [])] + \
         ['', '## Changed this run'] + [f'- {x}' for x in (s['changed'] or [f"mode {s['review_mode']} kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why"])] + \
         ['', '## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason'] + [f'- {x}' for x in (s.get('recs') or ['none received — a lane missing its rec is a fault the TLDR names'])] + \
         ['', 'Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.']
    open(os.path.join(HQ, 'STRATEGY.md'), 'w').write('\n'.join(md) + '\n')
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, 'a') as f: f.write(json.dumps({k: s[k] for k in ('t', 'backlog', 'oldest_h', 'finished_1h', 'reviewed_1h', 'review_mode', 'slope_per_h', 'stuck_runs', 'load_ratio', 'esc_overdue', 'prev_effective')}) + '\n')

def write_numbers(s):
    """M-02: ONE numbers source. Every report (TLDR, Dashboard, trend chart, main replies)
    quotes these values; numbers_gate.py refuses a report that differs or is >20 min old."""
    try:
        import pdfscore
        pdf = {f"U{r['unit']:02d}": {k: r[k] for k in ('ver', 'raw', 'score', 'label', 'fresh')} for r in pdfscore.all_units()}
    except Exception as e:
        pdf = {'error': str(e)}
    n = {'t': s['t'], 'generated_at': s.get('generated_at'), 'stale_alloc_rule': STALE_ALLOC_RULE,
         'allocation_asks': s.get('allocation_asks', []),
         'tz': 'America/New_York', 'source': 'strategy.py measure() + pdfscore.py',
         'backlog': s['backlog'], 'backlog_flippable': s.get('backlog_flippable'), 'backlog_frozen': s.get('backlog_frozen'), 'backlog_settled': s.get('backlog_settled'), 'backlog_rule': 'ALL rows status done-unreviewed (front matter)',
         'oldest_h': s['oldest_h'], 'finished_1h': s['finished_1h'], 'reviewed_1h': s['reviewed_1h'],
         'slope_per_h': s['slope_per_h'], 'review_mode': s['review_mode'], 'claimable': s['claimable'],
         'review_eligible': s.get('review_eligible', {}), 'esc_overdue': s['esc_overdue'], 'esc_unclaimed': s.get('esc_unclaimed', []), 'esc_frozen_proof': s.get('esc_frozen_proof', []), 'oldest10': s.get('oldest10', []), 'load_ratio': s['load_ratio'], 'pdf': pdf,
         'bottlenecks': s.get('bottlenecks', {})}
    json.dump(n, open(os.path.join(HQ, 'NUMBERS.json'), 'w'), indent=1, ensure_ascii=False)

def history():
    try: return [json.loads(l) for l in open(HIST) if l.strip()]
    except Exception: return []

def test():
    ok = True
    ok &= review_mode('NORMAL', 30, 0, 1, 0)[0] == 'NORMAL'
    ok &= review_mode('NORMAL', 35, 40, 1, 0)[0] == 'ELEVATED'        # projected crossing → early step up
    ok &= review_mode('ELEVATED', 35, 5, 1, 0)[0] == 'ELEVATED'       # hysteresis: not below 30
    ok &= review_mode('ELEVATED', 25, -10, 1, 0)[0] == 'NORMAL'
    ok &= review_mode('ELEVATED', 50, 5, 1, 3)[0] == 'SURGE'          # held 3 runs, worsening → escalate
    ok &= review_mode('ELEVATED', 7, 0, 2.9, 3, finished_1h=4, reviewed_1h=4)[0] == 'ELEVATED'  # TLDR-0627 planted: tiny flat backlog never SURGEs on age alone
    ok &= review_mode('ELEVATED', 7, 0, 4.2, 0, finished_1h=1, reviewed_1h=1)[0] == 'ELEVATED'  # TLDR-0742 planted: oldest>4 alone, tiny flat backlog, stays ELEVATED
    ok &= review_mode('ELEVATED', 40, 0, 4.2, 0)[0] == 'SURGE'        # oldest>4 with a real pile still SURGEs
    ok &= review_mode('ELEVATED', 8, 2, 4.7, 3, finished_1h=1, reviewed_1h=0)[0] == 'ELEVATED'  # TLDR-0812 planted: tiny rising pile + stuck never SURGEs
    ok &= review_mode('SURGE', 8, 2, 4.7, 0, finished_1h=1, reviewed_1h=0)[0] == 'ELEVATED'     # TLDR-0812 planted: tiny pile cannot hold SURGE by hysteresis
    ok &= review_mode('NORMAL', 160, 30, 3, 0)[0] == 'SURGE'
    ok &= review_mode('SURGE', 80, -20, 1, 0)[0] == 'SURGE'           # not below 70 yet
    ok &= review_mode('SURGE', 60, -20, 1, 0)[0] == 'ELEVATED'
    # GATE-STRATEGY-INFLOW-0213 planted bad/good (row 34145)
    bad = review_mode('NORMAL', 40, -2.2, 1, 0, finished_1h=88, reviewed_1h=53)
    good = review_mode('NORMAL', 25, -2.2, 1, 0, finished_1h=47, reviewed_1h=53)
    edge = review_mode('NORMAL', 35, 0, 1, 0, finished_1h=112, reviewed_1h=70)
    print('GATE-STRATEGY-INFLOW-0213 bad40/88/53', bad, 'good25/47/53', good, 'edge35/112/70', edge)
    ok &= bad[0] == 'ELEVATED' and bad[1] == 75 and good[0] == 'NORMAL' and edge[0] == 'ELEVATED'
    planted = [{'status': 'done-unreviewed', 'target_file': 'x.md'}, {'status': 'done-unreviewed'},
               {'status': 'done-unreviewed', 'target_file': ''}, {'status': 'done', 'target_file': 'y.md'}]
    ok &= len(backlog_rows(planted)) == 3   # no-target rows still count (22:47 denominator fix)
    now = datetime.datetime(2026, 12, 13, 22, 40)
    rows = [{'row': 1, 'status': 'pending', 'waiting_for': 'row 1 owner dispatcher dl 2026-12-13 22:50 EST'},   # BAD: unclaimed, due in 10
            {'row': 2, 'status': 'pending', 'claimed_by': 'dispatcher', 'deadline': '2026-12-13 22:50 EST'},  # claimed → ok
            {'row': 3, 'status': 'pending', 'deadline': '2026-12-13 23:40 EST'},                               # 60 min away → ok
            {'row': 4, 'status': 'pending', 'deadline': '2026-12-13 22:30 EST'}]                               # BAD: past, unclaimed
    ok &= [x['row'] for x in unclaimed_deadlines(rows, now)] == [4, 1]
    # ESC-CLAIM-BEFORE-DL-0235 planted stale-fm re-own: latest of fm vs waiting_for dl wins
    reown = [{'row': 5, 'status': 'pending', 'deadline': '2026-12-13 19:30 EST',
              'waiting_for': 'row 5 owner dispatcher dl 2026-12-13 23:20 EST: re-owned'},   # 40m out -> not due (fm-only read said past)
             {'row': 6, 'status': 'pending', 'deadline': '2026-12-13 19:45 EST',
              'waiting_for': 'row 6 owner dispatcher dl 2026-12-13 22:50 EST: re-owned'},   # due in 10, dl reported 22:50 not 19:45
             {'row': 7, 'status': 'pending', 'deadline': '2026-12-13 23:00 EST',
              'waiting_for': 'row 7 owner main dl 2026-12-13 22:50 EST: fm re-own later'}]  # fm later wins -> dl 23:00
    ru = unclaimed_deadlines(reown, now)
    ok_reown = ([x['row'] for x in ru] == [6, 7] and ru[0]['dl'] == '22:50' and ru[0]['mins'] == 10
                and ru[1]['dl'] == '23:00')
    print('REOWN-DEADLINE', 'PASS' if ok_reown else 'FAIL', ru)
    ok &= ok_reown
    # GATE-ESC-FROZEN-PROOF-1213 planted: frozen do-not-claim row (2400 class)
    # absent from ESC-UNCLAIMED, present in frozen list; plain ear row stays.
    froz = [{'row': 2400, 'status': 'pending', 'lane': 'context', 'deadline': '2026-12-13 22:50 EST',
             'waiting_for': 'row 2400 owner main dl 2026-12-13 22:50 EST: B041 frozen (not released); generator must stop listing it; release only if main names it'},
            {'row': 45051, 'status': 'pending', 'lane': 'main', 'deadline': '2026-12-13 22:50 EST',
             'waiting_for': 'row 45051 owner main dl 2026-12-13 22:50 EST: human ear verdict owed'}]
    ok_froz = ([x['row'] for x in unclaimed_deadlines(froz, now)] == [45051]
               and [x['row'] for x in frozen_deadlines(froz, now)] == [2400])
    print('ESC-FROZEN-PROOF-1213', 'PASS' if ok_froz else 'FAIL',
          unclaimed_deadlines(froz, now), frozen_deadlines(froz, now)); ok &= ok_froz
    planted_old = [{'row': i, 'id': f'R{i}', 'status': 'done-unreviewed',
                    'updated': f'2026-12-13 {10 + i:02d}:00 EST'} for i in range(12)] + \
                  [{'row': 99, 'id': 'DONE', 'status': 'done', 'updated': '2026-12-13 01:00 EST'},
                   {'row': 98, 'id': 'PEND', 'status': 'pending', 'updated': '2026-12-13 02:00 EST'}]
    o10 = oldest_done_unreviewed(planted_old, datetime.datetime(2026, 12, 13, 23, 0))
    ok &= [x['row'] for x in o10] == list(range(10)) and o10[0]['age_h'] == 13.0 and o10[-1]['age_h'] == 4.0
    # GATE-REVIEW-ALLOC-0113 planted: backlog all producer=dispatcher
    prod = [{'status': 'done-unreviewed', 'lane': 'dispatcher', 'owner': 'ravi',
             'claimed_by': 'dispatcher', 'target_file': 'x.md'} for _ in range(5)]
    elig = review_eligible_by_lane(prod)
    a0, acts0 = review_alloc('ELEVATED', elig, 5)
    ok &= elig['dispatcher'] == 0 and elig['reviews'] == 5 and elig['context'] == 5
    ok &= a0['dispatcher_review_slots'] == 0 and any('reviews' in x and 'context' in x for x in acts0)
    elig2 = review_eligible_by_lane(prod + [{'status': 'done-unreviewed', 'lane': 'context',
             'owner': 'ravi', 'target_file': 'y.md'}])
    a1, _ = review_alloc('ELEVATED', elig2, 6)
    ok &= elig2['dispatcher'] == 1 and a1['dispatcher_review_slots'] == 2  # eligible -> alloc > 0
    # GATE-REVIEW-ELIGIBLE-0913 (row 47832): eligible == claim-review denominator,
    # planted both ways -- producer=reviews row excluded for reviews, counted for
    # learning; producer-excluded row gives reviews>=1; mixed set (live claim,
    # frozen, no target) eligible per lane equals sum of lane_queue skip rule,
    # and never all-zero while claim-review can hand a row.
    import lane_queue as _lq2
    _now2 = _lq2._now_est()
    _mix = [
        {'status': 'done-unreviewed', 'lane': 'reviews', 'owner': 'noema', 'claimed_by': 'reviews', 'target_file': 'a.md', 'beat': 'B060'},
        {'status': 'done-unreviewed', 'lane': 'dispatcher', 'owner': 'ravi', 'claimed_by': 'dispatcher', 'target_file': 'b.md', 'beat': 'B061'},
        {'status': 'done-unreviewed', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context', 'target_file': 'c.md', 'beat': 'B062',
         'review_claimed_by': 'learning', 'review_claimed_at': _now2.strftime('%Y-%m-%d %H:%M') + ' EST'},
        {'status': 'done-unreviewed', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context', 'target_file': 'd.md', 'beat': 'B042'},
        {'status': 'done-unreviewed', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context', 'beat': 'B063'},
    ]
    _elig = review_eligible_by_lane(_mix)
    _denom = {l: sum(1 for d in _mix if not _lq2._review_skip_reason(d, l, _now2)) for l in LEASE}
    ok_elig = (_elig == _denom and _elig['reviews'] == 1 and _elig['learning'] == 2
               and review_eligible_by_lane(_mix[:1])['reviews'] == 0
               and review_eligible_by_lane(_mix[1:2])['reviews'] == 1
               and any(_elig.values()))
    print('REVIEW-ELIGIBLE-0913', 'PASS' if ok_elig else 'FAIL', _elig, _denom); ok &= ok_elig
    # row33618 planted: all backlog producer=dispatcher -> dispatcher alloc 0 + action names takers
    prod = [{'status': 'done-unreviewed', 'lane': 'dispatcher', 'owner': 'ravi', 'claimed_by': 'dispatcher', 'target_file': 'x.md'} for _ in range(5)]
    e = review_eligible(prod); ok &= e['dispatcher'] == 0 and e['reviews'] == 5 and e['context'] == 5
    base = {'t': '2026-12-14 01:00', 'backlog': 5, 'oldest_h': 1.0, 'finished_1h': 10, 'reviewed_1h': 0,
            'claimable': {l: 5 for l in LEASE}, 'esc_overdue': 0, 'esc_unclaimed': [], 'load_ratio': 1.0, 'review_eligible': e}
    d1 = decide(dict(base), []); ok &= d1['alloc']['dispatcher_review_slots'] == 0 and any('REVIEW-ALLOC' in x and 'reviews/context' in x for x in d1['actions'])
    e2 = review_eligible(prod + [{'status': 'done-unreviewed', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context', 'target_file': 'y.md'}] * 3)
    d2 = decide({**base, 'backlog': 8, 'review_eligible': e2}, []); ok &= e2['dispatcher'] == 3 and d2['alloc']['dispatcher_review_slots'] > 0
    # ESC-QUEUE-REGEN-0240 planted: frozen range + settled + held excluded, plain row flippable
    fb = flippable_backlog([
        {'status': 'done-unreviewed', 'beat': 'B037-B048', 'id': 'RANGE'},          # frozen (range)
        {'status': 'done-unreviewed', 'beat': 'B042', 'id': 'FROZEN'},              # frozen
        {'status': 'done-unreviewed', 'beat': 'B005', 'id': 'SETTLED', 'effective': 'yes'},
        {'status': 'done-unreviewed', 'beat': 'B006', 'id': 'HELDROW', 'waiting_for': 'HELD frozen remainder'},
        {'status': 'done-unreviewed', 'beat': 'B007', 'id': 'PLAIN'},                # flippable
        {'status': 'done', 'beat': 'B042', 'id': 'NOTBACKLOG'}])
    import lane_queue as _lq
    _frz = bool(list(_lq.FROZEN_BEATS))  # Unit4 approved 04:03 lifted B041-B048 freeze
    ok_fb = fb == ({'backlog_flippable': 1, 'backlog_frozen': 2, 'backlog_settled': 2} if _frz
                   else {'backlog_flippable': 3, 'backlog_frozen': 0, 'backlog_settled': 2})
    print('FLIPPABLE-BACKLOG', 'PASS' if ok_fb else 'FAIL', fb); ok &= ok_fb
    # ESC-STRATEGY-AGE-0330 planted stale/fresh/boundary headers
    stale=strategy_age_action('2026-12-14 02:49','2026-12-14 03:28')   # n-1203 case, 39m
    fresh=strategy_age_action('2026-12-14 03:28','2026-12-14 03:35')   # 7m
    edge15=strategy_age_action('2026-12-14 03:13','2026-12-14 03:28')  # exactly 15m
    edge16=strategy_age_action('2026-12-14 03:12','2026-12-14 03:28')  # 16m
    ok_age=(stale[0].startswith('do-not-audit') and stale[1]==39 and fresh[0]=='act-on-it'
            and edge15[0]=='act-on-it' and edge16[0].startswith('do-not-audit')
            and '>15 min' in STRATEGY_AGE_RULE and 'do NOT audit' in STRATEGY_AGE_RULE)
    print('STRATEGY-AGE-GATE','PASS' if ok_age else 'FAIL',stale,fresh,edge15,edge16); ok&=ok_age
    # ESC-GH-PREFETCH-0340 planted: frozen oldest (13168/B045 class, n-1207/08)
    # + frozen range + settled rows absent; non-frozen oldest present WITH fm.
    pf = oldest_done_unreviewed([
        {'row': 13168, 'id': 'ASSET-U04-TRAY-AXES', 'beat': 'B045', 'status': 'done-unreviewed',
         'lane': 'noema', 'owner': 'ravi', 'claimed_by': 'noema', 'target_file': 'x.md',
         'updated': '2026-12-14 01:00 EST'},                                    # frozen, oldest -> absent
        {'row': 2, 'id': 'RANGE', 'beat': 'B037-B048', 'status': 'done-unreviewed',
         'lane': 'context', 'updated': '2026-12-14 01:30 EST'},                 # frozen range -> absent
        {'row': 3, 'id': 'SETTLED', 'beat': 'B005', 'status': 'done-unreviewed', 'effective': 'yes',
         'lane': 'context', 'updated': '2026-12-14 02:00 EST'},                 # settled -> absent
        {'row': 4, 'id': 'PLAIN-OLDEST', 'beat': 'B007', 'status': 'done-unreviewed',
         'family': 'GAPCLOSE', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context',
         'target_file': 'plans/context/B007.md', 'updated': '2026-12-14 02:30 EST'},  # head, with fm
        {'row': 5, 'id': 'NEXT', 'beat': 'B049', 'status': 'done-unreviewed', 'lane': 'noema',
         'owner': 'noema', 'target_file': 'y.md', 'updated': '2026-12-14 03:00 EST'}],
        datetime.datetime(2026, 12, 14, 4, 0))
    head = pf[0] if pf else {}
    ok_pf = ([x['row'] for x in pf] == ([4, 5] if _frz else [13168, 2, 4, 5])
             and (not _frz or head.get('beat') == 'B007') and head.get('status') == 'done-unreviewed'
             and (not _frz or (head.get('lane') == 'context' and 'context' in (head.get('producer') or [])))
             and (not _frz or head.get('target_file') == 'plans/context/B007.md')
             and 'fetch+commit+postgrep' in GH_BUDGET_SHAPE and 'stale reserve' in GH_BUDGET_SHAPE
             and 'no separate row fetch' in GH_BUDGET_SHAPE)
    print('GH-PREFETCH-OLDEST', 'PASS' if ok_pf else 'FAIL', pf); ok &= ok_pf
    # ESC-STALE-ALLOC-1240 planted: snapshot stamped at generation; a row
    # flipped AFTER the snapshot (6450/6471 class) is marked flipped-since
    # (+landed-since when done) on re-check and droppable; unchanged row
    # stays clean; ESC ask claimed since is flipped, not landed.
    snap_t = datetime.datetime(2026, 12, 14, 12, 40)
    snap = oldest_done_unreviewed([
        {'row': 6450, 'id': 'FLIPPED-AFTER', 'beat': 'B007', 'status': 'done-unreviewed',
         'lane': 'context', 'target_file': 'x.md', 'updated': '2026-12-14 10:00 EST'},
        {'row': 6451, 'id': 'UNCHANGED', 'beat': 'B008', 'status': 'done-unreviewed',
         'lane': 'context', 'target_file': 'y.md', 'updated': '2026-12-14 10:05 EST'}], snap_t)
    esc_snap = unclaimed_deadlines([
        {'row': 3593, 'id': 'ESC-ASK', 'lane': 'dispatcher', 'status': 'pending',
         'deadline': '2026-12-14 12:50 EST', 'updated': '2026-12-14 12:30 EST'}], snap_t)
    fresh = [{'row': 6450, 'status': 'done', 'updated': '2026-12-14 12:45 EST', 'effective': 'yes'},
             {'row': 6451, 'status': 'done-unreviewed', 'updated': '2026-12-14 10:05 EST'},
             {'row': 3593, 'status': 'claimed', 'claimed_by': 'dispatcher', 'updated': '2026-12-14 12:46 EST'}]
    ann = annotate_stale_allocations(snap, fresh)
    ann_esc = annotate_stale_allocations(esc_snap, fresh)
    kept = annotate_stale_allocations(snap, fresh, exclude_flipped=True)
    d_ask = decide({'t': '2026-12-14 12:40', 'generated_at': '2026-12-14 12:40 EST',
                    'backlog': 5, 'oldest_h': 1.0, 'finished_1h': 10, 'reviewed_1h': 0,
                    'claimable': {l: 5 for l in LEASE}, 'esc_overdue': 1,
                    'esc_unclaimed': esc_snap, 'oldest10': snap, 'load_ratio': 1.0,
                    'review_eligible': {l: 5 for l in LEASE}}, [])
    ok_stale = (all(x.get('generated_at') == '2026-12-14 12:40 EST'
                    and x.get('flipped_since') is False and x.get('landed_since') is False
                    and x.get('state_at_generation') == f"{x['status']}@{x['updated']}"
                    for x in snap + esc_snap)
                and ann[0]['flipped_since'] is True and ann[0]['landed_since'] is True
                and 'flipped-since' in ann[0].get('stale_reason', '')
                and ann[1]['flipped_since'] is False and ann[1]['landed_since'] is False
                and [x['row'] for x in kept] == [6451]
                and ann_esc[0]['flipped_since'] is True and ann_esc[0]['landed_since'] is False
                and d_ask['allocation_asks'] and all(
                    a['generated_at'] == '2026-12-14 12:40 EST'
                    and a['flipped_since'] is False and a['landed_since'] is False
                    and '6450' in a['state_at_generation'] for a in d_ask['allocation_asks'])
                and 'flipped_since/landed_since' in STALE_ALLOC_RULE)
    print('STALE-ALLOC-1240', 'PASS' if ok_stale else 'FAIL', ann, ann_esc, d_ask['allocation_asks'])
    ok &= ok_stale
    # ESC-FLIP-UPDATED-2147 (row 62927) planted: same-minute review claim
    # (status+updated identical to generation) must mark flipped-since;
    # unchanged row with pre-existing review stamp stays clean; same-minute
    # flip to done with reviewed_by set is flipped+landed.
    _sm_t = datetime.datetime(2026, 12, 14, 21, 47)
    _sm = oldest_done_unreviewed([
        {'row': 7001, 'id': 'SAME-MIN-CLAIM', 'beat': 'B007', 'status': 'done-unreviewed',
         'lane': 'context', 'target_file': 'x.md', 'updated': '2026-12-14 21:47 EST'},
        {'row': 7002, 'id': 'UNCHANGED-STAMPED', 'beat': 'B008', 'status': 'done-unreviewed',
         'lane': 'context', 'target_file': 'y.md', 'updated': '2026-12-14 21:47 EST',
         'review_claimed_by': 'reviews', 'review_claimed_at': '2026-12-14 21:47 EST'},
        {'row': 7003, 'id': 'SAME-MIN-FLIP', 'beat': 'B009', 'status': 'done-unreviewed',
         'lane': 'context', 'target_file': 'z.md', 'updated': '2026-12-14 21:47 EST'}], _sm_t)
    _sm_fresh = [
        {'row': 7001, 'status': 'done-unreviewed', 'updated': '2026-12-14 21:47 EST',
         'review_claimed_by': 'reviews', 'review_claimed_at': '2026-12-14 21:47 EST'},
        {'row': 7002, 'status': 'done-unreviewed', 'updated': '2026-12-14 21:47 EST',
         'review_claimed_by': 'reviews', 'review_claimed_at': '2026-12-14 21:47 EST'},
        {'row': 7003, 'status': 'done', 'updated': '2026-12-14 21:47 EST',
         'reviewed_by': 'reviews', 'effective': 'yes'}]
    _sm_ann = annotate_stale_allocations(_sm, _sm_fresh)
    _sm_kept = annotate_stale_allocations(_sm, _sm_fresh, exclude_flipped=True)
    ok_sm = (_sm_ann[0]['flipped_since'] is True and _sm_ann[0]['landed_since'] is False
             and _sm_ann[1]['flipped_since'] is False and _sm_ann[1]['landed_since'] is False
             and _sm_ann[2]['flipped_since'] is True and _sm_ann[2]['landed_since'] is True
             and [x['row'] for x in _sm_kept] == [7002])
    print('FLIP-UPDATED-2147', 'PASS' if ok_sm else 'FAIL', _sm_ann); ok &= ok_sm
    # GATE-ELIGIBLE-DENOM-1243 (row 50708): eligible == claim-review handed
    # count on the SAME planted tree, producer dispatcher/noema backlog
    # (REV-1243: dry eligible all-0 while claim-review handed reviews 5).
    # Uses the real consumer (lane_queue.claim_review_detailed dry-run),
    # not a re-implementation of its skip rule, per lane.
    import tempfile as _tf, os as _os
    _lq3 = _lq2; _old_ctx = _lq3.CTX; _tmp = _tf.mkdtemp(); _lq3.CTX = _tmp; _lq3._ROWS_CACHE.clear()
    try:
        _spec = ([('dispatcher', 'ravi', 'dispatcher', 'B060', 'x.md', '')] * 5
                 + [('noema', 'noema', 'noema', 'B061', 'y.md', '')] * 3
                 + [('context', 'ravi', 'context', 'B042', 'z.md', ''),          # frozen
                    ('context', 'ravi', 'context', 'B062', '', ''),              # no target
                    ('context', 'ravi', 'context', 'B063', 'w.md', 'learning')]) # live claim
        for _i, (_lane, _own, _cb, _beat, _tgt, _rc) in enumerate(_spec):
            _extra = (f"review_claimed_by: {_rc}\nreview_claimed_at: \"{_now2.strftime('%Y-%m-%d %H:%M')} EST\"\n" if _rc else '')
            open(_os.path.join(_tmp, f'{950 + _i}.md'), 'w').write(
                f'---\nid: DENOM-{_i}\nrow: {950 + _i}\nlane: {_lane}\nowner: {_own}\n'
                f'claimed_by: {_cb}\nbeat: {_beat}\nstatus: done-unreviewed\n'
                f'target_file: "{_tgt}"\n{_extra}updated: "2026-12-14 12:00 EST"\n---\nbody\n')
        _lq3._ROWS_CACHE.clear(); _allr = _lq3.rows()
        _elig3 = review_eligible_by_lane(_allr, now=_now2)
        _handed = {l: len(_lq3.claim_review_detailed(l, 999, now=_now2, dry_run=True)[0]) for l in LEASE}
        _d3 = decide({'t': '2026-12-14 12:46', 'backlog': len(_spec), 'oldest_h': 1.0,
                      'finished_1h': 0, 'reviewed_1h': 0, 'claimable': {l: 5 for l in LEASE},
                      'esc_overdue': 0, 'esc_unclaimed': [], 'load_ratio': 1.0,
                      'review_eligible': _elig3}, [])
        ok_denom = (_elig3 == _handed and _elig3['reviews'] == 8 and _elig3['dispatcher'] == 3
                    and _elig3['noema'] == 5 and _elig3['learning'] == 8
                    and review_eligible(_allr, now=_now2) == _elig3
                    and _d3['alloc'].get('review_lanes')
                    and _d3['alloc']['review_eligible'] == _elig3)
        print('ELIGIBLE-DENOM-1243', 'PASS' if ok_denom else 'FAIL',
              'eligible', _elig3, 'handed', _handed, 'lanes', _d3['alloc'].get('review_lanes'))
        ok &= ok_denom
    finally:
        _lq3.CTX = _old_ctx; _lq3._ROWS_CACHE.clear()
    # BOTTLENECK-LIST-1309 planted: an ATOMIC gate holding rows and an unclassified gate must print action lines
    _bn = bottlenecks_summary({'generated_at': 'x', 'held_rows': 3, 'faults': 2, 'dep_faults': [],
                               'blockers': [{'blocker': 'HADI-EAR', 'class': 'ATOMIC', 'fanout': 2, 'transitive': 2, 'owner': 'hadi', 'age_h': 3.0, 'rows': ['1', '2'], 'fault': 'FAKE-GATE'},
                                            {'blocker': 'MYSTERY', 'class': 'UNCLASSIFIED', 'fanout': 1, 'transitive': 1, 'owner': '?', 'age_h': 1.0, 'rows': ['3'], 'fault': 'UNCLASSIFIED'},
                                            {'blocker': 'HADI-PDF-STAMP', 'class': 'SOURCE', 'fanout': 9, 'transitive': 9, 'owner': 'hadi', 'age_h': 5.0, 'rows': ['4'], 'fault': None}]})
    _ba = bottleneck_actions(_bn)
    ok_bn = (any(a.startswith('FAKE-GATE HADI-EAR holds 2 rows → release') for a in _ba) and
             any(a.startswith('UNCLASSIFIED-GATE MYSTERY 1 rows → classify in BOTTLENECKS.md') for a in _ba) and
             any(a.startswith('SOURCE-GATE HADI-PDF-STAMP fan-out 9 owner hadi age 5.0h') for a in _ba))
    print('BOTTLENECK-ACTIONS-1309', 'PASS' if ok_bn else 'FAIL', len(_ba)); ok &= ok_bn
    print('STRATEGY-TEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

if __name__ == '__main__':
    if '--test' in sys.argv: test()
    s = decide(measure(), history()); s['recs'] = recs()
    if '--dry' not in sys.argv: write(s); write_numbers(s)
    print(f"🧭 review {s['review_mode']} (backlog {s['backlog']} total / {s.get('backlog_flippable')} flippable (frozen {s.get('backlog_frozen')} + settled {s.get('backlog_settled')}), {s['slope_per_h']:+}/h, proj {s['projected_1h']}, oldest {s['oldest_h']}h) · dispatcher review slots {s['alloc']['dispatcher_review_slots']}/4 · lanes ≥{s['alloc']['lane_min_reviews']}/run · minting {s['alloc']['mint_production']}")
    print('  review-eligible per lane:', s.get('review_eligible'), '→ review lanes', s['alloc'].get('review_lanes'))
    for a in s['actions']: print('  →', a)
    for r in s['recs']: print('  rec:', r)
    print('  recs received (60 min):', len(s['recs']))
    print('  changed:', '; '.join(s['changed']) or 'kept', '· prev effective:', s['prev_effective'])
