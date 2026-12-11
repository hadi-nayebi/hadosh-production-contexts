#!/usr/bin/env python3
"""apply_pln_b016_020.py <worktree> — PLN-b016-020 execution list steps 1-16 (step 17 = validate + re-run).

Idempotent, keyed by node id. Each step: if already NEW -> skip; else assert the OLD value from the plan, write NEW.
Files: root (teaching clock), fragments b011-015 (folding-rule, numerals, equal-unit-rule), b016-020, b031-035.
Executor a81cfa16, job J0005.
"""
import json, sys, os

WT = sys.argv[1]
P = {
    'root': 'system/scenes/section-zero-b001-035.final.json',
    'b011': 'system/scenes/section-zero/b011-015.json',
    'b016': 'system/scenes/section-zero/b016-020.json',
    'b031': 'system/scenes/section-zero/b031-035.json',
}
D = {k: json.load(open(os.path.join(WT, p))) for k, p in P.items()}
ORIG = {k: json.dumps(v, ensure_ascii=False, indent=1) + '\n' for k, v in D.items()}
LOG = []
EPS = 2e-4


def log(step, msg):
    LOG.append(f'step {step}: {msg}')


def walk(n):
    if isinstance(n, dict):
        if 'id' in n:
            yield n
        for v in n.values():
            yield from walk(v)
    elif isinstance(n, list):
        for v in n:
            yield from walk(v)


def find(fk, nid, required=True):
    hits = [n for n in walk(D[fk]) if n.get('id') == nid]
    assert len(hits) <= 1, f'duplicate id {nid} in {fk}'
    if not hits:
        assert not required, f'node {nid} not found in {fk}'
        return None
    return hits[0]


def exists_anywhere(nid):
    return any(n.get('id') == nid for k in D for n in walk(D[k]))


def remove(fk, nid):
    """Remove the dict with this id (and its subtree) from whatever list holds it. Returns True if removed."""
    def rec(n):
        if isinstance(n, dict):
            for v in n.values():
                if rec(v):
                    return True
        elif isinstance(n, list):
            for i, v in enumerate(n):
                if isinstance(v, dict) and v.get('id') == nid:
                    del n[i]
                    return True
                if rec(v):
                    return True
        return False
    return rec(D[fk])


