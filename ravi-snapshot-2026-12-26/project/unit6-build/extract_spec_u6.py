"""U6-SPEC-FILL: unit6-build/spec/*.json from accepted v5g dump, C1 first (GEN 1-702).

Pattern unit5-build/extract_spec_u5.py. Values read from dump-v5g.json + v5g.* evaluated
arrays, retime map B (work/u6-gen-inputs/retime.json), findings MF1-MF16, audio sound.json.
GEN timeline via kit.timing.remap_fn: inserts hold picture (voice-only room tone), cuts
remove frames (voice earlier, picture keeps speed, word-tied events shift with words).
Drawn = present x object-colour alpha > 0.01 (sole material mixes transparency by Object
Info alpha; world scale is tiny by geometry design, so no scale term). Absence =
CONSTANT hide_render (MF14), never alpha-0/scale-0. Channels sparse-refit exact
piecewise polynomials (kit.sparse_keys.fit_keys), never per-frame baked.
Scope: --end GEN frame (default 702 = C1). Objects first drawn after scope are named
in TODO-FILL.tsv with owner U6-SPEC-FILL-C2, never hold C1.
--spec-dir/--pending-dir stage the fill away from live spec/ + spec-pending/, so a
later chunk fill never disturbs a build reading spec/ (U6-SPEC-FILL-C2, GEN 2323).
--camera-rig-fill PATH preserves that file's rig verbatim as camera.json rig (an extract
rerun must never overwrite U6-CAM-RIG's merged rig in spec/camera.json); rig coverage
beyond GEN 1319 is a named TODO (owner U6-CAM-RIG-C34).
MF3 applied when house objects are in scope: nothing house drawn before 'house.'
(GEN 1892); entrance alpha compressed/shifted, later sync preserved (see mf3_alpha).
Run from PROJ: render-slot/cpulock --job U6-SPEC-FILL-C2 -- nice -n 15 python3 unit6-build/extract_spec_u6.py --end 2323 --spec-dir unit6-build/spec-pending/spec-full-2323 --pending-dir unit6-build/spec-pending/spec-full-2323-pending --camera-rig-fill unit6-build/spec/camera.json
"""
import collections, hashlib, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
SPEC = os.path.join(HERE, 'spec')
if '--spec-dir' in sys.argv: SPEC = os.path.abspath(sys.argv[sys.argv.index('--spec-dir') + 1])
PENDING = os.path.join(HERE, 'spec-pending')
if '--pending-dir' in sys.argv: PENDING = os.path.abspath(sys.argv[sys.argv.index('--pending-dir') + 1])
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S, timing  # noqa
END = int(sys.argv[sys.argv.index('--end') + 1]) if '--end' in sys.argv else 702
CAM_FILL = sys.argv[sys.argv.index('--camera-rig-fill') + 1] if '--camera-rig-fill' in sys.argv else None
def P(p): return os.path.join(ROOT, p)
def load(p): return json.load(open(P(p)))
def sha256(p):
    h = hashlib.sha256()
    with open(P(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def R9(v): return [round(float(x), 9) for x in v]
DD = 'unit6-build/dump/'
INPUTS = [DD+'dump-v5g.json', DD+'v5g.json', DD+'v5g.mw.f32', DD+'v5g.col.f32', DD+'v5g.pres.u8',
          'work/u6-gen-inputs/retime.json', 'work/u6-gen-inputs/chunks.json',
          'work/u6-gen-inputs/findings.json', 'unit6-build/audio/sound.json']
for p in INPUTS: assert os.path.exists(P(p)), ('input missing (refused by name)', p)
inv = load(DD+'dump-v5g.json'); ev = load(DD+'v5g.json'); retime = load('work/u6-gen-inputs/retime.json')
chunks = load('work/u6-gen-inputs/chunks.json')['chunks']; findings = load('work/u6-gen-inputs/findings.json')
F1 = 2346; assert inv['frames'] == [1, F1] and ev['n_frames'] == F1 and ev['not_evaluated'] == []
assert ev['sha256_before'] == ev['sha256_after']
for fn, want in ev['files_sha256'].items(): assert sha256(DD+fn) == want, ('dump array hash', fn)
objs = {o['name']: o for o in inv['objects']}; assert len(objs) == 501
K = ev['keys']; kidx = {n: i for i, n in enumerate(K)}; NK = len(K)
extra_keys = [n for n in K if n not in objs]  # evaluated #2 duplicates, identical matrices (checked in proof)
mw = np.fromfile(P(DD+'v5g.mw.f32'), np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile(P(DD+'v5g.col.f32'), np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile(P(DD+'v5g.pres.u8'), np.uint8).reshape(F1, NK)
for mn, m in inv['materials'].items():
    assert 'ShaderNodeObjectInfo' in m['nodes']['types'] and 'ShaderNodeBsdfTransparent' in m['nodes']['types'], mn
VIS = (pres > 0) & (col[:, :, 3] > 0.01)
# timeline map B via kit timing remap
mb = retime['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0]-1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); G1 = W(F1); assert G1 == mb['gen'] == 2323, G1
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1]+1))
GEN2SRC = np.zeros(G1+1, dtype=int)
for f in range(1, F1+1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, G1+1):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g-1]
assert GEN2SRC[1] == 1 and GEN2SRC[G1] == F1
GF = np.arange(1, END+1); GV = GEN2SRC[1:END+1]-1
def gen_vis(n): return VIS[GV, kidx[n]]
def runs_of(v):
    out, s0 = [], None
    for g, x in enumerate(v, 1):
        if x and s0 is None: s0 = g
        if not x and s0 is not None: out.append([s0, g-1]); s0 = None
    if s0 is not None: out.append([s0, len(v)])
    return out
def fam(n): return re.split(r' \||\s•|\s\d', n)[0].strip()
# hub O = fleet shaft origins exactly (measured: all 13 shaft centres coincide)
shafts = sorted(n for n in objs if n.startswith('Shaft | '))
O = mw[99, [kidx[n] for n in shafts], :, 3].mean(0)
hub_spread = float(np.abs(mw[99, [kidx[n] for n in shafts], :, 3] - O).max())
assert hub_spread < 1e-6, ('fleet shaft origins do not coincide', hub_spread)
# classification
LEADERS = [x['name'] for x in findings['leaders']]  # MF4, 9
def classify(n):
    if objs[n]['type'] == 'CAMERA': return 'camera'
    if n in LEADERS: return 'leader_removed'
    if n.startswith(('Shaft | ', 'Head | ', 'Pin | ', 'Nucleus | ', 'Arrow base')): return 'kit_arrow'
    if re.match(r'^(House \d\d|House mean|Mean|Step) .*• (shaft|head)', n) or n in ('Mean • shaft edge', 'Mean • tip edge'): return 'kit_arrow'
    if n.startswith('Axis '): return 'axis_dash'
    if n.startswith('Arc '): return 'arc'
    if n.startswith('Light on '): return 'light_sweep'
    return 'library'
cls = {n: classify(n) for n in objs}; census = collections.Counter(cls.values())
kept_all = sorted(n for n, c in cls.items() if c == 'library')
# Full scope declares every library object (243): Drum 1 engraved 02/03 are drawn
# only v5g f~694-713, inside the MF7 drum-pause cut f696-726, so GEN never draws
# them; they stay declared always-hidden (census exact) instead of silently dropped.
kept = kept_all if END >= G1 else [n for n in kept_all if gen_vis(n).any()]
later = [n for n in kept_all if n not in kept]
never_drawn = [n for n in kept if not gen_vis(n).any()]
# sparse refit (U5 pattern)
def _fits(xs, ys, tol, max_deg=2):
    for deg in range(max_deg+1):
        if len(xs) <= deg: return True
        p = np.polyfit(xs-xs[0], ys, deg)
        if np.abs(np.polyval(p, xs-xs[0])-ys).max() <= tol: return True
    return False
def greedy_breaks(xs, ys, tol):
    n = len(xs); br = [0]; i = 0
    while i < n-1:
        step = 1; j = i+1
        while j < n-1 and _fits(xs[i:min(n, i+2*step)+1], ys[i:min(n, i+2*step)+1], tol):
            j = min(n-1, i+2*step); step *= 2
        lo, hi = j, min(n-1, i+2*step)
        while lo < hi:
            m = (lo+hi+1)//2
            if _fits(xs[i:m+1], ys[i:m+1], tol): lo = m
            else: hi = m-1
        i = max(lo, i+1); br.append(i)
    return [float(xs[k]) for k in br]
TOL = {'location': 2e-5, 'rotation_quaternion': 2e-5, 'scale': 2e-5, 'color': 2e-4}
def refit(xs, ys, tol):
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if np.abs(ys-ys[0]).max() <= tol: return None, float(ys[0]), 0.0
    keys, rep = S.fit_keys(list(xs), list(ys), breaks=greedy_breaks(xs, ys, tol), tol=tol*1.0001)
    err, wf = S.max_error(keys, list(xs), list(ys)); assert err <= tol*2.5, ('refit error', err, wf)
    S.validate_keys(keys); return keys, None, err
def hold_hidden(v, vis):
    v = v.copy(); idx = np.flatnonzero(vis)
    if len(idx) == 0: return v
    ar = np.arange(len(v))
    near = idx[np.clip(np.searchsorted(idx, ar), 0, len(idx)-1)]
    prev = idx[np.clip(np.searchsorted(idx, ar)-1, 0, len(idx)-1)]
    pick = np.where(np.abs(prev-ar) <= np.abs(near-ar), prev, near); v[~vis] = v[pick[~vis]]; return v
def mat_to_quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t+1)*2; q = [.25*s, (m[2,1]-m[1,2])/s, (m[0,2]-m[2,0])/s, (m[1,0]-m[0,1])/s]
    elif m[0,0] > m[1,1] and m[0,0] > m[2,2]:
        s = math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q = [(m[2,1]-m[1,2])/s, .25*s, (m[0,1]+m[1,0])/s, (m[0,2]+m[2,0])/s]
    elif m[1,1] > m[2,2]:
        s = math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q = [(m[0,2]-m[2,0])/s, (m[0,1]+m[1,0])/s, .25*s, (m[1,2]+m[2,1])/s]
    else:
        s = math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q = [(m[1,0]-m[0,1])/s, (m[0,2]+m[2,0])/s, (m[1,2]+m[2,1])/s, .25*s]
    q = np.array(q); return q/np.linalg.norm(q)
