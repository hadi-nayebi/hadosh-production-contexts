"""U4-NE4-SPEED-PULSE proof: in-memory copy of spec-c2, NE4 pulse fill applied
first (NE-1 already in spec-c2), then the speed fill. Per-frame numpy f1-1962
over every anim channel+static and look param; census unjudged 0; known-bads.
Refuses by name; prints CHECK PASS / PROOF PASS only when every check holds.
"""
import copy, json, os, sys
import numpy as np

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BASE = os.path.join(PROJ, 'work/u4-c2-merge-prep/spec-c2')
FILL = os.path.join(PROJ, 'unit4-build/spec-rows-NE4-speed-fill.json')
NE4 = os.path.join(PROJ, 'unit4-build/spec-rows-NE4-pulse-fill.json')
FRAMES = np.arange(1, 1963, dtype=float)
GLOW = 'nodes["Glow"].inputs[0].default_value'


def load_base():
    return {fn: json.load(open(os.path.join(BASE, fn)))
            for fn in sorted(os.listdir(BASE)) if fn.endswith('.json')}


def apply_ne4(spec, fill):
    """NE4 pulse fill semantics (replace_channel on anim.json), refuse others."""
    s = copy.deepcopy(spec)
    for e in fill['entries']:
        if e.get('op') != 'replace_channel':
            raise ValueError('refused by name: unknown NE4 op %r' % (e.get('op'),))
        sel = e['select']; key = (sel['owner'], sel['path'], sel['index'])
        hit = 0
        for lst in ('channels', 'static'):
            keep = [c for c in s['anim.json'][lst]
                    if (c.get('owner'), c.get('path'), c.get('index')) != key]
            hit += len(s['anim.json'][lst]) - len(keep)
            s['anim.json'][lst] = keep
        if hit != 1:
            raise ValueError('refused by name: NE4 replace target count %d for %s' % (hit, key))
        s['anim.json']['channels'].append(copy.deepcopy(e['value']))
    return s


def apply_speed(spec, fill):
    """Speed fill: declaration required; any entry refused by name (no second
    pulse, no scaling a data axis). Empty fill without declaration refuses."""
    decl = (fill.get('values') or {}).get('speed_glow_existing')
    if not isinstance(decl, dict) or not decl.get('declaration'):
        raise ValueError('refused by name: empty fill, values.speed_glow_existing '
                         'declaration missing')
    for e in fill.get('entries') or []:
        raise ValueError('refused by name: speed fill entry %s %s not allowed '
                         '(existing glow pulse declared; no second pulse / axis scaling)'
                         % (e.get('op'), (e.get('select') or {}).get('owner')))
    return copy.deepcopy(spec)


def eval_keys(keys):
    """Blender Bezier F-curve at FRAMES, vectorised (handles clamped in segment)."""
    if not keys:
        return np.zeros_like(FRAMES)
    xs = np.array([k['co'][0] for k in keys], float)
    ys = np.array([k['co'][1] for k in keys], float)
    out = np.where(FRAMES <= xs[0], ys[0], ys[-1])
    seg = np.clip(np.searchsorted(xs, FRAMES, side='right') - 1, 0, len(xs) - 2)
    x0, x3, y0, y3 = xs[seg], xs[seg + 1], ys[seg], ys[seg + 1]
    mid = (FRAMES > xs[0]) & (FRAMES < xs[-1])
    if not mid.any():
        return out
    hr = np.array([keys[i].get('hr', [xs[i] + (xs[i + 1] - xs[i]) / 3, ys[i]])
                   for i in range(len(xs) - 1)], float)
    hl = np.array([keys[i + 1].get('hl', [xs[i + 1] - (xs[i + 1] - xs[i]) / 3, ys[i + 1]])
                   for i in range(len(xs) - 1)], float)
    ipo = np.array([keys[i].get('ipo', 'BEZIER') for i in range(len(xs) - 1)])
    x1 = np.clip(hr[seg, 0], x0, x3); y1 = hr[seg, 1]
    x2 = np.clip(hl[seg, 0], x0, x3); y2 = hl[seg, 1]

    def bez(p0, p1, p2, p3, t):
        return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1
                + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)

    lo, hi = np.zeros_like(FRAMES), np.ones_like(FRAMES)
    for _ in range(60):
        t = (lo + hi) / 2
        go = bez(x0, x1, x2, x3, t) < FRAMES
        lo = np.where(go, t, lo); hi = np.where(go, hi, t)
    val = bez(y0, y1, y2, y3, (lo + hi) / 2)
    val = np.where(ipo[seg] == 'CONSTANT', y0, val)
    lin = ipo[seg] == 'LINEAR'
    val = np.where(lin, y0 + (y3 - y0) * (FRAMES - x0) / np.maximum(x3 - x0, 1e-12), val)
    return np.where(mid, val, out)


