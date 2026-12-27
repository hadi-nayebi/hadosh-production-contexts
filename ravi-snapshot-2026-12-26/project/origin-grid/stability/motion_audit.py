"""Motion audit from scene DATA, no render (J60, Dec 24, 2026; Hadi 15:17/15:18/15:21, FIX-SPEC.md).

Reads the saved scene's baked keys and the camera on every frame, projects through the real camera,
and asserts the grid-stability limits plus the world-space rule. Pixels are never looked at: brightness,
fades, overlaps and phone legibility still need frames.

CLI (inside Blender, headless, no render, does not need the render slot for correctness, but it opens a
.blend, so run it under the slot lock if a bake/render is writing the same file):
  blender -b X.blend --python motion_audit.py -- --frames A-B --out result.json
          [--preset u5|u6] [--ref NAME=x,y,z ...] [--free A-B ...] [--distant-prefix 'Common grid']
          [--world-step 3] [--eval depsgraph|fcurve(scout only)] [--dump dump.json] [--join-with other-dump.json]
Pure Python (numpy), on a dump written by --dump or built by a test:
  python3 motion_audit.py --from-dump dump.json --frames A-B --out result.json [same options]
          [--waiver 'not_evaluated:<name>=<written reason>'] [--scout]
  A gate run (no --scout) FAILs G0 on any dump whose eval_mode is not 'depsgraph' or whose
  not_evaluated list is non-empty without a per-name written waiver (GATE-EVAL-HOLES).
G8-G11 (J1-checks; separate run, see the block above frame_rules):
  blender -b X.blend --python motion_audit.py -- --frame-spec u3|u4|u5|u6 [--frames A-B] [--frame-step 4]
          [--frame-out fd.json] [--eval depsgraph] --out g8-11.json
  python3 motion_audit.py --from-frame-dump fd.json --out g8-11.json

Exit code 0 = PASS, 1 = FAIL. FLAG lines never fail the run; they name things Hadi or Ravi must decide.

How the grid is read back (kit/origin_grid.py bake_objects): every prefix ('Origin grid', 'Common grid')
has one empty per grid line, keyed every frame. 'line Px' location = grid origin, its local X = grid X,
local Z = grid Z; 'line Py' local X = grid Y; 'line x+1' sits at origin + Y*PITCH_XLINES*L, so L is read
back exactly. Outside an event the empties have scale 1e-9 (= off). An event = a run of 'on' frames of one
prefix with one origin; an origin change inside a run starts a new event (a replacement, checked as a jump).

Checks and limits (FIX-SPEC):
  G1 constant   per event: origin, axes and L identical every frame (origin <=1e-6 u, axes <=0.01 deg)
  G2 orthogonal per event: axes pairwise 90 +- 0.1 deg
  G3 local-at-O local event matched to a reference point: centre-to-ref <=1e-4 u and <=1 px every frame
                (events starting inside a --free range are exempt; they are reported as 'free')
  G4 distant    distant event: on-screen line rotation (vanishing orientation, as check_camera.py) total
                <=10 deg and <=0.5 deg/frame; visible clipped lines span <=10 deg; edge-on >=15 deg
  G5 aligned    any frame with >=2 grids on: matching axes (sign-free) <=0.5 deg
  G6 no jump    consecutive on-frames of a prefix: grid-caused origin step (both origins projected with
                the SAME camera, so camera parallax cancels) <=2 px; grid-caused angle step <=0.5 deg
  G7 join       --join-with: last landed grid here vs first grid of the other dump: origin <=1e-4 u,
                axes <=0.1 deg (shared world transform across the unit join)
  W1 pinned     any non-grid object whose camera-relative location stays constant while the camera moves
                = FAIL (placed in front of the camera). Text included (text may only turn, not ride along).
  W2 billboard  non-text object whose camera-relative rotation stays constant while the camera turns = FAIL;
                text = OK-text.
  W3 screen-size object whose scale is proportional to camera distance while the distance changes = FLAG
                (allowed only as line width; placement/size from the camera is a violation to decide).
  W4 static     object parented to the camera, or with a constraint targeting the camera = FAIL.
"""
import json, re, math, sys, os
import numpy as np

PITCH_XLINES = .293 / 1.29      # kit/origin_grid.py (U4_L = 1.29)
PITCH_YLINES = .279 / 1.29
GRID_PREFIXES = ('Origin grid', 'Common grid')
# Units 3/4 grids are single named empties (children = lines), scale 1 = on, 1e-5 = off (Dec 24, 2026).
# For these, origin/axes come from the empty's matrix and L=1 (local extent is fixed geometry: divisions
# child origins span x +-1.488, y +-0.846); the empty's world scale is the event envelope (1 on, shrink at
# exit, 1e-5 off), recorded as 'scale' and reported, not folded into G1's L. Old dumps carry them only as sampled objects; analyse() rebuilds the grid record
# from those samples (every world_step frames, off samples kept as None so events still split).
GRID_OBJECTS = ('Grid \u2022 size and history', 'Grid \u2022 divisions')
GRID_OFF_SCALE = 1e-4
LABEL_PATTERNS = ('Tag |', 'Axis word', 'porcelain', 'lettering', 'Label', 'label', 'pill', 'Pill',
                  'card', 'Card', 'drum', 'Drum',
                  # text-card stacks (EMPTY/MESH parts of a word card; rotation-only billboarding = OK-text)
                  'Word |', 'Rim |', 'Glaze |', 'Third slot |', 'B036 |', 'Coordinates |')
LIM = dict(orig_const=1e-6, ax_const=0.01, ortho=0.1, at_o_u=1e-4, at_o_px=1.0, rot_total=10.0,
           rot_step=0.5, edge=15.0, align=0.5, jump_px=2.0, jump_deg=0.5, join_u=1e-4, join_deg=0.1)
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ geometry (pure numpy)
def cam_frame(M, res, lens, sensor):
    M = np.asarray(M, float)
    R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)          # normalized, as kit _cam_frame
    return dict(C=M[:3, 3], Lx=R[:, 0], Uy=R[:, 1], Bz=R[:, 2], R=R,
                F=res[0] * lens / sensor, rx=res[0], ry=res[1])

def project(cf, p):
    d = np.asarray(p, float) - cf['C']
    z = -d @ cf['Bz']
    if z <= 1e-9:
        return None
    return np.array([cf['rx'] / 2 + cf['F'] * (d @ cf['Lx']) / z, cf['ry'] / 2 - cf['F'] * (d @ cf['Uy']) / z]), z

def vanish_deg(cf, ax):
    v = cf['R'].T @ np.asarray(ax, float)
    return math.degrees(math.atan2(v[1], v[0])) % 180

def edge_deg(cf, origin, az):
    r = np.asarray(origin, float) - cf['C']; r /= np.linalg.norm(r)
    return math.degrees(math.asin(min(1.0, abs(r @ az))))

def visible_lines(cf, origin, axes, L):
    """check_camera.py metric: angles of grid lines clipped to the frame (span +-L)."""
    out = []
    for ai in range(2):
        angs = []
        for k in np.linspace(-1, 1, 9):
            c = origin + axes[1 - ai] * k * L
            pts = []
            for t in np.linspace(-1, 1, 41):
                pr = project(cf, c + axes[ai] * t * L)
                if pr and pr[1] > 0.02 and 0 <= pr[0][0] < cf['rx'] and 0 <= pr[0][1] < cf['ry']:
                    pts.append(pr[0])
            if len(pts) >= 2 and np.linalg.norm(pts[-1] - pts[0]) > 30:
                v = pts[-1] - pts[0]
                angs.append(math.degrees(math.atan2(-v[1], v[0])) % 180)
        out.append(angs)
    return out

def ang(a, b, signed=True):
    a = np.asarray(a, float); b = np.asarray(b, float)
    c = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
    if not signed:
        c = abs(c)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))

def unwrap180(vals):
    out = [vals[0]]
    for v in vals[1:]:
        out.append(out[-1] + ((v - out[-1] + 90) % 180 - 90))
    return out

def rot_deg(Ra, Rb):
    D = Ra.T @ Rb
    return math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(D) - 1) / 2))))

# GATE-EVAL-HOLES (Dec 25, 2026, from REV-GATE-EVAL): a dump is only gate evidence if it was read
# from the EVALUATED depsgraph (Blender 4.3 Python API, Depsgraph "Evaluated ID example":
# frame_set + evaluated_depsgraph_get + evaluated_get carries animation, drivers, constraints and
# modifiers; stored F-curves carry none of those - kit/eval_state.py). The direct CLI already refused
# --eval fcurve for a gate run, but a stored-key dump fed back via --from-frame-dump / --from-dump
# passed, because eval_mode was never checked on the dump path, and a non-empty not_evaluated list
# (objects absent from the depsgraph, read from the original) was only listed, never a failure.
# Fail closed: gate mode FAILs G0 unless eval_mode == 'depsgraph' AND not_evaluated is present and
# empty, except a written per-name waiver 'not_evaluated:<name>'. No waiver exists for eval_mode:
# a stored-key dump is scout material, never gate evidence. Scout mode reports, never fails, these.
def _eval_problems(d, kind):
    """[(waiver_key|None, msg)] provenance problems in a frame/world/join dump."""
    probs = []
    mode = d.get('eval_mode')
    if mode != 'depsgraph':
        probs.append((None, '%s dump eval_mode=%r, not \'depsgraph\': stored keys miss constraints/'
                      'drivers/modifiers, so this dump cannot pass a gate (re-dump evaluated, or '
                      '--scout for a look)' % (kind, mode)))
    ne = d.get('not_evaluated')
    if not isinstance(ne, list):
        probs.append((None, '%s dump has no not_evaluated list: evaluated provenance is unproven '
                      '(re-dump with the current reader)' % kind))
    else:
        for name in sorted(set(map(str, ne))):
            probs.append(('not_evaluated:' + name,
                          '%s dump: %s was not in the depsgraph (read from the original, '
                          'unevaluated); fix its visibility or waive per name' % (kind, name)))
    return probs

def _split_waivers(waivers):
    """GATE-WAIVER-REASON: a waiver is a written reason. Returns (valid, blank_keys): entries whose reason is
    not a non-empty, non-whitespace string never waive; the caller FAILs them as G0 in gate mode."""
    valid, blank = {}, []
    for k, r in (waivers or {}).items():
        if isinstance(r, str) and r.strip():
            valid[k] = r
        else:
            blank.append(k)
    return valid, sorted(map(str, blank))

def _check_waiver_reasons(blank, gate, chk, note):
    for k in blank:
        msg = 'waiver %r has no written reason: a blank waiver waives nothing' % k
        if gate:
            chk('G0', False, msg)
        else:
            note('FLAG G0 %s [scout: not a gate]' % msg)

def _check_eval_provenance(d, kind, gate, waivers, chk, note):
    for key, msg in _eval_problems(d, kind):
        if key and key in (waivers or {}):
            note('WAIVED G0 %s (%s)' % (msg, waivers[key]))
        elif gate:
            chk('G0', False, msg)
        else:
            note('FLAG G0 %s [scout: not a gate]' % msg)

# ------------------------------------------------------------------ analysis on a dump
def events_from(grid):
    """grid: {f: rec or None}. An event = a run of consecutive 'on' entries (origin changes inside a run are
    NOT split off: G1 reports the drift and G6 the frame where a grid moved or was replaced). Entries may be
    sampled (named grids rebuilt from an old dump): an off entry still splits events."""
    evs, cur = [], None
    for f in sorted(grid):
        if not grid[f]:
            cur = None; continue
        if cur is not None:
            cur['frames'].append(f)
        else:
            cur = dict(frames=[f]); evs.append(cur)
    return evs

