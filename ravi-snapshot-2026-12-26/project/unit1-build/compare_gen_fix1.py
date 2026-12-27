"""U1-GEN-EVALDUMP (b): plain-Python every-frame compare of GEN vs FIX1 evaluated render-state dumps.

Usage: python3 unit1-build/compare_gen_fix1.py DUMPDIR [--gen gen] [--ref fix1] [--out unit1-build/proof/gen-vs-fix1.json]
Exit 0 = PASS (every difference maps to an intended fix), 1 = FAIL.

Every object x frame that differs is listed and mapped to ONE intended fix, or it is UNMAPPED (= FAIL):
  U1-ARC-SIGN    sign subtree (B007 | On the back bench + descendants) on f1123-1356: holds instead of shrinking
  U1-CARD-DASH   the 12 FIX1 dash objects -> 2 Geometry Nodes ink strokes (kit/ink_dash; pixels checked separately)
  U1-PENCIL-PATH pencil subtree (kit/spec_eval.rig_subtree): rigid relative to the tilt child, and tip + eraser
                 within the reviewed tolerances (pencil-ref asserts: 0.15 px drawing f531-623, 0.001 px elsewhere),
                 measured on the pencil's real points, the same way build_unit.verify_pencil does (U1-COMPARE-FAILS:
                 the old 0.1 px on 1-unit axis tips measured neither the pencil nor the reviewed tolerance)
  U1-CAM-RIG     camera: projected difference <= 0.05 px (all FIX1 rendered origins)
  NON-RENDERING  empties (instancers, rig controls), cameras other than the render camera, keys never rendered
  Render camera: the dump key whose matrix equals scene.camera's every frame (gate world dump wd-<label>.json);
                 a dump's camera_key_exact wins when present (U1-COMPARE-FAILS: GEN links the workshop set's own
                 static camera under the same name, so the bare name picked the wrong camera: 279 px)
  Late keys      allowed only for an ink stroke's evaluated mesh component ('<stroke>#2'), first seen exactly at the
                 stroke's first drawn frame (check_expect.dash_first_drawn); anything else is a provenance FAIL
  ABSENCE        1e-4 scale (FIX1) vs hide_render (GEN) = both absent (REV-U1-SCALEHIDE); not a difference
Provenance: both dumps must be eval_mode='depsgraph' with an empty not_evaluated list, no late keys, no unreadable
channels (else FAIL, same rule as the gate's G0), and their source sha256 unchanged across the session.
"""
import json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root from this file (SYS-CI-SNAPSHOT-2: frozen in CI)
P = lambda *a: os.path.join(ROOT, *a)
sys.path.insert(0, P('kit'))
import spec_eval as E          # rig_subtree: objects a shot rig decides (same set build_unit.verify uses)
import check_expect as X       # dash_first_drawn, pencil_tol_px, pencil_points (same numbers the build asserts)
TOL_U, TOL_COL, TOL_CH, TOL_GEO = 2e-5, 1e-5, 1e-5, 1e-4
TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
SIGN_FRAMES = (1123, 1356)


def load(d, label):
    h = json.load(open(os.path.join(d, label + '.json')))
    a = {}
    for ext, shape in h['shapes'].items():
        dt = np.uint8 if ext.endswith('u8') else np.float32
        a[ext.split('.')[0]] = np.fromfile(os.path.join(d, '%s.%s' % (label, ext)), dtype=dt).reshape(tuple(shape))
    return h, a


def subtree(layout, root):
    ch = {}
    for n, o in layout.items():
        ch.setdefault(o.get('fix1_parent', o.get('parent')), []).append(n)
        if o.get('parent') != o.get('fix1_parent', o.get('parent')):
            ch.setdefault(o.get('parent'), []).append(n)
    out, st = set(), [root]
    while st:
        n = st.pop()
        if n in out:
            continue
        out.add(n); st += ch.get(n, [])
    return out