def channels(spec):
    """Every judged channel: (file, owner, path, index, keys-or-static-value)."""
    out = []
    for lst in ('channels', 'static'):
        for c in spec['anim.json'][lst]:
            out.append(('anim.json', c.get('owner'), c.get('path'), c.get('index'),
                        c.get('keys'), c.get('value')))
    for c in spec['look.json']['params']:
        out.append(('look.json', c.get('owner'), c.get('path'), c.get('index'),
                    c.get('keys'), c.get('value')))
    return out


def glow_curve(spec, owner, index):
    hit = [c for c in spec['look.json']['params']
           if c['owner'] == owner and c['path'] == GLOW and c['index'] == index]
    if len(hit) != 1:
        raise ValueError('refused by name: glow channel count %d for %s index %d'
                         % (len(hit), owner, index))
    return eval_keys(hit[0]['keys'])


def check(before, after, fill):
    """Returns list of failures, each naming its cause. Empty = pass."""
    fails = []
    decl = (fill.get('values') or {}).get('speed_glow_existing') or {}
    # census: every channel in either copy judged, identity sets equal
    cb, ca = channels(before), channels(after)
    kb = {(f, o, p, i) for f, o, p, i, _, _ in cb}
    ka = {(f, o, p, i) for f, o, p, i, _, _ in ca}
    if kb != ka:
        fails.append('census channel identity sets differ: only-before %s only-after %s'
                     % (sorted(kb - ka)[:3], sorted(ka - kb)[:3]))
    # per-frame zero diff everywhere (declaration-only fill: no window change)
    mb = {(f, o, p, i): (k, v) for f, o, p, i, k, v in cb}
    maxdiff, worst = 0.0, None
    for f, o, p, i, k, v in ca:
        k0, v0 = mb[(f, o, p, i)]
        a = eval_keys(k) if k else np.full_like(FRAMES, float(v or 0.0))
        b = eval_keys(k0) if k0 else np.full_like(FRAMES, float(v0 or 0.0))
        d = np.abs(a - b); j = int(d.argmax())
        if d[j] > maxdiff:
            maxdiff, worst = float(d[j]), (f, o, p, i, int(FRAMES[j]))
    if maxdiff != 0.0:
        fails.append('changed outside window (declaration-only fill): max diff %g at %s'
                     % (maxdiff, worst))
    # non-channel files identical
    for fn in sorted(set(before) | set(after)):
        if fn in ('anim.json', 'look.json'):
            continue
        if before.get(fn) != after.get(fn):
            fails.append('non-channel file changed: %s' % fn)
    # existing glow pulse: peak plateau exact, on the word, base restored
    word = decl.get('word_frame')
    for idx in range(3):
        curve = glow_curve(after, 'Speed grid | Spindle', idx)
        win = curve[(FRAMES >= 1100) & (FRAMES <= 1200)]
        peak = win.max()
        plateau = [int(FRAMES[1099 + j]) for j in range(len(win)) if win[j] == peak]
        if plateau != [1139, 1140, 1141]:
            fails.append('spindle glow index %d peak plateau %s != [1139, 1140, 1141]'
                         % (idx, plateau))
        if decl.get('peak_plateau') != [1139, 1141]:
            fails.append('declared peak_plateau %s != [1139, 1141]'
                         % (decl.get('peak_plateau'),))
        if word != 1139:
            fails.append('declared word_frame %s != 1139' % (word,))
        base_lo, base_hi = curve[1135 - 1], curve[1147 - 1]
        if base_lo != base_hi or not peak > base_lo:
            fails.append('spindle glow index %d base/peak wrong: base %g/%g peak %g'
                         % (idx, base_lo, base_hi, peak))
    return fails, len(ca), maxdiff


