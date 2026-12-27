"""U4-C2-ROWS-REDO: rewrite the NE-4 splice entries of unit4-build/spec-c2-fill.json with ne4_carry.carry.
Input is always the pre-redo fill backup (work/u4-c2-rows-redo/backup/spec-c2-fill.json, SHA in backup/SHA256SUMS),
so a re-run is idempotent. Every other entry is copied byte-for-byte (asserted).
cwd PROJ: render-slot/cpulock --job U4-C2-ROWS-REDO -- nice -n 15 python3 work/u4-c2-rows-redo/redo_fill.py
"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ne4_carry as C

PROJ = C.PROJ
SRC = os.path.join(HERE, 'backup', 'spec-c2-fill.json')
DST = os.path.join(PROJ, 'unit4-build', 'spec-c2-fill.json')

fill = json.load(open(SRC))
base = C.base_look()['params']
new = copy.deepcopy(fill)
n_ev = n_hold = n_sp = 0
for e, e0 in zip(new['entries'], fill['entries']):
    if e['op'] != 'splice_keys':
        assert e == e0
        continue
    n_sp += 1
    s = e['select']
    bk = C.find(base, s['owner'], s['path'], s['index'])['keys']
    lo, hi = e0['window']
    keys, win, notes = C.carry(e0['value'], bk, lo, hi, '%s %s[%d]' % (s['owner'], s['path'], s['index']))
    e['value'] = keys; e['window'] = win
    ev = [n for n in notes if 'event' in n]; hd = [n for n in notes if 'hold' in n]
    n_ev += len(ev); n_hold += len(hd)
    if notes:
        e['carried'] = notes
        add = []
        if ev:
            add.append('v3 event(s) inside the window carried, re-based on the plan state (%s)' %
                       ', '.join('f%d-%d' % tuple(map(int, n['event'])) for n in ev))
        if hd:
            add.append('C2/C3 boundary hold: f%d keeps the plan value, f%d returns to the v3 value (C3 colour is a C3 row, '
                       'open question owned by U4-GEN-C2 until a U4-GEN-C3 job exists, then Hadi)' % tuple(map(int, hd[0]['hold'])))
        e['reason'] = e0['reason'] + ' | U4-C2-ROWS-REDO: ' + '; '.join(add)
    print('%-34s %-44s %d keys %2d -> %2d window %s events %s hold %s' % (
        s['owner'], s['path'], s['index'], len(e0['value']), len(keys), win,
        [tuple(map(int, n['event'])) for n in ev], [tuple(map(int, n['hold'])) for n in hd]), flush=True)
new['redo'] = {'job': 'U4-C2-ROWS-REDO', 'source_fill_sha256': 'backup/SHA256SUMS', 'rule': 'work/u4-c2-rows-redo/ne4_carry.py'}
json.dump(new, open(DST, 'w'), indent=1, default=float)
print('SPLICE ENTRIES', n_sp, 'EVENTS CARRIED', n_ev, 'HOLDS ADDED', n_hold, 'wrote', DST)