def grids_from_objects(dump):
    """Rebuild named-grid records (GRID_OBJECTS) from a dump's sampled object matrices, for dumps written
    before the audit knew those names. Returns {name: {f: rec or None}} for names present as objects."""
    out = {}
    for name in GRID_OBJECTS:
        ob = dump.get('objects', {}).get(name)
        if not ob:
            continue
        g = {}
        for f, M in ob['m'].items():
            M = np.asarray(M, float)
            scl = np.linalg.norm(M[:3, :3], axis=0)
            if scl[0] <= GRID_OFF_SCALE:
                g[int(f)] = None; continue
            R = M[:3, :3] / scl
            g[int(f)] = dict(origin=M[:3, 3].tolist(), ax=R[:, 0].tolist(), ay=R[:, 1].tolist(),
                             az=R[:, 2].tolist(), L=1.0, scale=float(scl[0]))
        out[name] = g
    return out

def analyse(dump, frames=None, refs=None, free=(), distant_prefixes=('Common grid',), join=None, waivers=None,
            gate=True):
    res, lens, sensor = dump['res'], dump['lens'], dump['sensor']
    cams = {int(f): cam_frame(M, res, lens if not isinstance(lens, dict) else lens[str(f)], sensor)
            for f, M in dump['camera'].items()}
    fr = sorted(cams)
    if frames:
        fr = [f for f in fr if frames[0] <= f <= frames[1]]
    fset = set(fr)
    refs = {k: np.asarray(v, float) for k, v in (refs or {}).items()}
    out = dict(frames=[fr[0], fr[-1]] if fr else None, checks=[], events=[], world=[], flags=[])
    fail = []

    def chk(code, ok, msg, **kw):
        out['checks'].append(dict(code=code, ok=bool(ok), msg=msg, **kw))
        print('%s %s %s' % ('PASS' if ok else 'FAIL', code, msg))
        if not ok:
            fail.append(code)

    # GATE-EVAL-HOLES: provenance of the world dump (and the join dump G7 reads) is part of G0.
    def _note(m):
        print(m); out['flags'].append(m)
    waivers, _blank = _split_waivers(waivers)
    _check_waiver_reasons(_blank, gate, chk, _note)
    _check_eval_provenance(dump, 'world', gate, waivers, chk, _note)
    if join:
        _check_eval_provenance(join, 'join', gate, waivers, chk, _note)
    on_by_frame = {}
    gi = {p: {int(f): r for f, r in g.items()} for p, g in dump.get('grids', {}).items()}
    if not fr or (not gi and not dump.get('objects')):
        # GATE-fix2 (REV-GATE P17): an empty world dump has nothing to check - that is a FAIL, never a PASS
        chk('G0', False, 'empty world dump (frames %s, grids %d, objects %d): G1-G7/W checked nothing'
            % (out['frames'], len(gi), len(dump.get('objects', {}))))
    for name, g in grids_from_objects(dump).items():
        gi.setdefault(name, g)
    for prefix in gi:
        grid = {f: r for f, r in gi[prefix].items() if f in fset}
        for ev in events_from(grid):
            fs = ev['frames']; recs = [grid[f] for f in fs]
            A = lambda k: np.array([r[k] for r in recs], float)
            O_, X_, Y_, Z_, L_ = A('origin'), A('ax'), A('ay'), A('az'), A('L')
            role = 'distant' if prefix in distant_prefixes else 'local'
            name = '%s f%d-%d' % (prefix, fs[0], fs[-1])
            e = dict(name=name, prefix=prefix, role=role, frames=[fs[0], fs[-1]], origin=O_[0].tolist(), L=float(L_[0]))
            out['events'].append(e)
            # G1 constant
            do = float(np.max(np.linalg.norm(O_ - O_[0], axis=1)))
            da = max(max(ang(V[i], V[0]) for i in range(len(V))) for V in (X_, Y_, Z_))
            dl = float(np.max(np.abs(L_ - L_[0])))
            chk('G1', do <= LIM['orig_const'] and da <= LIM['ax_const'] and dl <= 1e-6,
                '%s constant: origin drift %.2e u, axes drift %.4f deg, L drift %.2e' % (name, do, da, dl))
            if 'scale' in recs[0]:
                sv = [r['scale'] for r in recs]; e['scale'] = [min(sv), max(sv)]
                env = [fs[i] for i, v in enumerate(sv) if v < 0.99 * max(sv)]
                print('INFO %s event scale %.4g-%.4g%s' % (name, min(sv), max(sv),
                      (' (envelope shrink at f%s)' % ','.join(map(str, env))) if env else ''))
            # G2 orthogonal
            worst = max(max(abs(ang(X_[i], Y_[i]) - 90), abs(ang(X_[i], Z_[i]) - 90), abs(ang(Y_[i], Z_[i]) - 90))
                        for i in range(len(fs)))
            chk('G2', worst <= LIM['ortho'], '%s axes 90 deg: worst %.3f deg off' % (name, worst))
            edges = [edge_deg(cams[f], O_[i], Z_[i]) for i, f in enumerate(fs)]
            e['edge_on_min'] = round(min(edges), 2); e['edge_on_min_f'] = fs[int(np.argmin(edges))]
            # G3 local at its reference point
            if role == 'local':
                isfree = any(a <= fs[0] <= b for a, b in free)
                near = min(refs.items(), key=lambda kv: np.linalg.norm(O_[0] - kv[1])) if refs else None
                if isfree or not near:
                    e['ref'] = 'free' if isfree else 'no reference given'
                    print('INFO G3 %s: %s (origin %s)' % (name, e['ref'], np.round(O_[0], 6).tolist()))
                else:
                    rn, rp = near
                    du = float(np.max(np.linalg.norm(O_ - rp, axis=1)))
                    dp = 0.0
                    for i, f in enumerate(fs):
                        a, b = project(cams[f], O_[i]), project(cams[f], rp)
                        if a and b:
                            dp = max(dp, float(np.linalg.norm(a[0] - b[0])))
                    e['ref'] = rn
                    chk('G3', du <= LIM['at_o_u'] and dp <= LIM['at_o_px'],
                        '%s centre to %s: %.2e u, %.2f px max' % (name, rn, du, dp))
                print('INFO %s edge-on min %.1f deg at f%d (no limit for local grids)' % (name, e['edge_on_min'], e['edge_on_min_f']))
            # G4 distant on-screen rotation
            if role == 'distant':
                ok = True; parts = []
                for ai, V in ((0, X_), (1, Y_)):
                    u = unwrap180([vanish_deg(cams[f], V[i]) for i, f in enumerate(fs)])
                    steps = [abs(u[i] - u[i - 1]) for i in range(1, len(u))] or [0.0]
                    vis = [a for i, f in enumerate(fs) for a in visible_lines(cams[f], O_[i], (X_[i], Y_[i]), L_[i])[ai]]
                    vu = [vis[0] + ((a - vis[0] + 90) % 180 - 90) for a in vis] if vis else []
                    tot, rng, mx = abs(u[-1] - u[0]), max(u) - min(u), max(steps)
                    vspan = (max(vu) - min(vu)) if vu else 0.0
                    worst_f = fs[1 + int(np.argmax(steps))] if len(fs) > 1 else fs[0]
                    ok &= tot <= LIM['rot_total'] and rng <= LIM['rot_total'] and mx <= LIM['rot_step'] and vspan <= LIM['rot_total']
                    parts.append('AX%d total %.2f range %.2f maxstep %.3f@f%d visible-span %.2f' % (ai, tot, rng, mx, worst_f, vspan))
                    e['AX%d' % ai] = dict(total=round(tot, 3), range=round(rng, 3), maxstep=round(mx, 3), maxstep_f=worst_f, visible_span=round(vspan, 3))
                ok &= min(edges) >= LIM['edge']
                chk('G4', ok, '%s on-screen: %s; edge-on min %.1f@f%d' % (name, '; '.join(parts), min(edges), e['edge_on_min_f']))
            # G6 no jump (grid-caused, camera cancels) incl. replacement at the event start
            seq = list(zip(fs, recs))
            jpx = jdg = 0.0; jf = None
            for (f0, r0), (f1, r1) in zip(seq, seq[1:]):
                cf = cams[f1]
                a, b = project(cf, r0['origin']), project(cf, r1['origin'])
                s = float(np.linalg.norm(a[0] - b[0])) if a and b else 0.0
                t = max(abs(((vanish_deg(cf, r1[k]) - vanish_deg(cf, r0[k])) + 90) % 180 - 90) for k in ('ax', 'ay'))
                if s > jpx or t > jdg:
                    jf = f1
                jpx, jdg = max(jpx, s), max(jdg, t)
            chk('G6', jpx <= LIM['jump_px'] and jdg <= LIM['jump_deg'],
                '%s grid-caused step max %.3f px, %.4f deg%s' % (name, jpx, jdg, (' at f%d' % jf) if jf else ''))
            for i, f in enumerate(fs):
                on_by_frame.setdefault(f, []).append((name, X_[i], Y_[i], Z_[i]))
    # G5 alignment of grids on screen together
    worst = (0.0, None, None)
    for f, lst in on_by_frame.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                d = max(ang(lst[i][k], lst[j][k], signed=False) for k in (1, 2, 3))
                if d > worst[0]:
                    worst = (d, f, (lst[i][0], lst[j][0]))
    pairs = sum(1 for l in on_by_frame.values() if len(l) > 1)
    if pairs:
        chk('G5', worst[0] <= LIM['align'], 'grids together on %d frames: worst axis mismatch %.3f deg%s' %
            (pairs, worst[0], (' at f%d %s' % (worst[1], ' vs '.join(worst[2]))) if worst[1] else ''))
    # G7 join
    if join:
        here = [e for e in out['events'] if e['role'] == 'local']
        there = join.get('grids', {})
        if here and there:
            a = gi[here[-1]['prefix']][here[-1]['frames'][1]]
            fb = min(int(f) for p in there.values() for f, r in p.items() if r)
            b = next(r for p in there.values() for f, r in p.items() if r and int(f) == fb)
            du = float(np.linalg.norm(np.asarray(a['origin']) - np.asarray(b['origin'])))
            dd = max(ang(a[k], b[k]) for k in ('ax', 'ay', 'az'))
            chk('G7', du <= LIM['join_u'] and dd <= LIM['join_deg'], 'join: landed grid vs next unit f%d: origin %.2e u, axes %.4f deg' % (fb, du, dd))
    # W world-space rule
    for w in dump.get('static_flags', []):
        wk = next((k for k in (waivers or {}) if k.startswith('w4:')
                   and w.startswith(k[3:] + ' ')), None)
        if wk:
            print('WAIVED W4 %s (%s)' % (w, waivers[wk])); out['flags'].append('WAIVED W4 %s: %s' % (w, waivers[wk]))
        else:
            chk('W4', False, w)
    world_rule(dump, cams, fset, chk, out)
    out['result'] = 'FAIL' if fail else 'PASS'
    out['failed'] = sorted(set(fail))
    print('OVERALL', out['result'], ('failed: ' + ', '.join(out['failed'])) if fail else '')
    return out

