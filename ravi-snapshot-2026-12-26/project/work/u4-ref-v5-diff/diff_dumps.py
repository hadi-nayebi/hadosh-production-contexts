"""U4-REF-V5-DIFF: every-frame diff of two gen_proof_dump.py evaluated dumps (v3 accepted vs v5-C5 watched).
Streams frame by frame through np.memmap (constant memory). Keys/channels matched by NAME (not index).
Output: work/u4-ref-v5-diff/diff-raw.json (per key and per channel diff records + family groups).
Usage: python3 diff_dumps.py DIR_A LABEL_A DIR_B LABEL_B OUT.json
"""
import json, re, sys
import numpy as np

A_DIR, A_L, B_DIR, B_L, OUT = sys.argv[1:6]
TOL_T = 1e-3      # world units, translation
TOL_B = 1e-3      # basis (rotation*scale) components
TOL_C = 1e-3      # object colour
TOL_CH = 1e-4     # scalar channels (absolute)


def load(d, l):
    h = json.load(open('%s/%s.json' % (d, l)))
    F = h['shapes']['mw.f32'][0]
    mw = np.memmap('%s/%s.mw.f32' % (d, l), np.float32, 'r', shape=tuple(h['shapes']['mw.f32']))
    col = np.memmap('%s/%s.col.f32' % (d, l), np.float32, 'r', shape=tuple(h['shapes']['col.f32']))
    pr = np.memmap('%s/%s.pres.u8' % (d, l), np.uint8, 'r', shape=tuple(h['shapes']['pres.u8']))
    ch = np.memmap('%s/%s.ch.f32' % (d, l), np.float32, 'r', shape=tuple(h['shapes']['ch.f32']))
    return h, F, mw, col, pr, ch


ha, Fa, mwa, cola, pra, cha = load(A_DIR, A_L)
hb, Fb, mwb, colb, prb, chb = load(B_DIR, B_L)
assert Fa == Fb, (Fa, Fb)
F = Fa
f0 = ha['frames'][0]
ka, kb = ha['keys'], hb['keys']
ia = {k: i for i, k in enumerate(ka)}
ib = {k: i for i, k in enumerate(kb)}
common = [k for k in ka if k in ib]
only_a = [k for k in ka if k not in ib]
only_b = [k for k in kb if k not in ia]
IA = np.array([ia[k] for k in common]); IB = np.array([ib[k] for k in common])
ca = {c: i for i, c in enumerate(ha['channels'])}; cb = {c: i for i, c in enumerate(hb['channels'])}
chc = [c for c in ha['channels'] if c in cb]
CA = np.array([ca[c] for c in chc]); CB = np.array([cb[c] for c in chc])
N, M = len(common), len(chc)

# per frame flags and maxima
flag_t = np.zeros((F, N), bool); flag_b = np.zeros((F, N), bool); flag_c = np.zeros((F, N), bool)
flag_p = np.zeros((F, N), bool)
max_t = np.zeros(N); max_b = np.zeros(N); max_c = np.zeros(N)
arg_t = np.zeros(N, int); arg_b = np.zeros(N, int)
# presence both drawn (pres==1) masks: diffs only matter where at least one is drawn
drawn_any = np.zeros((F, N), bool)
flag_ch = np.zeros((F, M), bool); max_ch = np.zeros(M); arg_ch = np.zeros(M, int); nan_mis = np.zeros(M, int)
TI = [3, 7, 11]; BI = [0, 1, 2, 4, 5, 6, 8, 9, 10]
for f in range(F):
    a = np.asarray(mwa[f])[IA].astype(np.float64); b = np.asarray(mwb[f])[IB].astype(np.float64)
    dt = np.linalg.norm(a[:, TI] - b[:, TI], axis=1)
    db = np.abs(a[:, BI] - b[:, BI]).max(axis=1)
    dt = np.nan_to_num(dt, nan=0.0); db = np.nan_to_num(db, nan=0.0)
    dc = np.nan_to_num(np.abs(np.asarray(cola[f])[IA] - np.asarray(colb[f])[IB]).max(axis=1), nan=0.0)
    pa = np.asarray(pra[f])[IA]; pb = np.asarray(prb[f])[IB]
    flag_t[f] = dt > TOL_T; flag_b[f] = db > TOL_B; flag_c[f] = dc > TOL_C; flag_p[f] = pa != pb
    drawn_any[f] = (pa == 1) | (pb == 1)
    m = dt > max_t; max_t[m] = dt[m]; arg_t[m] = f + f0
    m = db > max_b; max_b[m] = db[m]; arg_b[m] = f + f0
    max_c = np.maximum(max_c, dc)
    xa = np.asarray(cha[f])[CA].astype(np.float64); xb = np.asarray(chb[f])[CB].astype(np.float64)
    na, nb = np.isnan(xa), np.isnan(xb)
    nan_mis += (na != nb)
    d = np.where(na | nb, 0.0, np.abs(xa - xb))
    flag_ch[f] = d > TOL_CH
    m = d > max_ch; max_ch[m] = d[m]; arg_ch[m] = f + f0


