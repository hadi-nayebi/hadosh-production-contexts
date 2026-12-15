#!/usr/bin/env python3
"""Noema's next 12 rows (ALLOC-0031, Hadi 2026-12-12 00:30: allocate properly between Ravi and Noema).

  noema_next.py        -> writes plans/hq/NOEMA_NEXT.md (regenerated every TLDR run) and prints a summary line

Order: GAPCLOSE first (while not paused, see GAPCLOSE_PAUSED_R431), then by tier T0..T4, then oldest row.
Owner:noema pending rows first; if fewer than 12 survive, fill from lane_queue claimable('noema')
(TLDR-1935-NOEMA-QUEUE 59273: one queue definition) labelled 'lane, no flip credit' — never an empty
NOEMA_NEXT beside a non-empty lane queue. No .claim lock. Frozen B041-B048 rows are excluded except the 53 Unit 4 release rows in
context/units/unit-04/APPLY_WAVE.md; external NEEDS-* rows are excluded. Each row names the playbook it
runs under. Also prints her done-last-hour / owned and the pending split ravi/noema, for the TLDR
'🧑‍🏫 Noema:' line. `--self-test` runs the planted exclusion test (ESC-NEXT-FILTER-1000).
"""
import os, re, glob, datetime, collections, sys
from zoneinfo import ZoneInfo
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
TZ = ZoneInfo('America/New_York')


def fm(h, k):
    m = re.search(rf'^{k}:\s*(.*)$', h, re.M)
    return m.group(1).strip().strip('"') if m else ''


def playbook(fam, jid):
    f = fam.upper()
    if f == 'GAPCLOSE': return "the row's own DONE MEANS block (one ✅ CLOSED line per gap)"
    if f == 'TX' or jid.startswith('TX-'): return 'plans/playbooks/TX.md'
    if f.startswith('ALT'): return 'plans/playbooks/ALT.md'
    if f.startswith('RECIPE'): return 'plans/context/PLAN_READY_RECIPE.md'
    if f.startswith('STD'): return 'plans/playbooks/STD.md'
    return 'plans/playbooks/CTX.md'


# RESERVED SLOT (NOEMA-RESERVED-SLOT, r-129 2026-12-12 15:09): a plan-ready beat in Noema's band with no
# landed JSON yet gets its JSON row FIRST in NOEMA_NEXT, ahead of every context mint. B041-B048 frozen
# until the B036-B039 phone check. Surface an existing owner:noema JSON row (waiting-context -> pending
# because its plan_ready gate is now met), else mint one LAYER-space row. Exactly one reserved row.
JSON_FAM = re.compile(r'^(LAYER|ATOM|EXEC|SKEL-FIX|PLAN-ATOM)', re.I)
LAYER_ORDER = ['LAYER-space', 'LAYER-assets', 'LAYER-camera', 'LAYER-pulses']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beatids
import os as _os
# ESC-NEXT-FILTER-1000 (liaison-1000, 2026-12-14): Unit 4 approval lifted the B041-B048 freeze ONLY for
# the 53 minted release rows (unit-04/APPROVED.md:7, APPLY_WAVE.md); every other B041-B048 row stays
# frozen (2400 CTX-C-B041-TILT listed #1 at 09:47 was the fault). Parse the release set from APPLY_WAVE.md;
# a parse failure yields an empty set = all frozen (fail closed), never a blanket unfreeze.
FROZEN = {f'B0{n}' for n in range(41, 49)}
def _release_u04():
    try:
        t = open(P + 'context/units/unit-04/APPLY_WAVE.md').read()
        return {m for m in re.findall(r'^\| (\d+) \|', t, re.M)}
    except OSError:
        return set()
RELEASE_U04 = _release_u04()
# GAPCLOSE minting paused (r-431): paused GAPCLOSE rows never list. STRATEGY.json mint_production
# 'paused...' also pauses them; lift r-431 by flipping this flag in a row, not by hand-editing NOEMA_NEXT.
GAPCLOSE_PAUSED_R431 = True