def decompose(Rw):
    s = np.sqrt((Rw**2).sum(axis=1)); q = np.zeros((len(Rw), 4)); prev = None
    for f in range(len(Rw)):
        if s[f].min() < 1e-12: q[f] = prev if prev is not None else [1,0,0,0]; continue
        qq = mat_to_quat(Rw[f]/s[f])
        if prev is not None and np.dot(qq, prev) < 0: qq = -qq
        q[f] = qq; prev = qq
    return s, q
# FONT class by DATA, not name (CRUDE-C1-FAULTS fault 3): rotation change relative to the
# camera over drawn frames in scope. Drum-engraved text rotates with its drum (GEN 1-1319:
# 31 FONT, 10.4-103.5 deg); label text holds one facing (11 FONT, 0.0000 deg, camera rotation
# constant) and gets MF10 facing by constraint, never baked keys. Threshold 1 deg sits in the
# measured empty gap (0.0000 vs >=10.4); relative-to-camera so a later camera move that the
# labels face through does not reclassify them as engraved.
def quat_mul(a, b):
    aw, ax, ay, az = a.T; bw, bx, by, bz = b.T
    return np.array([aw*bw-ax*bx-ay*by-az*bz, aw*bx+ax*bw+ay*bz-az*by,
                     aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw]).T