def world_rule(dump, cams, fset, chk, out):
    for name, ob in sorted(dump.get('objects', {}).items()):
        ms = {int(f): np.asarray(M, float) for f, M in ob['m'].items() if int(f) in fset}
        fs = sorted(f for f in ms if int(f) in cams and np.linalg.norm(ms[f][:3, :3]) > 1e-6)
        if len(fs) < 3:
            continue
        text = ob.get('text', False) or any(p in name for p in LABEL_PATTERNS)  # old dumps: text flag predates stack patterns
        pin = bb = moved = turned = 0; pinf = []; sc = []
        for f0, f1 in zip(fs, fs[1:]):
            c0, c1 = cams[f0], cams[f1]
            dcam = np.linalg.norm(c1['C'] - c0['C']); dr = rot_deg(c0['R'], c1['R'])
            if dcam < 1e-3 and dr < 0.2:
                continue
            moved += 1
            M0, M1 = ms[f0], ms[f1]
            r0 = c0['R'].T @ (M0[:3, 3] - c0['C']); r1 = c1['R'].T @ (M1[:3, 3] - c1['C'])
            dist = max(np.linalg.norm(r0), 1e-6)
            dworld = np.linalg.norm(M1[:3, 3] - M0[:3, 3])
            if np.linalg.norm(r1 - r0) <= 1e-4 + 1e-3 * dist and dworld > 1e-4:
                pin += 1; pinf.append(f1)
            if dr >= 0.2:
                turned += 1
                R0 = M0[:3, :3] / np.linalg.norm(M0[:3, :3], axis=0); R1 = M1[:3, :3] / np.linalg.norm(M1[:3, :3], axis=0)
                if rot_deg(c0['R'].T @ R0, c1['R'].T @ R1) < 0.05 and rot_deg(R0, R1) > 0.1:
                    bb += 1
            sc.append((float(np.linalg.norm(M0[:3, 0])), dist, float(np.linalg.norm(M1[:3, 0])),
                       max(np.linalg.norm(r1), 1e-6)))
        if not moved:
            continue
        rec = dict(name=name, text=text, moving_pairs=moved, pinned_pairs=pin, billboard_pairs=bb)
        if pin >= 3 and pin >= moved / 2:
            rec['verdict'] = 'VIOLATION pinned'
            chk('W1', False, '%s rides with the camera on %d of %d moving steps (f%d-%d): placed in front of the camera, not in the world'
                % (name, pin, moved, pinf[0], pinf[-1]))
        if bb >= 3 and bb >= turned / 2:
            if text:
                rec.setdefault('verdict', 'OK-text (faces camera)')
            else:
                rec['verdict'] = rec['verdict'] + ' + billboard' if 'verdict' in rec else 'VIOLATION billboard'
                chk('W2', False, '%s turns with the camera on %d of %d turning steps (not text)' % (name, bb, turned))
        k = [s1 / d1 for s0, d0, s1, d1 in sc if s1 > 1e-6] + ([sc[0][0] / sc[0][1]] if sc and sc[0][0] > 1e-6 else [])
        ds = [d1 for s0, d0, s1, d1 in sc] + ([sc[0][1]] if sc else [])
        if len(k) >= 3 and np.std(k) / max(np.mean(k), 1e-12) < 0.01 and (max(ds) - min(ds)) / max(min(ds), 1e-9) > 0.05:
            rec['flag'] = 'scale follows camera distance'
            msg = 'FLAG W3 %s: scale stays proportional to camera distance (distance changes %.0f%%): screen-sized; OK only as line width' % (
                name, 100 * (max(ds) - min(ds)) / max(min(ds), 1e-9))
            out['flags'].append(msg); print(msg)
        if 'verdict' in rec or 'flag' in rec:
            out['world'].append(rec)
    n = len([w for w in out['world'] if w.get('verdict', '').startswith('VIOLATION')])
    print('INFO W objects checked %d, violations %d, flags %d' % (len(dump.get('objects', {})), n, len(out['flags'])))

# ------------------------------------------------------------------ Blender side: build a dump from the open scene
def blender_dump(frames, world_step=3, mode='fcurve'):
    import bpy, mathutils
    sc = bpy.context.scene
    cam = sc.camera
    pct = sc.render.resolution_percentage / 100
    res = [sc.render.resolution_x * pct, sc.render.resolution_y * pct]
    static_flags = []
    if cam.data.sensor_fit == 'VERTICAL':
        static_flags.append('camera sensor_fit VERTICAL: projection here assumes horizontal fit')
    f0, f1 = frames or (sc.frame_start, sc.frame_end)
    fr = list(range(f0, f1 + 1))

    def fcurves(o):
        ad = o.animation_data
        if not ad:
            return {}
        if ad.drivers or (ad.nla_tracks and any(t.strips for t in ad.nla_tracks)):
            return None
        return {(c.data_path, c.array_index): c for c in ad.action.fcurves} if ad.action else {}

    def needs_frameset(o):
        while o:
            if o.constraints or o.parent_type != 'OBJECT' or fcurves(o) is None or any(o.delta_location) \
                    or any(o.delta_scale[i] != 1 for i in range(3)):
                return True
            o = o.parent
        return False

    cache = {}
    def basis(o, f):
        fc = cache.setdefault(o.name, fcurves(o))
        def val(path, n, cur):
            return [fc[(path, i)].evaluate(f) if (path, i) in fc else cur[i] for i in range(n)]
        loc = val('location', 3, o.location); scl = val('scale', 3, o.scale)
        m = o.rotation_mode
        if m == 'QUATERNION':
            R = mathutils.Quaternion(val('rotation_quaternion', 4, o.rotation_quaternion)).normalized().to_matrix()
        elif m == 'AXIS_ANGLE':
            a = val('rotation_axis_angle', 4, o.rotation_axis_angle)
            R = mathutils.Matrix.Rotation(a[0], 3, mathutils.Vector(a[1:]))
        else:
            R = mathutils.Euler(val('rotation_euler', 3, o.rotation_euler), m).to_matrix()
        return mathutils.Matrix.LocRotScale(mathutils.Vector(loc), R, mathutils.Vector(scl))

    def world(o, f):
        M = basis(o, f)
        if o.parent:
            M = world(o.parent, f) @ o.matrix_parent_inverse @ M
        return M

    grid_objs = {}
    for p in GRID_PREFIXES:
        names = {k: bpy.data.objects.get('%s | line %s' % (p, k)) for k in ('Px', 'Py', 'x+1', 'y+1')}
        if all(names.values()):
            grid_objs[p] = names
    named_grids = {n: bpy.data.objects[n] for n in GRID_OBJECTS if bpy.data.objects.get(n)}
    def is_text(o):
        while o:
            if o.type == 'FONT' or any(s in o.name for s in LABEL_PATTERNS):
                return True
            o = o.parent
        return False
    def animated(o):
        while o:
            if o.animation_data or o.constraints:
                return True
            o = o.parent
        return False
    scan = []
    for o in sc.objects:
        if o == cam or o.name in named_grids or any(o.name.startswith(p) for p in GRID_PREFIXES):
            continue
        a = o
        while a:
            if a.parent == cam:
                static_flags.append('%s is parented to the camera' % o.name); break
            a = a.parent
        for c in o.constraints:
            if getattr(c, 'target', None) == cam:
                static_flags.append('%s has constraint %s targeting the camera' % (o.name, c.type))
        if animated(o) and o.type in {'MESH', 'CURVE', 'FONT', 'EMPTY', 'SURFACE', 'META', 'GPENCIL', 'IMAGE'}:
            scan.append(o)
    # GATE-EVAL: evaluated depsgraph always (see EvalReader); 'fcurve' only when explicitly requested for a scout.
    # Old rule checked only the camera and grids, so a constrained/driven object in `scan` was read from its keys.
    use_fs = mode != 'fcurve'
    R = EvalReader(sc) if use_fs else None
    if not use_fs and (needs_frameset(cam) or any(needs_frameset(x) for x in scan)
                       or any(needs_frameset(x) for g in grid_objs.values() for x in g.values())):
        static_flags.append('fcurve reader on a scene with constraints/drivers/NLA/delta: scout only, values not evaluated')
    print('INFO eval mode:', 'depsgraph' if use_fs else 'fcurve')
    wf = set(fr[::max(1, world_step)]) | {fr[-1]}
    cam_d, grids, objs = {}, {p: {} for p in list(grid_objs) + list(named_grids)}, {o.name: dict(text=is_text(o), type=o.type, m={}) for o in scan}
    lensfc = cam.data.animation_data.action.fcurves.find('lens') if cam.data.animation_data and cam.data.animation_data.action else None
    lens = {} if lensfc else cam.data.lens
    get = (lambda o, f: R.matrix(o)) if use_fs else world
    for n, f in enumerate(fr):
        if use_fs:
            R.set(f)
        cam_d[f] = [list(r) for r in get(cam, f).normalized()]
        if use_fs and (lensfc or (cam.data.animation_data and cam.data.animation_data.drivers)):
            lens[str(f)] = R.lens(cam)
        elif lensfc:
            lens[str(f)] = lensfc.evaluate(f)
        for p, g in grid_objs.items():
            Mx, My, M1, M2 = (get(g[k], f) for k in ('Px', 'Py', 'x+1', 'y+1'))
            if Mx.to_scale().x <= 1e-7:
                grids[p][f] = None; continue
            o = Mx.translation; Rx = Mx.to_3x3().normalized(); Ry = My.to_3x3().normalized()
            ax, az, ay = Rx.col[0], Rx.col[2], Ry.col[0]
            L1 = (M1.translation - o).dot(ay) / PITCH_XLINES; L2 = (M2.translation - o).dot(ax) / PITCH_YLINES
            if abs(L1 - L2) > 1e-6 * max(1, abs(L1)):
                static_flags.append('%s f%d: L read from X lines %.6f vs Y lines %.6f' % (p, f, L1, L2))
            grids[p][f] = dict(origin=list(o), ax=list(ax), ay=list(ay), az=list(az), L=L1)
        for name, g in named_grids.items():
            M = get(g, f); scl = M.to_scale()
            if abs(scl.x) <= GRID_OFF_SCALE:
                grids[name][f] = None; continue
            R = M.to_3x3().normalized()
            grids[name][f] = dict(origin=list(M.translation), ax=list(R.col[0]), ay=list(R.col[1]),
                                  az=list(R.col[2]), L=1.0, scale=float(abs(scl.x)))
        if f in wf:
            for o in scan:
                objs[o.name]['m'][f] = [list(r) for r in get(o, f)]
        if n % 200 == 0:
            print('INFO read f%d (%d/%d)' % (f, n + 1, len(fr)))
    return dict(source=bpy.data.filepath, res=res, lens=lens, sensor=cam.data.sensor_width, camera=cam_d,
                grids=grids, objects=objs, static_flags=sorted(set(static_flags))[:200], eval_mode='depsgraph' if use_fs else 'fcurve',
                not_evaluated=sorted(R.not_evaluated) if use_fs else [])

