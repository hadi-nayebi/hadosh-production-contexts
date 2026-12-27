"""U5-ARCS-DASHES-2 census: v7 dump drawn spans (compare definition: pres==1 and
max column norm > 1e-3) retimed to GEN frames, for every family the bend pieces
replace or rebuild; plus GEN spec alpha>0 spans for the built names."""
import json, os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import timing
meta = json.load(open(os.path.join(ROOT, 'unit5-build/dump/v7.json')))
keys, F, N = meta['keys'], meta['n_frames'], len(meta['keys'])
mw = np.memmap(os.path.join(ROOT, 'unit5-build/dump/v7.mw.f32'), dtype='<f4', mode='r', shape=(F, N, 12))
col = np.memmap(os.path.join(ROOT, 'unit5-build/dump/v7.col.f32'), dtype='<f4', mode='r', shape=(F, N, 4))
pres = np.memmap(os.path.join(ROOT, 'unit5-build/dump/v7.pres.u8'), dtype='u1', mode='r', shape=(F, N))
retime = json.load(open(os.path.join(ROOT, 'work/u5-gen-inputs/retime.json')))
W = timing.remap_fn([tuple(e) for e in retime['edits']])
G1 = W(F)
GEN2V7 = np.zeros(G1 + 1, dtype=int)
for f in range(1, F + 1):
    GEN2V7[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2V7[g] == 0:
        GEN2V7[g] = GEN2V7[g - 1]
print('v7 frames', F, 'GEN frames', G1)

def runs(mask, base=1):
    out, s = [], None
    for i, v in enumerate(mask):
        if v and s is None: s = i
        if not v and s is not None: out.append([s + base, i - 1 + base]); s = None
    if s is not None: out.append([s + base, len(mask) - 1 + base])
    return out

def census(name):
    j = keys.index(name)
    m = np.asarray(mw[:, j]).reshape(F, 3, 4)
    scale = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
    drawn = (np.asarray(pres[:, j]) == 1) & (scale > 1e-3)
    alpha = np.asarray(col[:, j, 3])
    gen_drawn = drawn[GEN2V7[1:] - 1]
    gen_alpha = alpha[GEN2V7[1:] - 1]
    return dict(type=meta['types'].get(name), v7_drawn=runs(drawn),
                gen_drawn=runs(gen_drawn), gen_drawn_alpha_pos=runs(gen_drawn & (gen_alpha > 0)),
                alpha_min_drawn=float(alpha[drawn].min()) if drawn.any() else None)

lay = json.load(open(os.path.join(ROOT, 'unit5-build/spec/layout.json')))
fams = {}
for k in keys:
    fam = re.sub(r' \d+$', ' N', k)
    if any(s in fam for s in ('Arc |', 'Glow run', 'Common run', 'Mean', 'Axis size', 'Axis history', 'Axis speed', 'Datum')):
        fams.setdefault(fam, []).append(k)
for fam in sorted(fams):
    names = fams[fam]
    in_layout = [n for n in names if n in lay['objects']]
    ex = {kk: [n for n in names if n in lay['excluded'].get(kk, [])] for kk in ('kit_arrow', 'not_drawn')}
    sample = census(names[0])
    # span agreement across family
    spans = {json.dumps(census(n)['gen_drawn']) for n in names}
    print(f"{fam}: n={len(names)} in_layout={len(in_layout)} kit_arrow={len(ex['kit_arrow'])} "
          f"not_drawn={len(ex['not_drawn'])} distinct_gen_spans={len(spans)} sample={names[0]} {sample}")

print('--- replaced / same-name ref spans (GEN frames)')
for n in ['Arc | canoe 32','Arc | houseboat 32','Common run','Glow run | canoe',
          'Mean • shaft','Mean • head','Mean • shaft edge','Mean • tip edge',
          'Arrow base | Mean • head']:
    print(n, census(n))
spans32 = {json.dumps(census('Arc | %s 32' % b)['gen_drawn']) for b in
           ['canoe','carrack','coracle','cutter','galleon','houseboat','hovercraft',
            'kayak','longship','runabout','speedboat','trireme','yacht']}
print('arc32 distinct gen spans', spans32)
arr = json.load(open(os.path.join(ROOT, 'unit5-build/spec/arrows.json')))
def alpha_min(keys, span):
    # keys [[frame, rgba]] or [[frame, alpha]]; linear interp, min over span frames
    pts = [(k[0], k[1][3] if isinstance(k[1], list) else k[1]) for k in keys]
    vals = []
    for f in range(span[0], span[1] + 1):
        if f <= pts[0][0]: vals.append(pts[0][1])
        elif f >= pts[-1][0]: vals.append(pts[-1][1])
        else:
            for (fa, va), (fb, vb) in zip(pts, pts[1:]):
                if fa <= f <= fb: vals.append(va + (vb - va) * (f - fa) / (fb - fa)); break
    return min(vals)
for sec in ('arcs', 'dashes', 'glow_runs', 'axis_dashes'):
    for it in arr[sec]['items'][:1]:
        span = it['drawn_runs'][0]
        print(sec, it['id'], 'span', span,
              'color alpha min', alpha_min(it['color_keys'], span) if 'color_keys' in it else None,
              'fade alpha min', alpha_min(it['alpha_keys'], span) if 'alpha_keys' in it else None)
m = arr['mean_arrow']
print('mean shaft alpha min', alpha_min(m['shaft_color_keys'], m['drawn_runs'][0]),
      'head alpha min', alpha_min(m['head_color_keys'], m['drawn_runs'][0]),
      'head alpha first keys', m['head_color_keys'][:3], 'last', m['head_color_keys'][-3:])
print('common alpha min', alpha_min(arr['arcs']['common']['color_keys'], [1814, 2155]))