def intended_sets():
    layout = json.load(open(P('unit1-build', 'spec', 'layout.json')))['objects']
    anim = json.load(open(P('unit1-build', 'spec', 'anim.json')))
    sign = subtree(layout, 'B007 | On the back bench')
    rig = [r for r in anim.get('rigs', []) if r.get('job') == 'U1-PENCIL-PATH']
    pencil, pref = set(), None
    if rig:
        ps = json.load(open(P(rig[0]['spec'])))
        pencil = subtree(layout, ps['pencil']) | {ps['pencil'], ps.get('tilt_child')}
        pencil |= E.rig_subtree({'objects': layout}) & subtree(layout, ps['pencil'])
        pref = json.load(open(P('unit1-build', 'proof', 'pencil-ref.json')))
    hp = json.load(open(P('unit1-build', 'proof', 'hide-plan-proof.json')))
    dropped = set(hp.get('dropped', hp.get('replaced', [])) if isinstance(hp.get('dropped', hp.get('replaced', [])), list)
                  else hp.get('dropped', {}).keys())
    de = json.load(open(P('unit1-build', 'proof', 'gen-dash-expect.json')))
    strokes = set(de.get('strokes', [])) or {k.split('@')[0] for k in de.get('islands', {})}
    assets = json.load(open(P('unit1-build', 'spec', 'assets.json')))
    ds = json.load(open(P(assets['procedural'][0]['spec'])))
    pf = json.load(open(P('unit1-fix2', 'proof', 'u1-dash-stroke-proof.json')))['paths']
    return dict(sign=sign, pencil=pencil, dash_old=dropped, dash_new=strokes, pencil_ref=pref,
                dash_first=X.dash_first_drawn(ds, pf))


def render_camera_key(dd, h, A):
    """Key of the camera that renders (scene.camera) in one dump. Several CAMERA keys can share the source name
    (GEN: the linked set's static camera + the shot camera). Resolve by evidence: camera_key_exact if the dump
    recorded it, else the single candidate whose matrix equals the gate world dump's scene.camera every frame."""
    if h.get('camera_key_exact'):
        return h['camera_key_exact'], 'camera_key_exact'
    base = h['camera_key']
    cands = [k for k in h['keys'] if k.split('#')[0] == base and h['types'].get(k) == 'CAMERA']
    if len(cands) == 1:
        return cands[0], 'only camera of that name'
    wp = os.path.join(dd, 'wd-%s.json' % h['label'])
    if not os.path.exists(wp):
        return None, '%d cameras named %r and no world dump to tell scene.camera' % (len(cands), base)
    wc = json.load(open(wp))['camera']; F = h['n_frames']; f0 = h['frames'][0]
    W = np.array([np.asarray(wc[str(f0 + i)], np.float64)[:3] for i in range(F)])
    hit = [k for k in cands if np.abs(A['mw'][:F, h['keys'].index(k)].reshape(F, 3, 4) - W).max() <= 1e-5]
    if len(hit) != 1:
        return None, '%d of %d same-name cameras match scene.camera' % (len(hit), len(cands))
    return hit[0], 'matches scene.camera (wd-%s.json) every frame' % h['label']


def project(M, lens, sensor, res, p):
    """World point -> pixel (horizontal sensor fit). M = camera world 3x4 rows."""
    R, t = M[:, :3], M[:, 3]
    q = R.T @ (p - t)
    if q[2] >= -1e-6:
        return None
    s = lens / sensor * res[0]
    return np.array([res[0] / 2 + q[0] / -q[2] * s, res[1] / 2 - q[1] / -q[2] * s])


def scale_of(m):
    return float(np.linalg.norm(m.reshape(3, 4)[:, :3], axis=0).max())


