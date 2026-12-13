#!/usr/bin/env python3
"""Queue tiers (Hadi 2026-12-11 20:07): T0 SKEL -> T1 ATOM -> T2 RECIPE -> T3 vertical PLAN/EXEC/VERIFY -> T4 OBSERVE.

  queue_tiers.py            -> writes plans/jobs/QUEUE_TIERS.md (generated view; regenerate every run)
  queue_tiers.py --stamp    -> also adds a `tier:` line to the front matter of pending/claimed/running
                               job files that lack one (front matter only, body untouched)
Slots are shared, never all on one tier: vertical B036-B040 >=2, T0/T1 build >=2, T2 recipe >=1, T4 fills the rest.
"""
import os, re, sys, glob, collections, datetime
from zoneinfo import ZoneInfo
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
J = P + 'jobs/ctx/'
OPEN = {'pending', 'claimed', 'running', 'waiting-context'}


def fm(t, k):
    m = re.search(rf'^{k}:\s*(.*)$', t, re.M)
    return m.group(1).strip().strip('"') if m else ''


def tier_of(fam, jid, stage):
    f, i = fam.upper(), jid.upper()
    if f == 'REF' or i.startswith('REF-U'):  # PIPELINE v2 (Hadi 2026-12-13 07:09): unit reference layer = verification source
        return 'T1'
    if i.startswith('ASSET-U'):  # PIPELINE v2: asset from a STAMPED unit-PDF panel (playbooks/ASSET-FROM-PANEL.md)
        return 'T1'
    if f.startswith('SKEL') or i.startswith('SKEL-'):
        return 'T0'
    if f.startswith('AUDIO') or i.startswith('AUDIO-U') or i.startswith('AUDIO-B'):  # AUDIO LAYER FIRST (Hadi 2026-12-13 14:04): unit compartments + per-beat takes/pauses, live
        return 'T0'
    if f == 'LAYER-BG' or i.startswith('LAYER-BG-'):  # LAYER 1 BACKGROUND (Hadi 2026-12-13 15:18): foundational layer right after audio, plans/context/LAYER1_BACKGROUND.md
        return 'T0'
    if f.startswith('ATOM') or i.startswith('ATOM-') or f.startswith('LAYER') or i.startswith('LAYER-'):
        return 'T1'
    if f == 'TX' or i.startswith('TX-'):  # transcript atoms (Hadi 21:10), plan/execute/verify all T1
        return 'T1'
    if f in ('UPDF-APPLY', 'UPDF-VERIFY'):  # approved-unit apply/verify (Hadi 13:46, playbooks/UNIT.md): learning share, <=1 slot
        return 'T1'
    if f == 'UPDF-ALT':  # alternate unit PDFs fill idle slots only
        return 'T4'
    if f.startswith('UPDF-'):  # unit PDF creation/iteration (FRAMES/DESC/PANELS/COMIC/BUILD/ITER)
        return 'T2'
    if f == 'ALT' or i.startswith('ALT-'):  # A/B versions (Hadi 21:29, playbooks/ALT.md): ADD/SELECT/MERGE/SEQUENCE/DROP all T1
        return 'T1'
    if f.startswith('RECIPE') or i.startswith('RECIPE-') or i.endswith('-PASTE'):
        return 'T2'
    if stage in ('plan', 'execute', 'verify', 'condense') or f in ('PLAN', 'EXEC', 'EXECUTE', 'VERIFY', 'CONDENSE', 'PLAN-VERT'):
        return 'T3'
    return 'T4'


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _canon_beats(v):
    """BEAT-IDS-2308: show old letter aliases as their point ids (B094j -> B094.10)."""
    try:
        import beatids
        return beatids.ID_RX.sub(lambda m: beatids.canon(m.group(0)), v or '')
    except ImportError:
        return v


