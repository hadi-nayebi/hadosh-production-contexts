"""Merge verification (numpy). For each item: its objects' curves in Ravi-v1 == worker test copy inside the item's window (+-8 f);
every curve not owned by any item's objects == Cut16-orig at all frames."""
import json, sys, os, re, numpy as np
D = os.path.expanduser('~/workspace/projects/section-zero-blender/unit6-ravi-v1/')
def C(n):
    d = json.load(open(D + f'logs/curves/{n}.json')); return {k: np.array(v) for k, v in d.items()}
orig, v1 = C('Cut16-orig'), C('Ravi-v1')
items = {w: (set(json.load(open(D + f'items/{w}/touches.json'))['objects']), json.load(open(D + f'items/{w}/touches.json'))['render']) for w in sys.argv[1:]}
def owner(key, objs):
    pre=key.split('::')[0]
    return pre in objs or pre.split(':',1)[-1] in objs or any(u.split(':', 1)[-1] in objs for u in re.split(r'(?<! )\|(?! )', pre))
allobjs = set().union(*[o for o, _ in items.values()])
res = {'missing_in_v1': sorted(set(orig) - set(v1)), 'new_in_v1': sorted(set(v1) - set(orig))}
bad = [k for k in orig if k in v1 and not owner(k, allobjs) and np.abs(orig[k] - v1[k]).max() > 1e-4]
res['untouched_changed_n'] = len(bad); res['untouched_changed'] = bad[:20]
for w, (objs, rng) in items.items():
    a, b = min(r[0] for r in rng) - 8, max(r[1] for r in rng) + 8
    wc = C(w) if os.path.exists(D + f'logs/curves/{w}.json') else None
    mism, outside, changed_in = [], [], 0
    for k in v1:
        if not owner(k, objs): continue
        if wc is not None:
            ref = wc.get(k)
            if ref is None or np.abs(ref[a-1:b] - v1[k][a-1:b]).max() > 1e-4: mism.append(k)
        o = orig.get(k)
        if o is not None:
            d = np.abs(o - v1[k]) > 1e-4
            if d[a-1:b].any(): changed_in += 1
            m = d.copy(); m[a-1:b] = False
            fr = np.nonzero(m)[0] + 1
            if len(fr): outside.append((k, int(fr[0]), int(fr[-1]), int(len(fr))))
    res[w] = {'window': [a, b], 'worker_copy': wc is not None, 'n_mismatch_vs_worker': len(mism), 'mismatch': mism[:5],
              'curves_changed_in_window': changed_in, 'diff_vs_orig_outside_window': outside[:12]}
json.dump(res, open(D + 'logs/merge_verify.json', 'w'), indent=1)
print('missing', res['missing_in_v1'][:5], 'new', res['new_in_v1'][:30], 'untouched_changed', res['untouched_changed_n'], res['untouched_changed'][:5])
for w in items:
    x = res[w]; print(w, x['window'], 'copy', x['worker_copy'], 'mism', x['n_mismatch_vs_worker'], x['mismatch'][:2], 'changed', x['curves_changed_in_window'], [(k[-50:], p, q, n) for k, p, q, n in x['diff_vs_orig_outside_window']][:4])
