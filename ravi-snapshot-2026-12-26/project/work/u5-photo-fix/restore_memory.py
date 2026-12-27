"""Restore Unit 5 Memory print objects dropped by the extract's drawn test (H215).

Cause: unit5-build/extract_spec_u5.py VIS = pres & (world scale > 1e-3) & alpha.
The print planes carry large geometry (image plane) at small scale: Memory 01
surface peaks at scale 8.30e-4, Memory 02 family at 3.1-3.9e-4, all below 1e-3,
so they classified not_drawn and never entered layout/assets/anim/hide/props.
Memory 01 frame children peak at 1.04-1.06e-3, just above, so the frame built
and the print did not: Hadi's empty photo frame (18:28 Dec 26).

Fix: re-derive the 7 objects exactly as extract_spec_u5.py derives kept
library objects (same evaluated dump, F1 rotation, retime, sparse refit),
with the drawn test corrected to scale > 1e-5 (absence floor is 1e-9 shrink;
smallest real peak here 3.1e-4). Self-proof first: recompute the existing
Memory 01 acetate entries and refuse unless layout/hide match the live spec.
Writes layout.json, assets.json, anim.json, u5-hide-render.json (backups in
work/u5-photo-fix/before-spec/). Props library is then rebuilt by
unit5-build/extract_u5_props.py from the patched spec.
"""
import collections, json, math, os, shutil, sys
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPEC = os.path.join(ROOT, 'unit5-build/spec')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S
import timing

def P(p): return os.path.join(ROOT, p)
def load(p): return json.load(open(P(p)))
def R9(v): return [round(float(x), 9) for x in v]

RESTORE = ['Memory 01 • the tray', 'Memory 02 • speed',
           'Memory 02 • speed / acetate', 'Memory 02 • speed / copper',
           'Memory 02 • speed / cuts', 'Memory 02 • speed / edge',
           'Memory 02 • speed / rebate']
PROOF_OBJ = 'Memory 01 • the tray / acetate'