def main():
    stamp = '--stamp' in sys.argv
    rows = []
    for f in sorted(glob.glob(J + '*.md')):
        t = open(f, encoding='utf-8', errors='replace').read()
        if not t.startswith('---'):
            continue
        st = fm(t, 'status')
        if st not in OPEN and not (st == 'waiting-hadi' and fm(t, 'family').upper().startswith('UPDF')):
            continue
        jid, fam, stage = fm(t, 'id'), fm(t, 'family'), fm(t, 'stage')
        tier = fm(t, 'tier') or tier_of(fam, jid, stage)
        if fam.upper() in ('TX', 'ALT'):
            tier = 'T1'
        if fm(t, 'pipeline') == 'SKEL-U':  # PIPELINE v2: TX-UNN-LOCK row carrying the unit skeleton scope = T0
            tier = 'T0'
        if stage == 'verify' and fam.upper().startswith('LAYER'):
            tier = 'T1'
        if stamp and not fm(t, 'tier'):
            end = t.index('\n---', 3)
            t2 = t[:end] + f'\ntier: {tier}' + t[end:]
            open(f, 'w', encoding='utf-8').write(t2)
        rows.append((tier, st, fm(t, 'owner'), fam, jid, _canon_beats(fm(t, 'beat')), os.path.basename(f)[:-3]))
    c = collections.Counter(r[0] for r in rows)
    byst = collections.Counter((r[0], r[1]) for r in rows)
    byown = collections.Counter((r[0], r[2]) for r in rows)
    now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
    names = {'T0': 'AUDIO-U##/AUDIO-B### + LAYER-BG-U## (layer 1 background, LAYER1_BACKGROUND.md) + SKEL / SKEL-U — audio layer first: unit compartments, one take per beat, pause values, one music bed, pushed LIVE (Hadi 2026-12-13 14:04)', 'T1': 'ATOM/LAYER/TX/ALT — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot; ALT = A/B versions, playbooks/ALT.md)',
             'T2': 'RECIPE — rows closing plan-ready', 'T3': 'vertical PLAN/EXECUTE/VERIFY', 'T4': 'breadth OBSERVE'}
    out = [f'# QUEUE_TIERS — generated {now} EST by context/queue_tiers.py (do not hand-edit; regenerate each run)', '',
           'Slots shared (Hadi 20:07): vertical B036–B040 ≥2 · T0/T1 build ≥2 · TX transcript ≥1 (Hadi 21:10) · T2 recipe ≥1 (incl. UPDF unit-PDF creation, playbooks/UNIT.md) · UPDF-APPLY/VERIFY ≤1 slot (learning share, Hadi 13:46) · UPDF-ALT only in idle slots · T4 OBSERVE fills the rest. Claim the oldest row in a tier first.', '',
           '| tier | what | open | pending | waiting-context | claimed/running | ravi | noema |', '|---|---|---|---|---|---|---|---|']
    for k in ['T0', 'T1', 'T2', 'T3', 'T4']:
        out.append(f"| {k} | {names[k]} | {c[k]} | {byst[(k,'pending')]} | {byst[(k,'waiting-context')]} | {byst[(k,'claimed')]+byst[(k,'running')]} | {byown[(k,'ravi')]} | {byown[(k,'noema')]} |")
    out.append(f'| all | | {len(rows)} | | | | | |')
    out += ['', 'waiting-context = PLAN-ATOM/LAYER rows short of context (waiting_for: names the row/gap); context/rail_scan.py resumes them each cycle when it lands.']
    for k in ['T0', 'T1', 'T2', 'T3']:
        sel = [r for r in rows if r[0] == k]
        if not sel:
            continue
        out += ['', f'## {k} — {names[k]} (first 60 by row)', '', '| row | id | beat | status | owner |', '|---|---|---|---|---|']
        for r in sorted(sel, key=lambda r: r[6])[:60]:
            out.append(f'| {r[6]} | {r[4]} | {r[5]} | {r[1]} | {r[2]} |')
    pv = [r for r in rows if r[4].startswith(('REF-U', 'ASSET-U')) or r[3].upper() == 'REF']
    pv += [r for r in rows if r[0] == 'T0' and r[3].upper() == 'TX']
    out += ['', '## PIPELINE v2 — REF → SKEL-U → UPDF → ASSET → LAYER/APPLY (Hadi 2026-12-13 07:09, plans/hq/PIPELINE_V2.md)', '',
            'Slot order every cycle: 1 SKEL-U (T0 TX-UNN-LOCK rows) · 1 REF · 1 UPDF (unit PDF in unit order) · 1 APPLY/ASSET (stamped units only). Parked T4 observe rows return only when a REF.md names their gap.', '',
            '| row | id | family | tier | status | owner |', '|---|---|---|---|---|---|']
    out += [f'| {r[6]} | {r[4]} | {r[3]} | {r[0]} | {r[1]} | {r[2]} |' for r in sorted(pv, key=lambda r: int(r[6]) if r[6].isdigit() else 0)]
    fam4 = collections.Counter(r[3] for r in rows if r[0] == 'T4')
    tx = [r for r in rows if r[3].upper() == 'TX']
    out += ['', '## TX — transcript line atoms (Hadi 21:10, playbooks/TX.md; ≥1 slot every cycle)', '',
            f"open {len(tx)} · pending {sum(r[1]=='pending' for r in tx)} · ravi {sum(r[2]=='ravi' for r in tx)} · noema {sum(r[2]=='noema' for r in tx)} · next: " + ', '.join(f'{r[6]} {r[4]}' for r in sorted(tx, key=lambda r: int(r[6]) if r[6].isdigit() else 0)[:6])]
    alt = [r for r in rows if r[3].upper() == 'ALT']
    out += ['', '## ALT — A/B versions in the video (Hadi 21:29, playbooks/ALT.md; TX change -> ALT-ADD, never a replacement)', '',
            f"open {len(alt)} · pending {sum(r[1]=='pending' for r in alt)} · next: " + (', '.join(f'{r[6]} {r[4]}' for r in sorted(alt, key=lambda r: int(r[6]) if r[6].isdigit() else 0)[:6]) or '—')]
    up = [r for r in rows if r[3].upper().startswith('UPDF')]
    out += ['', '## UPDF — unit PDF storyboards (Hadi 2026-12-12 13:46, playbooks/UNIT.md): Unit N+1 build rows T2 · approved-unit APPLY/VERIFY T1 capped at 1 slot · ALT T4 idle only', '',
            '| row | id | family | tier | status | owner |', '|---|---|---|---|---|---|']
    out += [f'| {r[6]} | {r[4]} | {r[3]} | {r[0]} | {r[1]} | {r[2]} |' for r in sorted(up, key=lambda r: r[6])]
    out += ['', '## T4 by family', '', ' · '.join(f'{k} {v}' for k, v in fam4.most_common())]
    open(P + 'jobs/QUEUE_TIERS.md', 'w').write('\n'.join(out) + '\n')
    print(dict(c), len(rows))


if __name__ == '__main__':
    main()