_cam_name = [o['name'] for o in inv['objects'] if o['type'] == 'CAMERA'][0]
_, _q_cam = decompose(mw[GV, kidx[_cam_name]][:, :, :3])
font_class = {}
for n in kept:
    if objs[n]['type'] != 'FONT': continue
    _vis = gen_vis(n)
    if not _vis.any():  # never drawn in GEN (MF7 cut): classify on its v5g drawn frames
        _src = (pres[:, kidx[n]] > 0) & (col[:, kidx[n], 3] > 0.01)
        _vis = np.zeros(END, bool); _vis[min(END, int(np.flatnonzero(_src)[0]))] = True
    _, _q = decompose(mw[GV, kidx[n]][:, :, :3])
    _rel = quat_mul(np.array([_q_cam[:, 0], -_q_cam[:, 1], -_q_cam[:, 2], -_q_cam[:, 3]]).T, _q)
    _first = int(np.flatnonzero(_vis)[0])
    _dot = np.clip(np.abs(_rel @ _rel[_first]), 0, 1)
    _deg = float(np.degrees(2*np.arccos(_dot[_vis])).max())
    font_class[n] = dict(kind='engraved' if _deg > 1.0 else 'label',
                         rot_change_deg=round(_deg, 4), first_drawn=_first+1,
                         drawn=int(_vis.sum()))
GROW5 = ['Follow cutter', 'Follow houseboat', 'Voyage', 'Destination', 'Boatness']  # MF5 fade->grow
HOUSE_WORD_GEN = W(1927)   # 'house.' v5g f1927 (findings story_order)
CLUSTER_GEN = W(2188)      # 'cluster.' v5g f2188; Home drawings 1.2 s early move with MF3
mf3 = {}
def mf3_alpha(n, alpha):
    """MF3 story order on the GEN alpha curve. House mean point + home pins reach
    alpha>0.01 at GEN 1714-1717, 5.0-5.5 s before 'house.' GEN 1892: nothing house
    drawn before the word. Ramp already complete before the word (mean point):
    shift the entrance to the word, plateau/exit unchanged (min of shifted/original).
    Ramp still rising at the word (home pins, alpha 0.46 there, 1.0 at GEN 2323):
    compress [first, END] onto [word, END], end alpha/sync preserved. Home NN
    drawings: shift so alpha10 lands on 'cluster.', plateau/end unchanged."""
    a = alpha.copy(); drawn = np.flatnonzero(a > 0.01)
    if len(drawn) == 0: return a
    g0 = int(drawn[0]) + 1
    if n.startswith('Home pin ') or n in ('House mean point', 'House mean point \u2022 core'):
        if g0 >= HOUSE_WORD_GEN: return a
        if a[:HOUSE_WORD_GEN-1].max() >= 0.99:
            d = HOUSE_WORD_GEN - g0
            shifted = np.zeros_like(a); shifted[d:] = a[:-d]
            out = np.minimum(shifted, a); how = 'entrance shifted +%df to house word, plateau/exit unchanged' % d
        else:
            xs = np.linspace(g0, END, END - HOUSE_WORD_GEN + 1)
            out = np.zeros_like(a); out[HOUSE_WORD_GEN-1:] = np.interp(xs, np.arange(1, END+1), a)
            how = 'alpha ramp compressed GEN %d-%d onto %d-%d, end alpha preserved' % (g0, END, HOUSE_WORD_GEN, END)
        mf3[n] = dict(first_drawn_before=g0, first_drawn_after=int(np.flatnonzero(out > 0.01)[0]) + 1, method=how)
        return out
    if re.match(r'^Home \d\d \|', n):
        a10 = np.flatnonzero(a >= 0.1)
        if len(a10) == 0: return a
        d = CLUSTER_GEN - (int(a10[0]) + 1)
        if d <= 0: return a
        shifted = np.zeros_like(a); shifted[d:] = a[:-d]
        out = np.minimum(shifted, a)
        mf3[n] = dict(first_drawn_before=g0, first_drawn_after=int(np.flatnonzero(out > 0.01)[0]) + 1,
                      method='entrance shifted +%df so alpha10 lands on cluster word GEN %d, plateau/end unchanged' % (d, CLUSTER_GEN))
        return out
    return a
