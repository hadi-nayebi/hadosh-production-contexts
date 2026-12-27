"""REV-U4-NE4-AXIS-PULSES independent review. Own applier + own Bezier eval (numpy).
Reads only: spec-c2 copy, live spec (NE-1 order proof), NE-1/NE-4 fills, narration
word source (rows_a_lib: locked u4.json re-anchored to take WAV onsets), Unit 3 spec.
  render-slot/cpulock --job REV-U4-NE4-AXIS-PULSES -- nice -n 15 python3 work/rev-u4-ne4-axis-pulses/review_ne4.py
"""
import copy, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-c1-rows-a'))
import rows_a_lib as R

BASE = os.path.join(PROJ, 'work', 'u4-c2-merge-prep', 'spec-c2')
LIVE = os.path.join(PROJ, 'unit4-build', 'spec')
NE1 = json.load(open(os.path.join(PROJ, 'unit4-build', 'spec-rows-NE1-fill.json')))
NE4 = json.load(open(os.path.join(PROJ, 'unit4-build', 'spec-rows-NE4-pulse-fill.json')))
FR = np.arange(1, 1963, dtype=float)

def load_all(d):
    return {os.path.basename(p): json.load(open(p)) for p in sorted(glob.glob(os.path.join(d, '*.json')))}

def eval_curve(keys):
    """Vectorised Blender BEZIER/LINEAR/CONSTANT eval at FR (handles clamped in segment)."""
    co = np.array([k['co'] for k in keys], float)
    out = np.where(FR <= co[0, 0], co[0, 1], co[-1, 1]).astype(float)
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        x0, y0 = a['co']; x3, y3 = b['co']
        m = (FR > x0) & (FR < x3)
        if not m.any():
            continue
        ipo = a.get('ipo', 'BEZIER')
        if ipo == 'CONSTANT':
            out[m] = y0; continue
        if ipo == 'LINEAR':
            out[m] = y0 + (y3 - y0) * (FR[m] - x0) / (x3 - x0); continue
        x1 = min(max(a.get('hr', [x0 + (x3 - x0) / 3, y0])[0], x0), x3)
        y1 = a.get('hr', [0, y0])[1]
        x2 = min(max(b.get('hl', [x3 - (x3 - x0) / 3, y3])[0], x0), x3)
        y2 = b.get('hl', [0, y3])[1]
        lo, hi = np.zeros(m.sum()), np.ones(m.sum())
        for _ in range(80):
            t = (lo + hi) / 2
            x = (1-t)**3*x0 + 3*(1-t)**2*t*x1 + 3*(1-t)*t*t*x2 + t**3*x3
            lo = np.where(x < FR[m], t, lo); hi = np.where(x < FR[m], hi, t)
        t = (lo + hi) / 2
        out[m] = (1-t)**3*y0 + 3*(1-t)**2*t*y1 + 3*(1-t)*t*t*y2 + t**3*y3
    for f, v in co:  # exact at keys
        out[FR == f] = v
    return out

def apply_entries(spec, fill):
    """Own replace_channel applier; refuses unknown ops / select!=value identity."""
    s = copy.deepcopy(spec)
    for e in fill['entries']:
        if e['op'] != 'replace_channel':
            raise AssertionError('op %r not judged here' % e['op'])
        v = e['value']; key = (v['owner'], v['path'], v['index'])
        sel = e['select']
        assert key == (sel['owner'], sel['path'], sel['index']), ('select!=value', key, sel)
        hit = 0
        for lst in ('channels', 'static'):
            keep = [c for c in s['anim.json'].get(lst, [])
                    if (c.get('owner'), c.get('path'), c.get('index')) != key]
            hit += len(s['anim.json'].get(lst, [])) - len(keep)
            s['anim.json'][lst] = keep
        assert hit == 1, ('replace target count', key, hit)
        s['anim.json']['channels'].append(copy.deepcopy(v))
    return s

def chan(spec, owner, path, idx):
    hit = [c for c in spec['anim.json']['channels'] + spec['anim.json'].get('static', [])
           if (c.get('owner'), c.get('path'), c.get('index')) == (owner, path, idx)]
    return hit

EXPECT = {'Tag | SIZE': ('size', 1090, 1104, 1118),
          'Tag | EARLIER': ('history', 1104, 1118, 1132),
          'Tag | RECENT': ('history', 1104, 1118, 1132)}