DD = 'unit5-build/dump/'
inv = load(DD + 'dump-v7.json'); ev = load(DD + 'v7.json')
retime = load('work/u5-gen-inputs/retime.json')
F0, F1 = inv['frames']; assert (F0, F1) == (1, 3236)
objs = {o['name']: o for o in inv['objects']}
K = ev['keys']; NK = len(K); kidx = {n: i for i, n in enumerate(K)}
mw = np.fromfile(P(DD + 'v7.mw.f32'), np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile(P(DD + 'v7.col.f32'), np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile(P(DD + 'v7.pres.u8'), np.uint8).reshape(F1, NK)
wsc = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
VIS_OLD = (pres > 0) & (wsc > 1e-3) & (col[:, :, 3] > 0.01)
VIS_NEW = (pres > 0) & (wsc > 1e-5) & (col[:, :, 3] > 0.01)

EDITS = [tuple(e) for e in retime['edits']]
W = timing.remap_fn(EDITS)
G1 = W(F1); assert G1 == 3380
GEN2V7 = np.zeros(G1 + 1, dtype=int)
for f in range(1, F1 + 1):
    GEN2V7[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2V7[g] == 0: GEN2V7[g] = GEN2V7[g - 1]
GF = np.arange(1, G1 + 1)
GV = GEN2V7[1:] - 1

# F1 film frame, measured exactly as extract_spec_u5.py (uses VIS_OLD there)
def axis_dir(prefix, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' ') and '#' not in n and VIS_OLD[f - 1, kidx[n]]]
    Pt = mw[f - 1, ix, :, 3]; c = Pt.mean(0); u, s, vt = np.linalg.svd(Pt - c)
    return c, vt[0], s, len(ix)
cX, dX, sX, nX = axis_dir('Axis size'); cY, dY, sY, nY = axis_dir('Axis history'); cZ, dZ, sZ, nZ = axis_dir('Axis speed')
A = np.zeros((3, 3)); b = np.zeros(3)
for c, d in ((cX, dX), (cY, dY), (cZ, dZ)):
    Mp = np.eye(3) - np.outer(d, d); A += Mp; b += Mp @ c
O = np.linalg.solve(A, b)
def plus_sign(prefix, d, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' + ') and '#' not in n]
    return d if np.dot(mw[f - 1, ix, :, 3].mean(0) - O, d) > 0 else -d
dX, dY, dZ = plus_sign('Axis size', dX), plus_sign('Axis history', dY), plus_sign('Axis speed', dZ)
RV = np.array([dX, dY, dZ])
U, _, Vt = np.linalg.svd(RV); RV = U @ Vt
assert np.linalg.det(RV) > 0.999

def gen_world(n):
    i = kidx[n]
    M = mw[GV, i]
    Rw = np.einsum('ij,fjk->fik', RV, M[:, :, :3])
    t = O + (M[:, :, 3] - O) @ RV.T
    return Rw, t
def runs_of(v):
    out, s0 = [], None
    for g, x in enumerate(v, 1):
        if x and s0 is None: s0 = g
        if not x and s0 is not None: out.append([s0, g - 1]); s0 = None
    if s0 is not None: out.append([s0, len(v)])
    return out
def mat_to_quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2; w = .25 * s; x = (m[2, 1] - m[1, 2]) / s; y = (m[0, 2] - m[2, 0]) / s; z = (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; w = (m[2, 1] - m[1, 2]) / s; x = .25 * s; y = (m[0, 1] + m[1, 0]) / s; z = (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; w = (m[0, 2] - m[2, 0]) / s; x = (m[0, 1] + m[1, 0]) / s; y = .25 * s; z = (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; w = (m[1, 0] - m[0, 1]) / s; x = (m[0, 2] + m[2, 0]) / s; y = (m[1, 2] + m[2, 1]) / s; z = .25 * s
    q = np.array([w, x, y, z]); return q / np.linalg.norm(q)
def decompose(Rw):
    s = np.sqrt((Rw ** 2).sum(axis=1))
    q = np.zeros((len(Rw), 4)); prev = None
    for f in range(len(Rw)):
        if s[f].min() < 1e-12:
            q[f] = prev if prev is not None else [1, 0, 0, 0]; continue
        r = Rw[f] / s[f]
        qq = mat_to_quat(r)
        if prev is not None and np.dot(qq, prev) < 0: qq = -qq
        q[f] = qq; prev = qq
    return s, q
def _fits(xs, ys, tol, max_deg=2):
    for deg in range(0, max_deg + 1):
        if len(xs) <= deg: return True
        p = np.polyfit(xs - xs[0], ys, deg)
        if np.abs(np.polyval(p, xs - xs[0]) - ys).max() <= tol: return True
    return False
def greedy_breaks(xs, ys, tol, max_deg=2):
    n = len(xs); br = [0]; i = 0
    while i < n - 1:
        step = 1; j = i + 1
        while j < n - 1 and _fits(xs[i:min(n, i + 2 * step) + 1], ys[i:min(n, i + 2 * step) + 1], tol, max_deg):
            j = min(n - 1, i + 2 * step); step *= 2
        lo, hi = j, min(n - 1, i + 2 * step)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if _fits(xs[i:m + 1], ys[i:m + 1], tol, max_deg): lo = m
            else: hi = m - 1
        i = max(lo, i + 1); br.append(i)
    return [float(xs[k]) for k in br]
TOL = {'location': 2e-5, 'rotation_quaternion': 2e-5, 'scale': 2e-5, 'color': 2e-4}
def refit(xs, ys, tol):
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if np.abs(ys - ys[0]).max() <= tol: return None, float(ys[0]), 0.0
    br = greedy_breaks(xs, ys, tol)
    keys, rep = S.fit_keys(list(xs), list(ys), breaks=br, tol=tol * 1.0001)
    err, wf = S.max_error(keys, list(xs), list(ys))
    assert err <= tol * 2.5, ('refit error over tolerance', err, wf, tol)
    S.validate_keys(keys)
    return keys, None, err
def hold_hidden(v, vis):
    v = v.copy(); idx = np.flatnonzero(vis)
    if len(idx) == 0: return v
    near = idx[np.clip(np.searchsorted(idx, np.arange(len(v))), 0, len(idx) - 1)]
    prev = idx[np.clip(np.searchsorted(idx, np.arange(len(v))) - 1, 0, len(idx) - 1)]
    pick = np.where(np.abs(prev - np.arange(len(v))) <= np.abs(near - np.arange(len(v))), prev, near)
    v[~vis] = v[pick[~vis]]
    return v

def derive(n, vis_mat):
    o = objs[n]
    assert not o['parent'], n
    Rw, t = gen_world(n)
    vis = vis_mat[GV, kidx[n]]
    s, q = decompose(Rw)
    c = col[GV, kidx[n]]
    tr = dict(location=t, rotation_quaternion=q, scale=s, color=c)
    first = np.flatnonzero(vis)[0]
    layout = dict(type=o['type'], group='u5_props:Memory', collection='U5 | Memory', parent=None,
                  parent_type='OBJECT', mpi=[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                  loc=R9(tr['location'][first]), rot_mode='QUATERNION',
                  rot_quaternion=R9(tr['rotation_quaternion'][first]),
                  scale=R9(tr['scale'][first]), delta=None, hide_render=False, hide_viewport=False,
                  visible=True, color=R9(tr['color'][first]), cycles_vis=o.get('cycles_vis'),
                  holdout=False, shadow_catcher=False, materials=o['materials'], mat_link=o['mat_link'],
                  data=o['data'], modifiers=[], constraints=[], custom_props={}, label_kit=False)
    channels, static = [], []
    for path, arr in tr.items():
        for idx in range(arr.shape[1]):
            ys = hold_hidden(arr[:, idx], vis)
            keys, val, err = refit(GF, ys, TOL[path])
            row = dict(action=n + ' | GEN', owner_kind='OBJECT', owner=n, data=None, path=path,
                       index=idx, extend='CONSTANT', source='v7 eval (refit)',
                       fix='F1 film frame; restored H215 (extract drawn test scale>1e-3 dropped print planes)')
            if keys is None:
                row.update(keys=None, value=round(val, 9)); static.append(row)
            else:
                row['keys'] = keys; channels.append(row)
    hide = dict(runs=runs_of(vis), group='u5_props:Memory')
    return layout, channels, static, hide

# ---- self-proof: recompute an existing kept Memory child the extract's way
lay = load('unit5-build/spec/layout.json')
hid = load('unit5-build/spec/u5-hide-render.json')
pl, pc, ps, ph = derive(PROOF_OBJ, VIS_OLD)
assert pl == lay['objects'][PROOF_OBJ], ('proof layout mismatch', PROOF_OBJ)
assert ph == hid['objects'][PROOF_OBJ], ('proof hide mismatch', PROOF_OBJ, ph, hid['objects'][PROOF_OBJ])
print('SELF-PROOF ok: recomputed', PROOF_OBJ, 'layout+hide identical to live spec;',
      len(pc), 'channels,', len(ps), 'static')

# ---- derive the 7 with corrected drawn test; sanity: old test must say undrawn
derived = {}
for n in RESTORE:
    assert not VIS_OLD[:, kidx[n]].any(), ('old test draws it, not the bug', n)
    assert VIS_NEW[:, kidx[n]].any(), ('corrected test still undrawn', n)
    assert n in lay['excluded']['not_drawn'], n
    assert n not in lay['objects'], n
    derived[n] = derive(n, VIS_NEW)
    print('RESTORE', n, 'hide runs', derived[n][3]['runs'], 'channels', len(derived[n][1]),
          'static', len(derived[n][2]), 'mats', derived[n][0]['materials'])

if '--write' not in sys.argv:
    print('dry run only; pass --write to patch spec')
    sys.exit(0)

bk = P('work/u5-photo-fix/before-spec')
os.makedirs(bk, exist_ok=True)
for fn in ('layout.json', 'assets.json', 'anim.json', 'u5-hide-render.json'):
    shutil.copy2(os.path.join(SPEC, fn), os.path.join(bk, fn))

assets = load('unit5-build/spec/assets.json')
anim = load('unit5-build/spec/anim.json')
for n in RESTORE:
    layout, channels, static, hide = derived[n]
    lay['objects'][n] = layout
    lay['excluded']['not_drawn'].remove(n)
    hid['objects'][n] = hide
    anim['channels'].extend(channels)
    anim['static'].extend(static)
    if n not in assets['groups']['u5_props:Memory']['members']:
        assets['groups']['u5_props:Memory']['members'].append(n)
lay['objects'] = dict(sorted(lay['objects'].items()))
hid['objects'] = dict(sorted(hid['objects'].items()))
assets['groups']['u5_props:Memory']['members'].sort()
note = ' H215 restore Dec 26 2026: Memory print planes (scale<1e-3) re-derived, see work/u5-photo-fix/restore_memory.py.'
for d in (lay, assets, anim, hid):
    if note.strip() not in d.get('_status', ''):
        d['_status'] = d.get('_status', '') + note
for fn, d in (('layout.json', lay), ('assets.json', assets), ('anim.json', anim),
              ('u5-hide-render.json', hid)):
    with open(os.path.join(SPEC, fn), 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
print('WROTE spec: layout objects', len(lay['objects']), 'hide objects', len(hid['objects']),
      'anim channels', len(anim['channels']), 'static', len(anim['static']),
      'Memory members', len(assets['groups']['u5_props:Memory']['members']))
