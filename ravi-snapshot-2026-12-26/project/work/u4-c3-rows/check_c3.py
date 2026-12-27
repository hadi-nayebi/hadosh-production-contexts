"""U4-C3-ROWS proof: per-frame census (unjudged 0) + fills applied to a spec COPY, per-frame.
v3/base must FAIL the defect rows; filled copy must PASS. Exit 1 on any BAD."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import c3lib as L

BAD = []
def chk(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + detail if detail else ''))
    if not ok: BAD.append(name)

wf = L.word_frames()
words = {b: dict((w.strip('.,?!').lower(), f) for f, w in wf[b]['words']) for b in wf}
print('words B045 size/history/speed', words['B045']['size'], words['B045']['history'], words['B045']['speed'])
print('words B046 fourth', words['B046']['fourth'], 'B047 where/go/there/perpendicular/three',
      words['B047']['where'], words['B047']['go'], words['B047']["there's"],
      words['B047']['perpendicular'], words['B047']['three'])

# U4-47 pause: speech end (half a) to onset (half b), from take WAVs + spec placements
pause_f = wf['B047']['onset_b'] - wf['B047']['speech_end_a'] - 1
chk('U4-47 pause', pause_f == 48, 'silence %df = %.2fs (speech end f%d, onset f%d), rhetorical ~1.6s'
    % (pause_f, pause_f / 30.0, wf['B047']['speech_end_a'], wf['B047']['onset_b']))

# ---- per-frame census of everything drawn in C3 (v3 dump, drawn = pres & scale>1e-3)
m, out = L.dump_spans(); spans = out['spans']
REGISTER = {'Coordinate register', 'Coordinate ink', 'B046 | Make room', 'Ink | ,.003', 'Ink | ,.004',
            'Ink | SIZE.001', 'Ink | HISTORY', 'Ink | SPEED.001', 'Register jaw', 'Bracket',
            'Register jaw.001', 'Bracket.001'}
def classify(name, runs):
    if name in out['late_unknown']: return 'late-unknown-from-1865 (named, never read)'
    first = runs[0][0] if runs else None
    if first is None: return 'never drawn'
    if first < 1299: return 'continuity (drawn before C3)'
    base = name[:-2] if name.endswith('#2') else name
    if base in REGISTER and first == 1305: return 'SO-3 register before B045 (v3 defect, fill delays)'
    if name == 'Corner | Copper rivet': return 'B045 rivet full on Move'
    if 1324 <= first <= 1520: return 'B045 inside beat'
    if first in (1522, 1531, 1594): return 'B046 inside beat (FOURTH 1531 = BT-2 defect, fill retimes)'
    if 1639 <= first <= 1816: return 'B047 inside beat (trial/right-angle/bracket)'
    if first in (1865, 1950): return 'B048 inside beat'
    return None
judged = {}
for name, runs in spans.items():
    if any(b >= 1299 and a <= 1962 for a, b in runs):
        judged[name] = classify(name, runs)
unjudged = sorted(n for n, c in judged.items() if c is None)
from collections import Counter
print('census C3 drawn objects', len(judged), dict(Counter(judged.values())))
chk('census unjudged', unjudged == [], 'unjudged %d %s' % (len(unjudged), unjudged[:5]))
# per-frame: every drawn object every C3 frame carries a judgment
drawn_frames = 0; unjudged_frames = 0
for name, runs in spans.items():
    for a, b in runs:
        lo, hi = max(a, 1299), min(b, 1962)
        if lo <= hi:
            drawn_frames += hi - lo + 1
            if judged.get(name) is None: unjudged_frames += hi - lo + 1
print('census per-frame drawn object-frames', drawn_frames, 'unjudged object-frames', unjudged_frames)
chk('census per-frame unjudged', unjudged_frames == 0, 'unjudged object-frames %d' % unjudged_frames)
print('not_evaluated named', len(m['not_evaluated']), 'late_unknown owners', sorted(out['late_unknown']))

# right-angle family vs B047 words
ra = spans['B047 | Right angle.001']
chk('right-angle C3', ra == [[1748, 1815]] and words['B047']["there's"] <= 1748
    and words['B047']['perpendicular'] <= 1815 and words['B047']['three'] <= 1815,
    'runs %s inside answer There f%d .. three f%d' % (ra, words['B047']["there's"], words['B047']['three']))

# ---- f1865 unreadable census
unr = m['unreadable']
ch = np.memmap(os.path.join(L.U4, 'dump/v3.ch.f32'), dtype='<f4', mode='r').reshape(1962, len(m['channels']))
spec_text = ''
for n in ('anim.json', 'look.json', 'layout.json', 'u4-hide-render.json'):
    spec_text += open(os.path.join(L.SPEC, n)).read()
rows = []
for name in sorted(unr):
    v = np.asarray(ch[:, m['channels'].index(name)], float)
    owner = name.rsplit('|', 1)[0]
    rows.append((name, float(v[1863]), int(np.isfinite(v[1864:]).sum()),
                 len(np.unique(v[:1864])), spec_text.count(owner)))
    print('unreadable', rows[-1])
chk('f1865 channels', len(unr) == 10 and all(r[2] == 0 and r[3] == 1 and r[4] == 0 for r in rows),
    'channels %d, constant before f1865, NaN tail, owners absent from spec' % len(unr))

# ---- fills on a spec copy
base = {n: L.spec(n) for n in ('anim.json', 'look.json', 'u4-hide-render.json', 'intended-differences.json')}
fill = L.J(os.path.join(L.U4, 'spec-rows-C3-fill.json'))
focus_fill = L.J(os.path.join(L.U4, 'spec-rows-C3-cutter-focus-fill.json'))
filled = L.c2lib.apply(fill['entries'], base)
dim_only = [e for e in fill['entries'] if e['row'] != 'CUTTER-DIM']
filled_focus = L.c2lib.apply(dim_only + focus_fill['entries'], base)
print('fill entries', len(fill['entries']), 'focus entries', len(focus_fill['entries']))

def scale_at(specs, owner, f):
    return L.eval_keys(L.channel(specs, 'anim.json', owner, 'scale', 0)['keys'], f)
def runs_of(specs, name): return specs['u4-hide-render.json']['objects'][name]['runs']

# BT-2: base fails, filled passes, per frame
chk('BT-2 base defect', scale_at(base, 'B046 | FOURTH underline', 1538) == 1.0
    and words['B046']['fourth'] - 1538 == 61, 'v3 full f1538, word f1599, early 61f')
ok = all(scale_at(filled, 'B046 | FOURTH underline', f) == 0.0 for f in range(1299, 1592))
ok &= scale_at(filled, 'B046 | FOURTH underline', 1599) == 1.0
ok &= all(scale_at(filled, 'B046 | FOURTH underline', f) == 1.0 for f in range(1599, 1616))
ok &= all(scale_at(filled, 'B046 | FOURTH underline', f) == 0.0 for f in range(1622, 1792))
ok &= scale_at(filled, 'B046 | FOURTH underline', 1799) == 1.0
chk('BT-2 filled per-frame', ok and runs_of(filled, 'Indicator | FOURTH') == [[1592, 1621], [1792, 1902]],
    'grow 1591-1599 full on fourth, shrink by 1622, bracket kept')
# siblings: full on word, hide start word-7 (lead-in ok, no defect)
for owner, wname in (('B045 | SIZE', 'size'), ('B045 | HISTORY', 'history'), ('B045 | SPEED', 'speed')):
    w = words['B045'][wname]
    chk('sibling ' + owner, scale_at(base, owner, w) == 1.0 and runs_of(base, owner)[0][0] == w - 7,
        'full on %s f%d, hide start f%d' % (wname, w, w - 7))
for owner, wname in (('B045 | size', 'size'), ('B045 | history', 'history'), ('B045 | speed', 'speed')):
    w = words['B045'][wname]
    chk('pill ' + owner, scale_at(base, owner, w) == 1.0, 'grow-to-full on %s f%d' % (wname, w))

# SO-3 register
chk('SO-3 base defect', runs_of(base, 'Ink | SIZE.001')[0][0] == 1305, 'labels drawn f1305 before B045 f1324')
ok = all(runs_of(filled, n)[0][0] == 1325 for n in REGISTER)
ok &= scale_at(filled, 'Coordinate register', 1324) < 0.01
ok &= scale_at(filled, 'Coordinate register', 1343) == 1.0
chk('SO-3 filled', ok, 'register builds 1324-1343, labels from f1325')

# cutter both variants, per frame, whole life outside window unchanged
cutter = [p for p in base['look.json']['params']
          if p['owner'].startswith('Map | cutter | ') and not p['owner'].endswith('| ink')]
chk('cutter channels', len(cutter) == 24, 'channels %d' % len(cutter))
for label, specs, ref_frame in (('dim option A', filled, 1298), ('focus option B', filled_focus, 1299)):
    bad = 0
    for p in cutter:
        want = L.eval_keys(p['keys'], ref_frame)
        got = L.channel(specs, 'look.json', p['owner'], p['path'], p['index'])
        for f in range(1299, 1963):
            if abs(L.eval_keys(got['keys'], f) - want) > 1e-9: bad += 1
        for f in list(range(1, 1299)):
            if abs(L.eval_keys(got['keys'], f) - L.eval_keys(p['keys'], f)) > 1e-9: bad += 1
    chk('cutter ' + label + ' per-frame', bad == 0,
        'all 24 channels = %s value 1299-1962, unchanged 1-1298, bad %d'
        % ('context' if ref_frame == 1298 else 'focus', bad))
house = [p for p in base['look.json']['params'] if p['owner'] == 'Map | houseboat | edge' and p['index'] == 0][0]
print('houseboat edge R in C3', L.eval_keys(house['keys'], 1500),
      'cutter context R', L.eval_keys(cutter[0]['keys'], 1298),
      'cutter focus R', L.eval_keys(cutter[0]['keys'], 1299))

# whole-life diff scope: only declared owners change, only in declared windows
def chan_map(specs, target):
    coll = specs[target]['channels'] if target == 'anim.json' else specs[target]['params']
    return {(c['owner'], c['path'], c['index']): c['keys'] for c in coll}
for target, allowed in (('anim.json', {'Coordinate register', 'B046 | FOURTH underline'}),
                        ('look.json', {p['owner'] for p in cutter})):
    a, b = chan_map(base, target), chan_map(filled, target)
    changed = sorted(k for k in a if a[k] != b.get(k))
    chk('diff scope ' + target, all(k[0] in allowed for k in changed),
        'changed channels %d owners %s' % (len(changed), sorted({k[0] for k in changed})))
hide_changed = sorted(n for n in base['u4-hide-render.json']['objects']
                      if base['u4-hide-render.json']['objects'][n] != filled['u4-hide-render.json']['objects'].get(n))
chk('diff scope hide', set(hide_changed) == REGISTER | {'B046 | FOURTH underline', 'Indicator | FOURTH'},
    'changed %d' % len(hide_changed))

print('ROWS BAD', len(BAD), BAD)
sys.exit(1 if BAD else 0)
