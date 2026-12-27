#!/usr/bin/env python3
"""U3-C4-C6-PREP census on the accepted v6 dump (unit3-build/dump/v6.*).
Drawn = pres==1 and max basis-column norm > 1e-3 (compare_gen_u3 drawn_mask)."""
import json, math
import numpy as np

P = 'unit3-build/dump/v6'
h = json.load(open(P + '.json'))
NF, NO = h['shapes']['mw.f32'][:2]
mw = np.fromfile(P + '.mw.f32', dtype='<f4').reshape(NF, NO, 3, 4).astype(float)
col = np.fromfile(P + '.col.f32', dtype='<f4').reshape(NF, NO, 4).astype(float)
pres = np.fromfile(P + '.pres.u8', dtype='u1').reshape(NF, NO)
keys = h['keys']; idx = {k: i for i, k in enumerate(keys)}
sc = np.linalg.norm(mw[:, :, :3, :3], axis=2).max(2)
drawn = (pres == 1) & (sc > 1e-3)
out = {}

def spans(mask):
    f = np.where(mask)[0] + 1
    if len(f) == 0: return []
    br = np.where(np.diff(f) > 1)[0]
    return [[int(f[s]), int(f[e])] for s, e in zip(np.r_[0, br + 1], np.r_[br, len(f) - 1])]

# --- cut stillness: consecutive-frame change, frames 2900-2990 and 3400-3560
def stillness(lo, hi):
    rows = []
    for f in range(lo, hi):  # change INTO frame f+1
        d = np.abs(mw[f] - mw[f - 1])
        dm = float(d[drawn[f] | drawn[f - 1]].max()) if (drawn[f] | drawn[f - 1]).any() else 0.0
        dc = float(np.abs(col[f] - col[f - 1]).max())
        dp = int((pres[f] != pres[f - 1]).sum())
        rows.append((f + 1, dm, dc, dp))
    return rows
out['cut_c04_c05'] = stillness(2920, 2990)
out['cut_c05_c06'] = stillness(3400, 3560)

# --- leaders / threads / copper in 2189-4084 + shape/word counts
models = [k for k in keys if k.startswith('Model | ')]
words = [k for k in keys if k.startswith('Word | ')]
out['model_names'] = models; out['word_names'] = words
n_model = drawn[:, [idx[k] for k in models]].sum(1)
n_word = drawn[:, [idx[k] for k in words]].sum(1)
lead_like = [k for k in keys if any(t in k for t in ('Leader', 'Copper line', 'thread', 'Tether'))]
out['leaders'] = {}
for k in lead_like:
    sp = [s for s in spans(drawn[:, idx[k]]) if s[1] >= 2189]
    if not sp: continue
    a = max(sp[0][0], 2189); b = sp[-1][1]
    out['leaders'][k] = dict(spans=sp,
        model_range=[int(n_model[a-1:b].min()), int(n_model[a-1:b].max())],
        word_range=[int(n_word[a-1:b].min()), int(n_word[a-1:b].max())])
out['counts_at'] = {str(f): [int(n_model[f-1]), int(n_word[f-1])]
                    for f in (2189, 2400, 2500, 2541, 2561, 2570, 2948, 2949, 3200, 3470, 3471, 3800, 4084)}

# --- grid-ish objects drawn in range
out['grid'] = {k: spans(drawn[:, idx[k]]) for k in keys
               if ('Grid' in k or 'grid' in k) and drawn[2188:, idx[k]].any()}

# --- first drawn in 2189-4084, never drawn before 2189 (rendered types only)
RENDERED = {'MESH', 'CURVE', 'FONT', 'SURFACE', 'META', 'VOLUME', 'GPENCIL', 'GREASEPENCIL'}
first = []
for k in keys:
    if h['types'].get(k) not in RENDERED: continue
    d = drawn[:, idx[k]]
    if d[:2188].any() or not d[2188:].any(): continue
    first.append((int(np.argmax(d[2188:])) + 2189, k, spans(d)))
out['first_drawn'] = sorted(first)

# --- reframe: boat XY (boats_map angle x length from hub) through v6 camera, frames 1376-4084
bm = json.load(open('unit3-build/spec/boats_map.json'))['boats']
hub = np.array([0.1, -0.58, 0.1442])
cam = idx[h['camera_key_exact']]
worst = (1e9, None)
for f in range(1376, 4085):
    C = np.vstack([mw[f-1, cam], [0, 0, 0, 1]])
    Ci = np.linalg.inv(C)
    for b in bm:
        a = math.radians(b['angle_deg'])
        p = hub + np.array([b['length'] * math.cos(a), b['length'] * math.sin(a), 0.0])
        q = Ci @ np.append(p, 1.0)
        if q[2] >= -0.1: continue
        focal = 35.0 / 36.0 * 1280
        x = 640 + focal * q[0] / -q[2]; y = 360 - focal * q[1] / -q[2]
        m = min(x, 1280 - x, y, 720 - y)
        if m < worst[0]: worst = (float(m), (f, b['boat'], round(float(x), 1), round(float(y), 1)))
out['reframe_worst_margin_px'] = worst

# --- emphasis / exit / text-face object derivation
# SIZE / EARLIER axis tags + flash/shutter objects: name census
out['axis_tags'] = {k: spans(drawn[:, idx[k]]) for k in keys
                    if any(t in k for t in ('SIZE', 'EARLIER', 'RECENT')) and drawn[2188:, idx[k]].any()}
out['photo'] = {k: spans(drawn[:, idx[k]]) for k in keys
                if any(t in k for t in ('Flash', 'shutter', 'Shutter', 'Viewfinder', 'B033'))
                and drawn[2188:, idx[k]].any()}
json.dump(out, open('work/u3-c4-c6-prep/census.json', 'w'), indent=1)
print('leaders:', json.dumps(out['leaders'], indent=1))
print('counts_at (models,words):', out['counts_at'])
print('grid:', {k: v for k, v in out['grid'].items()})
print('reframe worst margin px:', worst)
print('first_drawn count:', len(first))
for f, k, sp in sorted(first): print(' ', f, k, sp[:3])