layout, channels, static, hide = {}, [], [], {}
fit_report = collections.Counter(); worst = collections.defaultdict(float); label_growth = {}
for n in kept:
    o = objs[n]; assert not o['parent'], ('parented kept', n)
    M = mw[GV, kidx[n]]; vis = gen_vis(n); s, q = decompose(M[:, :, :3])
    tr = dict(location=M[:, :, 3].copy(), rotation_quaternion=q, scale=s, color=col[GV, kidx[n]].copy())
    tr['color'][:, 3] = mf3_alpha(n, tr['color'][:, 3])  # MF3, no-op outside house/home scope
    vis = (pres[GV, kidx[n]] > 0) & (tr['color'][:, 3] > 0.01)
    if n in GROW5 and vis.any():  # MF5: grow from 3% dot, full at apex launch+16, alpha held full
        L = int(np.flatnonzero(vis)[0])+1; apex = min(END, L+16)
        full_alpha = float(tr['color'][apex-1, 3])
        for g in range(L, apex+1):
            u = (g-L)/16.0; tr['scale'][g-1] *= 0.03+0.97*(2*u-u*u); tr['color'][g-1, 3] = full_alpha
        label_growth[n] = dict(launch=L, apex=L+16, method='scale x grow profile dot 0.03 apex 16f applied in sampled track before refit (MF5)')
    hide[n] = dict(runs=runs_of(vis), group='u6_props:'+fam(n))
    first = int(np.flatnonzero(vis)[0]) if vis.any() else int(np.argmax(tr['color'][:, 3]))
    layout[n] = dict(type=o['type'], group='u6_props:'+fam(n), collection='U6 | '+fam(n), parent=None,
        parent_type='OBJECT', mpi=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]], loc=R9(tr['location'][first]),
        rot_mode='QUATERNION', rot_quaternion=R9(tr['rotation_quaternion'][first]), scale=R9(tr['scale'][first]),
        delta=None, hide_render=False, hide_viewport=False, visible=True, color=R9(tr['color'][first]),
        cycles_vis=o.get('cycles_vis'), holdout=False, shadow_catcher=False, materials=o['materials'],
        mat_link=o['mat_link'], data=o['data'], modifiers=[], constraints=[], custom_props={},
        label_kit=(o['type'] == 'FONT'))
    for path, arr in tr.items():
        if path == 'rotation_quaternion' and font_class.get(n, {}).get('kind') == 'label':
            continue  # MF10 label facing by constraint (spec-pending/u6-facing.json), never baked
        for idx in range(arr.shape[1]):
            if vis.any():
                keys, val, err = refit(GF, hold_hidden(arr[:, idx], vis), TOL[path]); worst[path] = max(worst[path], err)
            else:  # never drawn in GEN: static rest values, always hidden, no fake motion
                keys, val, err = None, float(arr[first, idx]), 0.0
            row = dict(action=n+' | GEN', owner_kind='OBJECT', owner=n, data=None, path=path, index=idx,
                       extend='CONSTANT', source='v5g eval (refit)', fix='MF14 hide_render absence')
            if keys is None: row.update(keys=None, value=round(val, 9)); static.append(row); fit_report['static'] += 1
            else: row['keys'] = keys; channels.append(row); fit_report['keys'] += len(keys); fit_report['animated'] += 1
# fleet tip tracks (pending arrows, MF11)
BOATS = sorted(n.split(' | ')[1] for n in objs if n.startswith('Head | '))
tips = {}
for b in BOATS:
    hn, sn = 'Head | '+b, 'Shaft | '+b; t = mw[GV, kidx[hn], :, 3]; vis = gen_vis(sn); tr = {}
    for idx in range(3):
        keys, val, err = refit(GF, hold_hidden(t[:, idx], vis), TOL['location'])
        tr[('x','y','z')[idx]] = keys if keys is not None else round(val, 9)
    tips[b] = dict(head_object_v5g=hn, drawn_runs=runs_of(vis), tip_keys=tr,
                   shaft_radius_scale=round(float(np.linalg.norm(mw[99, kidx[sn], :, 0])), 9))
def tip_track(head, shaft, start_min=None):
    t = mw[GV, kidx[head], :, 3]; vis = gen_vis(shaft); tr = {}
    for idx in range(3):
        keys, val, err = refit(GF, hold_hidden(t[:, idx], vis), TOL['location'])
        tr[('x','y','z')[idx]] = keys if keys is not None else round(val, 9)
    runs = runs_of(vis)
    if start_min and runs and runs[0][0] < start_min:  # MF3: not drawn before the word
        runs = [[max(a, start_min), b] for a, b in runs if b >= start_min]
    return dict(head_object_v5g=head, shaft_object_v5g=shaft, drawn_runs=runs, tip_keys=tr,
                shaft_radius_scale=round(float(np.linalg.norm(mw[99, kidx[shaft], :, 0])), 9))
LATER_ARROWS = [('house %02d' % i, 'House %02d \u2022 head' % i, 'House %02d \u2022 shaft' % i, HOUSE_WORD_GEN) for i in range(12)] + [
    ('house mean', 'House mean \u2022 head', 'House mean \u2022 shaft', HOUSE_WORD_GEN),
    ('mean', 'Mean \u2022 head', 'Mean \u2022 shaft', None),
    ('step original', 'Step \u2022 original \u2022 head', 'Step \u2022 original \u2022 shaft', None)]
later_tips = [dict(id=i, hub='Hub | local',
                   alpha=('MF3 entrance alpha compressed/shifted to house word GEN %d like home pins/mean point; '
                          'drawn_runs start clamped there' % HOUSE_WORD_GEN) if sm else
                         ('MF6 Mean shaft/tip edge pop-out v5g f1357 gets a fade exit in the arrow layer'
                          if i == 'mean' else 'alpha as v5g'),
                   **tip_track(h, sh, sm)) for i, h, sh, sm in LATER_ARROWS]
def drawn_span(names):
    fr = [g for n in names for g in range(1, END+1) if gen_vis(n)[g-1]]
    return [min(fr), max(fr)] if fr else None
# camera reference path + holds + angle off mean arrow axis (MF9 evidence)
cam = [o for o in inv['objects'] if o['type'] == 'CAMERA'][0]
Mc = mw[GV, kidx[cam['name']]]; cam_path = {}
for idx in range(3):
    keys, val, err = refit(GF, Mc[:, idx, 3], TOL['location'])
    cam_path['location_%d' % idx] = keys if keys is not None else round(val, 9)
