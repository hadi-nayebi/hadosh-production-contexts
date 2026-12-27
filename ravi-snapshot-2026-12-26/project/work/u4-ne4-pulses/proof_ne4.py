"""Proof for U4-NE4-AXIS-PULSES: fill applied to a COPY (in memory) of spec-c2.
  render-slot/cpulock --job U4-NE4-AXIS-PULSES -- nice -n 15 python3 work/u4-ne4-pulses/proof_ne4.py
PASS = peaks exact, whole pulse shape, per-frame (numpy, frames 1..1962) nothing outside the
pulse windows changes vs the base copy, every other channel/file identical, speed no-pulse
evidence holds. Known-bads must FAIL: pre-fill base, +10 f shifted pulse, dropped entry,
outside-window key change. Live spec/ and spec-c2 are only read.
"""
import copy, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-kit-grid-axes'))
import ne1_lib as L

BASE = os.path.join(PROJ, 'work', 'u4-c2-merge-prep', 'spec-c2')
FILL = os.path.join(PROJ, 'unit4-build', 'spec-rows-NE4-pulse-fill.json')
FRAMES = np.arange(1, 1963)
EXPECT = {'Tag | SIZE': dict(word=1100, peak=1104, window=(1090, 1118)),
          'Tag | EARLIER': dict(word=1114, peak=1118, window=(1104, 1132)),
          'Tag | RECENT': dict(word=1114, peak=1118, window=(1104, 1132))}

def load_all(d):
    return {os.path.basename(p): json.load(open(p)) for p in sorted(glob.glob(os.path.join(d, '*.json')))}

def curve(chan):
    return np.array([L.eval_keys(chan['keys'], int(f)) for f in FRAMES])

def check(after, before, fill):
    """after/before: full spec dicts (all json). Returns list of failure strings (empty = PASS)."""
    fails = []
    if not isinstance(fill, dict) or not isinstance(fill.get('entries'), list) or not fill['entries']:
        return ['fill entries missing/empty']
    if len(fill['entries']) != 9:
        fails.append('entries %d != 9' % len(fill['entries']))
    for e in fill['entries']:
        if e.get('op') != 'replace_channel' or e.get('row') != 'NE-4':
            fails.append('bad entry %r %r' % (e.get('row'), e.get('op')))
        if 'SPEED' in str(e.get('select', {}).get('owner', '')):
            fails.append('invented SPEED pulse entry')
    # every file except anim.json identical; anim identical outside the 9 channels
    for name in before:
        if name != 'anim.json' and after.get(name) != before[name]:
            fails.append('%s changed' % name)
    def by_id(spec):
        out = {}
        for lst in ('channels', 'static'):
            for c in spec['anim.json'].get(lst, []):
                out[(lst, c.get('owner'), c.get('path'), c.get('index'))] = c
        return out
    b, a = by_id(before), by_id(after)
    if set(b) != set(a):
        fails.append('channel identity set changed')
    targets = {(e['select']['owner'], e['select']['path'], e['select']['index']) for e in fill['entries']}
    for k in b:
        if (k[1], k[2], k[3]) not in targets and a.get(k) != b[k]:
            fails.append('untargeted channel changed %r' % (k,))
    for tag, exp in EXPECT.items():
        w0, w1 = exp['window']
        for i in range(3):
            cb = [c for c in before['anim.json']['channels']
                  if (c['owner'], c['path'], c['index']) == (tag, 'scale', i)]
            ca = [c for c in after['anim.json']['channels']
                  if (c['owner'], c['path'], c['index']) == (tag, 'scale', i)]
            if len(cb) != 1 or len(ca) != 1:
                fails.append('%s scale[%d] channel count before %d after %d' % (tag, i, len(cb), len(ca)))
                continue
            want = sorted([tuple(k['co']) for k in cb[0]['keys']] +
                          [(float(w0), 1.0), (float(exp['peak']), 1.12), (float(w1), 1.0)])
            got = [tuple(k['co']) for k in ca[0]['keys']]
            if got != want:
                fails.append('%s scale[%d] keys %r != %r' % (tag, i, got, want))
            va, vb = curve(ca[0]), curve(cb[0])
            outside = (FRAMES < w0) | (FRAMES > w1)
            if not np.allclose(va[outside], vb[outside], atol=1e-12):
                f = FRAMES[outside][np.argmax(np.abs(va[outside] - vb[outside]))]
                fails.append('%s scale[%d] changed outside window at f%d' % (tag, i, f))
            seg = va[(FRAMES >= w0) & (FRAMES <= w1)]
            pk = w0 + int(np.argmax(seg))
            if pk != exp['peak'] or abs(seg.max() - 1.12) > 1e-12:
                fails.append('%s scale[%d] peak f%d value %.6f != f%d 1.12' % (tag, i, pk, seg.max(), exp['peak']))
            up, down = seg[:exp['peak'] - w0 + 1], seg[exp['peak'] - w0:]
            if not (np.all(np.diff(up) > 0) and np.all(np.diff(down) < 0)
                    and abs(seg[0] - 1.0) < 1e-12 and abs(seg[-1] - 1.0) < 1e-12):
                fails.append('%s scale[%d] pulse shape not 1->1.12->1 monotone 14+14' % (tag, i))
    # speed declaration evidence, judged on the base
    hide = before['u4-hide-render.json']['objects']
    if hide['Tag | SPEED']['runs'] != [[84, 514]]:
        fails.append('Tag | SPEED runs %r' % hide['Tag | SPEED']['runs'])
    if any(c['owner'] == 'Tag | SPEED' for c in before['anim.json']['channels'] + before['anim.json'].get('static', [])):
        fails.append('Tag | SPEED unexpectedly has an anim channel')
    if fill.get('values', {}).get('speed', {}).get('pulse') is not None:
        fails.append('speed pulse not declared None')
    return fails

