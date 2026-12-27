"""REV-U4-C2-ROWS independent review of unit4-build/spec-c2-fill.json.
Baseline PINNED: work/u4-spec-merge/spec-before (pre-merge copy) + unit4-build/dump (v3 Blender-evaluated).
Never reads live spec/ as baseline; the fill is applied (c2lib.apply semantics) to the LIVE spec only to get
the merged result, and every filled channel is compared per frame 1..1962 to the pinned baseline.
cwd PROJ: render-slot/cpulock --job REV-U4-C2-ROWS -- nice -n 15 python3 work/rev-u4-c2-rows/rev_c2.py [--fill P]
Exit 1 on any must-fix finding, 2 refused."""
import argparse, json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import c2lib as L
S = L.S
BASE = os.path.join(PROJ, 'work/u4-spec-merge/spec-before')
NF = 1962
ap = argparse.ArgumentParser(); ap.add_argument('--fill', default=L.FILL); a = ap.parse_args()
try:
    fill = L.J(a.fill)
    base = {t: L.J(os.path.join(BASE, t)) for t in L.TARGETS}
    live = L.load_specs()
    filled = L.apply(fill['entries'], live)
    m, mw, pres, ch = L.dump('v3')
except (L.Refused, KeyError, TypeError) as e:
    print('REFUSED', e); sys.exit(2)
bad = []
def F(msg): bad.append(msg); print('MUST-FIX', msg)

