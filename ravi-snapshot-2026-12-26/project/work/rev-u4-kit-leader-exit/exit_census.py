#!/usr/bin/env python3
"""REV-U4-KIT-LEADER-EXIT census: every live leaders.json (unit*-build/**) and spec-rows fill row that declares a
leader exit; count exit shapes OUTSIDE the claimed set {frame:int, frames:int>=1, mode?:'fade'} and run every live
leader item through leader_rig.validate_leader_spec (ends faked) to show what the C1 build will meet."""
import glob, json, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import leader_rig as LR


class O:
    def __init__(self, n): self.name = n


def in_set(ex):
    return (isinstance(ex, dict) and set(ex) <= {'frame', 'frames', 'mode'} and ex.get('mode', 'fade') == 'fade'
            and all(isinstance(ex.get(k), int) and not isinstance(ex.get(k), bool) for k in ('frame', 'frames'))
            and ex['frames'] >= 1)


files = sorted(glob.glob(os.path.join(PROJ, 'unit*-build', '**', 'leaders.json'), recursive=True))
items = exits = outside = 0
validate_refused = []
for f in files:
    try:
        d = json.load(open(f))
    except Exception as e:
        print('UNREADABLE', os.path.relpath(f, PROJ), e); continue
    for lst in ('items', 'more_items'):
        for it in d.get(lst) or []:
            if not isinstance(it, dict):
                continue
            items += 1
            if 'exit' in it:
                exits += 1
                if not in_set(it['exit']):
                    outside += 1; print('OUTSIDE', os.path.relpath(f, PROJ), it.get('id'), it['exit'])
            ends = {it[k]['obj']: O(it[k]['obj']) for k in ('from', 'to') if isinstance(it.get(k), dict) and 'obj' in it[k]}
            try:
                LR.validate_leader_spec(it, ends)
            except ValueError as e:
                validate_refused.append((os.path.relpath(f, PROJ), str(e)))
rows = 0
for f in glob.glob(os.path.join(PROJ, 'unit*-build', 'spec-rows*.json')):
    s = json.load(open(f))
    for r in (s.get('entries') or s.get('rows') or []) if isinstance(s, dict) else []:
        if isinstance(r, dict) and isinstance(r.get('value'), dict) and 'exit' in r['value'] and 'leaders' in str(r.get('target')):
            rows += 1
            if not in_set(r['value']['exit']):
                outside += 1; print('OUTSIDE row', os.path.relpath(f, PROJ), r.get('select'), r['value']['exit'])
print('leaders.json files %d, leader items %d, items declaring exit %d, fill rows declaring leader exit %d'
      % (len(files), items, exits, rows))
for f, e in validate_refused:
    print('VALIDATE-REFUSED (pre-existing, not exit)' if 'exit' not in e else 'VALIDATE-REFUSED exit', f, '|', e)
print('count_outside %d' % outside)
