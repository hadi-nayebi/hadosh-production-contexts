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

def review_mode(prev, B, slope, oldest_h, stuck_runs):
    """hysteresis + projection + escalation when holding fails."""
    proj = B + max(slope, 0)  # one hour ahead
    i = ORDER.index(prev) if prev in ORDER else 0
    # step up early (before it is a bottleneck)
    if B > 90 or proj > 120 or oldest_h > 4: target = 2
    elif B > 40 or proj > 60 or oldest_h > 2: target = 1
    else: target = 0
    if target < i:  # step down only when clearly below the lower band and not rising
        if i == 2 and not (B < 70 and slope <= 0): target = 2
        elif i == 2: target = 1
        elif i == 1 and not (B < 30 and slope <= 0): target = 1
    if target == i and stuck_runs >= 3 and i < 2: target = i + 1  # holding failed 3 runs → escalate
    return ORDER[target], proj

def backlog_rows(allr):
    # ONE denominator (main 22:47): ALL done-unreviewed rows. A target_file
    # subset would fake improvement; grep overcounts (body mentions of the
    # status string). Reviewable subset is reported separately, never swapped in.
    return [d for d in allr if d.get('status') == 'done-unreviewed']

def review_eligible_by_lane(allr, lanes=None):
    """GATE-REVIEW-ALLOC-0113 (2026-12-14): backlog counts per REVIEWER lane,
    excluding rows that lane produced (lane_queue._review_skip_reason: producer
    lane/owner/claimer, no target_file, live review claim). Allocating review
    slots to a lane with 0 eligible rows silently turned SURGE/ELEVATED slots
    into overflow production (dispatcher LOG 01:03-01:13 review 0/4)."""
    import lane_queue as lq
    lanes = lanes or list(LEASE)
    du = backlog_rows(allr)
    return {l: sum(1 for d in du if not lq._review_skip_reason(d, l, None)) for l in lanes}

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
                    ('/'.join(takers[:3]) if takers else 'NO lane') +
                    ' must take the producer-lane backlog oldest-first (claim-review)')
    if backlog and not eligible.get('learning') and not eligible.get('teamwork'):
        alloc['learning_teamwork_review_share'] = 0.0
    return alloc, acts

def oldest_done_unreviewed(allr, now, n=10):
    """ESC-STRATEGY-OLDEST-2250 (n-1127): publish oldest ids+age so lanes take
    top-down; without ids lanes flip recent GAPCLOSEs and oldest age never falls.
    Sorted oldest first by `updated`; unparseable timestamps rank last (age None)."""
    out = []
    for d in backlog_rows(allr):
        t = parse_t(d.get('updated'))
        out.append({'row': d.get('row'), 'id': d.get('id'), 'lane': d.get('lane'),
                    'updated': str(d.get('updated') or ''),
                    'age_h': round((now - t).total_seconds() / 3600, 1) if t else None,
                    '_t': t})
    out.sort(key=lambda x: (x['_t'] is None, x['_t'] or now))
    for x in out[:n]: x.pop('_t', None)
    return out[:n]

def unclaimed_deadlines(allr, now, window_min=30):
    """M-04 (RAVI_MISTAKES): a deadline row due within 30 min (or past) that nobody claimed.
    Tonight: 23:00 live push promised on row 30552, pending + unclaimed at 22:40.
    Deadline = front-matter deadline: or 'dl YYYY-MM-DD HH:MM' in waiting_for."""
    out = []
    for d in allr:
        if d.get('status') != 'pending' or str(d.get('claimed_by') or '').strip(): continue
        dl = parse_t(d.get('deadline'))
        if not dl:
            m = re.search(r'dl (\d{4}-\d\d-\d\d \d\d:\d\d)', str(d.get('waiting_for') or ''))
            dl = parse_t(m.group(1)) if m else None
        if dl and (dl - now).total_seconds() <= window_min * 60:
            out.append({'row': d.get('row'), 'id': d.get('id'), 'lane': d.get('lane'), 'dl': dl.strftime('%H:%M'),
                        'mins': round((dl - now).total_seconds() / 60)})
    return sorted(out, key=lambda x: x['mins'])