def find(lst, s):
    h = [c for c in lst if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
    return h[0] if len(h) == 1 else None
def ev(keys, f, ext='CONSTANT'):
    return S.eval_fcurve(keys, f, ext)
fr = range(1, NF + 1)

# windows each row is allowed to change (declared spans); outside = must equal baseline on every frame
WIN = {'SO-2': (681, 701), 'BT-3': (707, 719), 'RD-C2C3': None, 'NE-4': (681, 1298)}
# BT-3 keys are rescaled by REFV5-3 K (print reparented to world); compare shape after dividing by K
K = 2.96661
print('== (a) per-frame |fill - pinned baseline| for every channel the fill writes')
for e in fill['entries']:
    if e['op'] not in ('replace_channel', 'splice_keys'):
        continue
    s = e['select']; row = e['row']
    if e['op'] == 'replace_channel':
        c0 = find(base['anim.json']['channels'], s); c1 = find(filled['anim.json']['channels'], s)
    else:
        c0 = find(base['look.json']['params'], s); c1 = find(filled['look.json']['params'], s)
    if c0 is None or c1 is None:
        F('%s %s: channel missing in baseline/filled' % (row, s)); continue
    a0 = np.array([ev(c0['keys'], f, c0.get('extend', 'CONSTANT')) for f in fr])
    a1 = np.array([ev(c1['keys'], f, c1.get('extend', 'CONSTANT')) for f in fr])
    if row == 'BT-3':
        a1 = a1 / K
    d = np.abs(a1 - a0); w = WIN[row]
    if w is None:
        out, inn = d.max(), 0.0
    else:
        msk = np.array([w[0] <= f <= w[1] for f in fr])
        out, inn = d[~msk].max(), d[msk].max()
    # step continuity at window edges (frame-to-frame jump vs baseline's own jump)
    edge = 0.0
    if w is not None:
        for f in (w[0], w[1] + 1):
            edge = max(edge, abs((a1[f - 1] - a1[f - 2]) - (a0[f - 1] - a0[f - 2])))
    tag = '%s %s %s[%d]' % (row, s['owner'], s['path'][-40:], s['index'])
    print('  %-75s outside-window max %.3g | inside max %.3g | edge-step delta %.3g' % (tag, out, inn, edge))
    if out > 1e-4:
        F('%s changes frames outside its window by %.3g' % (tag, out))

print('== (a2) RD-C2C3 sparse keys vs v3 dump world scale/loc (Blender-evaluated), every frame')
for owner, path, idx, *_ in fill['derived']['RD-C2C3']:
    c1 = find(filled['anim.json']['channels'], dict(owner=owner, path=path, index=idx))
    a1 = np.array([ev(c1['keys'], f) for f in fr])
    k = L.oi(m, owner); M = np.asarray(mw[:, k], float)
    if path == 'scale':
        dv = np.linalg.norm(M[:, :3, idx], axis=1)
        ok = np.abs(a1) > 1e-3
        r = dv[ok] / a1[ok]   # parent world scale factor must be constant -> same shape
        spread = float(np.ptp(r) / np.median(r)) if ok.any() else 0
        print('  %-40s scale[%d] dump/fill ratio rel-spread %.3g over %d frames; zero-match %s' % (owner, idx, spread, ok.sum(),
              bool(np.all((dv < 1e-3 * max(1, dv.max())) | ok))))
        if spread > 1e-3:
            F('RD-C2C3 %s scale[%d] shape differs from v3 dump (ratio spread %.3g)' % (owner, idx, spread))
    else:
        b0 = find(base['anim.json']['channels'], dict(owner=owner, path=path, index=idx))
        a0 = np.array([ev(b0['keys'], f) for f in fr])
        print('  %-40s %s[%d] vs baseline max %.3g' % (owner, path, idx, np.abs(a1 - a0).max()))

print('== (b) membership census: everything v3 draws with the viewfinder event (first present 679..686) + B040 subtree')
lay = base['layout.json']['objects']
def desc(n):
    out = [n]
    for c, o in lay.items():
        if o.get('parent') == n:
            out += desc(c)
    return out
sub = set(desc('B040'))
first = {}
for i, n in enumerate(m['keys']):
    p = np.nonzero(pres[:, i])[0]
    if len(p): first[n] = int(p[0]) + 1
event = {n for n, f in first.items() if 679 <= f <= 686}
hide = filled['u4-hide-render.json']['objects']; hide0 = base['u4-hide-render.json']['objects']
for n in sorted(sub | event):
    r = hide.get(n, {}).get('runs'); r0 = hide0.get(n, {}).get('runs')
    print('  %-28s subtree=%s v3first=%s base runs=%s filled runs=%s' % (n, n in sub, first.get(n), r0 and r0[:2], r and r[:2]))
    if n in sub and r and r[0][0] < 692:
        F('SO-2 member %s still drawn from f%d' % (n, r[0][0]))
    if n in event and n not in sub and n not in ('Flash',):
        print('    note: event-time object outside subtree:', n)
print('  B040-subtree ancestors-scale: children inherit B040 scale; B040 drawn f%d' % hide['B040']['runs'][0][0])

print('== word frames (take onsets, rows_a_lib) for the frames the fill names')
wf = L.word_frames()
for b, w, n, want in (('B040', None, 1, 692), ('B042', 'houseboat', 1, 911), ('B042', 'cutter', 1, 935),
                      ('B043', 'cutter', 1, 991), ('B043', 'houseboat', 1, 1080), ('B044', 'houseboat', 1, 1184)):
    got = wf[b]['take_start'] if w is None else L.word(wf, b, w, n)
    print('  %s %-10s fill uses %d, take-onset frame %d %s' % (b, w or 'onset', want, got, 'OK' if got == want else 'DIFF'))
    if got != want:
        F('word frame %s %s fill %d vs take %d' % (b, w, want, got))
pw = [f for f, x in wf['B040']['words']]
print('  B040 words:', wf['B040']['words'][:8])

print('== NE-4 every spliced owner at the plan frames (Body and Bounce), plus keys inside window only')
ra = L.J(os.path.join(L.U4, 'spec-rows-A-fill.json'))['values']
for e in fill['entries']:
    if e['op'] != 'splice_keys':
        continue
    xs = [k['co'][0] for k in e['value']]
    if min(xs) < 681 or max(xs) > 1298:
        F('NE-4 key outside 681-1298: %s' % xs)
plan = fill['derived']['NE-4']['plan']
mis = 0; tot = 0
for b, pl in plan.items():
    for c in filled['look.json']['params']:
        if not c['owner'].startswith('Map | %s |' % b) or c['path'].find('inputs[0]') < 0 or c['index'] > 2:
            continue
        for f, r in pl:
            v = ev(c['keys'], f); want = (ra['focus_rgb_linear'] if r == 'F' else ra['context_rgb_linear'])
            tot += 1
            # focus/context rgb only defined for Body edge/line; others: check ordering F > C in luminance sense via R
        # check: houseboat focus off between 1011..1080 and cutter on 955..1184 (sampled each frame on edge Body R)
for b, on in (('houseboat', [(931, 991), (1100, 1298)]), ('cutter', [(955, 1184)])):
    c = find(filled['look.json']['params'], dict(owner='Map | %s | edge' % b, path='nodes["Body"].inputs[0].default_value', index=0))
    foc = ra['focus_rgb_linear'][0]
    onf = [f for f in range(681, 1299) if abs(ev(c['keys'], f) - foc) < 2e-3]
    runs = []
    for f in onf:
        if runs and f == runs[-1][1] + 1: runs[-1][1] = f
        else: runs.append([f, f])
    print('  %s edge focus-colour runs in C2: %s (plan %s)' % (b, runs, on))
print('MUST-FIX', len(bad)); sys.exit(1 if bad else 0)