def feq(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < EPS
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(feq(x, y) for x, y in zip(a, b))
    return a == b


def keq(k, t, v):
    """key k has time t and value v (mode ignored)."""
    return feq(k[0], t) and feq(k[1], v)


# ---------- step 1: folding-rule (b011-015) ----------
n = find('b011', 'folding-rule')
NEW1 = [[80.9533333333, 1], [81.2033333333, 0]]
if 'x' not in n['tracks'] and feq(n['tracks'].get('opacity'), NEW1):
    log(1, 'already new, skip')
else:
    x = n['tracks']['x']
    assert keq(x[0], 80.9533333333, 0) and feq(x[-1][1], 1020), 'step1 old x mismatch'
    assert 'opacity' not in n['tracks']
    del n['tracks']['x']
    n['tracks']['opacity'] = NEW1
    log(1, 'deleted x (0->1020 slide over the rim), added opacity fade 80.9533->81.2033')

# ---------- step 2: numerals + equal-unit-rule (b011-015) ----------
FADE = [[["size-suppose", -0.17], 1], [["size-suppose", 0.08], 0]]
for nid, cue in (('yacht-numeral', 'value-4'), ('canoe-numeral', 'value-2'), ('galleon-numeral', 'value-8')):
    n = find('b011', nid)
    op = n['tracks']['opacity']
    if len(op) >= 2 and feq(op[-2:], FADE):
        log(2, f'{nid} already new, skip')
    else:
        assert feq(op[-1], [[cue, 0.075], 1]), f'step2 {nid} old opacity mismatch'
        op.extend(json.loads(json.dumps(FADE)))
        log(2, f'{nid} opacity + fade-out to [size-suppose,0.08]')
n = find('b011', 'equal-unit-rule')
if feq(n['tracks'].get('opacity'), FADE):
    log(2, 'equal-unit-rule already new, skip')
else:
    assert 'opacity' not in n['tracks'], 'step2 equal-unit-rule has opacity'
    n['tracks']['opacity'] = json.loads(json.dumps(FADE))
    log(2, 'equal-unit-rule opacity fade-out added')

# ---------- step 3: ordinal-guide + shadow (b016-020) ----------
n = find('b016', 'ordinal-guide')
NEWY = [[["size-suppose", 0.08], 421], [["size-suppose", 0.43], 409]]
NEWO = [[["size-suppose", 0.08], 0], [["size-suppose", 0.38], 1]]
if 'x' not in n['tracks'] and feq(n['tracks'].get('y'), NEWY) and feq(n['tracks'].get('opacity'), NEWO):
    log(3, 'ordinal-guide already new, skip')
else:
    assert feq(n['tracks']['y'], [["size-more", 755], [["size-suppose", 0.03], 409]]), 'step3 old y mismatch'
    assert n['box'][0] == 298
    del n['tracks']['x']
    n['tracks']['y'] = NEWY
    n['tracks']['opacity'] = NEWO
    log(3, 'ordinal-guide: x deleted (box 298), y 421->409, opacity 0->1 in place')
n = find('b016', 'ordinal-guide-shadow')
t = n['tracks']
if t.get('x') == 1.5 and t.get('y') == 3.0 and t.get('blur') == 1.5:
    log(3, 'shadow already new, skip')
else:
    assert feq(t['x'], [["size-more", 6], [["size-suppose", 0.03], 1.5]]), 'step3 shadow x'
    assert feq(t['y'], [["size-more", 12], [["size-suppose", 0.03], 3.0]]), 'step3 shadow y'
    assert feq(t['blur'], [["size-more", 4], [["size-suppose", 0.03], 1.5]]), 'step3 shadow blur'
    t['x'], t['y'], t['blur'] = 1.5, 3.0, 1.5
    log(3, 'shadow x/y/blur -> constants 1.5/3.0/1.5')

# ---------- step 4: delete nodes (b016-020) ----------
DEL4 = ['trial-spring-die', 'trial-left-mark', 'trial-right-mark', 'trial-ceramic-contact',
        'trial-telescoping-pickup', 'trial-brass-shoe', 'era-reading-groove', 'era-groove-reflection']
for nid in DEL4:
    if remove('b016', nid):
        log(4, f'deleted {nid}')
    else:
        log(4, f'{nid} already absent')
for nid in DEL4:
    assert not exists_anywhere(nid), f'step4 {nid} still present'

# ---------- step 5: trial-single-word-carriage .x/.y ----------
n = find('b016', 'trial-single-word-carriage')
APP5 = [[97.3333, -100], [98.9, -100], [99.75, 52], [100.8, 52], [101.3, 0]]
x = n['tracks']['x']
if 'y' not in n['tracks'] and len(x) >= 6 and feq(x[-5:], APP5) and keq(x[-6], 96.2167, 0):
    log(5, 'already new, skip')
else:
    assert any(keq(k, 96.2167, 0) for k in x), 'step5 key [96.2167,0] missing'
    assert 'y' in n['tracks']
    del n['tracks']['y']
    n['tracks']['x'] = [k for k in x if k[0] <= 96.2167 + EPS] + json.loads(json.dumps(APP5))
    log(5, f'y deleted; x keys t>96.2167 deleted ({len(x)}->{len(n["tracks"]["x"])} keys) and trial keys appended')

# ---------- step 6: ordinal-index .x ----------
n = find('b016', 'ordinal-index')
APP6 = [[97.3333, 560], [98.9, 560], [99.75, 712], [100.8, 712], [101.3, 660]]
x = n['tracks']['x']
if len(x) >= 6 and feq(x[-5:], APP6) and keq(x[-6], 96.2167, 660.0):
    log(6, 'already new, skip')
else:
    assert any(keq(k, 96.2167, 660.0) for k in x), 'step6 key [96.2167,660] missing'
    assert keq(x[-1], 107.0, 660), 'step6 last key not [107.0,660]'
    n['tracks']['x'] = [k for k in x if k[0] <= 96.2167 + EPS] + json.loads(json.dumps(APP6))
    log(6, f'x keys t>96.2167 deleted ({len(x)}->{len(n["tracks"]["x"])}) and left 560 / right 712 / return 660 appended')

# ---------- step 7: registered-stop-galleon .opacity ----------
n = find('b016', 'registered-stop-galleon')
if 'opacity' not in n['tracks']:
    log(7, 'already new, skip')
else:
    op = n['tracks']['opacity']
    assert len(op) == 4 and op[0][0][0] == 'trial-pickup' and op[-1][0][0] == 'recap-and', 'step7 old opacity mismatch'
    del n['tracks']['opacity']
    log(7, 'opacity track deleted (constant 1)')

# ---------- step 8: arrows ----------
n = find('b016', 'era-travel-left')
APPL = [[97.3333, 1.0], [97.5333, 0.0]]
sx = n['tracks']['stretchX']
if 'stretchY' not in n['tracks'] and feq(sx[-2:], APPL) and keq(sx[-3], 95.3, 1.0):
    log(8, 'left already new, skip')
else:
    kept = [k for k in sx if k[0] <= 95.3 + EPS]
    assert keq(kept[-1], 95.3, 1.0), 'step8 left last kept key mismatch'
    assert 'stretchY' in n['tracks']
    n['tracks']['stretchX'] = kept + json.loads(json.dumps(APPL))
    del n['tracks']['stretchY']
    log(8, 'left wing: shrink deleted, closes 97.3333->97.5333; stretchY deleted')
n = find('b016', 'era-travel-right')
APPR = [[96.0, 1.0], [96.2, 0.0], [98.7, 0.0], [98.9, 1.0], [99.75, 1.0], [99.95, 0.0]]
sx = n['tracks']['stretchX']
if feq(sx[-6:], APPR) and keq(sx[-7], 95.3, 1.0):
    log(8, 'right already new, skip')
else:
    kept = [k for k in sx if k[0] <= 95.3 + EPS]
    assert keq(kept[-1], 95.3, 1.0), 'step8 right last kept key mismatch'
    n['tracks']['stretchX'] = kept + json.loads(json.dumps(APPR))
    log(8, 'right wing: close 96.0-96.2, reopen 98.7-98.9, close 99.75-99.95')

# ---------- step 9: recap-recognized-yacht ----------
n = find('b016', 'recap-recognized-yacht')
NEW9 = [[["recap-identify", 0.0667], 0], [["recap-identify", 0.07], 1, "hold"],
        [["recap-and", 0.04], 1], [["recap-and", 0.0433], 0, "hold"]]
WHY9 = "cut on action: plate swaps on the frame the 4 tag lands/lifts; a cross-fade dipped text contrast to 3.6:1 (WCAG 1.4.3)"
if feq(n['tracks']['opacity'], NEW9) and n.get('deliberateCut') == WHY9:
    log(9, 'already new, skip')
else:
    assert feq(n['tracks']['opacity'], [["recap-identify", 0], [["recap-identify", 0.17], 1],
                                        [["recap-and", 0.04], 1], [["recap-and", 0.24], 0]]), 'step9 old opacity mismatch'
    n['tracks']['opacity'] = NEW9
    n['deliberateCut'] = WHY9
    log(9, 'opacity cross-fades -> hold cuts; deliberateCut added')

# ---------- step 10: register in place ----------
n = find('b016', 'recap-order-register')
NEW10O = [[["recap-assign", 0.12], 0], [["recap-assign", 0.42], 1]]
t = n['tracks']
if t.get('x') == 0 and t.get('y') == 53 and feq(t.get('opacity'), NEW10O):
    log(10, 'register already new, skip')
else:
    assert feq(t['y'][0], [["recap-assign", 0.12], 430]), 'step10 old y mismatch'
    t['x'], t['y'], t['opacity'] = 0, 53, NEW10O
    log(10, 'register: x 0, y 53 constant, opacity 0->1 (fade in place)')
n = find('b016', 'recap-register-shadow')
t = n['tracks']
if t.get('x') == 55 and t.get('y') == 2 and t.get('blur') == 1.5:
    log(10, 'register shadow already new, skip')
else:
    assert feq(t['x'], [[["recap-assign", 0.12], 64], [["recap-assign", 1.01], 55]]), 'step10 shadow x'
    assert feq(t['y'], [[["recap-assign", 0.12], 11], [["recap-assign", 1.01], 2]]), 'step10 shadow y'
    assert feq(t['blur'], [[["recap-assign", 0.12], 5], [["recap-assign", 1.01], 1.5]]), 'step10 shadow blur'
    t['x'], t['y'], t['blur'] = 55, 2, 1.5
    log(10, 'register shadow x/y/blur -> constants 55/2/1.5')

# ---------- step 11: rim reads + reader overshoot ----------
for nid in ('recap-rim-read-canoe', 'recap-rim-read-yacht', 'recap-rim-read-galleon'):
    log(11, f'deleted {nid}' if remove('b016', nid) else f'{nid} already absent')
    assert not exists_anywhere(nid)
n = find('b016', 'recap-reader')
NEW11 = [["recap-size", -32], [["recap-size", 0.22], 0]]
if feq(n['tracks']['x'], NEW11):
    log(11, 'recap-reader already new, skip')
else:
    assert feq(n['tracks']['x'], [["recap-size", -32], [["recap-size", 0.22], 0], [["recap-contact-galleon", 0.08], 0],
                                  [["recap-contact-galleon", 0.49], 38], ["closing-galleon", 38],
                                  [["closing-galleon", 0.46], 0]]), 'step11 old reader x mismatch'
    n['tracks']['x'] = NEW11
    log(11, 'recap-reader x: 38 px overshoot/return deleted')
assert find('b016', 'recap-reader-index') is not None

# ---------- step 12: keeper / leaf / folio shadow ----------
n = find('b016', 'closing-keeper')
NEW12 = [["closing-size", 0.74], [["closing-size", 0.4], 1]]
if feq(n['tracks']['brightness'], NEW12):
    log(12, 'keeper already new, skip')
else:
    assert feq(n['tracks']['brightness'], [["closing-size", 0.74], [["closing-size", 0.29], 1.07],
                                           [["closing-size", 0.4], 1]]), 'step12 keeper old'
    n['tracks']['brightness'] = NEW12
    log(12, 'keeper brightness overshoot 1.07 removed')
for nid in ('era-dated-leaf', 'era-folio-shadow'):
    n = find('b016', nid)
    tr = n['tracks']['turn']
    if keq(tr[-1], 118.0333333, 0) and not any(keq(k, 118.2733333, 18.5) for k in tr):
        log(12, f'{nid} turn already new, skip')
    else:
        assert keq(tr[-3], 118.0333333, 0) and keq(tr[-2], 118.2733333, 18.5) and keq(tr[-1], 118.6433333, 0), f'step12 {nid} turn old'
        del tr[-2:]
        log(12, f'{nid} turn flutter keys deleted')
n = find('b016', 'era-folio-shadow')
y = n['tracks']['y']
if not any(keq(k, 118.2733333, -41) for k in y) and not any(keq(k, 118.6433333, -46) for k in y):
    log(12, 'folio shadow y already new, skip')
else:
    assert keq(y[-2], 118.2733333, -41) and keq(y[-1], 118.6433333, -46), 'step12 shadow y old'
    del y[-2:]
    log(12, 'folio shadow y keys 118.2733/118.6433 deleted')
b = n['tracks']['blur']
if feq(b[-1], ['closing-era', 1.6]):
    log(12, 'folio shadow blur already new, skip')
else:
    assert feq(b[-3], ['closing-era', 1.6]) and len(b) >= 3 and feq(b[-2], [['closing-era', 0.24], 3.2]) \
        and feq(b[-1], [['closing-era', 0.61], 1.6]), 'step12 shadow blur old'
    del b[-2:]
    log(12, 'folio shadow blur: 2 keys after closing-era deleted')
n = find('b016', 'era-dated-leaf')
b = n['tracks']['brightness']
if feq(b[-1], ['closing-era', 1]):
    log(12, 'leaf brightness already new, skip')
else:
    assert feq(b[-4], ['closing-era', 1]) and feq(b[-3], [['closing-era', 0.18], 1.1]) \
        and feq(b[-2], [['closing-era', 0.43], 1.1]) and feq(b[-1], [['closing-era', 0.68], 1]), 'step12 leaf brightness old'
    del b[-3:]
    log(12, 'leaf brightness: 3 keys after closing-era deleted')

# ---------- step 13: pulse-guide-b017 ----------
SIG = D['b016']['signals']
S13 = {"type": "pulse", "at": [95.692], "amount": 0.1, "attack": 0.15, "release": 0.2,
       "mention": "B017 \"this SIZE line\"",
       "sync": "peak = onset 95.862 \u2212 20 ms (vosk + energy onset of placed clip v17)"}
ADD13 = {"base": 1, "add": [{"signal": "pulse-guide-b017", "out": "scale", "gain": 1}]}
for nid in ('ordinal-guide-body', 'ordinal-guide-shadow'):
    assert find('b016', nid)
if SIG.get('pulse-guide-b017') == S13:
    log(13, 'signal already new, skip')
else:
    assert 'pulse-guide-b017' not in SIG and not any('pulse-guide-b017' in D[k].get('signals', {}) for k in D)
    SIG['pulse-guide-b017'] = S13
    log(13, 'signal pulse-guide-b017 added (b016-020 signals)')
for nid in ('ordinal-guide-body', 'ordinal-guide-shadow'):
    n = find('b016', nid)
    if n.get('origin') == [0.5, 0.5] and n['tracks'].get('stretchY') == ADD13:
        log(13, f'{nid} already new, skip')
    else:
        assert 'stretchY' not in n['tracks'] and 'scale' not in n['tracks'] and 'origin' not in n, f'step13 {nid} old'
        n['origin'] = [0.5, 0.5]
        n['tracks']['stretchY'] = json.loads(json.dumps(ADD13))
        log(13, f'{nid} origin [0.5,0.5] + stretchY pulse')

# ---------- step 14: pulse-galleon-b020 ----------
S14 = {"type": "pulse", "at": [119.13], "amount": 0.1, "attack": 0.15, "release": 0.2,
       "mention": "B020 \"the GALleon's\"",
       "sync": "peak = word start 119.305 \u2212 20 ms (vosk, placed clip v20)"}
ADD14 = {"base": 1, "add": [{"signal": "pulse-galleon-b020", "out": "scale", "gain": 1}]}
if SIG.get('pulse-galleon-b020') == S14:
    log(14, 'signal already new, skip')
else:
    assert 'pulse-galleon-b020' not in SIG and not any('pulse-galleon-b020' in D[k].get('signals', {}) for k in D)
    SIG['pulse-galleon-b020'] = S14
    log(14, 'signal pulse-galleon-b020 added')
for nid in ('rank-print-galleon', 'rank-print-galleon-contact-shadow'):
    n = find('b016', nid)
    n.setdefault('tracks', {})
    if n.get('origin') == [0.5, 1] and n['tracks'].get('scale') == ADD14:
        log(14, f'{nid} already new, skip')
    else:
        assert 'scale' not in n['tracks'] and 'origin' not in n, f'step14 {nid} old'
        n['origin'] = [0.5, 1]
        n['tracks']['scale'] = json.loads(json.dumps(ADD14))
        log(14, f'{nid} origin [0.5,1] + scale pulse')

# ---------- step 15: teaching clock (root) ----------
n = find('root', 'teaching')
OLD15 = [[80.1, 78.6667], [81.25, 78.6667], [81.2666, 79.833333], [96.4333, 95.0], [96.4667, 95.2],
         [103.966667, 102.7], [104.0, 103.266667], [111.766667, 111.033333], [111.8, 111.433333],
         [120.8, 120.433333], [121.4333, 120.433333], [126.2, 120.433333]]
NEW15 = [[80.1, 78.6667], [95.5167, 94.0834], [96.9167, 95.65], [102.7167, 101.45], [105.0167, 104.2834],
         [111.4333, 110.70], [113.1667, 112.80], [120.8, 120.433333], [126.2, 120.433333]]
c = n['clock']
i = next(j for j, k in enumerate(c) if feq(k, [80.1, 78.6667]))
if feq(c[i:], NEW15):
    log(15, 'already new, skip')
else:
    assert feq(c[i:], OLD15), 'step15 old clock keys mismatch'
    n['clock'] = c[:i] + NEW15
    log(15, 'teaching clock: 12 keys from 80.1 replaced by 9 (ramps D/A/B/C, freeze kept, collinear key dropped)')

# ---------- step 16: speedboat-ring-pulse (b031-035) ----------
n = find('b031', 'speedboat-ring-pulse', required=False)
if n is None:
    log(16, 'already absent, skip')
else:
    assert feq(n['time'], [225.8, 228.766667]) and 'pulses twice' in n.get('why', ''), 'step16 old mismatch'
    assert remove('b031', 'speedboat-ring-pulse')
    assert find('b031', 'ray-speedboat-amber-ring', required=False) is not None or exists_anywhere('ray-speedboat-amber-ring')
    log(16, 'speedboat-ring-pulse deleted')
assert not exists_anywhere('speedboat-ring-pulse')

# ---------- write ----------
changed = []
for k, p in P.items():
    s = json.dumps(D[k], ensure_ascii=False, indent=1) + '\n'
    if s != ORIG[k]:
        open(os.path.join(WT, p), 'w').write(s)
        changed.append(p)
print('\n'.join(LOG))
print('CHANGED:', changed if changed else 'none')