def review_eligible(allr, now=None):
    # GATE-REVIEW-ALLOC-0113 row33618 (L-710): eligible backlog PER LANE,
    # producer lane excluded via lane_queue's own skip rule (one rule, two
    # consumers). Allocating review slots to a lane with 0 eligible rows
    # silently became overflow production (dispatcher 0/4, REV-0113).
    try:
        import lane_queue as lq
        skip = lq._review_skip_reason
    except Exception:
        def skip(d, who, now):
            return 'no target_file' if not d.get('target_file') else ('producer' if who in (d.get('lane'), d.get('owner'), d.get('claimed_by')) else '')
    du = backlog_rows(allr)
    return {l: sum(1 for d in du if not skip(d, l, now)) for l in LEASE}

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
            m = re.search(r'dl (\d{4}-\d\d-\d\d \d\d:\d\d)', str(d.get('waiting_for') or ''))
            if m and parse_t(m.group(1)) and parse_t(m.group(1)) < now: esc_over += 1
    esc_unclaimed = unclaimed_deadlines(allr, now)
    try: load5 = float(open('/proc/loadavg').read().split()[1])
    except Exception: load5 = 0.0
    return {'t': now.strftime('%Y-%m-%d %H:%M'), 'backlog': len(du), 'backlog_with_target': sum(1 for d in du if d.get('target_file')), 'oldest_h': round(max(ages) if ages else 0, 1),
            'finished_1h': fin, 'reviewed_1h': rev, 'claimable': claim, 'esc_overdue': esc_over, 'esc_unclaimed': esc_unclaimed, 'oldest10': oldest_done_unreviewed(allr, now),
            'review_eligible': review_eligible_by_lane(allr), 'load_ratio': round(load5 / CPUS, 2)}
            'finished_1h': fin, 'reviewed_1h': rev, 'claimable': claim, 'esc_overdue': esc_over, 'esc_unclaimed': esc_unclaimed, 'review_eligible': review_eligible(allr, now), 'oldest10': oldest_done_unreviewed(allr, now),
            'load_ratio': round(load5 / CPUS, 2)}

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
    mode, proj = review_mode(prev_mode, m['backlog'], slope, m['oldest_h'], stuck)
    acts = []
    starve = [l for l, n in m['claimable'].items() if l != 'reviews' and n < 2]
    flood = [l for l, n in m['claimable'].items() if n > LEASE[l] * 4 * 2]
    for l in starve: acts.append(f'STARVE {l}: claimable {m["claimable"][l]} → main mints ≥{LEASE[l]*2} atomic rows for {l} this run, or points {l} at reviews')
    for l in flood: acts.append(f'FLOOD {l}: claimable {m["claimable"][l]} > 2 h of work → no new {l} rows; dispatcher overflow takes oldest')
    if m['load_ratio'] > 3: acts.append(f'LOAD {m["load_ratio"]}× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds')
    elif m['load_ratio'] < 1.5: acts.append(f'LOAD {m["load_ratio"]}× CPUs → headroom: scale.py may add workers')
    eu = m.get('esc_unclaimed') or []
    if eu: acts.append(f'ESC-UNCLAIMED {len(eu)} deadline rows due ≤30 min with no claim: ' + ', '.join(f"{x['row']}({x['lane']} dl{x['dl']})" for x in eu[:10]) + ' → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)')
    if m['esc_overdue']: acts.append(f'ESC {m["esc_overdue"]} escalation rows past deadline → dispatcher takes them first; main checks why same run')
    alloc, alloc_acts = review_alloc(mode, m.get('review_eligible') or {}, m['backlog']); acts += alloc_acts
    alloc = dict(REVIEW_ALLOC[mode])
    elig = m.get('review_eligible') or {}
    if elig:
        alloc['review_eligible'] = elig
        want = alloc['dispatcher_review_slots']
        alloc['dispatcher_review_slots'] = min(want, elig.get('dispatcher', 0))
        if alloc['dispatcher_review_slots'] < want:
            takers = [l for l in ('reviews', 'context', 'learning', 'teamwork', 'noema') if elig.get(l, 0) > 0]
            acts.append(f"REVIEW-ALLOC dispatcher eligible {elig.get('dispatcher',0)} < slots {want} (producer-lane backlog, L-710) → dispatcher review alloc {alloc['dispatcher_review_slots']}; {'/'.join(takers) or 'no lane'} must take producer-lane backlog (eligible " + ', '.join(f"{l}:{elig.get(l,0)}" for l in LEASE) + '); dispatcher slots fill production, named not silent')
    effective = None
    if prev:
        if prev_mode == 'NORMAL': effective = m['backlog'] <= max(40, prev.get('backlog', 0))
        else: effective = m['backlog'] < prev.get('backlog', 0)
    changed = [f'initial strategy: review {mode}'] if not prev else [f'review mode {prev_mode} → {mode}'] if mode != prev_mode else []
    return {**m, 'review_mode': mode, 'slope_per_h': slope, 'projected_1h': proj, 'stuck_runs': stuck if mode == prev_mode else 0,
            'alloc': alloc, 'actions': acts, 'prev_effective': effective, 'changed': changed}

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
    json.dump(s, open(os.path.join(HQ, 'STRATEGY.json'), 'w'), indent=1)
    a = s['alloc']
    md = [f"# STRATEGY — {s['t']} (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)", '',
          f"**Review mode: {s['review_mode']}** — flow in {s['finished_1h']}/h vs reviewed {s['reviewed_1h']}/h · backlog {s['backlog']} (ALL done-unreviewed rows, one denominator; {s.get('backlog_with_target', '?')} of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope {s['slope_per_h']:+}/h, projected 1 h {s['projected_1h']}, oldest {s['oldest_h']} h",
          f"- dispatcher: {a['dispatcher_review_slots']} of 4 slots on oldest reviews",
          f"- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {a.get('review_eligible', {})} → review lanes {a.get('review_lanes', [])}",
          f"- review-eligible per lane (producer excluded, L-710): " + ', '.join(f"{l}:{n}" for l, n in (a.get('review_eligible') or {}).items()),
          f"- every lane: ≥{a['lane_min_reviews']} oldest reviews per run (rows it did not produce)",
          f"- learning + teamwork: {int(a['learning_teamwork_review_share']*100)}% of their lease on reviews",
          f"- production minting: {a['mint_production']}",
          f"- previous decision effective: {s['prev_effective']}" + (f" · held {s['stuck_runs']} runs without improving" if s['stuck_runs'] else ''),
          '', '## Other problems → actions'] + [f'- {x}' for x in (s['actions'] or ['none'])] + \
         ['', '## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)'] + \
         ([f"- row {x.get('row')} {x.get('id')} age {x.get('age_h')}h updated {x.get('updated')}" for x in (s.get('oldest10') or [])] or ['- none']) + \
         ['', '## Changed this run'] + [f'- {x}' for x in (s['changed'] or [f"mode {s['review_mode']} kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why"])] + \
         ['', '## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason'] + [f'- {x}' for x in (s.get('recs') or ['none received — a lane missing its rec is a fault the TLDR names'])] + \
         ['', 'Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.']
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
    n = {'t': s['t'], 'tz': 'America/New_York', 'source': 'strategy.py measure() + pdfscore.py',
         'backlog': s['backlog'], 'backlog_rule': 'ALL rows status done-unreviewed (front matter)',
         'oldest_h': s['oldest_h'], 'finished_1h': s['finished_1h'], 'reviewed_1h': s['reviewed_1h'],
         'slope_per_h': s['slope_per_h'], 'review_mode': s['review_mode'], 'claimable': s['claimable'],
         'review_eligible': s.get('review_eligible', {}), 'esc_overdue': s['esc_overdue'], 'esc_unclaimed': s.get('esc_unclaimed', []), 'oldest10': s.get('oldest10', []), 'load_ratio': s['load_ratio'], 'pdf': pdf}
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
    ok &= review_mode('NORMAL', 160, 30, 3, 0)[0] == 'SURGE'
    ok &= review_mode('SURGE', 80, -20, 1, 0)[0] == 'SURGE'           # not below 70 yet
    ok &= review_mode('SURGE', 60, -20, 1, 0)[0] == 'ELEVATED'
    planted = [{'status': 'done-unreviewed', 'target_file': 'x.md'}, {'status': 'done-unreviewed'},
               {'status': 'done-unreviewed', 'target_file': ''}, {'status': 'done', 'target_file': 'y.md'}]
    ok &= len(backlog_rows(planted)) == 3   # no-target rows still count (22:47 denominator fix)
    now = datetime.datetime(2026, 12, 13, 22, 40)
    rows = [{'row': 1, 'status': 'pending', 'waiting_for': 'row 1 owner dispatcher dl 2026-12-13 22:50 EST'},   # BAD: unclaimed, due in 10
            {'row': 2, 'status': 'pending', 'claimed_by': 'dispatcher', 'deadline': '2026-12-13 22:50 EST'},  # claimed → ok
            {'row': 3, 'status': 'pending', 'deadline': '2026-12-13 23:40 EST'},                               # 60 min away → ok
            {'row': 4, 'status': 'pending', 'deadline': '2026-12-13 22:30 EST'}]                               # BAD: past, unclaimed
    ok &= [x['row'] for x in unclaimed_deadlines(rows, now)] == [4, 1]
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
    # row33618 planted: all backlog producer=dispatcher -> dispatcher alloc 0 + action names takers
    prod = [{'status': 'done-unreviewed', 'lane': 'dispatcher', 'owner': 'ravi', 'claimed_by': 'dispatcher', 'target_file': 'x.md'} for _ in range(5)]
    e = review_eligible(prod); ok &= e['dispatcher'] == 0 and e['reviews'] == 5 and e['context'] == 5
    base = {'t': '2026-12-14 01:00', 'backlog': 5, 'oldest_h': 1.0, 'finished_1h': 10, 'reviewed_1h': 0,
            'claimable': {l: 5 for l in LEASE}, 'esc_overdue': 0, 'esc_unclaimed': [], 'load_ratio': 1.0, 'review_eligible': e}
    d1 = decide(dict(base), []); ok &= d1['alloc']['dispatcher_review_slots'] == 0 and any('REVIEW-ALLOC' in x and 'reviews/context' in x for x in d1['actions'])
    e2 = review_eligible(prod + [{'status': 'done-unreviewed', 'lane': 'context', 'owner': 'ravi', 'claimed_by': 'context', 'target_file': 'y.md'}] * 3)
    d2 = decide({**base, 'backlog': 8, 'review_eligible': e2}, []); ok &= e2['dispatcher'] == 3 and d2['alloc']['dispatcher_review_slots'] > 0
    print('STRATEGY-TEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

if __name__ == '__main__':
    if '--test' in sys.argv: test()
    s = decide(measure(), history()); s['recs'] = recs()
    if '--dry' not in sys.argv: write(s); write_numbers(s)
    print(f"🧭 review {s['review_mode']} (backlog {s['backlog']}, {s['slope_per_h']:+}/h, proj {s['projected_1h']}, oldest {s['oldest_h']}h) · dispatcher review slots {s['alloc']['dispatcher_review_slots']}/4 · lanes ≥{s['alloc']['lane_min_reviews']}/run · minting {s['alloc']['mint_production']}")
    print('  review-eligible per lane:', s.get('review_eligible'), '→ review lanes', s['alloc'].get('review_lanes'))
    for a in s['actions']: print('  →', a)
    for r in s['recs']: print('  rec:', r)
    print('  recs received (60 min):', len(s['recs']))
    print('  changed:', '; '.join(s['changed']) or 'kept', '· prev effective:', s['prev_effective'])
