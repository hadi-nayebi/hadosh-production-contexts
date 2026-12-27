# Proves heads-v3 = k(f) x heads-nosep (uniform scale about a fixed tip) on every head-frame.
import json, math
N = json.load(open('heads-nosep.json'))['heads']; V = json.load(open('heads-v3.json'))['heads']
worst = dict(uniform=0, tip_px=0, rot=0, missing=0); n = 0; shrunk = 0
for h in V:
    for f, r in V[h]['rows'].items():
        q = N[h]['rows'].get(f)
        if q is None: worst['missing'] += 1; continue
        n += 1
        if abs(q['s'][2]) < 1e-9: continue
        k = [r['s'][i] / q['s'][i] if abs(q['s'][i]) > 1e-9 else 1 for i in range(3)]
        worst['uniform'] = max(worst['uniform'], max(k) - min(k))
        worst['tip_px'] = max(worst['tip_px'], math.dist(r['apex'], q['apex']))
        worst['rot'] = max(worst['rot'], max(abs(a - b) for a, b in zip(r['q'], q['q'])))
        shrunk += k[2] < 0.999
print(json.dumps(dict(head_frames=n, shrunk_frames=shrunk, **{k: round(v, 5) for k, v in worst.items()})))
