"""Overlap separation is stable in time (no bpy, no render). Run:
python3 kit/selftest_overlap_stable.py
Known-bad case: Unit 6 v2 (houseboat/cutter heads flickered big/small, Hadi 19:14 Dec 23, 2026).
Its head dumps (unit6-ravi-v2/flicker/heads-*.json, from dump_heads.py) must FAIL the size-step
check and Unit 6 v3 must PASS; the kit's own rule rebuilt from the unshrunk dump must hold the
same factors as v3 and pass the strict 8% check (writes flicker/kitfix/factors-v3-kit.json). Exits non-zero on any failure."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arrows

ok = True


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


# 1 synthetic: two EQUAL heads side by side; float noise makes a different one 'smaller' each frame
rows, unsh = {}, {}
for f in range(1, 61):
    e = 1e-4 * (1 if f % 2 else -1)
    rows[f] = {'a': dict(apex=(0.0, 0.0), base=(-40.0 * (1 + e), 0.0), w=30.0),
               'b': dict(apex=(2.0, 14.0), base=(-38.0 * (1 - e) + 0.0, 14.0), w=30.0)}
legacy = [arrows.overlap_factors([rows[f]['a'], rows[f]['b']]) for f in range(1, 61)]
swaps = sum(1 for p, q in zip(legacy, legacy[1:]) if (p[0] < p[1]) != (q[0] < q[1]))
chk('legacy per-frame rule swaps the shrink between equal heads (the bug, reproduced)', swaps > 10, swaps)
need = arrows.overlap_need(rows)
kf = arrows.stable_overlap_factors(need, {'a': list(range(1, 61)), 'b': list(range(1, 61))})
ka, kb = kf['a'], kf['b']
chk('equal heads shrink TOGETHER by one factor', all(abs(ka[f] - kb[f]) < 1e-6 for f in ka), (ka[30], kb[30]))
chk('factor constant through the overlap', max(ka.values()) - min(ka.values()) < 1e-9, ka[30])
g = arrows.poly_gap(arrows.head_triangle_px(rows[30]['a']['apex'], rows[30]['a']['base'], 30, ka[30]),
                    arrows.head_triangle_px(rows[30]['b']['apex'], rows[30]['b']['base'], 30, kb[30]))
chk('shrunk heads at least one phone px apart, base >= 11 px', g >= arrows.OVERLAP_PAD_PX - 0.05
    and 30 * ka[30] >= arrows.MIN_HEAD_PX[1] - 1e-6, (round(g, 2), round(30 * ka[30], 1)))
# clearly smaller head gives way alone
r2 = {1: {'big': dict(apex=(0, 0), base=(-40, 0), w=30), 'small': dict(apex=(2, 14), base=(-22, 14), w=18)}}
n2 = arrows.overlap_need(r2)
chk('clearly smaller head gives way alone', 'small' in n2 and 'big' not in n2, n2)
# episode in the middle of a long range: eased in/out, no step > SIZE_STEP_MAX
fr = list(range(1, 201))
n3 = {'h': {f: 0.5 for f in range(80, 121)}}
k3 = arrows.stable_overlap_factors(n3, {'h': fr})['h']
mx = max(abs(k3[f] / k3[f - 1] - 1) for f in fr[1:])
chk('ramps ease in/out: largest frame step under 8% even for a 50% shrink', mx < arrows.SIZE_STEP_MAX, round(mx, 4))
chk('outside episode + ramp the head is full size', k3[50] == 1.0 and k3[150] == 1.0 and k3[100] == 0.5)

# 2 Unit 6 real data
D = os.path.join(HERE, '..', 'unit6-ravi-v2', 'flicker')
need_files = ('heads-nosep.json', 'heads-v2.json', 'heads-v3.json', 'factors-v3.json')
missing = [n for n in need_files if not os.path.exists(os.path.join(D, n))]
chk('Unit 6 known-bad data present', not missing, missing)
if not missing:
    N = json.load(open(os.path.join(D, 'heads-nosep.json')))['heads']
    V2 = json.load(open(os.path.join(D, 'heads-v2.json')))['heads']
    V3 = json.load(open(os.path.join(D, 'heads-v3.json')))['heads']

    def vis(r):
        return r['a'] > 0.01 and r['s'][2] > 1e-7

    def conv(H):
        return {h: {int(f): dict(apex=r['apex'], base=r['base'], visible=vis(r)) for f, r in d['rows'].items()}
                for h, d in H.items()}

    UN = conv(N)
    j2 = arrows.size_jumps(conv(V2), UN)
    j3 = arrows.size_jumps(conv(V3), UN)
    hb = [j for j in j2 if 'houseboat' in j[0] or 'cutter' in j[0]]
    chk('Unit 6 v2 (known bad) FAILS the size-step check', len(j2) > 0 and len(hb) > 0,
        '%d jumps, %d on houseboat/cutter, worst %s' % (len(j2), len(hb), j2[:1]))
    j3x = arrows.size_jumps(conv(V3), UN, thr=0.085)
    chk('Unit 6 v3 (baked 19:26, fixed-20-frame ramps) PASSES: no flicker, no step above 8.5%',
        not j3x and not [j for j in j3 if 'houseboat' in j[0] or 'cutter' in j[0]],
        'strict 8%%: %d smooth ramp steps at 8.0%%, worst %s -> kit rule now lengthens deep ramps' % (len(j3), j3[:2]))

    # the kit rule itself, rebuilt from the unshrunk heads, per family as arrow_hook groups them
    fams = {'boats': [n for n in N if n.startswith('Head |')],
            'house': [n for n in N if n.startswith('House') and n.endswith('head')],
            'mean': [n for n in ('Mean • head', 'Step • original • head') if n in N]}
    kit_k = {}
    for fam, hs in fams.items():
        fr_rows = {}
        for h in hs:
            for f, r in N[h]['rows'].items():
                if vis(r):
                    fr_rows.setdefault(int(f), {})[h] = dict(apex=r['apex'], base=r['base'], w=r['w'])
        fr_rows = {f: v for f, v in fr_rows.items() if len(v) >= 2}
        nd = arrows.overlap_need(fr_rows)
        kit_k.update(arrows.stable_overlap_factors(nd, {h: sorted(int(f) for f in N[h]['rows']) for h in hs}))
    F3 = json.load(open(os.path.join(D, 'factors-v3.json')))
    extra = sorted(set(kit_k) ^ set(F3))
    dmin = max(abs(min(kit_k[h].values()) - min(F3[h].values())) for h in F3 if h in kit_k)
    held = [(h, int(f)) for h, d in F3.items() for f, k in d.items()
            if k < 0.999 and abs(k - min(d.values())) < 1e-9]
    dheld = max(abs(kit_k[h][f] - F3[h][str(f)]) for h, f in held)
    chk('kit rule = Unit 6 v3 fix: same heads, same held factors (only deep ramps are longer)',
        not extra and dmin < 1e-4 and dheld < 1e-4,
        'heads %d, max diff held %.1e, depth %.1e' % (len(kit_k), dheld, dmin))
    json.dump({h: {str(f): round(k, 6) for f, k in d.items()} for h, d in kit_k.items()},
              open(os.path.join(D, 'kitfix', 'factors-v3-kit.json'), 'w'))

    def apply(H, kk):
        out = {}
        for h, d in H.items():
            out[h] = {}
            for f, r in d['rows'].items():
                k = kk.get(h, {}).get(int(f), 1.0)
                ax, ay = r['apex']; bx, by = r['base']
                out[h][int(f)] = dict(apex=(ax, ay), base=(ax + (bx - ax) * k, ay + (by - ay) * k), visible=vis(r))
        return out
    jk = arrows.size_jumps(apply(N, kit_k), UN)
    chk('kit rule applied to the unshrunk Unit 6 heads: no size step above 8%', not jk, jk[:5])

print('ALL PASS' if ok else 'SELFTEST FAILED', flush=True)
if not ok:
    sys.exit(1)