def compare(dd, gen='gen', ref='fix1', sets=None, require_fixes=True):
    hg, G = load(dd, gen)
    hr, R = load(dd, ref)
    sets = sets or intended_sets()
    fails, rows, mapped = [], [], {}
    camk_g, why_g = render_camera_key(dd, hg, G)
    camk_r, why_r = render_camera_key(dd, hr, R)
    for k_, w_, lab in ((camk_g, why_g, hg['label']), (camk_r, why_r, hr['label'])):
        if k_ is None:
            fails.append(dict(kind='camera', dump=lab, why='render camera unresolved: ' + w_))
    # provenance (fail closed)
    for h in (hg, hr):
        if h.get('eval_mode') != 'depsgraph' or h.get('not_evaluated') is None:
            fails.append(dict(kind='provenance', dump=h['label'], why='eval_mode/not_evaluated missing'))
        for n in h.get('not_evaluated') or []:
            fails.append(dict(kind='provenance', dump=h['label'], why='not evaluated: ' + n))
        for n, f in (h.get('late_keys') or {}).items():
            b_, sfx = n.rsplit('#', 1) if '#' in n else (n, '')
            if h is hg and sfx == '2' and b_ in sets['dash_new'] and sets['dash_first'].get(b_) == f:
                mapped.setdefault('U1-CARD-DASH', []).append(dict(key=n, frames=[int(f), int(f)],
                    detail='late key = stroke mesh component, first seen at its first drawn frame f%d' % f))
                continue
            fails.append(dict(kind='late key', dump=h['label'], key=n, frame=f))
        for n, why in (h.get('unreadable') or {}).items():
            fails.append(dict(kind='unreadable channel', dump=h['label'], channel=n, why=why))
        if h.get('sha256_before') != h.get('sha256_after'):
            fails.append(dict(kind='source changed', dump=h['label']))
    if hg['frames'] != hr['frames']:
        fails.append(dict(kind='frame range', gen=hg['frames'], ref=hr['frames']))
    F = min(hg['n_frames'], hr['n_frames']); f0 = hg['frames'][0]
    frames = np.arange(f0, f0 + F)
    gk, rk = {k: i for i, k in enumerate(hg['keys'])}, {k: i for i, k in enumerate(hr['keys'])}
    types = dict(hr['types']); types.update(hg['types'])
    gch = {n: i for i, n in enumerate(hg['channels'])}; rch = {n: i for i, n in enumerate(hr['channels'])}
    res = hr['res']

    def eff_all(A):
        """Effective render presence [F,N]: present flag and not shrunk below ABSENT_SCALE (1e-4 'hidden')."""
        sc = np.linalg.norm(A['mw'][:F].reshape(F, -1, 3, 4)[:, :, :, :3], axis=2).max(2)
        return (A['pres'][:F] == 1) & (sc >= ABSENT_SCALE)
    EG, ER = eff_all(G), eff_all(R)

    def eff(A, i):
        return (EG if A is G else ER)[:, i]

    def note(fix, key, a, b, detail):
        mapped.setdefault(fix, []).append(dict(key=key, frames=[int(a), int(b)], detail=detail))

    def runs(mask):
        idx = np.flatnonzero(mask)
        if not len(idx):
            return []
        cut = np.flatnonzero(np.diff(idx) > 1)
        st = np.r_[idx[0], idx[cut + 1]]; en = np.r_[idx[cut], idx[-1]]
        return [(int(frames[s]), int(frames[e])) for s, e in zip(st, en)]

    def classify(key, a, b, kind, detail):
        base = key.split('#')[0]
        if base in sets['sign'] and a >= SIGN_FRAMES[0] and b <= SIGN_FRAMES[1]:
            return note('U1-ARC-SIGN', key, a, b, kind + ' ' + detail)
        if base in sets['dash_old'] or base in sets['dash_new']:
            return note('U1-CARD-DASH', key, a, b, kind + ' ' + detail)
        r = dict(kind=kind, key=key, frames=[a, b], detail=detail)
        rows.append(r); fails.append(dict(r, why='UNMAPPED'))

    camM_r = np.asarray(R['mw'][:F, rk[camk_r]]).reshape(F, 3, 4) if camk_r in rk else None
    camM_g = np.asarray(G['mw'][:F, gk[camk_g]]).reshape(F, 3, 4) if camk_g in gk else None
    lens = np.asarray(R['ch'][:F, rch['camera|lens']]); sens = np.asarray(R['ch'][:F, rch['camera|sensor_width']])
    lens_g = np.asarray(G['ch'][:F, gch['camera|lens']]) if 'camera|lens' in gch else lens

    # pencil (U1-PENCIL-PATH): measured like build_unit.verify_pencil -------------------------------------------
    pen_px, pen_rel = np.zeros(F), {}
    pr_ = sets.get('pencil_ref')
    if pr_ and all(n in gk and n in rk for n in (pr_['pencil'], pr_['tilt_child'])):
        tipG = np.asarray(G['mw'][:F, gk[pr_['pencil']]], np.float64).reshape(F, 3, 4)
        tipR = np.asarray(R['mw'][:F, rk[pr_['pencil']]], np.float64).reshape(F, 3, 4)
        tiG = np.asarray(G['mw'][:F, gk[pr_['tilt_child']]], np.float64).reshape(F, 3, 4)
        tiR = np.asarray(R['mw'][:F, rk[pr_['tilt_child']]], np.float64).reshape(F, 3, 4)
        for fi in range(F):
            pg = X.pencil_points(tipG[fi], tiG[fi], pr_['eraser_local_z'])
            pr2 = X.pencil_points(tipR[fi], tiR[fi], pr_['eraser_local_z'])
            e = 0.0
            for a_, b_ in zip(pr2, pg):
                A_ = project(camM_r[fi], lens[fi], sens[fi], res, a_); B_ = project(camM_r[fi], lens[fi], sens[fi], res, b_)
                if A_ is not None and B_ is not None:
                    e = max(e, float(np.abs(A_ - B_).max()))
            pen_px[fi] = e
        pen_tol = np.array([X.pencil_tol_px(pr_, int(f)) for f in frames])
        def rel(M3, T3):   # pose relative to the tilt child (rigid body check)
            n_ = len(M3)
            M = np.concatenate([M3, np.tile([[[0, 0, 0, 1.0]]], (n_, 1, 1))], 1)
            T = np.concatenate([T3, np.tile([[[0, 0, 0, 1.0]]], (n_, 1, 1))], 1)
            return np.linalg.inv(T) @ M
        pen_rel = dict(tiG=tiG, tiR=tiR, rel=rel, tol=pen_tol)

    def pencil_ok(key, bad):
        if not pen_rel:
            return np.zeros(F, bool)
        mg_ = np.asarray(G['mw'][:F, gk[key]], np.float64).reshape(F, 3, 4)
        mr_ = np.asarray(R['mw'][:F, rk[key]], np.float64).reshape(F, 3, 4)
        rigid = np.zeros(F, bool)
        for fi in np.flatnonzero(bad):   # only frames that differ; a degenerate (absent) tilt child proves nothing
            try:
                d_ = pen_rel['rel'](mg_[fi:fi + 1], pen_rel['tiG'][fi:fi + 1]) - pen_rel['rel'](mr_[fi:fi + 1], pen_rel['tiR'][fi:fi + 1])
                rigid[fi] = np.abs(d_).max() <= TOL_U
            except np.linalg.LinAlgError:
                rigid[fi] = False
        if key in (sets['pencil_ref']['pencil'], sets['pencil_ref']['tilt_child']):
            rigid[:] = True     # the measured points themselves
        return rigid & (pen_px <= pen_rel['tol'] + 1e-9)

    # objects -------------------------------------------------------------------------------------------
    stats = dict(keys_gen=len(gk), keys_ref=len(rk), compared=0, object_frames=0)
    for key in sorted(set(gk) | set(rk)):
        if types.get(key) == 'EMPTY':
            continue
        if types.get(key) == 'CAMERA':   # cameras never render as objects; only the render camera's view matters
            extra = [lab for lab, kk, ck in (('gen', gk, camk_g), ('fix1', rk, camk_r)) if key in kk and key != ck]
            if extra:
                note('NON-RENDERING', key, frames[0], frames[-1], 'camera that is not scene.camera in ' + '+'.join(extra))
            continue
        eg = eff(G, gk[key]) if key in gk else np.zeros(F, bool)
        er = eff(R, rk[key]) if key in rk else np.zeros(F, bool)
        if not eg.any() and not er.any():
            if (key in gk) != (key in rk):
                note('NON-RENDERING', key, frames[0], frames[-1], 'never rendered; only in ' + ('gen' if key in gk else 'fix1'))
            continue
        stats['compared'] += 1; stats['object_frames'] += int((eg | er).sum())
        for a, b in runs(eg != er):
            classify(key, a, b, 'presence', 'gen=%s fix1=%s' % (bool(eg[a - f0]), bool(er[a - f0])))
        both = eg & er
        if not both.any():
            continue
        mg = np.asarray(G['mw'][:F, gk[key]]); mr = np.asarray(R['mw'][:F, rk[key]])
        du = np.abs(mg - mr).max(1); du[~both] = 0
        bad = du > TOL_U
        if bad.any() and key.split('#')[0] in sets['pencil'] and sets.get('pencil_ref'):
            ok = pencil_ok(key, bad)
            for a, b in runs(bad & ok):
                note('U1-PENCIL-PATH', key, a, b, 'rigid with the pencil; tip/eraser max %.4f px (tol %s)'
                     % (pen_px[a - f0:b - f0 + 1].max(), sorted({X.pencil_tol_px(sets['pencil_ref'], int(f))
                                                                for f in frames[a - f0:b - f0 + 1]})))
            bad = bad & ~ok
        for a, b in runs(bad):
            classify(key, a, b, 'matrix', 'max %.3g u' % du[a - f0:b - f0 + 1].max())
        cg = np.asarray(G['col'][:F, gk[key]]); cr = np.asarray(R['col'][:F, rk[key]])
        dc = np.abs(cg - cr).max(1); dc[~both] = 0
        for a, b in runs(dc > TOL_COL):
            classify(key, a, b, 'colour', 'max %.3g' % dc[a - f0:b - f0 + 1].max())
    # channels ------------------------------------------------------------------------------------------
    for n in sorted(set(gch) | set(rch)):
        if n.startswith('camera|'):
            continue
        key = n.split('|bevel_')[0].split('|sk|')[0].split('|geo|')[0].split('|body_hash')[0] if not n.startswith('look|') else None
        if n not in gch or n not in rch:
            if key is not None:
                kin = (key in gk and eff(G, gk[key]).any()) or (key in rk and eff(R, rk[key]).any())
                if not kin:
                    note('NON-RENDERING', n, frames[0], frames[-1], 'channel of a never-rendered key')
                    continue
            classify(key or n, frames[0], frames[-1], 'channel missing', 'only in ' + ('gen' if n in gch else 'fix1'))
            continue
        vg = np.asarray(G['ch'][:F, gch[n]], dtype=np.float64); vr = np.asarray(R['ch'][:F, rch[n]], dtype=np.float64)
        tol = TOL_GEO if '|geo|' in n else (0 if n.endswith('body_hash') else TOL_CH)
        d = np.abs(vg - vr); d[np.isnan(d)] = np.inf
        if key is not None:   # only frames where the object renders in either file
            m = np.zeros(F, bool)
            if key in gk: m |= eff(G, gk[key])
            if key in rk: m |= eff(R, rk[key])
            d[~m] = 0
        for a, b in runs(d > tol):
            classify(key or n, a, b, 'channel ' + n, 'max %.3g' % d[a - f0:b - f0 + 1].max())
    # required intended fixes: an intended difference must actually be there, in the right direction -------
    req = []
    root = 'B007 | LANGUAGE MODELS'   # the rendered lettering (the bench root is an empty)
    if root in gk:
        a0 = SIGN_FRAMES[0] - f0
        M = np.asarray(G['mw'][:F, gk[root]]); pr = np.asarray(G['pres'][:F, gk[root]]) == 1
        held = pr[a0:].all() and np.abs(M[a0:] - M[a0 - 1]).max() <= TOL_U and scale_of(M[a0 - 1]) >= ABSENT_SCALE
        req.append(dict(fix='U1-ARC-SIGN', ok=bool(held), check='GEN sign lettering rendered and held at its f%d pose on f%d-%d'
                        % (SIGN_FRAMES[0] - 1, SIGN_FRAMES[0], int(frames[-1]))))
    else:
        req.append(dict(fix='U1-ARC-SIGN', ok=False, check='GEN has no sign lettering key'))
    old_in_gen = sorted(k for k in sets['dash_old'] if k in gk and eff(G, gk[k]).any())
    new_ok = [k for k in sets['dash_new'] if k in gk and eff(G, gk[k]).any()]
    req.append(dict(fix='U1-CARD-DASH', ok=not old_in_gen and len(new_ok) == len(sets['dash_new']),
                    check='12 old dash objects not rendered in GEN (%d are); both ink strokes render (%d/%d)'
                    % (len(old_in_gen), len(new_ok), len(sets['dash_new']))))
    for r in req:
        if require_fixes and not r['ok']:
            fails.append(dict(kind='required fix missing', **r))
    # camera --------------------------------------------------------------------------------------------
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None)
    if camM_r is None or camM_g is None:
        fails.append(dict(kind='camera', why='camera key missing'))
    else:
        pts_keys = [k for k in rk if k in gk and types.get(k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts_keys]
        Rm = np.asarray(R['mw'][:F][:, idx]).reshape(F, -1, 3, 4)[:, :, :, 3]          # FIX1 origins [F,K,3]
        Pm = np.asarray(R['pres'][:F][:, idx]) == 1
        def proj(Mc, ln):                                                              # vectorised project()
            q = np.einsum('fji,fkj->fki', Mc[:, :, :3], Rm - Mc[:, None, :, 3])
            s_ = (ln / sens * res[0])[:, None]
            z = -q[:, :, 2]
            with np.errstate(divide='ignore', invalid='ignore'):
                return np.stack([res[0] / 2 + q[:, :, 0] / z * s_, res[1] / 2 - q[:, :, 1] / z * s_], -1), z > 1e-6
        A, okA = proj(camM_r, lens); Bp, okB = proj(camM_g, lens_g)
        inside = okA & Pm & (A[..., 0] > -100) & (A[..., 0] < res[0] + 100) & (A[..., 1] > -100) & (A[..., 1] < res[1] + 100)
        E = np.where(okB, np.abs(A - Bp).max(-1), 1e9); E[~inside] = 0
        w = E.max(1) if E.size else np.zeros(F)
        if len(w) and w.max() > 0:
            fi = int(w.argmax()); cam.update(worst_px=float(w[fi]), worst_frame=int(frames[fi]))
        for nm in ('sensor_width', 'shift_x', 'shift_y'):
            n = 'camera|' + nm
            if n in gch and n in rch and np.nanmax(np.abs(np.asarray(G['ch'][:F, gch[n]]) - np.asarray(R['ch'][:F, rch[n]]))) > 1e-6:
                fails.append(dict(kind='camera', why=n + ' differs'))
        cam['frames_over_0.001px'] = int((w > 1e-3).sum()) if len(w) else 0
        if cam['worst_px'] > TOL_CAM_PX:
            fails.append(dict(kind='camera', why='worst %.4f px f%s > %.2f' % (cam['worst_px'], cam['worst_frame'], TOL_CAM_PX)))
        elif cam['worst_px'] > 0:
            note('U1-CAM-RIG', 'camera', frames[0], frames[-1], 'worst %.4f px f%s' % (cam['worst_px'], cam['worst_frame']))
    # changed frames (sets render scope): frames where a RENDERED object's evaluated state differs, from the mapped
    # presence/matrix/pencil rows (channel-only rows of the old dash objects lie inside their presence rows).
    # The camera residual (<= TOL_CAM_PX on every frame) is reported separately: it is sub-pixel by construction.
    chg = np.zeros(F, bool)
    for fx in ('U1-ARC-SIGN', 'U1-CARD-DASH', 'U1-PENCIL-PATH'):
        for r_ in mapped.get(fx, []):
            if r_['detail'].startswith(('presence', 'matrix', 'rigid', 'colour')):
                chg[r_['frames'][0] - f0:r_['frames'][1] - f0 + 1] = True
    changed = dict(n=int(chg.sum()), runs=runs(chg), camera_only_frames=int(F - chg.sum()))
    out = dict(job='U1-GEN-EVALDUMP', changed_frames=changed, verdict='PASS' if not fails else 'FAIL', frames=[int(frames[0]), int(frames[-1])],
               gen=hg['source'], ref=hr['source'], stats=stats, camera=cam, required=req,
               mapped={k: dict(count=len(v), rows=v[:200]) for k, v in mapped.items()},
               unmapped=rows[:500], n_unmapped=len(rows), fails=fails[:500], n_fails=len(fails))
    return out


def reference_proof(dd, ref='fix1', outp=None):
    """Known-good / known-bad on the REAL reference dump before GEN is judged: fix1 vs fix1 = 0 differences;
    fix1 posing as GEN (sign still shrinks at 1123, 12 old dashes) must FAIL on both required fixes."""
    a = compare(dd, ref, ref, require_fixes=False)
    b = compare(dd, ref, ref)
    rk = {f.get('fix') for f in b['fails'] if f['kind'] == 'required fix missing'}
    rows = [dict(case='REFERENCE fix1 vs fix1: 0 differences', ok=a['verdict'] == 'PASS' and not a['mapped'] and a['n_unmapped'] == 0
                 and a['camera']['worst_px'] == 0, mapped={k: v['count'] for k, v in a['mapped'].items()}, unmapped=a['n_unmapped'],
                 fails=a['fails'][:20], compared=a['stats']),
            dict(case='KNOWN-BAD fix1 as GEN (sign shrinks at 1123, old dashes) FAILs', ok=b['verdict'] == 'FAIL' and rk == {'U1-ARC-SIGN', 'U1-CARD-DASH'},
                 required=b['required'])]
    rep = dict(job='U1-GEN-EVALDUMP compare reference proof', result='PASS' if all(r['ok'] for r in rows) else 'FAIL', rows=rows)
    if outp:
        json.dump(rep, open(outp, 'w'), indent=1, default=float)
    for r in rows:
        print('OK  ' if r['ok'] else 'BAD ', r['case'])
    print('COMPARE REFERENCE PROOF', rep['result'])
    return 0 if rep['result'] == 'PASS' else 2


def main(argv):
    dd = argv[0]
    if '--reference-proof' in argv:
        return reference_proof(dd, 'fix1', P('unit1-build', 'proof', 'compare-reference-proof.json'))
    o = dict(gen='gen', ref='fix1', out=P('unit1-build', 'proof', 'gen-vs-fix1.json'))
    for i in range(1, len(argv), 2):
        o[argv[i].lstrip('-')] = argv[i + 1]
    out = compare(dd, o['gen'], o['ref'])
    json.dump(out, open(o['out'], 'w'), indent=1, default=float)
    print('GEN-VS-FIX1', out['verdict'], 'frames %d-%d' % tuple(out['frames']), 'objects compared', out['stats']['compared'],
          'mapped', {k: v['count'] for k, v in out['mapped'].items()}, 'unmapped', out['n_unmapped'], 'fails', out['n_fails'])
    print('camera worst %.4f px f%s' % (out['camera']['worst_px'], out['camera']['worst_frame']))
    print('changed frames (rendered objects differ):', out['changed_frames']['n'], out['changed_frames']['runs'])
    for f in out['fails']:   # every failing row, never a slice (worker_build lesson)
        print('FAIL', json.dumps(f))
    return 0 if out['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