def check(after, before, fill, words):
    fails = []
    if not fill.get('entries'):
        return ['fill entries missing/empty']
    if len(fill['entries']) != 9:
        fails.append('entries %d != 9' % len(fill['entries']))
    sels = [(e['select']['owner'], e['select']['path'], e['select']['index']) for e in fill['entries']]
    want_sels = {(t, 'scale', i) for t in EXPECT for i in range(3)}
    if set(sels) != want_sels or len(set(sels)) != 9:
        fails.append('select set %r != %r' % (sorted(set(sels)), sorted(want_sels)))
    for name in before:
        if name != 'anim.json' and after.get(name) != before[name]:
            fails.append('%s changed' % name)
    def by_id(spec):
        return {(lst, c.get('owner'), c.get('path'), c.get('index')): c
                for lst in ('channels', 'static') for c in spec['anim.json'].get(lst, [])}
    b, a = by_id(before), by_id(after)
    if set(b) != set(a):
        fails.append('channel identity set changed +%r -%r' % (sorted(set(a)-set(b))[:3], sorted(set(b)-set(a))[:3]))
    for k in b:
        if (k[1], k[2], k[3]) not in want_sels and a.get(k) != b[k]:
            fails.append('untargeted channel changed %r' % (k,))
    for tag, (word, w0, peak, w1) in EXPECT.items():
        wf = words[word]
        if peak != wf + 4 or (w0, w1) != (peak - 14, peak + 14):
            fails.append('%s peak/window != word+4,14+14' % tag)
        for i in range(3):
            cb, ca = chan(before, tag, 'scale', i), chan(after, tag, 'scale', i)
            if len(cb) != 1 or len(ca) != 1:
                fails.append('%s scale[%d] count %d/%d' % (tag, i, len(cb), len(ca))); continue
            want = sorted([tuple(k['co']) for k in cb[0]['keys']] +
                          [(float(w0), 1.0), (float(peak), 1.12), (float(w1), 1.0)])
            got = [tuple(k['co']) for k in ca[0]['keys']]
            if got != want:
                fails.append('%s scale[%d] keys %r != %r' % (tag, i, got, want))
            if not all(np.isfinite(v) for _, v in got):
                fails.append('%s scale[%d] non-finite key' % (tag, i))
            va, vb = eval_curve(ca[0]['keys']), eval_curve(cb[0]['keys'])
            outside = (FR < w0) | (FR > w1)
            d = np.abs(va - vb)
            if d[outside].max() > 1e-12:
                fails.append('%s scale[%d] outside-window diff %.3g at f%d'
                             % (tag, i, d[outside].max(), FR[outside][np.argmax(d[outside])]))
            seg = va[(FR >= w0) & (FR <= w1)]
            if w0 + int(np.argmax(seg)) != peak or abs(seg.max() - 1.12) > 1e-12:
                fails.append('%s scale[%d] peak f%d v%.6f' % (tag, i, w0 + int(np.argmax(seg)), seg.max()))
            up, down = seg[:peak - w0 + 1], seg[peak - w0:]
            if not (np.all(np.diff(up) > 0) and np.all(np.diff(down) < 0)
                    and abs(seg[0] - 1) < 1e-12 and abs(seg[-1] - 1) < 1e-12 and seg.min() >= 1 - 1e-12):
                fails.append('%s scale[%d] shape not monotone 1->1.12->1' % (tag, i))
            # NE-1 keys carried: B038 pulse + shrink keys present with exact values
            for f, v in [(peak - 614 if tag == 'Tag | SIZE' else peak - 615, 1.12), (1299, 1.0), (1313, 1e-05)]:
                if (float(f), v) not in got:
                    fails.append('%s scale[%d] NE-1 key (%d,%g) not carried' % (tag, i, f, v))
    if fill.get('values', {}).get('speed', {}).get('pulse') is not None:
        fails.append('speed pulse not declared None')
    return fails

