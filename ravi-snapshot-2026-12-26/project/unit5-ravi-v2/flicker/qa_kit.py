# Unit 5 v4 QA: kit size_jumps (v3 vs v4 against the unshrunk heads), factor match, tips, alpha, named ranges.
import json, os, sys, math
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import arrows
N = json.load(open('heads-nosep.json'))['heads']; V3 = json.load(open('heads-v3.json'))['heads']; V4 = json.load(open('heads-v4.json'))['heads']
K = json.load(open('factors-v4.json'))
def vis(r): return r['a'] > 0.01 and r['s'][2] > 1e-7
def conv(H): return {h: {int(f): dict(apex=r['apex'], base=r['base'], visible=vis(r)) for f, r in d['rows'].items()} for h, d in H.items()}
UN = conv(N)
j3, j4 = arrows.size_jumps(conv(V3), UN), arrows.size_jumps(conv(V4), UN)
# factor match + tip + alpha + untouched heads
fm = tip = alpha = 0.0; untouched_diff = 0.0
for h in V4:
    for f, r in V4[h]['rows'].items():
        a = V3[h]['rows'][f]
        tip = max(tip, math.dist(r['apex'], a['apex'])); alpha = max(alpha, abs(r['a'] - a['a']))
        if f in N[h]['rows'] and abs(N[h]['rows'][f]['s'][2]) > 1e-9:
            k = r['s'][2] / N[h]['rows'][f]['s'][2]
            fm = max(fm, abs(k - K.get(h, {}).get(f, 1.0)))
        if h not in K: untouched_diff = max(untouched_diff, max(abs(x - y) for x, y in zip(r['s'] + r['L'], a['s'] + a['L'])))
# max visible per-frame step of on-screen length ratio (shrunk/unshrunk) per head
def maxstep(H):
    m = {}
    for h in H:
        if h not in K: continue
        fs = sorted(int(f) for f in H[h]['rows'] if str(f) in N[h]['rows'])
        best = 0
        for p, f in zip(fs, fs[1:]):
            if f != p + 1: continue
            a, b = H[h]['rows'][str(p)], H[h]['rows'][str(f)]; c, d = N[h]['rows'][str(p)], N[h]['rows'][str(f)]
            if not all(vis(x) for x in (a, b, c, d)): continue
            L = lambda r: math.dist(r['apex'], r['base'])
            if min(L(a), L(b), L(c), L(d)) < 1: continue
            best = max(best, abs((L(b) / L(a)) / (L(d) / L(c)) - 1))
        m[h] = round(best, 4)
    return m
ranges = {'f320': (320, 320), 'f489-495': (489, 495), 'f694': (694, 694), 'f768': (768, 768), 'f888': (888, 888),
          'f924-988': (924, 988), 'f1070-1142': (1070, 1142), 'f1177': (1177, 1177), 'f1205': (1205, 1205),
          'f1292': (1292, 1292), 'f2973-2995': (2973, 2995)}
def inr(j, a, b): return [x for x in j if a - 1 <= x[1] <= b + 1]
rr = {k: dict(v3=len(inr(j3, *v)), v4=len(inr(j4, *v))) for k, v in ranges.items()}
hc = lambda j: len([x for x in j if 'houseboat' in x[0] or 'cutter' in x[0]])
res = dict(size_jumps_v3=len(j3), size_jumps_v3_houseboat_cutter=hc(j3), worst_v3=j3[:3],
           size_jumps_v4=len(j4), size_jumps_v4_houseboat_cutter=hc(j4), worst_v4=j4[:3],
           named_ranges=rr, factor_match_max_err=round(fm, 6), tip_moved_max_px=round(tip, 3),
           alpha_changed_max=round(alpha, 6), untouched_heads_max_diff=untouched_diff,
           max_step_v3=maxstep(V3), max_step_v4=maxstep(V4))
json.dump(res, open('qa-kit.json', 'w'), indent=1); print(json.dumps(res, indent=1))