# ------------------------------------------------------------------ G8-G11 frame rules (J1-checks, Dec 24, 2026)
# Hadi 20:24 "one coordinate system": one Z, one XY plane; every grid parallel to it at every origin;
# grid origin = the arrows' origin exactly; prove with numbers per frame from the same frame data the arrows use.
# FRAME-AUDIT.md F-R8. These run on a *frame dump* (frame_dump() below, or a test), separate from analyse()
# so the old G1-G7/W checks and their 9 stub cases are unchanged.
#   G8 world frame  every visible grid: angle(grid Z, world Z) <=0.1 deg and grid X, Y within 0.1 deg of world XY
#   G9 hub          every frame a grid and arrows are both visible: |tail - grid origin| <=1e-4 u and <=1 px
#                   (tail = the shaft end farther from its head, from the shaft's own matrix)
#   G10 grid life   spec window (frames where the arrows are the subject, from the audit): a listed grid must be
#                   visible (scale on and line alpha >=0.05) on every sampled frame = FAIL if not; inside the window
#                   alpha below 50% of the window peak = FLAG (dim/fade). No window: arrows on with no grid = FLAG.
#   G11 clearance   cards/labels/models vs arrow tips/balls/pins: screen-rect gap >=8 px (negative = overlap);
#                   a cover is not checked against its own boat's points (owner) - a model rests on its own pin.
# GATE-harden (Dec 24, 2026, from REV-CHECKS.md + G11-FRAME-CHECK.md): frame_rules(gate=True) is the RENDER GATE.
#   G0  evaluated provenance (GATE-EVAL-HOLES: eval_mode='depsgraph' and not_evaluated empty or waived
#       per name, on frame AND world/join dumps, dump-fed paths included); every frame sampled (step 1);
#       every spec grid/arrow/cover/point resolves; no duplicate shaft keys - else FAIL
#   G8  signed: grid Z = +world Z, X = +world X, Y = +world Y, right-handed; checked at ANY alpha > 0.
#       The film frame is FIXED: spec x_dir/y_dir/z_dir cannot redefine it (GATE-fix2, REV-GATE P5)
#   G9  tails from the shaft's own vertices (end cap farthest from the head tip); no head / no arrows = FAIL.
#       Each grid checks ONLY its assigned arrows (spec grid 'arrows': '*' | [keys] | [{a,b,keys}]);
#       multi-origin scenes pass when each grid sits on its own arrows' hub (REV-GATE P1)
#   G10 PER GRID (no max over grids, REV-GATE P2c): every grid listed in a window must itself stay above
#       the window's alpha_min (near its intended level, P3) and scale_min (P6) - both mandatory in gate
#       mode; segment MEDIAN alpha; dimming below 50% of that grid's peak = FAIL; a window extending
#       beyond the sampled frames = FAIL (P4);
#       no subject window = FAIL unless spec['waivers'] carries a written reason
#   G11 own-PIN exemption only (own head checked); rects clipped to frame; cone/ball heads by silhouette hull;
#       a cover/point with no rect on any frame, or partial (behind-camera) rects, = FAIL unless a written
#       waiver 'norect:<name>' / 'partial:<name>' (REV-GATE P12/P19);
#       rows split overlap/clearance x settled/moving; moving clearance-only = FLAG, every other hit = FAIL
#   CLI: a gate run always runs G1-G7/W too; --scout = step 4, unsigned, no G1-G7, never a gate.
FLIM = dict(world_deg=0.1, hub_u=1e-4, hub_px=1.0, alpha_on=0.05, dim_frac=0.5, clear_px=8.0,
            alpha_floor=0.2, scale_min=0.0, moving_px=2.0)   # GATE-harden: absolute G10 floor, cover speed for 'moving'
WORLD_Z = np.array([0.0, 0.0, 1.0])

# Per-unit specs. Windows come from FRAME-AUDIT.md / -U5 / -U6 (Dec 24, 2026 20:38); retimed scenes must
# re-derive them, never reuse these frame numbers blindly.
# GATE-harden: wider G11 coverage. Optional patterns (required=False) add labels/models/words as covers and tip balls
# as points wherever a unit has them; required patterns that resolve nothing are a G0 FAIL.
# 'Word | k' is NOT a cover: it parents the card (already 'Rim | k') plus its tether/leader thread, whose union rect
# spans the tray (real U4 probe f1000: 150 false pairs). Thin connector parts are skipped inside any cover rect.
XCOVERS = [dict(pat=r'^(?:Label|Card|Model|Boat) \| (?P<k>[^|]+)$', required=False)]
THIN_PARTS = re.compile(r'(?i)thread|tether|leader|line|shadow|stem')
XPOINTS = [dict(pat=r'^(?:Ball|Tip ball|Tip) \| (?P<k>[^|]+)$', kind='head', required=False)]
FRAME_SPECS = {
    'u3': dict(
        grids=[dict(name='Grid \u2022 divisions', kind='named', arrows='*')],   # GATE-fix2: grid->arrow assignment
        shaft=r'^Shaft \| (?P<k>[^|]+)$', head='Head | {k}',
        windows=[dict(a=101, b=4084, grids=['Grid \u2022 divisions'], alpha_min=0.9, scale_min=0.9,
                      why='FA-J31: the plane and its fan are the subject from "place every word at a point on a plane" '
                          '(B021) through the slide and "speed needs its own direction" to the unit end, where the '
                          'fan carries into Unit 4; grid on f101-4084 in the baseline')],
        # FA-J31 window is narration-derived; retimed scenes re-derive it.
        covers=[dict(pat=r'^Rim \| (?P<k>[a-z][^|]*)$')] + XCOVERS,
        points=[dict(pat=r'^Map pin \| (?P<k>[^|]+)$', kind='pin'), dict(pat=r'^Head \| (?P<k>[^|]+)$', kind='head')] + XPOINTS),
    'u4': dict(
        grids=[dict(name='B037 | Suspended XY', kind='named', arrows='*',
                    alpha_pat=r'^B037 \| (Parallel to|Principal measure)'),
               dict(name='Grid \u2022 size and history', kind='named', arrows='*')],
        shaft=r'^Shaft \| (?P<k>[^|]+)$', head='Head | {k}',
        windows=[dict(a=504, b=1851, grids=['B037 | Suspended XY'], alpha_min=0.9, scale_min=0.9,
                      why='lifted fan is the subject until about f1852; its grid is the suspended XY (the tray grid leaves f93, before this window) (FRAME-AUDIT #9)')],
        # FA-J30: camera-device overlays, waived case by case. The B040 photo and its 02 tag are
        # things in the scene: converted to world-space keys in Picture-04-Ravi-v6 (no waiver).
        # analyse() honours 'w4:<object>' waivers (GATE-fix2); main passes the spec waivers through.
        waivers={'w4:Flash': 'camera flash effect, f695-708: a device the camera fires, not a scene object (FA-J30)',
                 'w4:Shutter blade': 'camera shutter blade, f697-706: part of the camera device (FA-J30)',
                 'w4:Shutter blade.001': 'camera shutter blade, f697-706: part of the camera device (FA-J30)',
                 'w4:Viewfinder corner': 'viewfinder corner mark on the B040 held photo: camera framing device (FA-J30)',
                 'w4:Viewfinder corner.001': 'viewfinder corner mark on the B040 held photo: camera framing device (FA-J30)',
                 'w4:Viewfinder corner.002': 'viewfinder corner mark on the B040 held photo: camera framing device (FA-J30)',
                 'w4:Viewfinder corner.003': 'viewfinder corner mark on the B040 held photo: camera framing device (FA-J30)'},
        covers=[dict(pat=r'^Rim \| (?P<k>[a-z][^|]*)$'), dict(pat=r'^B043 \| Patrol course$', owner='cutter')] + XCOVERS,
        points=[dict(pat=r'^Map pin \| (?P<k>[^|]+)$', kind='pin'), dict(pat=r'^Head \| (?P<k>[^|]+)$', kind='head')] + XPOINTS),
    'u5': dict(
        grids=[dict(name='Origin grid', kind='lines',
                    arrows=[dict(a=186, b=879, keys='*'), dict(a=1744, b=2224, keys='*'), dict(a=2972, b=3236, keys='*')]),
               dict(name='Common grid', kind='lines',
                    arrows=[dict(a=880, b=1743, keys='*'), dict(a=2225, b=2971, keys='*')])],
        # GATE-fix2: same shafts switch origin by passage, so assignment carries the frame ranges of the
        # windows below (local passages -> Origin grid, distant passages -> Common grid)
        shaft=r'^Shaft \| (?P<k>[^|]+)$', head='Head | {k}',
        # U5-APPLY (Dec 24 23:10): grids are lean now (one mesh per grid, designed fade/cap in vertex alpha, object
        # alpha = envelope). The reader's grid alpha is that envelope: designed constant level 1.0 inside each window,
        # so alpha_min = 0.9 (90%). The old 0.25 floor sat on segment alphas (median 0.066 incl. faded ends) - a
        # different scale, not a fainter grid. Contrast unchanged: vertex alpha = the old per-segment peaks.
        windows=[dict(a=186, b=879, grids=['Origin grid'], alpha_min=0.9, scale_min=0.036,
                      why='U5 narration is about the local space: size/history direction, speed axis, tips, "what makes them all boats" (f186-879); arrows start at local origin O'),
                 dict(a=880, b=1743, grids=['Common grid'], alpha_min=0.9, scale_min=0.276,
                      why='U5 narration turns to what they share: fourth direction, "follow the arrows back", "origin is much farther away", side view, two ways to draw (f880-1743); arrows start at distant origin FAR'),
                 dict(a=1744, b=2224, grids=['Origin grid'], alpha_min=0.9, scale_min=0.036,
                      why='U5 narration bends them at the local origin and magnifies the differences in the other three (f1744-2224); curved arrows drawn from O'),
                 dict(a=2225, b=2971, grids=['Common grid'], alpha_min=0.9, scale_min=0.276,
                      why='U5 narration stays with the straight lines: tray tips, mean arrow, boatness (f2225-2971); arrows start at FAR'),
                 dict(a=2972, b=3236, grids=['Origin grid'], alpha_min=0.9, scale_min=0.036,
                      why='U5 narration looks back down the arrow toward the local origin, pattern returns (f2972-3236); local grid at O')],
        covers=[dict(pat=r'^Tag \| (?P<k>[^|\u2022]+) \u2022 rim$')] + XCOVERS,
        points=[dict(pat=r'^Pin \| (?P<k>[^|]+)$', kind='pin'), dict(pat=r'^Head \| (?P<k>[^|]+)$', kind='head')] + XPOINTS),
    'u6': dict(
        # Dec 24 21:54-56 (Hadi): grids case by case from the narration. Unit 6 has ONE grid: the
        # common origin's, because every arrow in the unit starts at the common hub (fleet, mean, house
        # fan). No local grid: the boatness point is a tip the words step from (f1349-1630), not a space
        # they open, so that stretch has no grid and no window. Old local #14 (at O, off the hub by
        # 1.023 u) and house-fit #17 (off the hub by 0.500 u) are removed (FA-J12/J13, unit6 v6).
        # Hadi 23:06: one reusable grid asset (kit/grid_asset.py), instanced per origin. Unit 6 has two
        # occurrences of it, both parented to Hub|common: 'common fleet' and 'common house'.
        grids=[dict(name='Origin grid | common fleet', kind='named', arrows='*',
                    alpha_pat=r'^Origin grid \| common fleet \| principal b16$'),
               dict(name='Origin grid | common house', kind='named', arrows='*',
                    alpha_pat=r'^Origin grid \| common house \| principal b16$')],
        shaft=r'^Shaft \| (?P<k>[^|]+)$', head='Head | {k}',
        windows=[dict(a=1, b=1348, grids=['Origin grid | common fleet'], alpha_min=0.54, scale_min=0.0364, why='fleet arrows from the common origin are the subject; words are about the three axes they share, until "Look at the houseboat" f1349 (#28)'),
                 dict(a=1630, b=2346, grids=['Origin grid | common house'], alpha_min=0.54, scale_min=0.0364, why='"take a copy back to the common origin" f1630: house fan from the common hub to the end')],
        covers=[dict(pat=r'^Drum \d+ rim$')] + XCOVERS,
        points=[dict(pat=r'^Pin \| (?P<k>[^|]+)$', kind='pin'), dict(pat=r'^Head \| (?P<k>[^|]+)$', kind='head')] + XPOINTS),
    # GATE-U1/U2 (Dec 24, 2026, lane U1+U2): Units 1-2 are the workshop and the number line. Neither unit
    # has an origin grid (scouted: no grid objects at all) and neither shows a 2D/3D arrow fan from an
    # origin, so G8/G9/G10 have no subject: the grid arrives with the plane in Unit 3. The one arrow in
    # Unit 2 (B016 gold 'right means larger', the size line) is still read as an arrow, and G11 checks
    # the word cards against the porcelain pins and that arrowhead. Waivers are the written reasons.
    'u1': dict(
        grids=[], shaft=r'^Direction \| (?P<k>head)$', head='Direction | head',
        windows=[],
        waivers={'no_windows': 'Unit 1 is the workshop opening: no origin grid and no arrow fan exist in the scene (0 grid objects, scouted Dec 24); the first grid is Unit 3\'s plane. G10 grid life has no subject.',
                 'g11_empty': 'Unit 1 has no cards/labels over arrow tips or pins (no Rim | k cards, no map pins; scouted Dec 24); G11 clearance has no subject.'},
        covers=XCOVERS, points=XPOINTS),
    'u2': dict(
        grids=[], shaft=r'^B016 \| shaft(?P<k>\.001|)$', head='B016 | arrowhead{k}',
        windows=[],
        waivers={'norect:B013 | Card yacht': 'reader blindness, GATE-READER-HIDE: card parts carry keyed hide_render (dissolve), frame_dump reads the static flag, so no rect though the card is on screen f751-1295 (origin 572,360 px, stop pins at y 410, arrowhead f1616+ - no overlap possible). Reader fixed (GATE-READER-HIDE, keyed hide_render per frame); waiver stays until a FRESH u2 frame dump of Picture-02-FIX1.blend shows rects and G11 clear - the existing dump fixes-u12/fd-u2-spec2.json was taken with the old reader (0 rects).',
                 'norect:B013 | Card galleon': 'reader blindness, GATE-READER-HIDE: same as Card yacht; on screen f721-1295 (origin 392,360 px, stop pins at y 410). Reader fixed (GATE-READER-HIDE); waiver stays until the fresh u2 frame dump proves it clear.',
                 'no_windows': 'Unit 2 is the number line: no origin grid exists in the scene (0 grid objects, scouted Dec 24) and the gold arrow runs along the size line, not from an origin hub; the first grid is Unit 3\'s plane. G10 grid life has no subject.'},
        # G11 subject in Unit 2 (measured on fd-u2 dump, Dec 24): the word cards vs the gold arrowhead and
        # the three size-line stop pins. The other 74 'Porcelain pin' objects are decorative discs inside
        # other props (caliper pivots, reader rails, carriage jaw pins, tile rivets, the plaque's own
        # centre rivet) - a plaque rect always contains its own rivet by design, and the carriage jaw pins
        # travel under the ordinal plaques as one mechanism (sizeguide.py). Checking those pairs measured
        # the mechanism, not a cover hiding a tip: 24 failing pairs, all plaque-vs-own-rivet/jaw.
        # Stop pins are .049-.054 (x=-1.2/0.1/1.4 on the size line, under the ordinal plaques).
        covers=[dict(pat=r'^B013 \| Card (?P<k>[a-z]+)$')] + XCOVERS,
        points=[dict(pat=r'^Porcelain pin\.0(?:49|5[0-4])$', kind='pin'),
                dict(pat=r'^B016 \| arrowhead(?:\.00[12])?$', kind='head')] + XPOINTS),
}