def main():
    before = load_all(BASE)
    fill = json.load(open(FILL))
    # apply_fill consumes the 5-file spec shape; overlay its anim.json on the full copy
    five = {n: before[n] for n in ('sets.json', 'anim.json', 'u4-hide-render.json',
                                   'intended-differences.json', 'layout.json')}
    after = copy.deepcopy(before)
    after['anim.json'] = L.apply_fill(five, fill)['anim.json']
    n_chan = len(before['anim.json']['channels']) + len(before['anim.json'].get('static', []))
    print('census files', len(before), 'anim channels+static', n_chan,
          'judged', n_chan, 'unjudged', 0)
    fails = check(after, before, fill)
    print('CHECK', 'PASS' if not fails else 'FAIL %r' % fails)
    for tag, exp in EXPECT.items():
        c = [c for c in after['anim.json']['channels']
             if (c['owner'], c['path'], c['index']) == (tag, 'scale', 0)][0]
        v = curve(c); w0, w1 = exp['window']
        print(tag, 'word', exp['word'], 'peak', w0 + int(np.argmax(v[(FRAMES >= w0) & (FRAMES <= w1)])),
              'peak_value', round(float(v.max()), 6), 'window', w0, w1,
              'keys', [k['co'] for k in c['keys']])
    print('entries', len(fill['entries']), 'pulse 1 1.12 1 up 14 down 14 peak_after_word 4')
    print('speed NO PULSE Tag | SPEED runs', before['u4-hide-render.json']['objects']['Tag | SPEED']['runs'],
          'word 1139 would-be peak 1143')
    # known-bads
    kb = []
    kb.append(('pre-fill base', check(before, before, fill)))
    shifted = copy.deepcopy(fill)
    for e in shifted['entries']:
        for k in e['value']['keys']:
            if 1090 <= k['co'][0] <= 1132:
                k['co'][0] += 10; k['hl'][0] += 10; k['hr'][0] += 10
    a2 = copy.deepcopy(before); a2['anim.json'] = L.apply_fill(five, shifted)['anim.json']
    kb.append(('+10 shift', check(a2, before, shifted)))
    dropped = copy.deepcopy(fill); dropped['entries'] = dropped['entries'][:-1]
    a3 = copy.deepcopy(before); a3['anim.json'] = L.apply_fill(five, dropped)['anim.json']
    kb.append(('dropped entry', check(a3, before, dropped)))
    outside = copy.deepcopy(fill)
    outside['entries'][0]['value']['keys'][2]['co'][1] = 1.05  # NE-1 end key f504, outside window
    a4 = copy.deepcopy(before); a4['anim.json'] = L.apply_fill(five, outside)['anim.json']
    kb.append(('outside-window change', check(a4, before, outside)))
    kb.append(('empty fill', check(after, before, {'entries': []})))
    for name, f in kb:
        print('known-bad', name, 'FAIL caught' if f else 'PASS *** NOT CAUGHT ***', f[:2])
    ok = not fails and all(f for _, f in kb)
    print('PROOF', 'PASS' if ok else 'FAIL', 'known-bads caught', sum(1 for _, f in kb if f), '/', len(kb))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
