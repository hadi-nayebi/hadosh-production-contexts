#!/usr/bin/env python3
"""Noema's next 12 rows (ALLOC-0031, Hadi 2026-12-12 00:30: allocate properly between Ravi and Noema).

  noema_next.py        -> writes plans/hq/NOEMA_NEXT.md (regenerated every TLDR run) and prints a summary line

Order: GAPCLOSE (B041-B048) first, then by tier T0..T4, then oldest row. Only status pending, owner noema,
no .claim lock. Each row names the playbook it runs under. Also prints her done-last-hour / owned and the
pending split ravi/noema, for the TLDR '🧑‍🏫 Noema:' line.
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
FROZEN = set() if _os.path.exists(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'units', 'unit-04', 'APPROVED.md')) else {f'B0{n}' for n in range(41, 49)}  # UNFREEZE-U04-0405: lifted on Unit 4 approval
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
    now = datetime.datetime.now(TZ)
    rows = []
    for p in glob.glob(P + 'jobs/ctx/*.md'):
        t = open(p, errors='replace').read(4000)
        if not t.startswith('---'): continue
        h = t.split('---', 2)[1]
        rows.append({k: fm(h, k) for k in ('id', 'row', 'beat', 'family', 'stage', 'status', 'owner', 'tier', 'updated', 'target_file', 'alloc', 'lane', 'waiting_for')} | {'p': p})
    pend = collections.Counter(r['owner'] for r in rows if r['status'] == 'pending')
    owned = [r for r in rows if r['owner'] == 'noema']
    done_h = 0
    for r in owned:
        if r['status'].startswith('done'):
            try:
                u = datetime.datetime.strptime(r['updated'][:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                done_h += (now - u).total_seconds() <= 3600
            except ValueError:
                pass
    # NOEMA-ROUTE-0030-3 (Ravi 2026-12-13 00:45 EST): never hand her a row on a frozen beat (B041–B048: she got
    # 6111 GAPCLOSE-B042-R) or on an old letter alias / MOVED tombstone (BEAT_IDS.md) — dead rows cost a cycle.
    skipped = collections.Counter()
    def _dead(r):
        b = (r['beat'] or '').strip()
        tf = r.get('target_file') or ''
        fam = r.get('family') or ''
        if fam.startswith('UPDF') and r.get('alloc') != 'ALLOC-1600': skipped['main-chat unit PDF'] += 1; return True      # main-chat PDF workers own these; ALLOC-1600 (Hadi 16:00) gives Noema UPDF rows 21888/12750/13342
        if JSON_GATE_ON and JSON_FAM.match(fam): skipped['JSON-COMPARTMENTS gate'] += 1; return True
        if fam == 'TX' and beatids.ID_FULL_RX.match(beatids.canon(b) or '') and int(beatids.canon(b)[1:4]) <= 65:
            skipped['locked transcript (ALT only)'] += 1; return True                     # Units 1-6 transcripts locked
        # ESC-QUEUE-REGEN-0240 (n-1177): a RANGE touching frozen beats (20308 beat
        # B037-B048, remainder frozen B041-B048) and any HELD row must never list;
        # the exact-beat check above let 20308 through at #4 in the 02:30 regen.
        if 'HELD' in (r.get('waiting_for') or '').upper(): skipped['held'] += 1; return True
        _nums=[int(x) for x in re.findall(r'B0*(\d{1,3})', b.upper())]
        if FROZEN and _nums and any(41 <= n <= 48 for n in range(min(_nums), max(_nums)+1)): skipped['frozen'] += 1; return True
        if b in FROZEN or (b[:4] in FROZEN and not b[4:5].isdigit()): skipped['frozen'] += 1; return True
        if b and beatids.is_old_alias(b): skipped['alias'] += 1; return True
        if tf:
            full = P.replace('plans/', '') + tf if tf.startswith('plans/') else P + tf
            m = re.search(r'context/(B\d{3}[a-z.0-9]*)\.(md|json)$', tf)
            if m and beatids.is_old_alias(m.group(1)): skipped['alias'] += 1; return True
            if os.path.isfile(full) and open(full, errors='replace').read(300).find('moved: true') >= 0:
                skipped['tombstone'] += 1; return True
        return False
    # LANES-1213 (Hadi 2026-12-13 16:11): her runway = lane: noema rows (plans/hq/LANES.md),
    # owner:noema still counts; held rows (waiting_for JSON-COMPARTMENTS/AUDIO-BASE-100) never listed.
    cand = [r for r in rows if (r['owner'] == 'noema' or r.get('lane') == 'noema') and r['status'] == 'pending'
            and 'JSON-COMPARTMENTS' not in (r.get('waiting_for') or '') and 'AUDIO-BASE-100' not in (r.get('waiting_for') or '')
            and not os.path.exists(r['p'] + '.claim') and not _dead(r)]
    # ESC-NOEMA-FLIPCREDIT-0744 (teamwork audit112): lane:noema rows owned by ravi/unclaimed earn
    # zero owner-noema flip credit (1640/6183/39611 flipped done owner:ravi, bar stayed 0/0), so
    # owner:noema rows sort FIRST; lane-only rows fill only after them and are labelled by owner.
    cand.sort(key=lambda r: (r['owner'] != 'noema', r['family'] != 'GAPCLOSE', r['tier'] or 'T9', int(r['row']) if (r['row'] or '').isdigit() else 999999))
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
         f'Noema: done last hour {done_h} / owned {len(owned)} · pending split ravi {pend["ravi"]} / noema {pend["noema"]}', '',
         '| # | row | id | beat | tier | owner | playbook |', '|---|---|---|---|---|---|---|']
    if res:
        L[-2:-2] = [f'RESERVED SLOT (row 1, claim it FIRST every cycle until json_writes>=1): {act}. A cycle without this',
                    'stage_writer/JSON row claimed is refused by plans/context/claim_gate.py gate_json_slot().', '']
    for i, r in enumerate(nxt, 1):
        pb = playbook(r['family'], r['id'])
        if res and r is res:
            pb = "reserved slot: the row's own body; land JSON via plans/stage_inbox/<JOB-ID>/ (how-to plans/hq/lane_templates/NOEMA_STAGE_INBOX.md)"
        L.append(f"| {i} | {r['row']} | {r['id']} | {r['beat']} | {r.get('tier','')} | {r.get('owner','')} | {pb} |")
    if not dry: open(P + 'hq/NOEMA_NEXT.md', 'w').write('\n'.join(L) + '\n')
    if not dry: open(P + 'hq/NOEMA_NEXT.md', 'a').write('')
    print(f'RESERVED: {res["row"]} {res["id"]} {res["beat"]} ({act})' if res else f'RESERVED: none ({act})')
    print(f'skipped dead rows: {dict(skipped)}')
    print(f'NOEMA_NEXT: {len(nxt)} rows · done last hour {done_h}/{len(owned)} owned · pending split R {pend["ravi"]} / N {pend["noema"]}')


if __name__ == '__main__':
    main()