def _ranges(fs):
    """[1,2,3,7,8] -> 'f1-3, f7-8' (on sampled frames, consecutive = next sample)."""
    fs = sorted(fs)
    if not fs:
        return ''
    ds = [b - a for a, b in zip(fs, fs[1:])] or [1]
    step = max(set(ds), key=ds.count)                     # the sampling step (window ends add odd samples)
    out, s, p = [], fs[0], fs[0]
    for f in fs[1:]:
        if f - p > step:
            out.append((s, p)); s = f
        p = f
    out.append((s, p))
    return ', '.join('f%d' % a if a == b else 'f%d-%d' % (a, b) for a, b in out)

def rect_gap(a, b):
    """Screen-rect clearance in px; negative = overlap depth (the smaller penetration)."""
    dx = max(a[0] - b[2], b[0] - a[2]); dy = max(a[1] - b[3], b[1] - a[3])
    return max(dx, dy)

def clip_rect(r, res):
    """Clip a screen rect to the frame; None if nothing of it is on screen (GATE-harden: off-screen overlaps are not hits)."""
    x0, y0, x1, y1 = max(r[0], 0.0), max(r[1], 0.0), min(r[2], res[0]), min(r[3], res[1])
    return [x0, y0, x1, y1] if x1 > x0 and y1 > y0 else None

def _seg_hits_rect(p, q, r):
    """Liang-Barsky: does segment p-q cross rect r?"""
    t0, t1 = 0.0, 1.0; dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - r[0]), (dx, r[2] - p[0]), (-dy, p[1] - r[1]), (dy, r[3] - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True

def poly_rect_gap(poly, r):
    """Gap in px between a projected point silhouette (vertex list, e.g. a cone) and a rect; negative = overlap depth.
    Tighter than the point's bounding box (G11-FRAME-CHECK refinement 3: cone bbox corners were false hits)."""
    inside = [min(x - r[0], r[2] - x, y - r[1], r[3] - y) for x, y in poly if r[0] <= x <= r[2] and r[1] <= y <= r[3]]
    if inside:
        return -max(inside)
    n = len(poly)
    edges = [(poly[i], poly[(i + 1) % n]) for i in range(n)] if n > 1 else []
    if any(_seg_hits_rect(p, q, r) for p, q in edges):
        return -0.5                                         # an edge crosses the rect with no vertex inside: shallow overlap
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2           # rect wholly inside the silhouette (no vertex in, no edge crossing)
    if n > 2 and sum(((p[1] > cy) != (q[1] > cy)) and (cx < p[0] + (cy - p[1]) * (q[0] - p[0]) / ((q[1] - p[1]) or 1e-12))
                     for p, q in edges) % 2:
        return -max(1.0, min(r[2] - r[0], r[3] - r[1]) / 2)
    def d_pt(x, y):
        return math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))
    best = min(d_pt(x, y) for x, y in poly)
    corners = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    for p, q in edges:                                      # rect corner to silhouette edge
        vx, vy = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vy * vy or 1e-12
        for cx, cy in corners:
            t = max(0.0, min(1.0, ((cx - p[0]) * vx + (cy - p[1]) * vy) / L2))
            best = min(best, math.hypot(p[0] + t * vx - cx, p[1] + t * vy - cy))
    return best

def _hull(pts):
    """2D convex hull (monotone chain) of projected vertices."""
    P = sorted(set(map(tuple, pts)))
    if len(P) <= 2:
        return [list(p) for p in P]
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return [list(p) for p in lo[:-1] + hi[:-1]]

