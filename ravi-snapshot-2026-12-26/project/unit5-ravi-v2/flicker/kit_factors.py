# Unit 5 stable overlap factors FROM THE KIT (kit/arrows.py overlap_need + stable_overlap_factors, Dec 23 2026),
# per family exactly as arrow_hook groups them, on the unshrunk heads (heads-nosep.json, replay proven exact vs v3).
# Writes factors-v4.json (new) and factors-current-v3.json (what v3 did). Same output names apply_v4.py reads.
import json, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import arrows
D = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(D + '/heads-nosep.json'))['heads']
V = json.load(open(D + '/heads-v3.json'))['heads']
def vis(r): return r['a'] > 0.01 and r['s'][2] > 1e-7
fams = {'boats': [n for n in N if n.startswith('Head |')],
        'house': [n for n in N if n.startswith('House') and n.endswith('head')],
        'mean': [n for n in ('Mean • head', 'Step • original • head') if n in N]}
kit_k = {}
for fam, hs in fams.items():
    fr = {}
    for h in hs:
        for f, r in N[h]['rows'].items():
            if vis(r): fr.setdefault(int(f), {})[h] = dict(apex=r['apex'], base=r['base'], w=r['w'])
    fr = {f: v for f, v in fr.items() if len(v) >= 2}
    kit_k.update(arrows.stable_overlap_factors(arrows.overlap_need(fr), {h: sorted(int(f) for f in N[h]['rows']) for h in hs}))
json.dump({h: {str(f): round(k, 6) for f, k in d.items()} for h, d in kit_k.items()}, open(D + '/factors-v4.json', 'w'))
cur = {h: {f: (round(V[h]['rows'][f]['s'][2] / N[h]['rows'][f]['s'][2], 6) if abs(N[h]['rows'][f]['s'][2]) > 1e-9 else 1.0)
           for f in N[h]['rows']} for h in N if h in V}
json.dump(cur, open(D + '/factors-current-v3.json', 'w'))
for h, d in sorted(kit_k.items()):
    print(h, 'min k', round(min(d.values()), 3))