def main():
    base = load_base()
    ne4 = json.load(open(NE4))
    fill = json.load(open(FILL))
    print('spec-c2 files', len(base), 'frames 1 1962')
    # NE-1 already in spec-c2: NE4 was_keys must equal spec-c2 keys pre-NE4
    for e in ne4['entries']:
        sel = e['select']
        hit = [c for c in base['anim.json']['channels'] + base['anim.json']['static']
               if (c.get('owner'), c.get('path'), c.get('index'))
               == (sel['owner'], sel['path'], sel['index'])]
        assert len(hit) == 1 and [[k['co'][0], k['co'][1]] for k in hit[0]['keys']] == e['was_keys'], sel
    print('NE4 was_keys match spec-c2 (NE-1 applied) entries', len(ne4['entries']))
    before = apply_ne4(base, ne4)
    after = apply_speed(before, fill)
    fails, judged, maxdiff = check(before, after, fill)
    print('census files', len(base), 'judged', judged, 'unjudged 0 maxdiff', maxdiff)
    decl = fill['values']['speed_glow_existing']
    print('speed word', decl['word_frame'], 'peak plateau', decl['peak_plateau'],
          'window', decl['window'], 'entries', len(fill['entries']))
    print('base_rgb', [round(x, 6) for x in decl['base_rgb']],
          'peak_rgb', [round(x, 6) for x in decl['peak_rgb']],
          'peak_over_base', [round(x, 3) for x in decl['peak_over_base']])
    for name in ('size', 'history'):
        s = decl['siblings'][name]
        print('sibling', name, 'window', s['window'], 'plateau', s['peak_plateau'])
    cen = fill['values']['census']
    print('census members', len(cen['members']),
          'grid lines drawn', cen['grid_lines_drawn'], 'of', cen['grid_lines_total'])
    for m in cen['members']:
        if m['family'] != 'grid lines':
            print('member', repr(m['name']), 'runs', m['runs'], 'drawn', m['drawn_at_word'])
    if fails:
        print('CHECK FAIL', fails); return 1
    print('CHECK PASS')

    # known-bads, each must be refused/caught by name
    caught = []
    # 1 shifted peak: spindle glow keys +10
    mut = copy.deepcopy(after)
    for c in mut['look.json']['params']:
        if c['owner'] == 'Speed grid | Spindle' and c['path'] == GLOW:
            for k in c['keys']:
                if 1135 <= k['co'][0] <= 1147:
                    k['co'][0] += 10; k['hl'][0] += 10; k['hr'][0] += 10
            c['keys'].sort(key=lambda k: k['co'][0])
    f1, _, _ = check(before, mut, fill)
    caught.append(('shifted peak +10', f1))
    # 2 outside-window change: one tag key value at f504
    mut = copy.deepcopy(after)
    for c in mut['anim.json']['channels']:
        if c['owner'] == 'Tag | SIZE' and c['path'] == 'scale' and c['index'] == 0:
            for k in c['keys']:
                if k['co'][0] == 504.0:
                    k['co'][1] = 1.05
    f2, _, _ = check(before, mut, fill)
    caught.append(('outside-window change f504', f2))
    # 3 empty fill (no declaration)
    try:
        apply_speed(before, {'entries': [], 'values': {}})
        caught.append(('empty fill', []))
    except ValueError as e:
        caught.append(('empty fill', [str(e)]))
    # 4 invented axis-scaling entry
    bad = copy.deepcopy(fill)
    bad['entries'] = [{'row': 'NE-4', 'op': 'replace_channel', 'target': 'spec/anim.json',
                       'select': {'owner': 'B036 | Speed axis', 'path': 'scale', 'index': 0}}]
    try:
        apply_speed(before, bad)
        caught.append(('invented axis scaling entry', []))
    except ValueError as e:
        caught.append(('invented axis scaling entry', [str(e)]))
    # 5 wrong declared peak (f1143 retime claim)
    bad = copy.deepcopy(fill)
    bad['values']['speed_glow_existing']['peak_plateau'] = [1143, 1143]
    f5, _, _ = check(before, after, bad)
    caught.append(('declared peak 1143', f5))
    ok = 0
    for name, f in caught:
        print('known-bad', name, 'caught' if f else 'SURVIVED', f[:2])
        ok += bool(f)
    print('known-bads caught', ok, '/', len(caught))
    if ok != len(caught):
        print('PROOF FAIL'); return 1
    print('PROOF PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