mean_dir = mw[99, kidx['Mean • head'], :, 3]-O; mean_dir /= np.linalg.norm(mean_dir)
cam_dir = Mc[:, :, 3]-O; cam_dir = cam_dir/np.linalg.norm(cam_dir, axis=1)[:, None]
ang = np.degrees(np.arccos(np.clip(np.abs(cam_dir @ mean_dir), -1, 1)))
# grid size: median |tip-O| at GEN 350
mid = min(350, END); L = [np.linalg.norm(mw[GEN2SRC[mid]-1, kidx['Head | '+b], :, 3]-O) for b in BOATS]
grid_size = round(float(np.median(L)), 6)
house_word_gen = W(1927)  # 'house.' v5g f1927 (findings story_order)
os.makedirs(SPEC, exist_ok=True); os.makedirs(PENDING, exist_ok=True)
STATUS = 'spec fill Dec 26 2026 from accepted v5g dump (2346f -> GEN 2323f, scope GEN 1-%d); owned TODO rows name their job' % END
TODO = 'TODO_DUMP:'; todo_rows = []
def todo(path, note, owner): todo_rows.append((path, note, owner)); return TODO+note+' owner '+owner
def write(name, obj):
    if isinstance(obj, dict) and '_status' not in obj: obj = dict(_status=STATUS, **obj)
    json.dump(obj, open(os.path.join(SPEC, name), 'w'), indent=1, ensure_ascii=False)
def write_pending(name, obj):
    json.dump(dict(_status='NOT LOADED by build_unit: '+STATUS, **obj),
              open(os.path.join(PENDING, name), 'w'), indent=1, ensure_ascii=False)
write('render.json', dict(layer=0, preset='kit/render_preset.PRESET (Cycles)', name='06 • A step toward house',
    frame_start=1, frame_end=G1, fps=30, resolution=[1280, 720], percent=100, view_transform='Standard',
    look='None', exposure=0.0, gamma=1.0, film_transparent=False, motion_blur=False, compositor=False,
    view_layers=['ViewLayer'], camera=cam['name'],
    world=dict(name=inv['world']['name'], color=R9(inv['world']['color']), use_nodes=False),
    markers=[[c['id'], c['gen'][0]] for c in chunks], scene_props={'unit': 6, 'retime': 'work/u6-gen-inputs/retime.json map_B'},
    scope_gen=[1, END]))
write('sets.json', dict(job='U6-SPEC-FILL', library=None,
    library_reason='MF16: Unit 6 is all computer space, no workshop set, NO LANGUAGE MODELS sign',
    groups=dict(rigged_assets={}, rigid_movers={}), hubs={'Hub | local': R9(O)},
    hub_why={'Hub | local': 'O = fleet shaft origins exactly (13 centres coincide, spread %.2e, dump f100); MF1 grid origin = fleet hub' % hub_spread},
    z_story_frame=1,
    grids=[dict(name='Grid • local 1', hub='Hub | local', env='computer', size=grid_size, appear=1,
        leave=house_word_gen+24, pulses=[], level=1.0, z_axis=True,
        z_axis_reason='Z axis introduced in Unit 4 (third number straight up); Unit 6 grid draws Z (MF1)',
        reason='MF2 window follows fan subject: on from f1 while fleet fan is subject, leaves when subject changes to house at GEN %d (+24f kit exit dissolve); house grid f2220 removed (first house grid Unit 7); size median |tip-O| GEN %d' % (house_word_gen, mid))],
    grid_note='one kit grid instance local at O, world Z-up (MF1); pulses none declared (review call)'))
json.dump(dict(job='U6-SPEC-FILL', hubs={'Hub | local': R9(O)},
    why={'Hub | local': 'fleet shaft origins exactly, spread %.2e' % hub_spread}),
    open(os.path.join(SPEC if '--spec-dir' in sys.argv else HERE, 'spec-hub-fill.json'), 'w'), indent=1, ensure_ascii=False)
groups = collections.defaultdict(list)
for n in layout: groups[layout[n]['group']].append(n)
write('assets.json', dict(layer=2, library='unit6-build/assets/u6_props.blend',
    library_job=(todo_rows.append(('assets.json.library', 'extract props blend from ref, %d layout objects, MF10 facing, MF8 drum clearance, MF12 line width' % len(layout), 'U6-PROPS-LIB-2' if END > 1319 else 'U6-PROPS-LIB')), ('U6-PROPS-LIB-2' if END > 1319 else 'U6-PROPS-LIB') + ' extract props blend from unit6-build/ref/u6-v5g-build-ref.blend: only %d layout objects, geometry/materials/rest, no actions; MF10 label-FONT Damped Track facing via kit route (spec-pending/u6-facing.json, owner KIT-TEXT-FACING; drum-engraved FONT rotation is keyed in anim, not a constraint); MF8 drums world-placed, cards clear pins >=8px; MF12 line width >=1.5px' % len(layout))[1],
    how='linked, never appended; GEN rest transforms from layout.json',
    groups={g: dict(collection='U6 | '+g.split(':', 1)[1], members=sorted(m), animated=True) for g, m in sorted(groups.items())},
    animated_root=dict(collection='U6 | props', groups=sorted(groups)), procedural=[], label_rescale=None,
    desk_words=dict(job='U6-SPEC-FILL', decision='omit', library='kit/assets/desk_words.blend', how='no workshop desk in Unit 6 (MF16)', words={})))
