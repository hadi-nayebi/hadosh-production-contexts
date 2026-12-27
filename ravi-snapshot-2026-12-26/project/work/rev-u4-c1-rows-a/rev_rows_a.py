"""REV-U4-C1-ROWS-A reviewer script (read-only; cwd PROJ).
1. rows A checks on the LIVE merged spec (no apply) and on the pre-merge spec (work/u4-spec-merge/spec-before)
2. merge faithfulness: every fill row's value == live spec entry
3. undeclared-change scan: for every live entry touched by a rows-A row, compare with pre-merge keys:
   keys after f680 identical? C1 keys that changed outside the declared spans?
4. OG-6 neighbours: objects under B037 | Size / B037 | History / Suspended XY that are NOT scaled (heads/labels at line ends)
5. NE-2: children of Map pin | speedboat (would inherit the z change)
"""
import copy, json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c1-rows-a'))
import rows_a_lib as L, check_rows_a as C

PRE = os.path.join(PROJ, 'work/u4-spec-merge/spec-before')


def load(d):
    return dict(look=L.J(os.path.join(d, 'look.json')), anim=L.J(os.path.join(d, 'anim.json')),
                hide=L.J(os.path.join(d, 'u4-hide-render.json')), layout=L.J(os.path.join(d, 'layout.json')))


f, wf, COL, TAB = C.ctx_fill(); dm = L.dump()
live = load(L.SPEC); pre = load(PRE)
print('== 1. row checks')
for nm, s in (('LIVE merged', live), ('PRE-merge', pre)):
    try:
        r = C.run_all(s, wf, COL, TAB, dm)
        for k in C.ROWS:
            print('%-12s %-5s %s  %s' % (nm, k, 'PASS' if r[k][0] else 'FAIL', '; '.join(r[k][1])[:220]))
    except L.Refused as e:
        print(nm, 'REFUSED', e)
try:
    ap = C.apply(pre, f)
    r = C.run_all(ap, wf, COL, TAB, dm)
    print('PRE+fill    ', {k: r[k][0] for k in C.ROWS})
except L.Refused as e:
    ap = None; print('PRE+fill REFUSED', e)

print('== 2. merge faithfulness (fill row == live)')
def entry(s, r):
    mt = r['match']
    if r['op'] == 'replace_runs':
        return s['hide']['objects'][mt['object']]['runs']
    if r['op'] == 'set':
        return s['layout']['objects'][mt['object']][mt['field']][mt['index']]
    lst = s['look']['params'] if r['target'] == 'look.json' else s['anim']['channels'] + s['anim']['static']
    h = [c for c in lst if c['owner'] == mt['owner'] and c['path'] == mt['path'] and c['index'] == mt['index']]
    return h
bad = 0; n = 0
for r in f['rows']:
    if r['op'] in ('note_same_keys_as_BC-1', 'owned_elsewhere'):
        continue
    n += 1; e = entry(live, r)
    if r['op'] in ('replace_runs', 'set'):
        ok = e == r['value']
    else:
        if len(e) != 1:
            ok = False
        elif r['op'] in ('replace_keys', 'add_param'):
            ok = e[0].get('keys') == r['keys']
        else:
            ok = abs(e[0].get('value') - r['value']) < 1e-12 and not e[0].get('keys')
    if not ok:
        bad += 1
        if bad <= 8: print('  MISMATCH', r['row'], r['op'], r['match'], (str(e)[:200]))
print('MERGE rows %d mismatched %d' % (n, bad))

print('== 3. undeclared changes vs pre-merge (replace_keys rows)')
def kf(ks): return [(k['co'][0], round(k['co'][1], 6), k.get('ipo'), k.get('h1'), k.get('h2'),
                     round(k['hl'][0], 4), round(k['hl'][1], 6), round(k['hr'][0], 4), round(k['hr'][1], 6)) for k in ks]
post_changed = 0; c1_changed = []
for r in f['rows']:
    if r['op'] != 'replace_keys':
        continue
    e = entry(pre, r)
    if len(e) != 1:
        print('  pre entry missing', r['match']); continue
    old, new = kf(e[0]['keys']), kf(r['keys'])
    if [k for k in old if k[0] > 680] != [k for k in new if k[0] > 680]:
        post_changed += 1
        if post_changed <= 5:
            print('  POST-C1 CHANGED', r['row'], r['match']['owner'], r['match']['path'][:25], r['match']['index'])
            print('     old', [k[:2] for k in old if k[0] > 600][:8]); print('     new', [k[:2] for k in new if k[0] > 600][:8])
    if [k for k in old if k[0] <= 680] != [k for k in new if k[0] <= 680]:
        c1_changed.append((r['row'], r['match']['owner']))
print('POST-C1 key lists changed: %d ; C1 key lists changed: %d' % (post_changed, len(c1_changed)))
from collections import Counter
print('  C1 changed by row', Counter(x[0] for x in c1_changed))

print('== 3b. handle shape at the C1/C2 seam (key at <=680 and first key >680): flat handles?')
seam = Counter()
for r in f['rows']:
    if r['op'] not in ('replace_keys', 'add_param') or r['row'] not in ('BC-1', 'BC-2'):
        continue
    ks = r['keys']
    last = [k for k in ks if k['co'][0] <= 680][-1]
    nxt = [k for k in ks if k['co'][0] > 680][:1]
    if nxt and abs(nxt[0]['co'][1] - last['co'][1]) > 1e-9:
        seam['C1 end -> next key differs (ramp starts at f%d)' % last['co'][0]] += 1
    if abs(last['hr'][1] - last['co'][1]) > 1e-9:
        seam['last C1 key has non-flat right handle'] += 1
print(dict(seam))

print('== 4. OG-6 neighbours')
lay = live['layout']['objects']
scaled = set(r['match']['owner'] for r in f['rows'] if r['row'] == 'OG-6')
par = {k: (v.get('parent') if isinstance(v, dict) else None) for k, v in lay.items()}
def anc(o):
    out = []
    while par.get(o):
        o = par[o]; out.append(o)
    return out
grp = [o for o in lay if any(a in ('B037 | Size', 'B037 | History', 'B037 | Suspended XY') for a in anc(o))]
m, mw, pres, ch = dm
for o in sorted(grp):
    if o in scaled or o.startswith('B037 | Parallel to'):
        continue
    if o in m['keys']:
        i = m['keys'].index(o); vis = np.nonzero(np.asarray(pres[:680, i]) > 0)[0]
        v = '%d C1 frames present (f%d-f%d)' % (len(vis), vis[0] + 1, vis[-1] + 1) if len(vis) else 'not present in C1'
    else:
        v = 'not in dump'
    print('  unscaled member', o, 'parent', par.get(o), '|', v)
print('  scaled', len(scaled))

print('== 5. NE-2 pin children')
for o, p in par.items():
    if p == 'Map pin | speedboat':
        print('  child', o)