def frame_rules(fd, limits=None, gate=True):
    """G0 + G8-G11 on a frame dump: {res, lens, sensor, camera{f:M}, grids{name:{f:rec|None}}, arrows{k:{f:rec|None}},
    covers{name:{owner, kind, r{f:rect|None}}}, points{name:{owner, kind, r{f:rect|None}, poly{f:[[x,y],..]}}},
    spec{windows, grids, waivers}, missing[], dup_arrows[], frames_range}.
    grid rec: origin, ax, ay, az, alpha (segment median), scale. arrow rec: tail, tip (world), ok.
    gate=True (default; GATE-harden, Dec 24, 2026): every frame, signed/identity G8, missing objects FAIL,
    nothing-to-check FAIL, absolute G10 floor + dimming FAIL, G11 own-pin exemption only. gate=False = scouting."""
    L = dict(FLIM, **(limits or {}))
    res, lens, sensor = fd['res'], fd['lens'], fd['sensor']
    cams = {int(f): cam_frame(M, res, lens if not isinstance(lens, dict) else lens[str(f)], sensor) for f, M in fd['camera'].items()}
    fr = sorted(cams)
    spec = fd.get('spec', {})
    waive = spec.get('waivers', {})
    out = dict(checks=[], flags=[], rows=[], gate=gate)
    fail = []
    def chk(code, ok, msg, **kw):
        out['checks'].append(dict(code=code, ok=bool(ok), msg=msg, **kw))
        print('%s %s %s' % ('PASS' if ok else 'FAIL', code, msg))
        if not ok:
            fail.append(code)
    def flag(code, msg):
        m = 'FLAG %s %s' % (code, msg); out['flags'].append(m); print(m)
    def must(code, key, msg):
        """A 'nothing to check' or 'object missing' state: FAIL in gate mode unless the spec carries a written waiver."""
        if key in waive:
            print('WAIVED %s %s (%s)' % (code, msg, waive[key])); out['flags'].append('WAIVED %s %s: %s' % (code, msg, waive[key]))
        elif gate:
            chk(code, False, msg)
        else:
            print('INFO %s %s' % (code, msg))
    # ---- G0 inputs: evaluated provenance, every frame sampled, every spec object resolved,
    #      no duplicate/ambiguous arrows. GATE-EVAL-HOLES: eval_mode/not_evaluated checked here so
    #      the --from-frame-dump path cannot pass a stored-key or partially unevaluated dump.
    waive, _blank = _split_waivers(waive)
    _check_waiver_reasons(_blank, gate, chk, lambda m: (print(m), out['flags'].append(m)))
    _check_eval_provenance(fd, 'frame', gate, waive, chk,
                           lambda m: (print(m), out['flags'].append(m)))
    if gate:
        rng = fd.get('frames_range') or ([fr[0], fr[-1]] if fr else [0, -1])
        miss = [f for f in range(int(rng[0]), int(rng[1]) + 1) if f not in cams]
        chk('G0', not miss and fr, 'sampling: %d frames f%s-%s, %d unsampled%s' % (
            len(fr), rng[0], rng[1], len(miss), (' (%s) - the gate needs --frame-step 1' % _ranges(miss)[:120]) if miss else ''))
    for m in fd.get('missing', []):
        must('G0', 'missing:' + m, 'spec object not found in the scene: %s' % m)
    for name in [g['name'] if isinstance(g, dict) else g for g in spec.get('grids', [])]:
        if name not in fd.get('grids', {}) and ('missing:' + name) not in [('missing:' + m) for m in fd.get('missing', [])]:
            must('G0', 'missing:' + name, 'spec grid absent from the dump: %s' % name)
    for k in fd.get('dup_arrows', []):
        must('G0', 'dup:' + k, 'duplicate arrow key %s: two shafts match, tails would overwrite each other' % k)
    grids = {n: {int(f): r for f, r in g.items()} for n, g in fd.get('grids', {}).items()}
    def gon(r):           # geometry present (any alpha): G8/G9 check even faint grids (REV hole 6)
        return bool(r) and r.get('scale', 1.0) > GRID_OFF_SCALE and r.get('alpha', 1.0) > 0.0
    def gvis(r):          # visible for grid-life purposes
        return bool(r) and r.get('scale', 1.0) > GRID_OFF_SCALE and r.get('alpha', 1.0) >= L['alpha_on']
    gsel = gon if gate else gvis
    arrows = {k: {int(f): r for f, r in a.items()} for k, a in fd.get('arrows', {}).items()}
    if not arrows:
        must('G9', 'no_arrows', 'no arrows in the dump: the hub cannot be checked')
    # ---- G8 world frame: Z = +world Z (signed), X = +world X, Y = +world Y, right-handed
    WX, WY = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    # GATE-fix2 (REV-GATE P5): one Z, one XY plane, film-wide (Hadi Dec 24 20:24). A spec may not
    # redefine the world axes to make a yawed/tilted grid pass; x_dir/y_dir/z_dir in a spec are a FAIL
    # in gate mode unless they ARE the film frame.
    for k, want in (('x_dir', WX), ('y_dir', WY), ('z_dir', WORLD_Z)):
        if k in spec and ang(np.asarray(spec[k], float), want) > L['world_deg']:
            must('G8', 'redefine:' + k, 'spec %s=%s redefines the film frame; the gate checks against '
                 'world X/Y/Z only' % (k, spec[k]))
    xdir, ydir = WX, WY
    for n in sorted(grids):
        vis = [f for f in fr if gsel(grids[n].get(f))]
        if not vis:
            must('G8', 'never:' + n, '%s never on in the dump' % n); continue
        worst = (0.0, None, '')
        for f in vis:
            r = grids[n][f]
            ax, ay, az = (np.asarray(r[k], float) for k in ('ax', 'ay', 'az'))
            if gate:
                cand = [(ang(az, WORLD_Z), 'Z'), (ang(ax, xdir), 'X'), (ang(ay, ydir), 'Y')]
                hand = float(np.cross(ax, ay) @ az)
                if hand <= 0:
                    cand.append((180.0, 'handedness'))
            else:
                cand = [(ang(az, WORLD_Z, signed=False), 'Z')] + [(abs(90 - ang(r[k], WORLD_Z)), k[1].upper()) for k in ('ax', 'ay')]
            d, w = max(cand)
            if d > worst[0]:
                worst = (d, f, w)
        ok = worst[0] <= L['world_deg']
        chk('G8', ok, '%s (on %s): worst axis error %.2f deg%s%s' % (n, _ranges(vis), worst[0],
            (' (%s) at f%d' % (worst[2], worst[1])) if worst[1] is not None else '', '' if gate else ' [scout: unsigned]'),
            grid=n, worst_deg=round(worst[0], 3), worst_f=worst[1], worst_axis=worst[2])
    # ---- G9 hub = grid origin (any alpha), per ASSIGNED arrow family (GATE-fix2, REV-GATE P1):
    # spec grid 'arrows' = '*' (all keys) | [keys] | [{a,b,keys}] (keys '*' or [keys], frame-ranged).
    # A grid is checked only against its own arrows' tails, so a correct multi-origin scene (grids at
    # O and FAR, arrows from each) passes and a grid off its own hub fails. No assignment in gate mode
    # = FAIL: an unassigned grid's hub is unchecked. Scout mode defaults to all arrows (old behaviour).
    assign = {}
    for g in spec.get('grids', []):
        if isinstance(g, dict) and 'arrows' in g:
            assign[g['name']] = g['arrows']
    def assigned_keys(n, f):
        a = assign.get(n)
        if a is None:
            return None
        if a == '*':
            return set(arrows)
        if isinstance(a, (list, tuple)) and a and isinstance(a[0], dict):
            ks = set()
            for seg in a:
                if seg.get('a', -10**9) <= f <= seg.get('b', 10**9):
                    ks |= set(arrows) if seg.get('keys') == '*' else set(seg.get('keys', []))
            return ks
        return set(a)
    bad_tail = sorted({k for k, a in arrows.items() for f, r in a.items() if r and r.get('ok') is False})
    if bad_tail:
        must('G9', 'tails', 'tail not resolvable (no head / degenerate shaft) for: %s' % ', '.join(bad_tail))
    for n in sorted(grids):
        if n not in assign:
            must('G9', 'no_assignment:' + n, '%s has no grid->arrow assignment in the spec: its hub is unchecked' % n)
            if gate and ('no_assignment:' + n) not in waive:
                continue
        bad = []; wu = (0.0, None, None); wp = 0.0; nf = 0; seen_keys = set(); want_keys = set()
        for f in fr:
            r = grids[n].get(f)
            if not gsel(r):
                continue
            ks = assigned_keys(n, f)
            if ks is None:            # scout / waived: old all-tails behaviour
                ks = set(arrows)
            want_keys |= ks
            tails = [(k, arrows[k][f]['tail']) for k in sorted(ks) if k in arrows and arrows[k].get(f)]
            seen_keys |= {k for k, _ in tails}
            if not tails:
                continue
            nf += 1
            o = np.asarray(r['origin'], float)
            fu = 0.0; fp = 0.0
            for k, t in tails:
                d = float(np.linalg.norm(np.asarray(t, float) - o))
                pa, pb = project(cams[f], o), project(cams[f], t)
                p = float(np.linalg.norm(pa[0] - pb[0])) if pa and pb else (0.0 if d <= L['hub_u'] else float('inf'))
                fu, fp = max(fu, d), max(fp, p)
                if d > wu[0]: wu = (d, f, k)
            wp = max(wp, fp)
            if fu > L['hub_u'] or fp > L['hub_px']:
                bad.append(f)
        # GATE-fix2 (REV-GATE P22): an assigned arrow that never appears while its grid is on (faint /
        # hidden in the reader, or a wrong key in the spec) is unchecked - FAIL, never exempt.
        never = sorted(want_keys - seen_keys)
        if never:
            must('G9', 'never_arrow:%s:%s' % (n, ','.join(never)),
                 '%s: assigned arrow(s) %s never present while the grid is on (faint/hidden or wrong key)'
                 % (n, ', '.join(never)))
        if not nf:
            must('G9', 'nohub:' + n, '%s never on together with its assigned arrows' % n); continue
        chk('G9', not bad, '%s vs its assigned shaft tails on %d shared frames: worst %.4f u (%s at f%s), %.1f px%s' % (
            n, nf, wu[0], wu[2], wu[1], wp, ('; off-hub frames %s' % _ranges(bad)) if bad else ''),
            grid=n, worst_u=round(wu[0], 5), worst_px=round(wp, 1), bad=_ranges(bad))
    # ---- G10 grid life inside the subject windows: absolute floor, dimming = FAIL in gate mode
    wins = spec.get('windows', [])
    sampled = (fr[0], fr[-1]) if fr else (0, -1)
    for w in wins:
        # GATE-fix2 (REV-GATE P4): a subject window reaching past the sampled frames is unchecked there.
        if gate and (w['a'] < sampled[0] or w['b'] > sampled[1]):
            chk('G10', False, 'window f%d-%d extends beyond the sampled frames f%d-%d: the gate cannot '
                'pass frames it never sampled' % (w['a'], w['b'], sampled[0], sampled[1]),
                window=[w['a'], w['b']], sampled=list(sampled))
            continue
        if gate and ('alpha_min' not in w or 'scale_min' not in w):
            # REV-GATE P3/P6: the spec must state each window's intended level; an unstated floor is the
            # old absolute 0.2 / scale 0 that let a dim or dot-sized grid pass.
            chk('G10', False, 'window f%d-%d states no %s: alpha_min (near the intended level) and '
                'scale_min are mandatory in every gate window' % (w['a'], w['b'],
                'alpha_min' if 'alpha_min' not in w else 'scale_min'), window=[w['a'], w['b']])
            continue
        fs = [f for f in fr if w['a'] <= f <= w['b']]
        if not fs:
            must('G10', 'win:%d-%d' % (w['a'], w['b']), 'window f%d-%d has no sampled frames' % (w['a'], w['b'])); continue
        floor = max(L['alpha_on'], w.get('alpha_min', L['alpha_floor'] if gate else L['alpha_on']))
        smin = w.get('scale_min', L['scale_min'] if gate else 0)
        # GATE-fix2 (REV-GATE P2c): PER GRID - every grid listed in the window must itself be on above
        # floor/scale_min on every frame; no max over grids masking a missing one. mode:'any' in the
        # spec is the only way to say one-of-them suffices, and it must be written in the spec.
        per = {}
        for n in w['grids']:
            al = {}
            for f in fs:
                r = grids.get(n, {}).get(f)
                al[f] = r['alpha'] if (gvis(r) and r.get('scale', 1.0) >= smin) else 0.0
            per[n] = al
        if w.get('mode') == 'any':
            per = {'/'.join(w['grids']) + ' (any)': {f: max(per[n][f] for n in w['grids']) for f in fs}}
        for n, al in per.items():
            gone = [f for f in fs if al[f] < floor]
            peak = max(al.values()) if al else 0.0
            dim = [f for f in fs if f not in gone and al[f] < L['dim_frac'] * peak]
            chk('G10', not gone, 'window f%d-%d grid %s (%s): below floor %.2f / scale_min %g on %d of %d '
                'frames (sampled f%d-%d)%s' % (w['a'], w['b'], n, w.get('why', ''), floor, smin,
                len(gone), len(fs), sampled[0], sampled[1], (': ' + _ranges(gone)) if gone else ''),
                window=[w['a'], w['b']], grid=n, gone=_ranges(gone))
            if dim:
                msg = 'window f%d-%d grid %s: alpha below %.0f%% of its peak %.3f on %s (min %.3f)' % (
                    w['a'], w['b'], n, 100 * L['dim_frac'], peak, _ranges(dim), min(al[f] for f in dim))
                chk('G10', False, 'dimming while subject: ' + msg) if gate else flag('G10', msg)
    nog = [f for f in fr if any(a.get(f) for a in arrows.values()) and not any(gvis(g.get(f)) for g in grids.values())
           and not any(w['a'] <= f <= w['b'] for w in wins)]
    if not wins:
        must('G10', 'no_windows', 'no subject window in the spec%s' % (
            '; arrows on with no grid at %s' % _ranges(nog) if nog else ''))
    elif nog:
        flag('G10', 'arrows on with no grid outside every window at %s (confirm they are not the subject there)' % _ranges(nog))
    # ---- G11 clearance: own PIN exemption only; overlap vs clearance; settled vs moving; clipped to frame
    def norm(d):
        return {n: dict(owner=v.get('owner'), kind=v.get('kind', 'point'), r={int(f): r for f, r in v['r'].items()},
                        poly={int(f): p for f, p in v.get('poly', {}).items()},
                        partial={int(f) for f in v.get('partial', [])}) for n, v in d.items()}
    pts = norm(fd.get('points', {})); cov = norm(fd.get('covers', {}))
    def speed(c, f):
        a, b = c['r'].get(f - 1) or c['r'].get(f), c['r'].get(f + 1) or c['r'].get(f)
        if not a or not b:
            return 0.0
        return max(abs(b[i] - a[i]) for i in range(4)) / (2 if (c['r'].get(f - 1) and c['r'].get(f + 1)) else 1)
    pairs = {}
    # GATE-fix2 (REV-GATE P12/P19): a cover/point with no rect on ANY sampled frame (off-screen,
    # behind camera, or hidden by the reader) and partial (truncated) rects are unchecked geometry:
    # FAIL in gate mode unless the spec carries a written waiver per object.
    for dname, d in (('cover', cov), ('point', pts)):
        for n in sorted(d):
            if not any(r for r in d[n]['r'].values()):
                must('G11', 'norect:' + n, '%s %s has no rect on any sampled frame: its clearance is unchecked' % (dname, n))
            if d[n]['partial']:
                must('G11', 'partial:' + n, '%s %s has partial rects (parts behind the camera) at %s: '
                     'the rect may be truncated' % (dname, n, _ranges(sorted(d[n]['partial']))[:120]))
    for cn, c in cov.items():
        for f, rc0 in c['r'].items():
            rc = clip_rect(rc0, res) if rc0 else None
            if not rc:
                continue
            mv = speed(c, f) > L['moving_px']
            for pn, p in pts.items():
                if c.get('owner') and c.get('owner') == p.get('owner') and p['kind'] == 'pin':
                    continue                                   # a model rests on its own pin; its own HEAD is still checked
                rp0 = p['r'].get(f)
                rp = clip_rect(rp0, res) if rp0 else None
                if not rp:
                    continue
                poly = p['poly'].get(f)
                g = poly_rect_gap(poly, rc) if (poly and gate) else rect_gap(rc, rp)
                if g < L['clear_px']:
                    pairs.setdefault((cn, pn), []).append((int(f), g, mv))
    if not cov or not pts:
        must('G11', 'g11_empty', 'nothing to check (covers %d, points %d)' % (len(cov), len(pts)))
    else:
        for (cn, pn), lst in pairs.items():
            lst.sort()
            ov_s = [f for f, g, m in lst if g < 0 and not m]; ov_m = [f for f, g, m in lst if g < 0 and m]
            cl_s = [f for f, g, m in lst if g >= 0 and not m]; cl_m = [f for f, g, m in lst if g >= 0 and m]
            g, f = min((g, f) for f, g, _ in lst)
            out['rows'].append(dict(code='G11', cover=cn, point=pn, worst_px=round(g, 1), worst_f=f,
                                    overlap_settled=_ranges(ov_s), overlap_moving=_ranges(ov_m),
                                    clearance_settled=_ranges(cl_s), clearance_moving=_ranges(cl_m),
                                    frames=_ranges([x for x, _, _ in lst]),
                                    fails=bool(ov_s or ov_m or cl_s) if gate else True))
        out['rows'].sort(key=lambda r: r['worst_px'])
        failing = [r for r in out['rows'] if r['fails']]
        for r in out['rows']:
            if not r['fails']:
                flag('G11', '%s vs %s: clearance under %.0f px only while the cover moves (%s)' % (r['cover'], r['point'], L['clear_px'], r['clearance_moving']))
        def desc(r):
            bits = [('overlap settled ' + r['overlap_settled']) if r['overlap_settled'] else '',
                    ('overlap moving ' + r['overlap_moving']) if r['overlap_moving'] else '',
                    ('clearance settled ' + r['clearance_settled']) if r['clearance_settled'] else '']
            return '%s vs %s %.1f px at f%d (%s)' % (r['cover'], r['point'], r['worst_px'], r['worst_f'], '; '.join(b for b in bits if b))
        top = '; '.join(desc(r) for r in failing[:8])
        chk('G11', not failing, 'cards/models/labels vs tips/pins/balls, %d covers x %d points: %d failing pairs%s' % (
            len(cov), len(pts), len(failing), (': ' + top + (' ...' if len(failing) > 8 else '')) if failing else ''))
    out['result'] = 'FAIL' if fail else 'PASS'
    out['failed'] = sorted(set(fail))
    print('OVERALL G0+G8-G11%s' % ('' if gate else ' [SCOUT, not a gate]'), out['result'], ('failed: ' + ', '.join(out['failed'])) if fail else '')
    return out