def runs(mask):
    """frame runs [start,end] (1-based scene frames) where mask is True"""
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    out = []; s = p = idx[0]
    for i in idx[1:]:
        if i != p + 1:
            out.append([int(s + f0), int(p + f0)]); s = i
        p = i
    out.append([int(s + f0), int(p + f0)])
    return out


def compress(r, limit=6):
    return r if len(r) <= limit else r[:3] + [['...', len(r) - 6]] + r[-3:]


BOATS = 'canoe kayak speedboat houseboat hovercraft cutter galleon yacht runabout coracle longship trireme carrack'.split()


def family(k):
    k = k.replace('#2', '')
    k = re.sub(r'\.\d{3}', '', k)
    for bt in BOATS:
        k = re.sub(r'\b%s\b' % bt, '*', k, flags=re.I)
    return k


keyrec = []
for j, k in enumerate(common):
    dm = drawn_any[:, j]
    vis_t = flag_t[:, j] & dm; vis_b = flag_b[:, j] & dm; vis_c = flag_c[:, j] & dm
    vis_p = flag_p[:, j]
    if not (flag_t[:, j].any() or flag_b[:, j].any() or flag_c[:, j].any() or vis_p.any()):
        continue
    keyrec.append(dict(key=k, family=family(k), type=ha['types'].get(k),
                       max_t=round(float(max_t[j]), 5), at_t=int(arg_t[j]),
                       max_b=round(float(max_b[j]), 5), at_b=int(arg_b[j]), max_c=round(float(max_c[j]), 5),
                       frames_t_drawn=int(vis_t.sum()), frames_b_drawn=int(vis_b.sum()), frames_c_drawn=int(vis_c.sum()),
                       frames_pres=int(vis_p.sum()),
                       frames_any_undrawn_only=int(((flag_t[:, j] | flag_b[:, j] | flag_c[:, j]) & ~dm).sum()),
                       runs_t=compress(runs(vis_t)), runs_b=compress(runs(vis_b)), runs_c=compress(runs(vis_c)),
                       runs_pres=compress(runs(vis_p)),
                       pres_a_drawn=int((np.asarray(pra[:, ia[k]]) == 1).sum()),
                       pres_b_drawn=int((np.asarray(prb[:, ib[k]]) == 1).sum())))
chrec = []
for j, c in enumerate(chc):
    if flag_ch[:, j].any() or nan_mis[j]:
        chrec.append(dict(channel=c, max=round(float(max_ch[j]), 6), at=int(arg_ch[j]), frames=int(flag_ch[:, j].sum()),
                          nan_mismatch=int(nan_mis[j]), runs=compress(runs(flag_ch[:, j]))))
fam = {}
for r in keyrec:
    g = fam.setdefault(r['family'], dict(family=r['family'], n=0, max_t=0, max_b=0, max_c=0, frames_vis_any=set(),
                                         n_visible=0, keys=[]))
    g['n'] += 1; g['keys'].append(r['key'])
    g['max_t'] = max(g['max_t'], r['max_t']); g['max_b'] = max(g['max_b'], r['max_b']); g['max_c'] = max(g['max_c'], r['max_c'])
    vis = r['frames_t_drawn'] + r['frames_b_drawn'] + r['frames_c_drawn'] + r['frames_pres']
    g['n_visible'] += vis > 0
famrec = []
for g in fam.values():
    j_idx = [common.index(k) for k in g['keys']]
    m = np.zeros(F, bool)
    for j in j_idx:
        m |= ((flag_t[:, j] | flag_b[:, j] | flag_c[:, j]) & drawn_any[:, j]) | flag_p[:, j]
    g['visible_runs'] = compress(runs(m), 8); g['visible_frames'] = int(m.sum())
    del g['frames_vis_any']
    famrec.append(g)
famrec.sort(key=lambda g: -max(g['max_t'], g['max_b'], g['max_c']))
cam = ha['camera_key']
jc = common.index(cam) if cam in common else None
out = dict(a=dict(dir=A_DIR, label=A_L, source=ha['source'], sha=ha['sha256_before']),
           b=dict(dir=B_DIR, label=B_L, source=hb['source'], sha=hb['sha256_before'], sha_after=hb['sha256_after']),
           frames=F, tol=dict(t=TOL_T, basis=TOL_B, col=TOL_C, ch=TOL_CH),
           n_common=N, only_a=only_a, only_b=only_b, n_channels_common=M,
           channels_only_a=[c for c in ha['channels'] if c not in cb], channels_only_b=[c for c in hb['channels'] if c not in ca],
           camera=dict(key=cam, max_t=float(max_t[jc]) if jc is not None else None, max_b=float(max_b[jc]) if jc is not None else None),
           n_keys_differ=len(keyrec), n_keys_differ_visible=sum(1 for r in keyrec if r['frames_t_drawn'] + r['frames_b_drawn'] + r['frames_c_drawn'] + r['frames_pres']),
           families=famrec, keys=keyrec, channels=chrec)
json.dump(out, open(OUT, 'w'), indent=1)
print('DIFF OK common', N, 'only_a', len(only_a), 'only_b', len(only_b), 'keys differ', len(keyrec),
      'visible', out['n_keys_differ_visible'], 'families', len(famrec), 'channels differ', len(chrec),
      'camera max_t %.3g max_b %.3g' % (out['camera']['max_t'], out['camera']['max_b']))