def _mint_paused():
    try:
        import json
        alloc = json.load(open(P + 'hq/STRATEGY.json')).get('alloc') or {}
        return 'paused' in str(alloc.get('mint_production') or '')
    except Exception:
        return False


def exclusion(r):
    """ESC-NEXT-FILTER-1000 exclusion reason for a candidate row, or None if claimable by Noema."""
    if r.get('owner') != 'noema':
        return 'not owner:noema'
    jid = r.get('id') or ''
    fam = r.get('family') or ''
    if jid.startswith('NEEDS-') or fam == 'AUD-STEM':
        return 'external NEEDS-STEM'
    if (fam == 'GAPCLOSE' or jid.startswith('GAPCLOSE')) and (GAPCLOSE_PAUSED_R431 or _mint_paused()):
        return 'GAPCLOSE paused (r-431)'
    nums = [int(x) for x in re.findall(r'B0*(\d{1,3})', (r.get('beat') or '').upper())]
    if nums and any(41 <= n <= 48 for n in range(min(nums), max(nums) + 1)) \
            and str(r.get('row') or '') not in RELEASE_U04:
        return 'frozen B041-B048 (not a Unit4 release row)'
    return None


# TAKEOVER-COUNT-CODE-1700 (row 55858, CORE_RULES R60, lead agreement 2026-12-14 16:50/16:58):
# done_h counts toward the 10 ONLY (a) film-delta rows and (b) genuine different-worker review
# flips Noema performed; hygiene, restates and duplicate flips count 0. Deterministic from front
# matter actually present (sampled 2026-12-14: owner/status/family/target_file/claimed_by/
# reviewed_by/reviewer/effective/json_writes/stage; json_writes is 0-or-absent on every done
# owner:noema row, so it cannot be the sole film-delta signal). Explicit fm stamps win:
# film_delta: yes/no, hygiene: yes, restate: yes, duplicate: yes. Otherwise film-delta is
# inferred ONLY from a direct film artifact target (compartment/scene JSON, asset media, unit
# PDF/panels/transcript) or a LAYER*/VISUAL/ASSET/UPDF family; beat-context observe rows
# (CLK/STD/HAND/STYLE/GAP/CTX/GAPCLOSE into B*.md), HQ/manifesto/template/job-row targets and
# unknown targets are NOT film-delta (fail closed). A review flip is genuine only when
# effective is yes/no, a reviewer naming a noema worker is stamped, claimed_by is stamped and
# is a different worker, and the row is not duplicate/hygiene/restate. Reviewed half (R60):
# owner:noema rows flipped in the same 60-min window with effective yes/no by a different
# worker; need >=5 flips and yes/(yes+no) >= 70% (ALLOCATION denominator, 2026-12-13).
_ZERO_RX = re.compile(r'HYGIENE|RESTATE|DUPLICATE|-DUP\b|DUP\d', re.I)
_FILM_TARGET_RX = re.compile(
    r'(compartments/[^ ]*\.json|scenes/[^ ]*\.json|assets/[^ ]+|'
    r'units/unit-\d+/[^ ]*\.(pdf|json)|units/unit-\d+/[^ ]*(TRANSCRIPT|panels)[^ ]*|'
    r'\.(mp3|wav|m4a|mp4|mov|webm|png|jpe?g|pdf)\b)', re.I)
_FILM_FAM_RX = re.compile(r'^(LAYER|VISUAL|ASSET|UPDF)', re.I)


def _yes(v):
    return str(v or '').strip().lower() in ('yes', 'true', '1')


def _is_zero(r):
    if _yes(r.get('hygiene')) or _yes(r.get('restate')) or _yes(r.get('duplicate')):
        return True
    if (r.get('status') or '') == 'duplicate' or (r.get('stage') or '') == 'duplicate':
        return True
    if 'superseded' in (r.get('verdict') or '').lower() or 'duplicate' in (r.get('verdict') or '').lower():
        return True
    return bool(_ZERO_RX.search(r.get('id') or '') or _ZERO_RX.search(r.get('family') or ''))


def _worker(v):
    return re.sub(r'[^a-z0-9]+', '', (v or '').lower())