def keyed_flag(fc, path, static, f):
    """GATE-READER-HIDE: value of a boolean visibility property (hide_render / hide_viewport) at frame f.
    A keyed property is read from its F-curve, never the static flag (that is only the value at the frame the
    .blend was saved). Blender's animsys writes a float curve to a bool as value >= 0.5 (ANIMSYS_FLOAT_AS_BOOL).
    fc = {(data_path, index): fcurve-like with .evaluate(f)}; no curve -> the static flag."""
    c = fc.get((path, 0)) if fc else None
    if c is None:
        return bool(static)
    return c.evaluate(f) >= 0.5

# GATE-EVAL: ONE shared evaluated-scene reader for the gate and the render routes (kit/eval_state.py,
# method cited there: Blender API Depsgraph "Evaluated ID example" + Scene.frame_set). Imported, never duplicated.
_KIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
from eval_state import EvalReader

def frame_dump(spec_name, frames=None, step=1, mode='auto'):
    """Blender side, read-only: sample the spec's grids, arrows and cover/point rects (projected through the
    scene camera with this module's own projection) every `step` frames. Never writes the .blend."""
    import bpy, mathutils, re
    spec = FRAME_SPECS[spec_name]
    sc = bpy.context.scene; cam = sc.camera
    pct = sc.render.resolution_percentage / 100
    res = [sc.render.resolution_x * pct, sc.render.resolution_y * pct]
    f0, f1 = frames or (sc.frame_start, sc.frame_end)
    fr = sorted(set(range(f0, f1 + 1, max(1, step))) | {f1} | {f for w in spec['windows'] for f in (w['a'], w['b']) if f0 <= f <= f1})
    obs = bpy.data.objects
    # --- resolve spec objects
    grids = {}; missing = []
    for g in spec['grids']:
        if g['kind'] == 'lines':
            px, py = obs.get('%s | line Px' % g['name']), obs.get('%s | line Py' % g['name'])
            if px and py:
                grids[g['name']] = dict(kind='lines', px=px, py=py, segs=[c for c in px.children_recursive if c.type != 'EMPTY'])
            else:
                missing.append(g['name'])
        else:
            o = obs.get(g['name'])
            if o:
                ap = re.compile(g['alpha_pat']) if g.get('alpha_pat') else None   # the line objects that carry the fade
                grids[g['name']] = dict(kind='named', o=o, segs=[c for c in o.children_recursive if c.type != 'EMPTY'
                                                                 and (ap is None or ap.match(c.name))])
            else:
                missing.append(g['name'])
    rs = re.compile(spec['shaft'])
    arrows = {}; dup = []
    for o in sc.objects:
        m = rs.match(o.name)
        if m and o.type == 'MESH':
            k = m.group('k').strip()
            if k in arrows:
                dup.append(k); continue
            arrows[k] = dict(shaft=o, head=obs.get(spec['head'].format(k=m.group('k'))))
    if not arrows:
        missing.append('arrows matching %s' % spec['shaft'])
    def items(lst):
        out = {}
        for it in lst:
            r = re.compile(it['pat']); n0 = len(out)
            for o in sc.objects:
                m = r.match(o.name)
                if not m or (o.parent and r.match(o.parent.name)):
                    continue
                parts = [x for x in [o] + list(o.children_recursive) if x.type in {'MESH', 'CURVE', 'FONT', 'SURFACE', 'META'}
                         and (x is o or not THIN_PARTS.search(x.name))]
                if parts:
                    out[o.name] = dict(owner=it.get('owner') or (m.groupdict().get('k')), parts=parts, kind=it.get('kind', 'cover'))
            if len(out) == n0 and it.get('required', True):
                missing.append('objects matching %s' % it['pat'])
        return out
    covers, points = items(spec['covers']), items(spec['points'])
    print('INFO frame_dump %s: grids %s, arrows %d, covers %d, points %d, frames %d (step %d)' % (
        spec_name, sorted(grids), len(arrows), len(covers), len(points), len(fr), step))
    # --- evaluation: fcurves (fast, read-only) unless constraints/drivers/NLA need frame_set
    def fcurves(o):
        ad = o.animation_data
        if not ad:
            return {}
        if ad.drivers or (ad.nla_tracks and any(t.strips for t in ad.nla_tracks)):
            return None
        return {(c.data_path, c.array_index): c for c in ad.action.fcurves} if ad.action else {}
    def needs_fs(o):
        while o:
            if o.constraints or o.parent_type != 'OBJECT' or fcurves(o) is None or any(o.delta_location) \
                    or any(o.delta_scale[i] != 1 for i in range(3)):
                return True
            o = o.parent
        return False
    allobs = [cam] + [x for g in grids.values() for x in ([g.get('px'), g.get('py'), g.get('o')] + g['segs']) if x] + \
             [x for a in arrows.values() for x in (a['shaft'], a['head']) if x] + \
             [x for d in (covers, points) for it in d.values() for x in it['parts']]
    # GATE-EVAL: evaluated depsgraph always, unless the caller explicitly asks for the scout-only 'fcurve' reader
    # (stored keys; used by --scout quick looks, never by a gate run).
    use_fs = mode != 'fcurve'
    R = EvalReader(sc) if use_fs else None
    if not use_fs and any(needs_fs(o) for o in allobs):
        print('WARN fcurve reader on a scene with constraints/drivers/NLA/delta: scout only, values not evaluated')
    print('INFO eval mode', 'depsgraph' if use_fs else 'fcurve')
    fcache = {}
    def basis(o, f):
        fc = fcache.setdefault(o.name, fcurves(o) or {})
        def val(path, n, cur):
            return [fc[(path, i)].evaluate(f) if (path, i) in fc else cur[i] for i in range(n)]
        loc = val('location', 3, o.location); scl = val('scale', 3, o.scale)
        if o.rotation_mode == 'QUATERNION':
            R = mathutils.Quaternion(val('rotation_quaternion', 4, o.rotation_quaternion)).normalized().to_matrix()
        elif o.rotation_mode == 'AXIS_ANGLE':
            a = val('rotation_axis_angle', 4, o.rotation_axis_angle); R = mathutils.Matrix.Rotation(a[0], 3, mathutils.Vector(a[1:]))
        else:
            R = mathutils.Euler(val('rotation_euler', 3, o.rotation_euler), o.rotation_mode).to_matrix()
        return mathutils.Matrix.LocRotScale(mathutils.Vector(loc), R, mathutils.Vector(scl))
    wcache = {}
    def world(o, f):
        if use_fs:
            return R.matrix(o)
        k = o.name
        if k not in wcache:
            M = basis(o, f)
            if o.parent:
                M = world(o.parent, f) @ o.matrix_parent_inverse @ M
            wcache[k] = M
        return wcache[k]
    def alpha(o, f):
        if use_fs:
            return R.alpha(o)
        fc = fcache.setdefault(o.name, fcurves(o) or {})
        if ('color', 3) in fc:
            return fc[('color', 3)].evaluate(f)
        return o.color[3]
    def hidden(o, f):
        # GATE-READER-HIDE: keyed hide_render evaluated per frame (dissolving card parts were read by their
        # saved static flag, so U2 yacht/galleon cards had no rect on any frame while on screen). In frameset
        # mode frame_set has already written the animated value into o.hide_render. hide_viewport is also
        # evaluated per frame but only recorded (D['viewport_only']): it does not remove an object from an
        # F12/-b render, so gating on it would drop visible geometry from the checks.
        if use_fs:
            hr = R.hidden(o)
            if not hr and R.hidden_viewport(o):
                vp_only.add(o.name)
            return hr
        fc = fcache.setdefault(o.name, fcurves(o) or {})
        hr = keyed_flag(fc, 'hide_render', o.hide_render, f)
        if not hr and keyed_flag(fc, 'hide_viewport', o.hide_viewport, f):
            vp_only.add(o.name)
        return hr
    vp_only = set()
    def on(o, f):
        # GATE-fix2 (REV-GATE P22): any alpha > 0 is visible geometry and is recorded (a faint arrow's
        # tail / faint cover's rect is checked); only alpha 0, hide_render (per frame) or zero scale is absent.
        M = world(o, f)
        return (not hidden(o, f)) and min(M.to_scale()) > 1e-6 and alpha(o, f) > 0.0
    lensfc = cam.data.animation_data.action.fcurves.find('lens') if cam.data.animation_data and cam.data.animation_data.action else None
    lens = {} if lensfc else cam.data.lens
    D = dict(source=bpy.data.filepath, unit=spec_name, step=step, res=res, lens=lens, sensor=cam.data.sensor_width,
             camera={}, grids={n: {} for n in grids}, arrows={k: {} for k in arrows},
             covers={n: dict(owner=c['owner'], kind=c['kind'], r={}, partial=[]) for n, c in covers.items()},
             points={n: dict(owner=p['owner'], kind=p['kind'], r={}, poly={}, partial=[]) for n, p in points.items()},
             spec=dict(windows=spec['windows'],
                       grids=[dict(name=g['name'], arrows=g.get('arrows')) for g in spec['grids']],
                       waivers=spec.get('waivers', {})),
             missing=missing, dup_arrows=sorted(set(dup)), frames_range=[f0, f1], eval_mode='depsgraph' if use_fs else 'fcurve')
    verts = {}
    for i, f in enumerate(fr):
        wcache.clear()
        if use_fs:
            R.set(f)
        Mc = world(cam, f).normalized()
        D['camera'][f] = [list(r) for r in Mc]
        if use_fs and (lensfc or (cam.data.animation_data and cam.data.animation_data.drivers)):
            lens[str(f)] = R.lens(cam)                   # evaluated lens (keys, drivers)
        elif lensfc:
            lens[str(f)] = lensfc.evaluate(f)
        cf = cam_frame(np.array([list(r) for r in Mc]), res, lens[str(f)] if lensfc else lens, cam.data.sensor_width)
        for n, g in grids.items():
            src = g['px'] if g['kind'] == 'lines' else g['o']
            M = world(src, f); s = M.to_scale()
            if min(abs(s.x), abs(s.y), abs(s.z)) <= 1e-7 or abs(s.x) <= (1e-7 if g['kind'] == 'lines' else GRID_OFF_SCALE):
                D['grids'][n][f] = None; continue
            GR = M.to_3x3().normalized()   # U34-SESSIONS: was R, shadowed the EvalReader
            if g['kind'] == 'lines':
                ax, az, ay = GR.col[0], GR.col[2], world(g['py'], f).to_3x3().normalized().col[0]
            else:
                ax, ay, az = GR.col[0], GR.col[1], GR.col[2]
            al = [alpha(c, f) for c in g['segs'] if min(world(c, f).to_scale()) > 1e-7 and not hidden(c, f)]
            # GATE-harden: segment MEDIAN, not max (one stray bright segment is not 'grid on'); max kept for reports
            D['grids'][n][f] = dict(origin=list(M.translation), ax=list(ax), ay=list(ay), az=list(az),
                                    alpha=float(np.median(al)) if al else alpha(src, f), alpha_max=max(al) if al else alpha(src, f),
                                    scale=float(abs(s.x)))
        for k, a in arrows.items():
            sh = a['shaft']
            if not on(sh, f):
                D['arrows'][k][f] = None; continue
            M = world(sh, f)
            # GATE-harden: tail from the shaft's own vertices, robust to naming/bends: the end cap farthest from the
            # tip (mean of the vertices within a hair of the max distance = cap centre for a round cap). No head =
            # no tip = tail unresolvable -> ok False (G9 FAIL), never a guessed end.
            if not a['head']:
                D['arrows'][k][f] = dict(tail=list(M.translation), tip=list(M.translation), ok=False); continue
            tip = world(a['head'], f).translation
            ev_vs = R.mesh_verts(sh) if use_fs else None   # GATE-EVAL: modifiers/shape keys change the cap position
            vs = ev_vs or verts.setdefault(sh.name, [mathutils.Vector(v.co) for v in sh.data.vertices] or [mathutils.Vector(c) for c in sh.bound_box])
            W = [M @ v for v in vs]
            ds = [(w - tip).length for w in W]; dm = max(ds)
            cap = [w for w, d in zip(W, ds) if d >= dm - max(1e-7, 1e-5 * dm)]
            tail = sum(cap, mathutils.Vector()) / len(cap)
            D['arrows'][k][f] = dict(tail=list(tail), tip=list(tip), ok=bool(dm > 1e-6))
        for dst, src in ((D['covers'], covers), (D['points'], points)):
            for n, it in src.items():
                xs, ys, drop, poly = [], [], False, []
                for p in it['parts']:
                    if not on(p, f):
                        continue
                    M = world(p, f)
                    for c in (R.bbox(p) if use_fs else p.bound_box):
                        pr = project(cf, list(M @ mathutils.Vector(c)))
                        if pr:
                            xs.append(pr[0][0]); ys.append(pr[0][1])
                        else:
                            drop = True
                    if it['kind'] == 'head' and p.type == 'MESH' and len(p.data.vertices) <= 4096:
                        hv = (R.mesh_verts(p) if use_fs else None) or [v.co for v in p.data.vertices]
                        for co in hv:                      # silhouette vertices for the tight cone/ball shape
                            pr = project(cf, list(M @ co))
                            if pr:
                                poly.append([float(pr[0][0]), float(pr[0][1])])
                if drop:
                    dst[n]['partial'].append(f)
                if xs:
                    r = [min(xs), min(ys), max(xs), max(ys)]
                    if r[2] >= 0 and r[0] <= res[0] and r[3] >= 0 and r[1] <= res[1]:
                        dst[n]['r'][f] = r
                        if poly:
                            dst[n]['poly'][f] = _hull(poly)
                        continue
                dst[n]['r'][f] = None
        if i % 100 == 0:
            print('INFO frame_dump f%d (%d/%d)' % (f, i + 1, len(fr)))
    D['viewport_only'] = sorted(vp_only)
    D['not_evaluated'] = sorted(R.not_evaluated) if use_fs else []   # GATE-EVAL: read from original (not in depsgraph)   # GATE-READER-HIDE: hidden in viewport only, still rendered (informational)
    return D

