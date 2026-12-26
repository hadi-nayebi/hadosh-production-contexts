#!/usr/bin/env python3
"""Group locked beats into combined Chatterbox requests (plan only, no spend).
Rules (BATCH-PIPELINE.md §2):
 - consecutive beats in locked play order, never across units;
 - estimated speech <= CAP_S (30 s; upstream Chatterbox stops at 1000 speech
   tokens = 40 s per call) counting 0.5 s per beat junction, and <= CAP_CH chars;
 - one settings profile per request (house recipe);
 - SOLO request: the deliberate trail-off B103 (no full stop, would run on);
 - HELD: B078 (wording question) with its neighbour B072 riding along;
 - questions, coinages, foreign words and short lines stay in their combined request (their
   delivery is driven by the text itself; extra solo candidates only on failure).
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CAP_S, CAP_CH, CAND = 30.0, 480, 3
SOLO = {'B103': 'deliberate trail-off: ends without a full stop, so it cannot run on into the next beat'}
HOLD = {'B078': 'held for Hadi\'s "home"/"floor area" answer'}
HOLD_WITH = {'B072': 'B078'}   # B072 is generated together with B078 once B078 is answered
PRICE = 0.025

def plan():
    units = json.load(open(os.path.join(HERE, 'beats.json')))
    out = {}
    for u, beats in units.items():
        reqs = []; cur = []
        def flush():
            nonlocal cur
            if cur: reqs.append(dict(kind='combined' if len(cur) > 1 else 'single', beats=cur)); cur = []
        for b in beats:
            if b['beat'] in HOLD_WITH:
                flush(); cur = [b]; continue
            if cur and cur[-1]['beat'] in HOLD_WITH and b['beat'] in HOLD:
                reqs.append(dict(kind='held', beats=cur + [b], why=HOLD[b['beat']] + '; ' + cur[-1]['beat'] + ' rides with it'))
                cur = []; continue
            if b['beat'] in HOLD or b['beat'] in SOLO:
                flush()
                reqs.append(dict(kind='held' if b['beat'] in HOLD else 'solo', beats=[b],
                                 why=HOLD.get(b['beat']) or SOLO[b['beat']]))
                continue
            est = sum(x['target'] for x in cur) + 0.5 * len(cur) + b['target']
            ch = sum(len(x['text']) + 1 for x in cur) + len(b['text'])
            if cur and (est > CAP_S or ch > CAP_CH): flush()
            cur.append(b)
        flush()
        for i, r in enumerate(reqs, 1):
            r['id'] = 'U%02d-R%02d' % (int(u), i)
            r['chars'] = sum(len(x['text']) for x in r['beats']) + len(r['beats']) - 1
            r['est_s'] = round(sum(x['target'] for x in r['beats']) + 0.5 * (len(r['beats']) - 1), 1)
            r['beat_ids'] = [x['beat'] for x in r['beats']]
        out[u] = reqs
    return out

if __name__ == '__main__':
    p = plan()
    json.dump(p, open(os.path.join(HERE, 'batch-plan.json'), 'w'), indent=1)
    tot = dict(req=0, held=0)
    for u, reqs in p.items():
        live = [r for r in reqs if r['kind'] != 'held']
        print(f"Unit {u}: {len(live)} requests (+{len(reqs)-len(live)} held), x{CAND} candidates = "
              f"{len(live)*CAND} calls = ${len(live)*CAND*PRICE:.2f}; max {max(r['est_s'] for r in reqs)} s / {max(r['chars'] for r in reqs)} ch")
        for r in reqs:
            print('  ', r['id'], r['kind'], r['est_s'], 's', r['chars'], 'ch', ' '.join(r['beat_ids']))
        tot['req'] += len(live); tot['held'] += len(reqs) - len(live)
    print('TOTAL', tot, 'calls x3 =', tot['req']*CAND, '$%.2f' % (tot['req']*CAND*PRICE))