write('layout.json', dict(layer=3, precision='rest = first drawn GEN frame in scope, evaluated v5g world matrix',
    delta_objects=[], objects=layout, excluded=dict(
        kit_arrow=sorted(n for n, c in cls.items() if c == 'kit_arrow'),
        axis_dash=sorted(n for n, c in cls.items() if c == 'axis_dash'),
        arc=sorted(n for n, c in cls.items() if c == 'arc'),
        light_sweep=sorted(n for n, c in cls.items() if c == 'light_sweep'),
        leader_removed=sorted(LEADERS), later_chunk=later,
        reasons={'kit_arrow': 'MF11 true 3D kit arrows pending (spec-pending/u6-arrows-pending.json, owner U6-ARROWS kit tip-arrow layer)',
                 'axis_dash': 'MF13 GN screen-constant dashes pending, owner U6-AXIS-DASH',
                 'arc': 'grouped-by-use arcs pending kit curve layer, owner U6-ARROWS',
                 'light_sweep': 'MF6 one travelling sweep with fades pending, owner U6-LIGHT-SWEEP',
                 'leader_removed': 'MF4 leaders removed (<=7 word labels); labels anchored at target',
                 'later_chunk': 'first drawn after GEN %d; fill in C2+ (owner U6-SPEC-FILL-C2)' % END})))
write('anim.json', dict(layer=4, channels=channels, static=static, rigs=[], pending=[],
    refused=['per-frame baked keys (refit sparse, tolerances %s)' % TOL, 'alpha-0/scale-0 absence (hide_render)',
             'baked label-FONT facing rotation (MF10 constraint, spec-pending/u6-facing.json, owner KIT-TEXT-FACING); drum-engraved FONT rotation restored as sparse keys (U6-SPEC-FONT-ROT)'], label_growth=label_growth,
    scope_gen=[1, END]))
write('u6-hide-render.json', dict(job='U6-SPEC-FILL', method='Absent = keyed Constant hide_render (MF14 alpha-0 hiding), never scale ~0',
    builder_call='kit.asset_place.add_presence(obj, runs)', objects=hide,
    always_visible=[], always_hidden=[], never_drawn_gen=never_drawn,
    never_drawn_why='drawn only inside an MF7 cut (Drum 1 engraved 02/03, v5g f~694-713 in cut f696-726); GEN never draws them, runs=[] hides every frame, declared so the library census stays exact at 243 (always_hidden must be disjoint from objects, spec_eval.hide_plan)',
    intended_diff_frames=[]))
write('look.json', dict(layer=5, attr_contract="Attribute node VIEW_LAYER reads property 'prop'", params=[],
    note='colour on Object.color (Object Info alpha -> transparency), keyed in anim.json'))
# no fades.json: empty groups refuse in builder; alpha fades in anim color channels
cam_loc = Mc[0, :, 3]; fwd_all = -Mc[:, :, 2]/np.linalg.norm(Mc[:, :, 2], axis=1)[:, None]
aim_all = Mc[:, :, 3] + fwd_all*0.5
def rail_fit(pts_all, sample_idx):
    pts = pts_all[sample_idx]; rail = []
    for i, pt in enumerate(pts):
        prev = pts[max(0, i-1)]; nxt = pts[min(len(pts)-1, i+1)]
        rail.append(dict(co=R9(pt), hl=R9(pt-(nxt-prev)/6), hr=R9(pt+(nxt-prev)/6)))
    dense = np.linalg.norm(np.diff(pts_all, axis=0), axis=1); cum = np.r_[0, np.cumsum(dense)]
    frac = cum[sample_idx]/cum[-1] if cum[-1] > 0 else np.zeros(len(sample_idx))
    return rail, frac
move = np.flatnonzero(np.abs(np.diff(Mc[:, :, 3], axis=0)).max(axis=1) > 1e-9)
if len(move) == 0:
    rig = dict(controller='Camera rig | controller', prop='dolly', start=R9(cam_loc), end=R9(cam_loc),
               look=R9(aim_all[0]), target=R9(aim_all[0]), track='TRACK_NEGATIVE_Z', constraint='TRACK_TO', up='UP_Y',
               dolly_keys=[S.key(1.0, 0.0, 'CONSTANT'), S.key(float(END), 0.0, 'CONSTANT')])
else:
    idx = sorted(set([0, int(move[0])] + list(range(int(move[0]), int(move[-1])+2, 30)) + [END-1]))
    crail, cfrac = rail_fit(Mc[:, :, 3], idx); arail, afrac = rail_fit(aim_all, idx)
    dolly = [S.key(float(i+1), float(f), 'LINEAR') for i, f in zip(idx, cfrac)]
    remap = [S.key(float(x), float(y), 'LINEAR') for x, y in zip(cfrac, afrac) if True]
    # strictly increasing x for remap (drop duplicate fractions, keep last)
    remap = [k for j, k in enumerate(remap) if j == len(remap)-1 or remap[j+1]['co'][0] > k['co'][0] + 1e-6]
    rig = dict(controller='Camera rig | controller', prop='dolly', start=R9(Mc[0, :, 3]), end=R9(Mc[-1, :, 3]),
               look=R9(aim_all[0]), target=R9(aim_all[-1]), track='TRACK_NEGATIVE_Z', constraint='TRACK_TO', up='UP_Y',
               rail_resolution=64, camera_rail=crail, aim_rail=arail, dolly_keys=dolly, aim_remap_keys=remap)
if CAM_FILL:  # preserve the merged rig verbatim; extract must never overwrite it
    rig = load(CAM_FILL)['rig']
    _scope = (rig.get('mf9') or {}).get('scope_gen') or [1, 1319]
    if _scope[1] < END:
        todo_rows.append(('camera.json.rig.c3c4', 'rig fill covers GEN 1-%d (MF9 orbit, preserved verbatim from %s); extend fit to GEN %d, dolly ends GEN %d until then' % (_scope[1], CAM_FILL, END, _scope[1]), 'U6-CAM-RIG-C34'))