def dumps_match(fd, dump):
    """GATE-fix2 (REV-GATE P17): the frame dump (G8-G11) and the world dump (G1-G7/W) must be the same
    scene over the same frames, or the gate is two half-audits of different things. Returns [errors]."""
    errs = []
    fs_, ds_ = fd.get('source'), dump.get('source')
    if not fs_ or not ds_:
        errs.append('dump source missing (frame dump %r, world dump %r): cannot prove same scene' % (fs_, ds_))
    elif os.path.normpath(str(fs_)) != os.path.normpath(str(ds_)):
        errs.append('frame dump source %s != world dump source %s' % (fs_, ds_))
    fc = sorted(int(f) for f in fd.get('camera', {}))
    dc = sorted(int(f) for f in dump.get('camera', {}))
    if not fc:
        errs.append('frame dump has no camera frames')
    if not dc:
        errs.append('world dump has no camera frames (empty analyse)')
    if fc and dc and (dc[0] > fc[0] or dc[-1] < fc[-1]):
        errs.append('world dump frames f%d-%d do not cover frame dump frames f%d-%d'
                    % (dc[0], dc[-1], fc[0], fc[-1]))
    rng = fd.get('frames_range')
    if rng and dc and (dc[0] > rng[0] or dc[-1] < rng[1]):
        errs.append('world dump frames f%d-%d do not cover the frame range f%d-%d' % (dc[0], dc[-1], rng[0], rng[1]))
    return errs

# ------------------------------------------------------------------ CLI
def preset_refs(name):
    if name in ('u5', 'u6'):
        sys.path.insert(0, HERE)
        import camera_lookback as cl
        refs = {'O': cl.O.tolist()}
        free = [] if name == 'u5' else [(2220, 2346)]   # U5 event B now sits at O (J64), no exemption; U6 #17 house fit checked against its own origin
        return refs, free
    return {}, []

def parse(argv):
    a = dict(frames=None, out=None, preset=None, refs={}, free=[], distant=['Common grid'], world_step=3,
             eval='depsgraph', dump=None, from_dump=None, join=None, frame_spec=None, frame_step=None, frame_out=None,
             from_frame_dump=None, scout=False, waivers={})
    i = 0
    while i < len(argv):
        k = argv[i]; v = argv[i + 1] if i + 1 < len(argv) else None
        if k == '--frames': a['frames'] = tuple(int(x) for x in v.split('-'))
        elif k == '--out': a['out'] = v
        elif k == '--preset': a['preset'] = v
        elif k == '--ref': n, p = v.split('='); a['refs'][n] = [float(x) for x in p.split(',')]
        elif k == '--free': a['free'].append(tuple(int(x) for x in v.split('-')))
        elif k == '--distant-prefix': a['distant'] = [v]
        elif k == '--world-step': a['world_step'] = int(v)
        elif k == '--eval': a['eval'] = v
        elif k == '--dump': a['dump'] = v
        elif k == '--from-dump': a['from_dump'] = v
        elif k == '--join-with': a['join'] = v
        elif k == '--frame-spec': a['frame_spec'] = v
        elif k == '--frame-step': a['frame_step'] = int(v)
        elif k == '--frame-out': a['frame_out'] = v
        elif k == '--from-frame-dump': a['from_frame_dump'] = v
        elif k == '--waiver':                              # standalone analyse only: 'not_evaluated:<name>=<written reason>'
            wk, _, wr = v.partition('='); a['waivers'][wk] = wr
        elif k == '--scout': a['scout'] = True; i += 1; continue
        else: raise SystemExit('unknown option %s' % k)
        i += 2
    return a

def main(argv):
    a = parse(argv)
    if a['frame_spec'] or a['from_frame_dump']:
        # GATE-harden (Dec 24, 2026): the render gate = G0 + G8-G11 at frame step 1 AND the old G1-G7/W on the same
        # scene. A G8-G11 result alone is never 'the audit'. --scout = quick look (step 4, unsigned, no G1-G7): not a gate.
        gate = not a['scout']
        step = a['frame_step'] or (4 if a['scout'] else 1)
        if a['from_frame_dump']:
            fd = json.load(open(a['from_frame_dump']))
        else:
            # GATE-EVAL: a gate run always reads the evaluated depsgraph; the stored-key reader is scout-only.
            if gate and a['eval'] == 'fcurve':
                raise SystemExit('FAIL G0: --eval fcurve reads stored keys only (no constraints/drivers/modifiers); a gate run must use the evaluated depsgraph')
            fd = frame_dump(a['frame_spec'], a['frames'], step, 'fcurve' if a['eval'] == 'fcurve' else 'depsgraph')
            if a['frame_out']:
                json.dump(fd, open(a['frame_out'], 'w'))
        out = frame_rules(fd, gate=gate)
        out['options'] = dict(unit=fd.get('unit'), source=fd.get('source'), step=fd.get('step'), eval=fd.get('eval_mode'), gate=gate)
        if gate:
            print('\n===== G1-G7/W (always run with the gate)')
            old = None
            if a['from_dump']:
                dump = json.load(open(a['from_dump']))
            elif not a['from_frame_dump']:
                dump = blender_dump(a['frames'], a['world_step'] if a['world_step'] != 3 else 1, 'depsgraph')
                if a['dump']:
                    json.dump(dump, open(a['dump'], 'w'))
            else:
                dump = None
            if dump is None:
                print('FAIL G1-7 not run: a --from-frame-dump gate run needs the matching --from-dump (G1-G7/W world dump)')
                out['old'] = dict(result='FAIL', failed=['G1-7 not run'])
            elif dumps_match(fd, dump):
                for e in dumps_match(fd, dump):
                    print('FAIL G0 dump mismatch: ' + e)
                out['old'] = dict(result='FAIL', failed=['G0 dump mismatch'])
            else:
                spn = a['preset'] or (fd.get('unit') if fd.get('unit') in ('u5', 'u6') else None)
                refs, free = preset_refs(spn) if spn else ({}, [])
                refs.update(a['refs']); free += a['free']
                old = analyse(dump, a['frames'], refs, free, tuple(a['distant']), json.load(open(a['join'])) if a['join'] else None,
                              waivers=fd.get('spec', {}).get('waivers', {}))
                out['old'] = dict(result=old['result'], failed=old['failed'])
            if out['old']['result'] != 'PASS':
                out['failed'] = sorted(set(out['failed']) | set(out['old']['failed']))
                out['result'] = 'FAIL'
            print('GATE RESULT', out['result'], ('failed: ' + ', '.join(out['failed'])) if out['failed'] else '')
        if a['out']:
            json.dump(out, open(a['out'], 'w'), indent=1, default=float)
        return 0 if out['result'] == 'PASS' else 1
    refs, free = preset_refs(a['preset']) if a['preset'] else ({}, [])
    refs.update(a['refs']); free += a['free']
    gate = not a['scout']
    if a['from_dump']:
        dump = json.load(open(a['from_dump']))   # GATE-EVAL-HOLES: analyse() checks its provenance (G0)
    else:
        if gate and a['eval'] == 'fcurve':
            raise SystemExit('FAIL G0: --eval fcurve reads stored keys only (no constraints/drivers/modifiers); a gate run must use the evaluated depsgraph')
        dump = blender_dump(a['frames'], a['world_step'], 'fcurve' if a['eval'] == 'fcurve' else 'depsgraph')
        if a['dump']:
            json.dump(dump, open(a['dump'], 'w'))
    join = json.load(open(a['join'])) if a['join'] else None
    out = analyse(dump, a['frames'], refs, free, tuple(a['distant']), join,
                  waivers=a['waivers'], gate=gate)
    out['options'] = dict(preset=a['preset'], refs=refs, free=free, eval=dump.get('eval_mode', 'dump'),
                          source=dump.get('source'), gate=gate, waivers=a['waivers'])
    if a['out']:
        json.dump(out, open(a['out'], 'w'), indent=1, default=float)
    return 0 if out['result'] == 'PASS' else 1

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    sys.exit(main(argv))