def _effective(r):
    e = (r.get('effective') or '').strip().lower()
    if e.startswith('yes'):
        return 'yes'
    if e.startswith('no'):
        return 'no'
    m = re.search(r'effective[:\s]*"?(yes|no)', (r.get('review') or '').lower())
    return m.group(1) if m else ''


def _reviewer(r):
    return r.get('reviewed_by') or r.get('reviewer') or ''


def is_film_delta(r):
    if _is_zero(r):
        return False
    if 'film_delta' in r and str(r.get('film_delta') or '').strip():
        return _yes(r.get('film_delta'))
    try:
        if int(str(r.get('json_writes') or 0).strip() or 0) >= 1:
            return True
    except ValueError:
        pass
    if _FILM_TARGET_RX.search(r.get('target_file') or ''):
        return True
    return bool(_FILM_FAM_RX.match(r.get('family') or ''))


def is_genuine_review_flip(r):
    """A review flip Noema performed on a different worker's row (counts toward the 10)."""
    if _is_zero(r) or not _effective(r):
        return False
    rev, prod = _reviewer(r), r.get('claimed_by') or ''
    return 'noema' in rev.lower() and bool(prod) and _worker(rev) != _worker(prod)


def takeover_counts(rows, now):
    """Return (done_h, reviewed_yes, reviewed_total) for the last 60 min, R60 counting."""
    credited, rev_yes, rev_total = set(), 0, 0
    for r in rows:
        if not (r.get('status') or '').startswith('done'):
            continue
        try:
            u = datetime.datetime.strptime((r.get('updated') or '')[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
        except ValueError:
            continue
        if not (0 <= (now - u).total_seconds() <= 3600):
            continue
        if r.get('owner') == 'noema' and is_film_delta(r):
            credited.add(r.get('p') or r.get('row') or r.get('id'))
        if is_genuine_review_flip(r):
            credited.add(r.get('p') or r.get('row') or r.get('id'))
        # reviewed half: her rows flipped by a different worker in the same window
        eff, rev, prod = _effective(r), _reviewer(r), r.get('claimed_by') or ''
        if r.get('owner') == 'noema' and eff and rev and not _is_zero(r) \
                and (not prod or _worker(rev) != _worker(prod)):
            rev_total += 1
            rev_yes += eff == 'yes'
    return len(credited), rev_yes, rev_total


def lane_fill(cand, claimable_rows, limit=12):
    """59273: fill owner:noema candidates from lane_queue claimable('noema') head,
    deduped by row, each fill labelled lane/no-flip-credit. Pure for planted test."""
    out=list(cand); seen={str(r.get('row')) for r in out}
    for r in claimable_rows:
        if len(out)>=limit: break
        if str(r.get('row')) in seen: continue
        seen.add(str(r.get('row')))
        out.append({**r,'owner_label':f"{r.get('owner') or '?'} (lane, no flip credit)"})
    return out


def self_test():
    base = {'owner': 'noema', 'family': 'C', 'beat': 'B050', 'row': '99999', 'id': 'CTX-C-B050'}
    cases = [
        ('frozen 2400-like B041 non-release excluded', {**base, 'row': '2400', 'beat': 'B041', 'id': 'CTX-C-B041-TILT'}, True),
        ('Unit4 release row 36117 B041 allowed', {**base, 'row': '36117', 'beat': 'B041', 'id': 'UPDF-APPLY-U04-6'}, False),
        ('paused GAPCLOSE excluded', {**base, 'row': '', 'beat': 'B001', 'family': '', 'id': 'GAPCLOSE-EXEC1941-1213-R'}, True),
        ('external NEEDS-STEM 6217 excluded', {**base, 'row': '6217', 'owner': 'unclaimed', 'family': 'AUD-STEM', 'id': 'NEEDS-STEM-B050-0615'}, True),
        ('owner:ravi lane row excluded', {**base, 'owner': 'ravi', 'id': 'AUDIO-U05-PAUSE', 'beat': 'B049'}, True),
        ('clean owner:noema B050 allowed', dict(base), False),
    ]
    ok = True
    for name, r, want_excluded in cases:
        got = exclusion(r)
        passed = (got is not None) == want_excluded
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'} {name}: exclusion={got!r}")
    print(f"release rows parsed: {len(RELEASE_U04)} (expect 53)")
    ok &= len(RELEASE_U04) == 53
    # Planted R60 counting test (55858): hygiene/restate/duplicate-flip done rows in the last
    # hour must NOT raise done_h; a film-delta row and a genuine different-worker review flip must.
    now = datetime.datetime(2026, 12, 14, 17, 30, tzinfo=TZ)
    def planted(**kw):
        r = {'owner': 'noema', 'status': 'done', 'updated': '2026-12-14 17:10 EST',
             'family': 'VISUAL', 'id': 'PLANTED', 'row': '1', 'p': kw.pop('p')}
        r.update(kw)
        return r
    film = planted(p='film', target_file='plans/context/compartments/unit-01.json')
    hygiene = planted(p='hyg', family='CLK', id='HYGIENE-CLK-B052', target_file='plans/context/B052.md')
    restate = planted(p='rest', family='GAPCLOSE', id='RESTATE-LESSONS', restate='yes',
                      target_file='plans/hq/LESSONS.md')
    dup_flip = planted(p='dup', owner='ravi', id='REVIEW-12820-DUP', duplicate='yes',
                       effective='yes', claimed_by='ravi-context w1',
                       reviewed_by='noema-reviews rev1')
    same_worker = planted(p='same', owner='ravi', effective='yes',
                          claimed_by='noema-reviews rev1', reviewed_by='noema-reviews rev1')
    real_flip = planted(p='flip', owner='ravi', effective='yes',
                        claimed_by='ravi-context w1', reviewed_by='noema-reviews rev1')
    ctx_only = planted(p='ctx', family='STD', id='STD-B102-1', target_file='plans/context/B102.md')
    counts = [
        ('hygiene+restate+duplicate-flip+same-worker+ctx-only = 0',
         takeover_counts([hygiene, restate, dup_flip, same_worker, ctx_only], now)[0], 0),
        ('film-delta alone = 1', takeover_counts([film], now)[0], 1),
        ('film-delta + genuine flip = 2 (no double count)',
         takeover_counts([film, real_flip, hygiene, dup_flip], now)[0], 2),
        ('reviewed half 4yes/5 = 80% >=70, >=5',
         takeover_counts([planted(p=f'r{i}', effective='yes' if i < 4 else 'no',
                                  claimed_by='noema-forward fwd1',
                                  reviewed_by='ravi-reviews rev1') for i in range(5)], now)[1:], (4, 5)),
    ]
    for name, got, want in counts:
        passed = got == want
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'} planted R60 {name}: got={got} want={want}")
    fill=lane_fill([], [{'row':'51965','id':'LAYER-B062-2R','owner':'ravi'},{'row':'3285','id':'LAYER-B068-3','owner':'ravi'}])
    fill2=lane_fill([{'row':'51965','id':'X','owner':'noema'}], [{'row':'51965','id':'LAYER-B062-2R','owner':'ravi'},{'row':'3392','id':'LAYER-B082d-2','owner':'ravi'}])
    for name,got,want in [('lane fill empty cand -> lane head labelled', [r['row'] for r in fill], ['51965','3285']),
                          ('lane fill label no flip credit', fill[0].get('owner_label'), 'ravi (lane, no flip credit)'),
                          ('lane fill dedupes owner row', [r['row'] for r in fill2], ['51965','3392'])]:
        passed=got==want; ok&=passed; print(f"{'PASS' if passed else 'FAIL'} planted 59273 {name}: got={got!r} want={want!r}")
    print('SELF-TEST', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1
_GATE = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dispatcher/JSON_COMPARTMENTS_GATE')
JSON_GATE_ON = os.path.exists(_GATE) and open(_GATE).read().strip().lower().startswith('on')


def _bnum(b):
    m = re.match(r'B(\d{3})', b or '')
    return int(m.group(1)) if m else 0


def plan_ready_beats():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import completeness as c
    out = []
    for p in sorted(glob.glob(P + 'context/B*.md')):
        b = os.path.basename(p)[:-3]
        if not re.match(r'^B\d{3}[a-z]?$', b) or b in FROZEN or not (49 <= _bnum(b) <= 109):
            continue
        try:
            if c.score_beat(p)['plan_ready']: out.append(b)
        except Exception:
            pass
    return out


def _set_fm(path, kv):
    t = open(path).read()
    _, h, body = t.split('---', 2)
    for k, v in kv.items():
        if re.search(rf'^{k}:', h, re.M): h = re.sub(rf'^{k}:.*$', f'{k}: {v}', h, count=1, flags=re.M)
        else: h = h.rstrip('\n') + f'\n{k}: {v}\n'
    open(path, 'w').write('---' + h + '---' + body)


def reserve(rows, now, dry=False):
    """Return (row dict, action) for the one reserved JSON slot, or (None, why)."""
    for b in plan_ready_beats():
        js = [r for r in rows if r['beat'] == b and JSON_FAM.match(r['family'] or r['id'] or '')]
        if any(r['status'] in ('claimed', 'running') or os.path.exists(r['p'] + '.claim') for r in js):
            continue  # someone is writing this beat's fragment now
        mine = [r for r in js if r['owner'] == 'noema' and r['status'] in ('pending', 'waiting-context')
                and not os.path.exists(r['p'] + '.claim')]
        mine.sort(key=lambda r: (LAYER_ORDER.index(r['family']) if r['family'] in LAYER_ORDER else 9, int(r['row'] or 0)))
        if mine:
            r = mine[0]
            act = 'surfaced'
            if r['status'] == 'waiting-context' and not dry:
                _set_fm(r['p'], {'status': 'pending', 'reserved': 'noema-json-slot',
                                 'updated': f'"{now:%Y-%m-%dT%H:%M:%S%z}"'})
                with open(r['p'], 'a') as f:
                    f.write(f'\n- {now:%Y-%m-%d %H:%M} EST NOEMA-RESERVED-SLOT: gate plan_ready({b}) met '
                            f'(completeness.py computed) -> pending; reserved slot #1 in plans/hq/NOEMA_NEXT.md\n')
                r['status'] = 'pending'; act = 'surfaced (waiting-context -> pending)'
            elif not dry:
                _set_fm(r['p'], {'reserved': 'noema-json-slot'})
            return r, act
        if not any(r['status'].startswith('done') for r in js):
            nums = [int(os.path.basename(p)[:-3]) for p in glob.glob(P + 'jobs/ctx/*.md') if os.path.basename(p)[:-3].isdigit()]
            n = max(nums) + 1
            while os.path.exists(P + f'jobs/ctx/{n}.md'): n += 1
            jid = f'LAYER-{b}-JSON-{now:%H%M}'
            r = {'id': jid, 'row': str(n), 'beat': b, 'family': 'LAYER-space', 'tier': 'T1', 'status': 'pending',
                 'owner': 'noema', 'p': P + f'jobs/ctx/{n}.md'}
            if not dry:
                open(r['p'], 'w').write(f"""---\nid: {jid}\nrow: {n}\nbeat: "{b}"\nfamily: LAYER-space\nstage: execute\nstatus: pending\nowner: noema\nreserved: noema-json-slot\nupdated: "{now:%Y-%m-%dT%H:%M:%S%z}"\nattempts: 0\ntier: T1\ngate: plan_ready({b})\nbranch: muse/sz-next\nexpected_min: 15\n---\n\nLayer: background/space for {b} in its scene fragment (system/scenes/section-zero/*.json) from plans/context/{b}.md STATE/PROPOSED rows. Everything in JSON/assets on muse/sz-next, nothing in the player. Verify: validator 0 errors, 390 px still at the change, identity render. Land via stage_writer.py enqueue with --base-from. json_writes>=1 or it is not done.\n""")
            return r, f'minted row {n}'
    return None, 'no plan-ready band beat without a landed/claimed JSON row'


def main():
    if '--self-test' in sys.argv:
        sys.exit(self_test())
    now = datetime.datetime.now(TZ)
    rows = []
    for p in glob.glob(P + 'jobs/ctx/*.md'):
        t = open(p, errors='replace').read(4000)
        if not t.startswith('---'): continue
        h = t.split('---', 2)[1]
        rows.append({k: fm(h, k) for k in ('id', 'row', 'beat', 'family', 'stage', 'status', 'owner', 'tier', 'updated', 'target_file', 'alloc', 'lane', 'waiting_for', 'claimed_by', 'reviewed_by', 'reviewer', 'effective', 'review', 'verdict', 'json_writes', 'film_delta', 'hygiene', 'restate', 'duplicate')} | {'p': p})
    pend = collections.Counter(r['owner'] for r in rows if r['status'] == 'pending')
    owned = [r for r in rows if r['owner'] == 'noema']
    # R60 (55858): only film-delta + genuine different-worker review flips; hygiene/restate/dup = 0.
    done_h, rev_yes, rev_total = takeover_counts(rows, now)
    rev_pct = round(100 * rev_yes / rev_total) if rev_total else 0
    bar = 'MET' if done_h >= 10 and rev_total >= 5 and rev_pct >= 70 else 'not met'
    # NOEMA-ROUTE-0030-3 (Ravi 2026-12-13 00:45 EST): never hand her a row on a frozen beat (B041–B048: she got
    # 6111 GAPCLOSE-B042-R) or on an old letter alias / MOVED tombstone (BEAT_IDS.md) — dead rows cost a cycle.
    skipped = collections.Counter()
    def _dead(r):
        b = (r['beat'] or '').strip()
        tf = r.get('target_file') or ''
        fam = r.get('family') or ''
        why = exclusion(r)  # ESC-NEXT-FILTER-1000: frozen non-release / paused GAPCLOSE / external / not owner:noema
        if why: skipped[why] += 1; return True
        if fam.startswith('UPDF') and r.get('alloc') != 'ALLOC-1600': skipped['main-chat unit PDF'] += 1; return True      # main-chat PDF workers own these; ALLOC-1600 (Hadi 16:00) gives Noema UPDF rows 21888/12750/13342
        if JSON_GATE_ON and JSON_FAM.match(fam): skipped['JSON-COMPARTMENTS gate'] += 1; return True
        if fam == 'TX' and beatids.ID_FULL_RX.match(beatids.canon(b) or '') and int(beatids.canon(b)[1:4]) <= 65:
            skipped['locked transcript (ALT only)'] += 1; return True                     # Units 1-6 transcripts locked
        # ESC-QUEUE-REGEN-0240 (n-1177): a RANGE touching frozen beats (20308 beat
        # B037-B048, remainder frozen B041-B048) and any HELD row must never list;
        # the exact-beat check above let 20308 through at #4 in the 02:30 regen.
        if 'HELD' in (r.get('waiting_for') or '').upper(): skipped['held'] += 1; return True
        # frozen B041-B048 (with Unit4 release-row exemption) is handled by exclusion() above
        if b and beatids.is_old_alias(b): skipped['alias'] += 1; return True
        if tf:
            full = P.replace('plans/', '') + tf if tf.startswith('plans/') else P + tf
            m = re.search(r'context/(B\d{3}[a-z.0-9]*)\.(md|json)$', tf)
            if m and beatids.is_old_alias(m.group(1)): skipped['alias'] += 1; return True
            if os.path.isfile(full) and open(full, errors='replace').read(300).find('moved: true') >= 0:
                skipped['tombstone'] += 1; return True
        return False
    # LANES-1213 (Hadi 2026-12-13 16:11): her runway = lane: noema rows (plans/hq/LANES.md).
    # ESC-NEXT-FILTER-1000: only owner:noema rows list (lane-only ravi/unclaimed rows earn no flip
    # credit and 6217 NEEDS-STEM owner:unclaimed listed #3); held rows never listed.
    cand = [r for r in rows if r['owner'] == 'noema' and r['status'] == 'pending'
            and 'JSON-COMPARTMENTS' not in (r.get('waiting_for') or '') and 'AUDIO-BASE-100' not in (r.get('waiting_for') or '')
            and not os.path.exists(r['p'] + '.claim') and not _dead(r)]
    # ESC-NOEMA-FLIPCREDIT-0744 (teamwork audit112): lane:noema rows owned by ravi/unclaimed earn
    # zero owner-noema flip credit (1640/6183/39611 flipped done owner:ravi, bar stayed 0/0), so
    # owner:noema rows sort FIRST; lane-only rows fill only after them and are labelled by owner.
    cand.sort(key=lambda r: (r['owner'] != 'noema', r['family'] != 'GAPCLOSE', r['tier'] or 'T9', int(r['row']) if (r['row'] or '').isdigit() else 999999))
    # 59273 one queue definition: same head lane_queue/noema_sync name, labelled.
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import lane_queue as _lq
        cand = lane_fill(cand, _lq.claimable('noema'), limit=12)
    except Exception:
        pass  # owner-only list stands; never invent rows
    dry = '--dry-run' in sys.argv
    # ALLOC-1600 (Hadi 2026-12-13 16:00): no JSON-timing row is minted or reserved while the
    # JSON-COMPARTMENTS gate is on (goal hidden_files/dispatcher/JSON_COMPARTMENTS_GATE).
    res, act = (None, 'held: JSON-COMPARTMENTS gate on') if JSON_GATE_ON else reserve(rows, now, dry)
    if res:
        cand = [r for r in cand if r['p'] != res['p']]
    nxt = ([res] if res else []) + cand[:12 - (1 if res else 0)]
    L = [f'# NOEMA_NEXT — generated {now:%Y-%m-%d %H:%M} EST by plans/context/noema_next.py (do not hand-edit)', '',
         'Load first: plans/CONTEXT_HUB.md · allocation rules: plans/hq/ALLOCATION.md', '',
         'Claim exactly these rows, in this order, using the playbook named on each. One row = one file-countable change',
         '(a closed gap line, a sourced beat-file row, a job front-matter flip). Report "claimed N, done M, gap lines closed K".', '',
         f'Noema takeover bar (CORE_RULES R60: >=10 done/60min counting ONLY film-delta rows + genuine different-worker review flips, hygiene/restates/duplicate flips = 0; AND >=5 reviewed at >=70% effective): done last hour {done_h}/10 · reviewed {rev_yes}/{rev_total} = {rev_pct}% · bar {bar} / owned {len(owned)} · pending split ravi {pend["ravi"]} / noema {pend["noema"]}', '',
         '| # | row | id | beat | tier | owner | playbook |', '|---|---|---|---|---|---|---|']
    if res:
        L[-2:-2] = [f'RESERVED SLOT (row 1, claim it FIRST every cycle until json_writes>=1): {act}. A cycle without this',
                    'stage_writer/JSON row claimed is refused by plans/context/claim_gate.py gate_json_slot().', '']
    for i, r in enumerate(nxt, 1):
        pb = playbook(r['family'], r['id'])
        if res and r is res:
            pb = "reserved slot: the row's own body; land JSON via plans/stage_inbox/<JOB-ID>/ (how-to plans/hq/lane_templates/NOEMA_STAGE_INBOX.md)"
        L.append(f"| {i} | {r['row']} | {r['id']} | {r['beat']} | {r.get('tier','')} | {r.get('owner_label') or r.get('owner','')} | {pb} |")
    if not dry: open(P + 'hq/NOEMA_NEXT.md', 'w').write('\n'.join(L) + '\n')
    if not dry: open(P + 'hq/NOEMA_NEXT.md', 'a').write('')
    print(f'RESERVED: {res["row"]} {res["id"]} {res["beat"]} ({act})' if res else f'RESERVED: none ({act})')
    print(f'skipped dead rows: {dict(skipped)}')
    print(f'NOEMA_NEXT: {len(nxt)} rows · takeover R60 done last hour {done_h}/10 (film-delta + genuine different-worker review flips only; hygiene/restate/duplicate = 0) · reviewed {rev_yes}/{rev_total} = {rev_pct}% (need >=5 at >=70%) · bar {bar} · {len(owned)} owned · pending split R {pend["ravi"]} / N {pend["noema"]}')


if __name__ == '__main__':
    main()