else:
    todo_rows.append(('camera.json.rig.mf9', 'MF9 move camera >=25deg off arrow axis (reference angle 0.0deg C1) ; rig fitted to reference path in scope', 'U6-CAM-RIG'))
write('camera.json', dict(layer=6, job='U6-SPEC-FILL', object=cam['name'],
    data=dict(name=cam['data']['name'], lens=cam['data']['lens'], sensor=cam['data']['sensor'], type=cam['data']['type'],
              clip=R9(cam['data']['clip']), shift=R9(cam['data']['shift']), dof=False), rig=rig,
    reference_path=dict(what='v5g camera location GEN scope 1-%d' % END, keys=cam_path,
                        angle_off_mean_axis_deg=dict(min=round(float(ang.min()), 2), max=round(float(ang.max()), 2))),
    proof=dict(tol_px=0.05, worst_px=None, by='rig preserved verbatim from %s (mf9 scope %s)' % (CAM_FILL, (rig.get('mf9') or {}).get('scope_gen')) if CAM_FILL else 'U6-CAM-RIG (MF9 off-axis move changes picture by design)')))
write('sound.json', load('unit6-build/audio/sound.json'))
write('photo.json', dict(prints=[], note='no photo prints in Unit 6'))
write_pending('u6-arrows-pending.json', dict(layer='arrows', kit='kit/arrow_layer.py tip_arrows (U6-ARROWS): items need id/shaft_d/material/hub_spans/drawn_runs/tip_keys; shaft_d + material + hub_spans owed by U6-ARROWS, tracks/runs declared here',
    hub='Hub | local', hub_point=R9(O),
    tip_arrows=dict(items=[dict(id=b, hub='Hub | local',
        shaft_d=todo('spec-pending/u6-arrows-pending.json.tip_arrows.items[%d].shaft_d' % i, 'kit standard shaft diameter, head ~2x old (MF11), line >=1.5px (MF12)', 'U6-ARROWS'),
        **tips[b]) for i, b in enumerate(BOATS)]),
    later_arrows=dict(items=[dict(shaft_d=todo('spec-pending/u6-arrows-pending.json.later_arrows.items[%d].shaft_d' % i, 'kit standard shaft diameter, head ~2x old (MF11), line >=1.5px (MF12)', 'U6-ARROWS'), **t) for i, t in enumerate(later_tips)],
                      mean_edge_fade=todo('spec-pending/u6-arrows-pending.json.later_arrows.mean_edge_fade', 'MF6 Mean shaft/tip edge pop-out v5g f1357 (GEN 1353) gets fade exit', 'U6-ARROWS')),
    axis_dashes=dict(objects=sorted(n for n, c in cls.items() if c == 'axis_dash'), drawn_span_gen=drawn_span([n for n, c in cls.items() if c == 'axis_dash']), method='MF13 GN screen-constant dashes',
                     owner=todo('spec-pending/u6-arrows-pending.json.axis_dashes.owner', 'GN dash objects', 'U6-AXIS-DASH')),
    arcs=dict(objects=sorted(n for n, c in cls.items() if c == 'arc'), drawn_span_gen=drawn_span([n for n, c in cls.items() if c == 'arc']),
              owner=todo('spec-pending/u6-arrows-pending.json.arcs.owner', 'kit curve arcs', 'U6-ARROWS')),
    light_sweep=dict(objects=sorted(n for n, c in cls.items() if c == 'light_sweep'),
                     drawn_runs_gen={n: runs_of(gen_vis(n)) for n in sorted(n for n, c in cls.items() if c == 'light_sweep')},
                     method='MF6 one travelling sweep with fades, no pops (28 segments pop in/out v5g f1883-1927; Hadi call, build recommended)',
                     owner=todo('spec-pending/u6-arrows-pending.json.light_sweep.owner', 'travelling sweep', 'U6-LIGHT-SWEEP'))))
_labels = sorted(n for n, c in font_class.items() if c['kind'] == 'label')
write_pending('u6-facing.json', dict(layer='facing', job='U6-SPEC-FONT-ROT',
    why='CRUDE-C1-FAULTS fault 3: kit/build_unit.py + kit/asset_place.py have no facing consumption (grep DAMPED_TRACK/facing: only kit/rigs.py camera), so the declaration waits here, NOT loaded by build_unit',
    method='Damped Track constraint on the label override, target = shot camera, track_axis TRACK_Z, rotation only (position/scale stay world-placed from layout+anim); rest rotation in layout.json is first-drawn v5g facing',
    owner=todo('spec-pending/u6-facing.json.kit_route', 'kit facing declaration route (anim facing list -> Damped Track TRACK_Z) + Blender proof', 'KIT-TEXT-FACING'),
    scope_gen=[1, END], threshold_deg=1.0,
    classification='measured rotation change relative to camera over drawn frames in scope; engraved >1deg keyed in anim, label <=1deg facing by constraint',
    facing=_labels,
    census={n: font_class[n] for n in sorted(font_class)}))
entries = []
for x in findings['leaders']:
    entries.append(dict(object=x['name'], channel='presence', span_gen=[W(x['first']), W(x['last'])],
                        kind='removed_v6/must_not_draw_gen', reason='MF4 leader removed, <=%d word labels' % x['word_labels_max']))
entries.append(dict(object='Grid • local 1', channel='presence/orientation', span_gen=[1, house_word_gen+24],
                    kind='intended', reason='MF1/MF2 grid at fleet hub O world Z-up, window follows fan, house grid removed'))