def main():
    # 1. word frames from narration timing source, not the fill
    wf = R.word_frames(beats=('B038', 'B043'))
    words = {w: R.word(wf, 'B043', w) for w in ('size', 'history', 'speed')}
    print('B043 words', wf['B043']['words'])
    print('B043 take_start', wf['B043']['take_start'], 'residual', wf['B043']['residual'],
          'onsets', wf['B043']['onsets'])
    print('word frames', words, 'B038 size/history/Speed',
          R.word(wf, 'B038', 'size'), R.word(wf, 'B038', 'history'), R.word(wf, 'B038', 'Speed'))
    # 2. Unit 3 pulse precedent + kit peak convention, read directly
    u3 = json.load(open(os.path.join(PROJ, 'unit3-build', 'spec', 'anim.json')))
    u3c = [c for c in u3['channels'] if c['owner'] == 'Tag | SIZE' and c['path'] == 'scale' and c['index'] == 0]
    print('unit3 Tag|SIZE scale0 keys', [k['co'] for k in u3c[0]['keys']] if u3c else 'NONE')
    og = open(os.path.join(PROJ, 'kit', 'origin_grid.py')).read()
    print('kit DEFAULT_PEAK_AFTER_WORD=4 present', 'DEFAULT_PEAK_AFTER_WORD = 4' in og)
    # 3. NE-1 order: spec-c2 tag channels/hide/axes == live spec + NE-1 fill (own applier, replace_channel subset)
    before = load_all(BASE); live = load_all(LIVE)
    ne1_chan = {'entries': [e for e in NE1['entries'] if e['op'] == 'replace_channel']}
    live_ne1 = apply_entries(live, ne1_chan)
    for tag in EXPECT:
        for i in range(3):
            print('NE1-order', tag, i, 'spec-c2==live+NE1',
                  chan(before, tag, 'scale', i) == chan(live_ne1, tag, 'scale', i),
                  'was_keys==spec-c2', [e['was_keys'] for e in NE4['entries']
                                        if e['select'] == {'owner': tag, 'path': 'scale', 'index': i}][0]
                  == [k['co'] for k in chan(before, tag, 'scale', i)[0]['keys']])
    hide = before['u4-hide-render.json']['objects']
    print('tag runs', {t: hide[t]['runs'] for t in list(EXPECT) + ['Ink | SIZE', 'Ink | EARLIER', 'Ink | RECENT']})
    print('grid axes in spec-c2', before['sets.json']['grid']['instance'].get('axes'))
    # 4. main check, per-frame 1..1962
    after = apply_entries(before, NE4)
    n = len(before['anim.json']['channels']) + len(before['anim.json'].get('static', []))
    print('census files', len(before), 'channels+static', n)
    fails = check(after, before, NE4, words)
    print('CHECK', 'PASS' if not fails else 'FAIL %r' % fails)
    for tag, (word, w0, peak, w1) in EXPECT.items():
        v = eval_curve(chan(after, tag, 'scale', 0)[0]['keys'])
        seg = v[(FR >= w0) & (FR <= w1)]
        print(tag, 'word', words[word], 'peak f%d v%.4f' % (w0 + int(np.argmax(seg)), seg.max()),
              'v@word %.4f v@w0 %.4f v@w1 %.4f' % (v[words[word]-1], seg[0], seg[-1]),
              'max outside diff %.3g' % np.abs(v - eval_curve(chan(before, tag, 'scale', 0)[0]['keys']))[(FR < w0) | (FR > w1)].max())
    # 5. SPEED census
    layout = before['layout.json']['objects']
    for name in ('Tag | SPEED', 'Ink | SPEED', 'SPEED | enamel', 'B036 | Speed heading', 'B036 | Speed axis'):
        print('SPEED census', name, 'runs', hide[name]['runs'], 'parent', layout[name].get('parent'),
              'channels', [(c['path'], c['index']) for c in before['anim.json']['channels'] + before['anim.json'].get('static', [])
                           if c['owner'] == name])
    head = chan(before, 'B036 | Speed heading', 'scale', 0)[0]
    hv = eval_curve(head['keys'])
    print('heading scale f514 %.6g f515 %.6g f1139 %.6g f1143 %.6g' % (hv[513], hv[514], hv[1138], hv[1142]))
    for i in range(3):
        av = eval_curve(chan(before, 'B036 | Speed axis', 'scale', i)[0]['keys'])
        print('speed axis scale[%d] f1139 %.6g f1143 %.6g' % (i, av[1138], av[1142]))
    drawn_speed = sorted(nm for nm, o in hide.items()
                         if 'SPEED' in nm.upper() and any(a <= 1143 and b >= 1139 for a, b in o['runs']))
    print('objects with SPEED in name drawn f1139-1143', drawn_speed)
    # 6. own known-bads
    kb = []
    def variant(name, fn):
        f2 = copy.deepcopy(NE4); fn(f2)
        try:
            a2 = apply_entries(before, f2); r = check(a2, before, f2, words)
        except AssertionError as e:
            r = ['refused %r' % (e.args,)]
        kb.append((name, r))
    variant('peak on word (no +4)', lambda f: [k.update(co=[k['co'][0] - 4, k['co'][1]],
            hl=[k['hl'][0] - 4, k['hl'][1]], hr=[k['hr'][0] - 4, k['hr'][1]])
            for e in f['entries'] for k in e['value']['keys'] if 1090 <= k['co'][0] <= 1132])
    variant('peak 1.20', lambda f: [k['co'].__setitem__(1, 1.20) for e in f['entries']
            for k in e['value']['keys'] if k['co'][1] == 1.12 and k['co'][0] > 1000])
    variant('handle tamper outside window', lambda f: f['entries'][0]['value']['keys'][2]['hr'].__setitem__(1, 1.30))
    variant('unseen spelling owner trailing space', lambda f: (f['entries'][0]['select'].update(owner='Tag | SIZE '),
            f['entries'][0]['value'].update(owner='Tag | SIZE ')))
    variant('NaN peak', lambda f: [k['co'].__setitem__(1, float('nan')) for e in f['entries'][:1]
            for k in e['value']['keys'] if k['co'][0] == 1104])
    variant('invented SPEED entry', lambda f: f['entries'].append(
            dict(row='NE-4', target='spec/anim.json', op='replace_channel',
                 select={'owner': 'Tag | SPEED', 'path': 'scale', 'index': 0},
                 value=dict(owner='Tag | SPEED', path='scale', index=0, keys=[]), was_keys=[], why='x')))
    variant('duplicate SIZE entry, RECENT dropped', lambda f: f['entries'].__setitem__(8, copy.deepcopy(f['entries'][0])))
    for name, r in kb:
        print('known-bad', name, 'caught' if r else '*** NOT CAUGHT ***', r[:2])
    ok = not fails and all(r for _, r in kb)
    print('REVIEW', 'PASS' if ok else 'FAIL', 'known-bads caught', sum(1 for _, r in kb if r), '/', len(kb))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