for n, g in label_growth.items():
    entries.append(dict(object=n, channel='scale+color.alpha', span_gen=[g['launch'], g['apex']],
                        kind='intended', reason='MF5 fade entrance replaced by grow-from-dot'))
entries.append(dict(object='house fan/pins/mean', channel='presence+color.alpha',
                    span_gen=[1, house_word_gen-1], kind='must_not_draw_gen',
                    reason='MF3 nothing house before house. GEN %d; entrance alpha compressed/shifted in extract (mf3_alpha), end/plateau sync preserved; %d library objects transformed' % (house_word_gen, len(mf3))))
for c in mb['cuts']:
    entries.append(dict(object='picture', channel='timing', span_gen=[W(c['remove'][0]-1), W(c['remove'][0]-1)+1],
                        kind='intended', reason='MF7 cut %d-%d voice earlier, picture keeps speed under narration' % tuple(c['remove'])))
MUSTFIX = {
 'MF1': 'applied in spec: one hub O fleet shaft origins, grid local world Z-up', 'MF2': 'applied: grid window 1-%d, house grid removed' % (house_word_gen+24),
 'MF3': 'applied in extract when in scope: house hidden until GEN %d, entrance alpha compressed/shifted (mf3_alpha, %d library objects + house arrows drawn_runs clamped); Home drawings alpha10 on cluster GEN %d' % (house_word_gen, len(mf3), CLUSTER_GEN),
 'MF4': 'applied: 9 leaders excluded, declared removed', 'MF5': 'applied: Follow/Voyage/Destination/Boatness labels grow-from-dot when in scope; FONT world-placed',
 'MF6': 'declared pending: light sweep owner U6-LIGHT-SWEEP (28 objects, drawn runs in pending), mean edge fade owner U6-ARROWS; Outside hull gone with MF4 leaders', 'MF7': 'applied: map B via kit.timing.remap_fn, cuts 93f inserts 70f',
 'MF8': 'applied: drums world-placed sparse refit; >=8px card clearance owner U6-PROPS-LIB',
 'MF9': 'rig preserved verbatim when --camera-rig-fill given (GEN 1-2323, orbit decaying with C3 swing, U6-CAM-RIG-C34); without it, rig fitted to reference path in scope',
 'MF10': 'applied in part (U6-SPEC-FONT-ROT): drum-engraved FONT rotation restored sparse-refit from dump; label FONT facing declared spec-pending/u6-facing.json, kit route owner KIT-TEXT-FACING',
 'MF11': 'declared pending: fleet 13 + house 12 + house-mean + mean + step tip tracks in spec-pending, shaft_d/material/hub_spans owner U6-ARROWS (kit tip_arrows landed)',
 'MF12': 'declared: line >=1.5px owner U6-ARROWS/U6-PROPS-LIB-2', 'MF13': 'declared pending axis GN dashes U6-AXIS-DASH',
 'MF14': 'applied: absence CONSTANT hide_render', 'MF15': 'applied: sound.json from U6-AUDIO clean bed',
 'MF16': 'applied: sets.library null, no LANGUAGE MODELS sign, one encode route'}
write('intended-differences.json', dict(must_fix=MUSTFIX, entries=entries))
if later: todo('spec/later-chunks', '%d library objects first drawn after GEN %d plus house/mean/step arrows, arcs, sweep: C2 703-1319 then C3/C4 fill' % (len(later), END), 'U6-SPEC-FILL-C2')
order = ['render','sets','assets','layout','anim','look','camera','sound','u6-hide-render','photo','intended-differences']
write('INDEX.json', dict(order=order, reference=dict(blend='unit6-build/ref/u6-v5g-build-ref.blend', sha256=ev['sha256_before']),
    inputs={p: sha256(p) for p in INPUTS}, gen_frames=G1, scope_gen=[1, END],
    chunks=[dict(chunk=c['id'], frames=c['gen']) for c in chunks]))
with open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w') as f:
    for p, note, owner in todo_rows: f.write('%s\t%s\t%s\n' % (p, note.replace('\t', ' '), owner))
report = dict(scope=[1, END], census=dict(census), kept=len(layout), later=len(later), hub=R9(O), hub_spread=hub_spread,
              grid_size=grid_size, house_word_gen=house_word_gen, fit=dict(fit_report),
              worst_err={k: float(v) for k, v in worst.items()}, extra_eval_keys=len(extra_keys),
              cam_angle_deg=[round(float(ang.min()),2), round(float(ang.max()),2)],
              mf3_objects=len(mf3), later_arrows=len(later_tips), camera_rig_fill=CAM_FILL,
              never_drawn_gen=never_drawn,
              font=dict(engraved=sum(1 for c in font_class.values() if c['kind'] == 'engraved'),
                        label=sum(1 for c in font_class.values() if c['kind'] == 'label'),
                        engraved_min_deg=min([c['rot_change_deg'] for c in font_class.values() if c['kind'] == 'engraved'] or [None]),
                        label_max_deg=max([c['rot_change_deg'] for c in font_class.values() if c['kind'] == 'label'] or [None])),
              todo=[r[0]+' -> '+r[2] for r in todo_rows])
_proof = os.path.join(SPEC, 'proof.json') if '--spec-dir' in sys.argv else os.path.join(HERE, 'proof', 'u6-spec-extract.json')
os.makedirs(os.path.dirname(_proof), exist_ok=True)
json.dump(report, open(_proof, 'w'), indent=1, ensure_ascii=False)
print('U6-SPEC-FILL', json.dumps(report, ensure_ascii=False))
