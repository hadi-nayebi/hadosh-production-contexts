"""U6-GEN-C1: every-frame compare of Unit 6 GEN dump vs v5g reference dump.

Usage: python3 unit6-build/compare_u6.py DUMPDIR --gen gen --ref unit6-build/dump/v5g --out PROOF.json
Exit 0 = PASS, 1 = FAIL (proof JSON written either way), 2 = input refused by name.

GEN frames are retimed (map_B): GEN frame g is judged against v5g frame GEN2SRC[g]
(inserts hold the picture, cut frames are dropped), read from work/u6-gen-inputs/retime.json.
Objects are judged against that retime-mapped reference. The CAMERA is not: MF9 moved
it off the mean-arrow axis, so the GEN camera is judged against the intended path
declared in spec/camera.json rig.mf9 (the reference move profile rigidly orbited
about the mean tip, the same intended path unit6-build/check_cam_rig_u6.py proves the
rig against), never against the v5g reference camera. A GEN camera still on the
reference path FAILS (MF9 not applied); so does one off the mf9 path, a NaN camera,
a camera outside the mf9 scope (GEN 1-2323 since U6-CAM-RIG-C34), and a camera
whose intended difference is not declared in spec/intended-differences.json.
Drawn = render presence AND world scale > 1e-3. Every drawn rendered key on BOTH sides
must carry a finite matrix+colour (NaN fails closed by name) whatever declaration covers it.
Declared differences are data in unit6-build/spec/intended-differences.json:
  removed_v6/must_not_draw_gen  ref may draw it, GEN must not (FAIL if GEN draws)
  gen_only                      GEN must draw it on every judged frame in span,
                                ref does not (FAIL by name if absent from GEN,
                                undrawn in span, colour alpha <= 0 in span
                                (present+scale at alpha 0 is invisible;
                                REV-U6-AXIS-DASH-3), drawn outside span, or
                                ref draws it): a presence requirement, not
                                only a permission (REV-U6-AXIS-DASH-2)
  intended scale+color.alpha    presence+translation judged, scale/alpha exempt in span
  intended rotation             presence/translation/scale/colour judged vs ref
                                in span, rotation judged vs the camera: GEN +Z
                                (text normal) points at the GEN camera and the
                                label is not rolled against the camera axes
                                (KIT-TEXT-FACING Damped Track TRACK_Z; reference
                                labels are screen-parallel, never the judge)
  Grid intended                 ref grid keys exempt, GEN grid keys judged finite + at hub
                                (incl. kit 'Origin grid | Grid • ...' keys, declared
                                gen_only over their alpha>0 window so an absent grid
                                FAILs by name)
  intended kit-geometry         kit-built arrow (Head|*/Shaft|*, Mean edge) vs its
                                reference object (ref_object, renamed House/Mean/Step
                                included): GEN axis_gen column vs ref axis_ref column
                                direction, GEN origin = ref origin + ref axis unit *
                                origin_along (shaft 0 = hub, head -8.5*shaft_d), colour
                                (alpha exempt only where declared: MF3 house, MF6 edge
                                fade); GEN must be drawn alpha>0 in span, must not be
                                visible outside span, ref alpha>0.01 in span. Absent /
                                undrawn / alpha-0 FAIL by name (U6-COMPARE-DECLARATIONS).
                                MAGNITUDE judged too (U6-COMPARE-DECLARATIONS-2, reviewer
                                plant: halved canoe shaft/head axis passed): GEN/ref
                                axis-norm ratio must equal declared norm_ratio within
                                norm_ratio_tol (relative) on norm_ratio_span_gen
                                (default span_gen; settled sub-span where the reference
                                norm itself grows/shrinks, e.g. Step entrance)
  intended presence-scale       Pin|*/Nucleus|*: GEN scale ~1 (mesh radius) vs ref
                                scale = radius, so presence is pres, not scale>1e-3;
                                translation, colour, normalised Gram, uniform
                                scale and GEN/ref mean-column-norm ratio vs declared
                                norm_ratio/norm_ratio_tol judged (Pin x3 plant FAILs);
                                absent/undrawn/alpha-0 FAIL by name
  intended bounded-residual     one archive residual, bounded per object/channel/span/max
                                (U6-COMPARE-DECLARATIONS-2; never a blanket tolerance
                                raise): residual_kind colour|matrix|kit-geometry-colour|
                                presence-scale-colour with max_err (error above the base
                                tolerance passes only inside span_gen and at/below
                                max_err), or residual_kind presence with direction
                                ref-only, max_frames and max_ref_alpha (ref drawn, GEN
                                not, only inside span, at most max_frames, ref alpha
                                at/below max_ref_alpha on those frames). Anything
                                outside the bound FAILs by name as before
  channel vocabulary            every entry's channel must be in CHANNELS (exact match);
                                an unknown spelling refuses by name at validation
  intended duplicate-of         '#2' instance-duplicate key judged by exact identity
                                to its base on BOTH sides; the base is judged normally,
                                so a base fault is never declared away
  Camera matrix intended        GEN camera judged vs rig.mf9 intended path (above)
Anything drawn in ref, absent/undrawn in GEN, and undeclared FAILS by name (this is how
the pending fleet tip arrows, owner U5-ARROW-3D, show up: a named picture gap, not a pass).
Anything drawn in GEN that ref does not draw and is undeclared FAILS by name.
"""
import argparse, hashlib, json, math, os, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S  # noqa: E402
TOL = 2e-5
COL_TOL = 1e-4
CAM_TOL = 1e-4   # Blender-domain rig vs mf9 intended, selftest-measured over GEN 1-2323
RENDERED = ('MESH', 'FONT', 'CURVE', 'LIGHT')
CHANNELS = ('presence', 'presence/orientation', 'presence+color.alpha',
            'scale', 'scale+color.alpha', 'timing', 'matrix', 'rotation',
            'kit-geometry', 'presence-scale', 'duplicate-of',
            'bounded-residual')
RESIDUAL_KINDS = ('colour', 'matrix', 'kit-geometry-colour',
                  'presence-scale-colour', 'presence')


def err(v):
    v = float(v)
    return v if math.isfinite(v) else float('inf')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load_dump(prefix):
    hdr_p = prefix + '.json'
    if not os.path.isfile(hdr_p):
        raise ValueError('missing dump header: ' + hdr_p)
    hdr = json.load(open(hdr_p))
    keys = hdr.get('keys')
    if not isinstance(keys, list) or not keys or len(set(keys)) != len(keys):
        raise ValueError('dump keys missing/empty/duplicate: ' + hdr_p)
    frames = hdr.get('frames')
    if not (isinstance(frames, list) and len(frames) == 2 and all(isinstance(x, int) for x in frames)):
        raise ValueError('dump frames malformed: ' + hdr_p)
    nf = frames[1] - frames[0] + 1
    if hdr.get('n_frames') != nf:
        raise ValueError('dump n_frames disagrees with frames: ' + hdr_p)
    mw = np.fromfile(prefix + '.mw.f32', np.float32)
    col = np.fromfile(prefix + '.col.f32', np.float32)
    pres = np.fromfile(prefix + '.pres.u8', np.uint8)
    n = len(keys)
    if mw.size != nf * n * 12 or col.size != nf * n * 4 or pres.size != nf * n:
        raise ValueError('dump array sizes disagree with header: ' + prefix)
    return hdr, mw.reshape(nf, n, 3, 4).astype(np.float64), \
        col.reshape(nf, n, 4).astype(np.float64), pres.reshape(nf, n)


def gen2src(gen_end):
    p = os.path.join(ROOT, 'work/u6-gen-inputs/retime.json')
    mb = json.load(open(p))['map_B']
    edits = [(i['insert_after'], i['frames']) for i in mb['inserts']] + \
            [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
    removed = set()
    for c in mb['cuts']:
        removed.update(range(c['remove'][0], c['remove'][1] + 1))
    def W(f):
        return f + sum(d for q, d in edits if f > q)
    m = {}
    for f in range(1, mb['v5g'] + 1):
        if f not in removed:
            m[W(f)] = f
    out, last = [], 1
    for g in range(1, gen_end + 1):
        last = m.get(g, last)
        out.append(last)
    return out


def drawn(mw, pres):
    scale = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)  # [F,N] max column norm
    return (pres == 1) & (scale > 1e-3), scale


def _vec3(x, name):
    if not (isinstance(x, (list, tuple)) and len(x) == 3
            and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in x)):
        raise ValueError('camera.json %s is not a finite vec3: %r' % (name, x))
    return np.array(x, float)


def _rot_about(v, u, deg):
    t = math.radians(deg)
    return (v * math.cos(t) + np.cross(u, v) * math.sin(t)
            + u * np.dot(u, v) * (1 - math.cos(t)))


def _rot_rows(v, u, deg):
    t = np.radians(deg)
    c, s = np.cos(t)[:, None], np.sin(t)[:, None]
    return (v * c + np.cross(np.broadcast_to(u, v.shape), v) * s
            + u * (v @ u)[:, None] * (1 - c))


_MF9_CACHE = {}


def mf9_paths(cam):
    try:
        key = hashlib.sha256(json.dumps(cam, sort_keys=True).encode()).hexdigest()
    except Exception:
        key = None
    if key is not None and key in _MF9_CACHE:
        return _MF9_CACHE[key]
    out = _mf9_paths_uncached(cam)
    if key is not None:
        _MF9_CACHE[key] = out
    return out


def _mf9_paths_uncached(cam):
    """(scope, intended, reference) camera matrices [n,3,4] over rig.mf9 scope.

    Intended (U6-CAM-RIG + U6-CAM-RIG-C34, scope GEN 1-2323): orbit the
    reference pos/aim about rig.mf9.pivot_tip by theta(f) = orbit_deg *
    clamp((decay_angle_deg - ang_ref(f)) / decay_angle_deg, 0, 1), ang_ref
    the reference angle at the tip vs the cone direction hub->tip. C1+C2
    (GEN 1-1319) the reference is the move profile on the held-framing
    segment (holds forced, theta = orbit_deg); C3+C4 the reference is
    reference_path location + rig.mf9.reference_aim_keys (aim = pos +
    fwd*0.5, holds forced at the held framing), theta decaying to 0 as
    the swing passes decay_angle_deg off axis. Reference = same profile
    un-orbited. Mirrors check_cam_rig_u6.py intended(); the selftest binds
    it to the Blender-domain rig matrices every frame. Anything
    missing/malformed refuses by name: no mf9, no camera judge."""
    if not isinstance(cam, dict) or not isinstance(cam.get('rig'), dict):
        raise ValueError('camera.json rig missing or not an object')
    rig = cam['rig']
    mf9 = rig.get('mf9')
    if not isinstance(mf9, dict):
        raise ValueError('camera.json rig.mf9 missing or not an object: %r' % (mf9,))
    tip = _vec3(mf9.get('pivot_tip'), 'rig.mf9.pivot_tip')
    hub = _vec3(mf9.get('hub'), 'rig.mf9.hub')
    axis = _vec3(mf9.get('orbit_axis_camera_right'),
                 'rig.mf9.orbit_axis_camera_right')
    if abs(np.linalg.norm(axis) - 1.0) > 1e-6:
        raise ValueError('camera.json rig.mf9.orbit_axis_camera_right not unit: %r'
                         % (mf9.get('orbit_axis_camera_right'),))
    deg = mf9.get('orbit_deg')
    if not (isinstance(deg, (int, float)) and not isinstance(deg, bool)
            and math.isfinite(deg) and deg != 0):
        raise ValueError('camera.json rig.mf9.orbit_deg not a nonzero finite '
                         'number (MF9 not applied in spec): %r' % (deg,))
    decay = mf9.get('decay_angle_deg')
    if not (isinstance(decay, (int, float)) and not isinstance(decay, bool)
            and math.isfinite(decay) and decay > abs(deg)):
        raise ValueError('camera.json rig.mf9.decay_angle_deg malformed: %r'
                         % (decay,))
    scope = mf9.get('scope_gen')
    if not (isinstance(scope, list) and len(scope) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in scope)
            and 1 <= scope[0] < scope[1]):
        raise ValueError('camera.json rig.mf9.scope_gen malformed: %r' % (scope,))
    lo, hi = scope
    moves = rig.get('moves')
    if not (isinstance(moves, list) and moves and all(
            isinstance(m, dict) and m.get('what') in ('hold', 'move')
            and isinstance(m.get('frames'), list) and len(m['frames']) == 2
            and all(isinstance(x, int) and not isinstance(x, bool)
                    for x in m['frames'])
            and lo <= m['frames'][0] <= m['frames'][1] <= hi
            for m in moves)):
        raise ValueError('camera.json rig.moves malformed: %r' % (moves,))
    holds = [tuple(m['frames']) for m in moves if m['what'] == 'hold']
    start = _vec3(rig.get('start'), 'rig.start')
    cone = tip - hub
    if np.linalg.norm(cone) == 0 or np.linalg.norm(start - tip) == 0:
        raise ValueError('camera.json rig.mf9 pivot_tip/hub/start degenerate')
    cone_u = cone / np.linalg.norm(cone)
    cosang = float(np.dot(start - tip, cone_u) / np.linalg.norm(start - tip))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, cosang))))
    if ang < 25.0 - 1e-6:
        raise ValueError('camera.json rig start %.4f deg off mean axis < 25 '
                         '(MF9 not applied in spec)' % ang)
    rp = cam.get('reference_path')
    keys = rp.get('keys') if isinstance(rp, dict) else None
    if not isinstance(keys, dict):
        raise ValueError('camera.json reference_path.keys missing or not an object')
    aim_keys = mf9.get('reference_aim_keys')
    if not isinstance(aim_keys, dict):
        raise ValueError('camera.json rig.mf9.reference_aim_keys missing '
                         'or not an object: %r' % (aim_keys,))
    frames = list(range(lo, hi + 1))
    try:
        fr = np.array(frames, float)
        pos = np.stack([_eval_keys(keys['location_%d' % i], fr)
                        for i in range(3)], axis=1)
        aim = np.stack([_eval_keys(aim_keys['aim_%d' % i], fr)
                        for i in range(3)], axis=1)
    except Exception as ex:
        raise ValueError('camera.json reference_path/reference_aim_keys '
                         'unreadable: %r' % (ex,))
    if not (np.isfinite(pos).all() and np.isfinite(aim).all()):
        raise ValueError('camera.json reference path evaluates non-finite')
    for a, b in holds:
        pos[a - lo:b - lo + 1] = pos[a - lo]
        aim[a - lo:b - lo + 1] = aim[a - lo]
    # C1+C2 segment profile over the first move (GEN 758-787): held
    # framings from the reference at the move ends, holds forced
    mv = [tuple(m['frames']) for m in moves if m['what'] == 'move']
    m0, m1 = mv[0]
    a, b = pos[m0 - lo].copy(), pos[m1 - lo].copy()
    look0, tgt0 = aim[m0 - lo].copy(), aim[m1 - lo].copy()
    dv = b - a
    if float(dv @ dv) == 0:
        raise ValueError('camera.json reference held framings coincide')
    c12 = min(1319, hi)
    t = (pos[:c12 - lo + 1] - a) @ dv / (dv @ dv)
    denom = t[m1 - lo] - t[m0 - lo]
    if not math.isfinite(denom) or denom == 0:
        raise ValueError('camera.json reference_path move profile degenerate')
    tn = np.clip((t - t[m0 - lo]) / denom, 0, 1)
    tn[:m0 - lo + 1] = 0.0
    tn[m1 - lo:] = 1.0
    pos[:c12 - lo + 1] = a + tn[:, None] * dv
    aim[:c12 - lo + 1] = look0 + tn[:, None] * (tgt0 - look0)
    ang_ref = np.degrees(np.arccos(np.clip(
        (pos - tip) @ cone_u / np.linalg.norm(pos - tip, axis=1), -1, 1)))
    theta = float(deg) * np.clip((float(decay) - ang_ref) / float(decay),
                                 0, 1)
    ipos = tip + _rot_rows(pos - tip, axis, theta)
    iaim = tip + _rot_rows(aim - tip, axis, theta)
    intended = np.empty((len(frames), 3, 4))
    reference = np.empty((len(frames), 3, 4))
    for i in range(len(frames)):
        reference[i] = E.track_to(pos[i], aim[i])[:3]
        intended[i] = E.track_to(ipos[i], iaim[i])[:3]
    if not (np.isfinite(intended).all() and np.isfinite(reference).all()):
        raise ValueError('camera.json rig.mf9 intended path evaluates non-finite')
    return scope, intended, reference


def _eval_keys(keys, xv, snap=1e-4):
    """Vectorised hermite eval of dx/3-handle keys with Blender exact-match
    snap (check_cam_rig_u6 pattern); falls back to eval_fcurve otherwise."""
    xs = np.array([k['co'][0] for k in keys], float)
    ys = np.array([k['co'][1] for k in keys], float)
    if any(k.get('ipo') not in ('BEZIER', 'LINEAR') for k in keys):
        return np.array([S.eval_fcurve(keys, float(x), 'CONSTANT')
                         for x in xv])
    xv = np.array(xv, float)
    i = np.clip(np.searchsorted(xs, xv, side='right') - 1, 0, len(xs) - 2)
    # general Bezier segment: solve x(u) = xv by Newton (vectorised),
    # LINEAR segments are the u-linear special case via handles on chord
    p0x, p3x = xs[i], xs[i + 1]
    p1x = np.array([keys[j]['hr'][0] for j in i], float)
    p2x = np.array([keys[j + 1]['hl'][0] for j in i], float)
    p0y, p3y = ys[i], ys[i + 1]
    p1y = np.array([keys[j]['hr'][1] for j in i], float)
    p2y = np.array([keys[j + 1]['hl'][1] for j in i], float)
    lin = np.array([keys[j].get('ipo') == 'LINEAR' for j in i])
    u = np.clip((xv - p0x) / np.maximum(p3x - p0x, 1e-12), 0, 1)
    for _ in range(10):
        mt = 1 - u
        x = mt**3 * p0x + 3 * mt**2 * u * p1x + 3 * mt * u**2 * p2x + u**3 * p3x
        dx = (3 * mt**2 * (p1x - p0x) + 6 * mt * u * (p2x - p1x)
              + 3 * u**2 * (p3x - p2x))
        u = np.clip(u - (x - xv) / np.where(np.abs(dx) < 1e-12, 1e-12, dx),
                    0, 1)
    mt = 1 - u
    out = mt**3 * p0y + 3 * mt**2 * u * p1y + 3 * mt * u**2 * p2y + u**3 * p3y
    out = np.where(lin, p0y + (p3y - p0y) * np.clip(
        (xv - p0x) / np.maximum(p3x - p0x, 1e-12), 0, 1), out)
    out = np.where(xv <= xs[0], ys[0], out)
    out = np.where(xv >= xs[-1], ys[-1], out)
    for j in (np.clip(np.searchsorted(xs, xv), 0, len(xs) - 1),
              np.clip(np.searchsorted(xs, xv) - 1, 0, len(xs) - 1)):
        out = np.where(np.abs(xs[j] - xv) <= snap, ys[j], out)
    return out


def rig_matrices_blender(cam, scope):
    """Rig matrices over scope on the Blender percent domain (what
    kit/rigs writes); spec_eval's 0..1 remap evaluation snaps aim near
    dense remap keys (owner KIT-REMAP-EVAL-DOMAIN), so the selftest binds
    intended to this, not to E.camera_rig_matrix."""
    import rigs as RG
    rig = cam['rig']
    res = rig.get('rail_resolution', 64)
    cs, cfr = E._rail_table(rig['camera_rail'], rig['start'], rig['end'], res)
    as_, afr = E._rail_table(rig['aim_rail'], rig['look'], rig['target'], res)

    def pt(samples, fr, frac):
        frac = min(max(float(frac), 0.0), 1.0)
        i = min(max(int(np.searchsorted(fr, frac, side='right')) - 1, 0),
                len(samples) - 2)
        span = fr[i + 1] - fr[i]
        u = 0.0 if span <= 0 else (frac - fr[i]) / span
        return samples[i] + u * (samples[i + 1] - samples[i])

    frames = np.arange(scope[0], scope[1] + 1, dtype=float)
    pct = _eval_keys(RG.scale_dolly_keys(rig['dolly_keys']), frames)
    aimf = _eval_keys(RG.scale_remap_keys(rig['aim_remap_keys']), pct)
    return np.array([E.track_to(pt(cs, cfr, p / 100.0), pt(as_, afr, a))[:3]
                     for p, a in zip(pct, aimf)])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('dumpdir')
    ap.add_argument('--gen', default='gen')
    ap.add_argument('--ref', default='unit6-build/dump/v5g')
    ap.add_argument('--out', required=True)
    ap.add_argument('--spec', default='unit6-build/spec')
    a = ap.parse_args(argv)
    proof = {'job': 'U6-GEN-C1', 'compare': 'unit6-build/compare_u6.py'}
    try:
        gen_prefix = os.path.join(a.dumpdir, a.gen) if os.path.isdir(a.dumpdir) else a.dumpdir
        ref_prefix = a.ref if os.path.isabs(a.ref) else os.path.join(ROOT, a.ref)
        gh, gmw, gcol, gpres = load_dump(gen_prefix)
        rh, rmw, rcol, rpres = load_dump(ref_prefix)
        spec = a.spec if os.path.isabs(a.spec) else os.path.join(ROOT, a.spec)
        intended = json.load(open(os.path.join(spec, 'intended-differences.json')))
        entries = intended.get('entries')
        if not isinstance(entries, list):
            raise ValueError('intended-differences entries not a list')
        for e in entries:
            if not isinstance(e, dict) or not isinstance(e.get('object'), str) \
                    or not (isinstance(e.get('span_gen'), list) and len(e['span_gen']) == 2
                            and all(isinstance(x, int) and not isinstance(x, bool)
                                    for x in e['span_gen'])
                            and e['span_gen'][0] <= e['span_gen'][1]):
                raise ValueError('intended-differences entry malformed: %r' % (e,))
            if e.get('kind') not in ('intended', 'gen_only', 'must_not_draw_gen',
                                     'removed_v6', 'removed_v6/must_not_draw_gen'):
                raise ValueError('intended-differences kind not in vocabulary '
                                 '(exact match, no substring): %r' % (e,))
            if e.get('channel') not in CHANNELS:
                raise ValueError('intended-differences channel not in '
                                 'vocabulary (exact match, no substring): %r'
                                 % (e,))
            # new consumer channels validate every field the judge reads;
            # a malformed declaration refuses by name, never routes nowhere
            def _num(v):
                return isinstance(v, (int, float)) and not isinstance(v, bool) \
                    and math.isfinite(v)
            def _norm_ok(e):
                # magnitude declaration (U6-COMPARE-DECLARATIONS-2): ratio +
                # relative tolerance, optional settled sub-span inside span
                if not (_num(e.get('norm_ratio')) and e['norm_ratio'] > 0
                        and _num(e.get('norm_ratio_tol'))
                        and 0 < e['norm_ratio_tol'] <= 0.5):
                    return False
                ns = e.get('norm_ratio_span_gen', e['span_gen'])
                return isinstance(ns, list) and len(ns) == 2 \
                    and all(isinstance(x, int) and not isinstance(x, bool)
                            for x in ns) \
                    and e['span_gen'][0] <= ns[0] <= ns[1] <= e['span_gen'][1]
            if e.get('channel') == 'kit-geometry':
                if e.get('kind') != 'intended' \
                        or not isinstance(e.get('ref_object'), str) \
                        or e.get('axis_gen') not in (0, 1, 2) \
                        or e.get('axis_ref') not in (0, 1, 2) \
                        or not _num(e.get('origin_along')) \
                        or not (_num(e.get('origin_tol')) and e['origin_tol'] > 0) \
                        or not isinstance(e.get('alpha_exempt', False), bool) \
                        or not _norm_ok(e):
                    raise ValueError('kit-geometry entry malformed: %r' % (e,))
            if e.get('channel') == 'presence-scale':
                if e.get('kind') != 'intended' \
                        or not isinstance(e.get('ref_object'), str) \
                        or not (_num(e.get('translation_tol'))
                                and e['translation_tol'] > 0) \
                        or not _norm_ok(e):
                    raise ValueError('presence-scale entry malformed: %r' % (e,))
            if e.get('channel') == 'bounded-residual':
                rk = e.get('residual_kind')
                if e.get('kind') != 'intended' or rk not in RESIDUAL_KINDS:
                    raise ValueError('bounded-residual entry malformed: %r'
                                     % (e,))
                if rk == 'presence':
                    if e.get('direction') != 'ref-only' \
                            or not (isinstance(e.get('max_frames'), int)
                                    and not isinstance(e['max_frames'], bool)
                                    and e['max_frames'] >= 1) \
                            or not (_num(e.get('max_ref_alpha'))
                                    and 0 < e['max_ref_alpha'] <= 1):
                        raise ValueError('bounded-residual presence entry '
                                         'malformed: %r' % (e,))
                elif not (_num(e.get('max_err')) and e['max_err'] > 0):
                    raise ValueError('bounded-residual entry malformed: %r'
                                     % (e,))
            if e.get('channel') == 'duplicate-of':
                if e.get('kind') != 'intended' \
                        or not isinstance(e.get('base'), str) \
                        or e['object'] != e['base'] + '#2':
                    raise ValueError('duplicate-of entry malformed: %r' % (e,))
        cam_spec = json.load(open(os.path.join(spec, 'camera.json')))
        mf9_scope, mf9_intended, _mf9_reference = mf9_paths(cam_spec)
    except Exception as ex:
        proof.update(verdict='FAIL', n_fails=1, frames=[0, 0],
                     input_malformed=str(ex))
        json.dump(proof, open(a.out, 'w'), indent=1)
        print('COMPARE FAIL input-malformed:', ex)
        return 2

    g0, g1 = gh['frames']
    src = gen2src(g1)                       # GEN frame -> v5g frame, index g-1
    ridx = np.array([src[g - 1] - rh['frames'][0] for g in range(g0, g1 + 1)])
    if ridx.min() < 0 or ridx.max() >= rmw.shape[0]:
        proof.update(verdict='FAIL', n_fails=1, frames=[g0, g1],
                     input_malformed='retime maps outside ref dump')
        json.dump(proof, open(a.out, 'w'), indent=1)
        print('COMPARE FAIL retime outside ref')
        return 2
    rmw, rcol, rpres = rmw[ridx], rcol[ridx], rpres[ridx]   # ref aligned to GEN frames
    nf = g1 - g0 + 1
    gkeys, rkeys = gh['keys'], rh['keys']
    gpos = {k: i for i, k in enumerate(gkeys)}
    rpos = {k: i for i, k in enumerate(rkeys)}
    gtypes, rtypes = gh.get('types', {}), rh.get('types', {})
    gdraw, _ = drawn(gmw, gpres)
    rdraw, _ = drawn(rmw, rpres)

    fails = []          # (kind, name, frames_count, first, last, worst)
    def fail(kind, name, mask, worst=None):
        idx = np.nonzero(mask)[0]
        if len(idx):
            w = None if worst is None else float(worst)
            fails.append({'kind': kind, 'object': name, 'frames': int(len(idx)),
                          'first_gen': int(g0 + idx[0]), 'last_gen': int(g0 + idx[-1]),
                          'worst': (w if w is None or math.isfinite(w) else 'inf')})

    # presence values + finite guard, both sides, drawn rendered keys
    for side, pres, mw, col, keys, types, dr in (
            ('gen', gpres, gmw, gcol, gkeys, gtypes, gdraw),
            ('ref', rpres, rmw, rcol, rkeys, rtypes, rdraw)):
        bad_pres = ~np.isin(pres, (0, 1))
        for j, k in enumerate(keys):
            if bad_pres[:, j].any():
                fail('presence-unreadable-' + side, k, bad_pres[:, j])
            if types.get(k) in RENDERED and dr[:, j].any():
                fin = np.isfinite(mw[:, j]).all(axis=(1, 2)) & np.isfinite(col[:, j]).all(axis=1)
                fail('non-finite-' + side, k, dr[:, j] & ~fin)

    removed = {}        # name -> span mask (GEN frames)
    gen_only = {}       # name -> span mask: GEN-only built lines (MF13 Axis dash)
    scale_exempt = {}
    rotation = {}       # name -> span mask: intended rotation (facing labels)
    for e in entries:
        lo, hi = e['span_gen']
        mask = np.array([lo <= g <= hi for g in range(g0, g1 + 1)])
        if not mask.any():
            continue
        if e.get('kind') in ('removed_v6', 'must_not_draw_gen',
                             'removed_v6/must_not_draw_gen'):
            removed[e['object']] = removed.get(e['object'], np.zeros(nf, bool)) | mask
        if e.get('kind') == 'gen_only':
            gen_only[e['object']] = gen_only.get(e['object'], np.zeros(nf, bool)) | mask
        if e.get('kind') == 'intended' and e.get('channel') in ('scale', 'scale+color.alpha'):
            scale_exempt[e['object']] = scale_exempt.get(e['object'], np.zeros(nf, bool)) | mask
        if e.get('kind') == 'intended' and e.get('channel') == 'rotation':
            rotation[e['object']] = rotation.get(e['object'], np.zeros(nf, bool)) | mask

    cam = gh.get('camera_key_exact') or gh.get('camera_key')
    # gen_only is a presence requirement: declared object present in GEN and
    # drawn on every judged frame inside its span, FAIL by name otherwise.
    # Drawn here includes visibility: gen_only has no reference colour judge,
    # so colour alpha <= 0 in span (the dash fade channel) is invisible axes
    # behind a PASS unless judged (REV-U6-AXIS-DASH-3). Declared alpha_keys
    # stay > 0 on every in-span frame (min 0.0015), so no fade false-fails.
    # Judged here, not in the key-union loop below, so an object absent from
    # BOTH dumps (missed GEN merge) still fails instead of never being seen.
    for k in sorted(gen_only):
        gj = gpos.get(k)
        if gj is None:
            fail('gen-only-absent', k, gen_only[k])
        elif gtypes.get(k) not in RENDERED:
            fail('gen-only-not-rendered', k, gen_only[k])
        else:
            fail('gen-only-undrawn', k, gen_only[k] & ~gdraw[:, gj])
            alpha = gcol[:, gj, 3]
            judged_alpha = alpha[gen_only[k] & gdraw[:, gj]]
            # ~(alpha > 0) fails closed on 0, negative and NaN alike
            fail('gen-only-alpha', k, gen_only[k] & gdraw[:, gj] & ~(alpha > 0),
                 float(judged_alpha.min()) if judged_alpha.size
                 and np.isfinite(judged_alpha).all() else None)

    # bounded residuals (U6-COMPARE-DECLARATIONS-2): per object/residual_kind,
    # the bound applies only inside its declared span; outside it the base
    # tolerance judges exactly as before (never a blanket raise)
    residuals = {}
    for e in entries:
        if e.get('channel') == 'bounded-residual' \
                and e.get('kind') == 'intended':
            lo, hi = e['span_gen']
            residuals.setdefault((e['object'], e['residual_kind']),
                                 []).append(
                (np.array([lo <= g <= hi for g in range(g0, g1 + 1)]), e))

    def err_bound(name, kind, base):
        bound = np.full(nf, float(base))
        for mask, e in residuals.get((name, kind), ()):
            bound = np.where(mask, np.maximum(bound, e['max_err']), bound)
        return bound

    # --- declared replacements judged as pairs (U6-COMPARE-DECLARATIONS).
    # Handled GEN/ref keys skip the union loop; the pair judge below is the
    # whole verdict for them, including GEN visible outside its span.
    handled = set()
    pair_worst_col = 0.0
    pair_declared = {'kit-geometry': 0, 'presence-scale': 0, 'duplicate-of': 0}
    for e in entries:
        ch = e.get('channel')
        if ch not in pair_declared or e.get('kind') != 'intended':
            continue
        pair_declared[ch] += 1
        name = e['object']
        lo, hi = e['span_gen']
        span = np.array([lo <= g <= hi for g in range(g0, g1 + 1)])
        gj = gpos.get(name)
        if ch == 'duplicate-of':
            handled.add(name)
            if not span.any():
                continue
            bj, rbj, rj = gpos.get(e['base']), rpos.get(e['base']), rpos.get(name)
            if gj is None or bj is None or rj is None or rbj is None:
                fail('duplicate-absent', name, span)
                continue
            for side, mw, col, pres, ja, jb in (
                    ('gen', gmw, gcol, gpres, gj, bj),
                    ('ref', rmw, rcol, rpres, rj, rbj)):
                dm = np.abs(mw[:, ja] - mw[:, jb]).max(axis=(1, 2))
                dc = np.abs(col[:, ja] - col[:, jb]).max(axis=1)
                dm = np.array([err(x) for x in dm])
                dc = np.array([err(x) for x in dc])
                fail('duplicate-not-identical-' + side, name,
                     span & ((dm > 0) | (dc > 0) | (pres[:, ja] != pres[:, jb])),
                     max(dm[span].max(), dc[span].max()))
            continue
        rname = e['ref_object']
        handled.add(name); handled.add(rname)
        if gj is not None and gtypes.get(name) in RENDERED:
            visible = (gpres[:, gj] == 1) & (gcol[:, gj, 3] > 0.01)
            fail(ch + '-outside-span', name, visible & ~span)
        if not span.any():
            continue
        rj = rpos.get(rname)
        if gj is None or gtypes.get(name) not in RENDERED:
            fail(ch + '-absent', name, span)
            continue
        if rj is None or rtypes.get(rname) not in RENDERED:
            fail(ch + '-ref-absent', name, span)
            continue
        fail(ch + '-undrawn', name, span & ~gdraw[:, gj])
        fail(ch + '-alpha', name,
             span & gdraw[:, gj] & ~(gcol[:, gj, 3] > 0),
             float(gcol[span & gdraw[:, gj], gj, 3].min())
             if (span & gdraw[:, gj]).any() else None)
        fail(ch + '-ref-not-visible', name,
             span & ~((rpres[:, rj] == 1) & (rcol[:, rj, 3] > 0.01)))
        both = span & gdraw[:, gj] & (rpres[:, rj] == 1)
        if not both.any():
            continue
        dc = np.abs(gcol[:, gj] - rcol[:, rj]).max(axis=1)
        if e.get('alpha_exempt'):
            dc = np.abs(gcol[:, gj, :3] - rcol[:, rj, :3]).max(axis=1)
        dc = np.array([err(x) for x in dc])
        pair_worst_col = max(pair_worst_col, float(dc[both].max()))
        fail(ch + '-colour', name,
             both & (dc > err_bound(name, ch + '-colour', COL_TOL)),
             dc[both].max())
        # magnitude: GEN/ref norm ratio vs the declared ratio (halved shaft
        # and Pin x3 plants FAIL here by name; direction/origin alone passed)
        nlo, nhi = e.get('norm_ratio_span_gen', e['span_gen'])
        nmask = both & np.array([nlo <= g <= nhi
                                 for g in range(g0, g1 + 1)])
        if ch == 'kit-geometry':
            gn_ = np.linalg.norm(gmw[:, gj, :, e['axis_gen']], axis=1)
            rn_ = np.linalg.norm(rmw[:, rj, :, e['axis_ref']], axis=1)
        else:
            gn_ = np.linalg.norm(gmw[:, gj, :, :3], axis=1).mean(axis=1)
            rn_ = np.linalg.norm(rmw[:, rj, :, :3], axis=1).mean(axis=1)
        with np.errstate(invalid='ignore', divide='ignore'):
            rel = np.abs((gn_ / rn_) / e['norm_ratio'] - 1)
        rel = np.array([err(x) for x in rel])
        if nmask.any():
            fail(ch + '-magnitude', name,
                 nmask & ~(rel <= e['norm_ratio_tol']),
                 float(rel[nmask].max()))
        if ch == 'kit-geometry':
            ga = gmw[:, gj, :, e['axis_gen']]
            ra = rmw[:, rj, :, e['axis_ref']]
            gn = np.linalg.norm(ga, axis=1); rn = np.linalg.norm(ra, axis=1)
            with np.errstate(invalid='ignore', divide='ignore'):
                cosang = np.einsum('fi,fi->f', ga / gn[:, None], ra / rn[:, None])
                want = rmw[:, rj, :, 3] + (ra / rn[:, None]) * e['origin_along']
            cosang = np.where((gn > 0) & (rn > 0) & np.isfinite(cosang),
                              cosang, -np.inf)
            fail('kit-geometry-axis', name, both & ~(cosang > 0.999999),
                 float(cosang[both].min()))
            dt = np.linalg.norm(gmw[:, gj, :, 3] - want, axis=1)
            dt = np.array([err(x) for x in dt])
            fail('kit-geometry-origin', name, both & (dt > e['origin_tol']),
                 dt[both].max())
        else:  # presence-scale
            dt = np.linalg.norm(gmw[:, gj, :, 3] - rmw[:, rj, :, 3], axis=1)
            dt = np.array([err(x) for x in dt])
            fail('presence-scale-translation', name,
                 both & (dt > e['translation_tol']), dt[both].max())
            gs = np.linalg.norm(gmw[:, gj, :, :3], axis=1)
            rs = np.linalg.norm(rmw[:, rj, :, :3], axis=1)
            with np.errstate(invalid='ignore', divide='ignore'):
                gnu = gmw[:, gj, :, :3] / gs[:, None, :]
                rnu = rmw[:, rj, :, :3] / rs[:, None, :]
                dgram = np.abs(np.einsum('fji,fjk->fik', gnu, gnu)
                               - np.einsum('fji,fjk->fik', rnu, rnu)).max(axis=(1, 2))
                gratio = gs.max(axis=1) / gs.min(axis=1)
                rratio = rs.max(axis=1) / rs.min(axis=1)
            dgram = np.array([err(x) for x in dgram])
            fail('presence-scale-gram', name, both & (dgram > 1e-3),
                 dgram[both].max())
            fail('presence-scale-nonuniform', name,
                 both & ~((gratio <= 1.01) & (rratio <= 1.01)
                          & (gs.min(axis=1) > 0) & (rs.min(axis=1) > 0)))

    def is_grid(name):
        return name.startswith('Grid') or 'GridAsset' in name \
            or name.startswith('grid') or name.startswith('Origin grid | Grid \u2022 ')

    judged = {'common': 0, 'removed_declared': 0,
              'gen_only_declared': len(gen_only), 'grid_declared': 0,
              'rotation_declared': len(rotation),
              'kit_geometry_declared': pair_declared['kit-geometry'],
              'presence_scale_declared': pair_declared['presence-scale'],
              'duplicate_declared': pair_declared['duplicate-of'],
              'bounded_residual_declared': sum(
                  len(v) for v in residuals.values())}
    worst_mw, worst_col = 0.0, pair_worst_col
    for k in sorted(set(gkeys) | set(rkeys)):
        if k in handled:
            continue    # judged as a declared pair above
        gj, rj = gpos.get(k), rpos.get(k)
        gtype = gtypes.get(k) if gj is not None else None
        rtype = rtypes.get(k) if rj is not None else None
        if gtype not in RENDERED and rtype not in RENDERED:
            continue
        gd = gdraw[:, gj] if gj is not None else np.zeros(nf, bool)
        rd = rdraw[:, rj] if rj is not None else np.zeros(nf, bool)
        if k in removed:
            judged['removed_declared'] += 1
            fail('must-not-draw-gen', k, gd & removed[k])
            gd = gd & ~removed[k]
            rd = rd & ~removed[k]
            if not (gd.any() or rd.any()):
                continue
        if k in gen_only:
            gd = gd & ~gen_only[k]      # in-span GEN drawing is the declaration;
            if not (gd.any() or rd.any()):   # outside span / ref drawing falls
                continue                     # through and FAILs by name below
        if is_grid(k):
            judged['grid_declared'] += 1
            continue    # finite guard above; hub judged by picture checks
        if gj is None or rj is None:
            fail('drawn-in-ref-not-in-gen' if rj is not None else 'drawn-in-gen-not-in-ref',
                 k, rd if rj is not None else gd)
            continue
        judged['common'] += 1
        pmask = gd != rd
        for rmask_, e in residuals.get((k, 'presence'), ()):
            # bounded presence residual: ref drawn, GEN not, inside span,
            # ref alpha at/below the declared max, at most max_frames total
            allowed = pmask & rmask_ & rd & ~gd \
                & (rcol[:, rj, 3] <= e['max_ref_alpha'])
            if int(allowed.sum()) <= e['max_frames']:
                pmask = pmask & ~allowed
        fail('presence-mismatch', k, pmask)
        both = gd & rd
        if both.any():
            dm = np.abs(gmw[:, gj] - rmw[:, rj]).max(axis=(1, 2))
            dc = np.abs(gcol[:, gj] - rcol[:, rj]).max(axis=1)
            ex = scale_exempt.get(k, np.zeros(nf, bool))
            if ex.any():
                dt = np.abs(gmw[:, gj, :, 3] - rmw[:, rj, :, 3]).max(axis=1)
                dm = np.where(ex, dt, dm)
                dc_rgb = np.abs(gcol[:, gj, :3] - rcol[:, rj, :3]).max(axis=1)
                dc = np.where(ex, dc_rgb, dc)
            rmask = rotation.get(k)
            if rmask is not None and (rmask & both).any():
                # intended rotation in span: translation + scale vs ref,
                # internal basis shape (Gram of normalised columns) vs ref
                # so shear/reflection cannot hide, facing vs camera below;
                # rotation vs ref is never judged (screen-parallel ref).
                dt = np.abs(gmw[:, gj, :, 3] - rmw[:, rj, :, 3]).max(axis=1)
                gs = np.linalg.norm(gmw[:, gj, :, :3], axis=1)
                rs = np.linalg.norm(rmw[:, rj, :, :3], axis=1)
                dscale = np.abs(gs - rs).max(axis=1)
                dm_rot = np.where(ex, dt, np.maximum(dt, dscale))
                dm = np.where(rmask, dm_rot, dm)
                with np.errstate(invalid='ignore', divide='ignore'):
                    gn = gmw[:, gj, :, :3] / gs[:, None, :]
                    rn = rmw[:, rj, :, :3] / rs[:, None, :]
                    dgram = np.abs(np.einsum('fji,fjk->fik', gn, gn)
                                   - np.einsum('fji,fjk->fik', rn, rn)).max(axis=(1, 2))
                dgram = np.array([err(x) for x in dgram])
                fail('rotation-gram', k, both & rmask & (dgram > 1e-3),
                     dgram[both & rmask].max())
            if rmask is not None and (rmask & gd).any():
                if cam not in gpos:
                    fail('rotation-no-camera', k, rmask & gd)
                else:
                    cpos = gmw[:, gpos[cam], :, 3]
                    cax = gmw[:, gpos[cam], :, :3]
                    cn = np.linalg.norm(cax, axis=1)
                    gax = gmw[:, gj, :, :3]
                    gn2 = np.linalg.norm(gax, axis=1)
                    to_cam = cpos - gmw[:, gj, :, 3]
                    tn = np.linalg.norm(to_cam, axis=1)
                    with np.errstate(invalid='ignore', divide='ignore'):
                        cosang = np.einsum('fi,fi->f', gax[:, :, 2] / gn2[:, 2:3],
                                           to_cam / tn[:, None])
                        xdot = np.einsum('fi,fi->f', gax[:, :, 0] / gn2[:, 0:1],
                                         cax[:, :, 0] / cn[:, 0:1])
                        ydot = np.einsum('fi,fi->f', gax[:, :, 1] / gn2[:, 1:2],
                                         cax[:, :, 1] / cn[:, 1:2])
                    ang = np.arccos(np.clip(cosang, -1.0, 1.0))
                    ang = np.where((tn > 1e-9) & (gn2[:, 2] > 1e-12)
                                   & np.isfinite(ang), ang, np.inf)
                    fail('rotation-not-facing-camera', k,
                         gd & rmask & ~(ang <= 1e-3),
                         ang[gd & rmask].max())
                    fail('rotation-roll-vs-camera', k,
                         gd & rmask & ~((xdot > 0) & (ydot > 0)))
            dm = np.array([err(x) for x in dm]); dc = np.array([err(x) for x in dc])
            worst_mw = max(worst_mw, float(dm[both].max()))
            worst_col = max(worst_col, float(dc[both].max()))
            fail('matrix', k, both & (dm > err_bound(k, 'matrix', TOL)),
                 dm[both].max())
            fail('colour', k, both & (dc > err_bound(k, 'colour', COL_TOL)),
                 dc[both].max())

    # camera matrix: MF9 intended path from spec/camera.json rig.mf9, NOT the
    # retime-mapped v5g reference camera (objects above still judge vs ref).
    cam_worst = cam_ref_worst = None
    if cam not in gpos:
        fails.append({'kind': 'camera-missing', 'object': str(cam), 'frames': nf,
                      'first_gen': g0, 'last_gen': g1, 'worst': None})
    else:
        if cam != cam_spec.get('object'):
            fail('camera-name-mismatch', cam, np.ones(nf, bool))
        declared = any(e['object'] == cam and e.get('channel') == 'matrix'
                       and e.get('kind') == 'intended'
                       and e['span_gen'][0] <= g0 and e['span_gen'][1] >= g1
                       for e in entries)
        if not declared:
            fail('camera-mf9-undeclared', cam, np.ones(nf, bool))
        gen_frames = np.arange(g0, g1 + 1)
        in_scope = (gen_frames >= mf9_scope[0]) & (gen_frames <= mf9_scope[1])
        if not in_scope.all():
            # outside the reviewed mf9 scope GEN 1-2323: fail by name
            fail('camera-mf9-out-of-scope', cam, ~in_scope)
        if in_scope.any():
            want = mf9_intended[gen_frames[in_scope] - mf9_scope[0]]
            d = np.abs(gmw[in_scope, gpos[cam]] - want).max(axis=(1, 2))
            cam_worst = err(d.max())
            bad = np.zeros(nf, bool)
            bad[np.nonzero(in_scope)[0][~(d <= CAM_TOL)]] = True  # NaN fails
            fail('camera-not-on-mf9-intended-path', cam, bad, cam_worst)
        if cam in rpos:  # informational: MF9 distance from the reference camera
            cam_ref_worst = err(np.abs(gmw[:, gpos[cam]]
                                       - rmw[:, rpos[cam]]).max())

    proof.update(
        verdict='PASS' if not fails else 'FAIL',
        n_fails=len(fails), frames=[g0, g1],
        frame_range=[g0, g1], ref_frames=[src[g0 - 1], src[g1 - 1]],
        gen_dump_header_sha256=sha(gen_prefix + '.json'),
        gen_blend_sha256=gh.get('sha256_before'),
        ref_dump_header_sha256=sha(ref_prefix + '.json'),
        ref_blend_sha256=rh.get('sha256_before'),
        gen_keys=len(gkeys), ref_keys=len(rkeys), judged=judged,
        worst_matrix_err=worst_mw, worst_colour_err=worst_col,
        camera_judged_against='spec/camera.json rig.mf9 intended path',
        camera_mf9_scope=mf9_scope,
        camera_worst_err=(cam_worst if cam_worst is None
                          or math.isfinite(cam_worst) else 'inf'),
        camera_vs_reference_worst_err=(cam_ref_worst if cam_ref_worst is None
                                       or math.isfinite(cam_ref_worst) else 'inf'),
        tolerances={'matrix': TOL, 'colour': COL_TOL, 'camera': CAM_TOL},
        declared_entries_in_range=sum(1 for e in entries
                                      if e['span_gen'][0] <= g1 and e['span_gen'][1] >= g0),
        failures=fails,
        failure_kinds={k: sum(1 for f in fails if f['kind'] == k)
                       for k in sorted({f['kind'] for f in fails})})
    json.dump(proof, open(a.out, 'w'), indent=1)
    print('COMPARE', proof['verdict'], 'frames', g0, g1, 'judged', judged,
          'worst_mw %.3g worst_col %.3g cam %s' % (worst_mw, worst_col, cam_worst))
    for f in fails:
        print(' FAIL', f['kind'], f['object'], 'frames', f['frames'],
              f['first_gen'], '-', f['last_gen'], 'worst', f['worst'])
    return 0 if not fails else 1


def selftest():
    assert err(float('nan')) == float('inf') and err(float('inf')) == float('inf')
    assert err(1e-6) == 1e-6
    s = gen2src(702)
    assert s[0] == 1 and s[53] == 53 and s[62] == 54, s[50:65]  # insert hold after 53
    cam_spec = json.load(open(os.path.join(ROOT, 'unit6-build/spec/camera.json')))
    scope, intended, reference = mf9_paths(cam_spec)
    # intended path binds to the rig mirror the builder builds, every frame,
    # and is far from the reference path (the plant below discriminates)
    rig_worst = float(np.abs(rig_matrices_blender(cam_spec, scope)
                             - intended).max())
    ref_worst = float(np.abs(intended - reference).max())
    print('mf9 scope', scope, 'rig-vs-intended worst %.3e' % rig_worst,
          'reference-vs-intended worst %.4f' % ref_worst, 'cam_tol', CAM_TOL)
    assert rig_worst <= CAM_TOL, rig_worst
    assert ref_worst > CAM_TOL, ref_worst

    cam_name = cam_spec['object']
    box = np.eye(3, 4)

    def write_dump(prefix, frames, cam_mw, box_shift=0.0, extra=()):
        # extra: [(name, type, pres[nf], mw[nf,3,4])] or with a 5th item,
        # colour alpha scalar or alpha[nf]
        nf = frames[1] - frames[0] + 1
        keys = [cam_name, 'Box'] + [x[0] for x in extra]
        hdr = {'keys': keys,
               'types': dict({cam_name: 'CAMERA', 'Box': 'MESH'},
                             **{x[0]: x[1] for x in extra}),
               'frames': frames, 'n_frames': nf, 'camera_key_exact': cam_name,
               'sha256_before': 'selftest'}
        json.dump(hdr, open(prefix + '.json', 'w'))
        mw = np.zeros((nf, len(keys), 3, 4), np.float32)
        mw[:, 0] = cam_mw
        mw[:, 1] = box
        mw[:, 1, 0, 3] += box_shift
        pres = np.ones((nf, len(keys)), np.uint8)
        col = np.ones((nf, len(keys), 4), np.float32)
        for i, x in enumerate(extra):
            pres[:, 2 + i] = x[2]
            mw[:, 2 + i] = x[3]
            if len(x) > 4:
                col[:, 2 + i, 3] = x[4]
        mw.tofile(prefix + '.mw.f32')
        col.tofile(prefix + '.col.f32')
        pres.tofile(prefix + '.pres.u8')

    # baseline spec: live entries minus the U6-COMPARE-DECLARATIONS pair
    # channels and origin-grid gen_only (their plants are separate below);
    # older plants keep judging exactly what they judged before
    def strip_new(e):
        e['entries'] = [x for x in e['entries']
                        if x.get('channel') not in ('kit-geometry',
                                                    'presence-scale',
                                                    'duplicate-of',
                                                    'bounded-residual')
                        and not x['object'].startswith('Origin grid | ')]
        return e

    baseline = {}

    def run(td, name, gen_frames, gen_cam, spec_dir=None, box_shift=0.0,
            gen_extra=(), ref_extra=()):
        src = gen2src(gen_frames[1])
        ref_frames = [src[gen_frames[0] - 1], src[gen_frames[1] - 1]]
        # out-of-scope plant past GEN end: ref span caps at the last frame,
        # pad it to the gen span so the plant dump shapes match
        ref_frames[1] = max(ref_frames[1],
                            ref_frames[0] + gen_frames[1] - gen_frames[0])
        nf = gen_frames[1] - gen_frames[0] + 1
        write_dump(os.path.join(td, name + '-gen'), gen_frames, gen_cam, box_shift,
                   gen_extra)
        write_dump(os.path.join(td, name + '-ref'), ref_frames,
                   np.tile(reference[0], (nf, 1, 1)), extra=ref_extra)
        out = os.path.join(td, name + '.proof.json')
        argv = [os.path.join(td, name + '-gen'), '--ref', os.path.join(td, name + '-ref'),
                '--out', out]
        argv += ['--spec', spec_dir or baseline['dir']]
        rc = main(argv)
        return rc, json.load(open(out))

    with tempfile.TemporaryDirectory(prefix='compare-u6-selftest-') as td:
        baseline['dir'] = os.path.join(td, 'baseline-spec')
        os.makedirs(baseline['dir'])
        json.dump(cam_spec, open(os.path.join(baseline['dir'], 'camera.json'), 'w'))
        json.dump(strip_new(json.load(open(os.path.join(
            ROOT, 'unit6-build/spec/intended-differences.json')))),
            open(os.path.join(baseline['dir'], 'intended-differences.json'), 'w'))
        good = intended[:8].copy()
        rc, proof = run(td, 'good', [1, 8], good)
        print('plant intended-path rc', rc, proof['verdict'],
              'camera_worst_err', proof['camera_worst_err'],
              'camera_vs_reference_worst_err', proof['camera_vs_reference_worst_err'])
        assert rc == 0 and proof['verdict'] == 'PASS', proof
        assert proof['n_fails'] == 0 and proof['frames'] == [1, 8], proof
        # same through the camera move (GEN 758-787), not only the holds
        rc, proof = run(td, 'goodmove', [758, 765], intended[757:765].copy())
        print('plant intended-path-move rc', rc, proof['verdict'])
        assert rc == 0 and proof['verdict'] == 'PASS', proof
        # objects still judge vs the retime-mapped reference, camera or not
        rc, proof = run(td, 'boxoff', [1, 8], good, box_shift=0.01)
        print('plant object-off-reference rc', rc, proof['failure_kinds'])
        assert rc == 1 and 'matrix' in proof['failure_kinds'], proof
        assert proof['n_fails'] == len(proof['failures']) > 0 \
            and proof['frames'] == [1, 8], proof
        # camera on the reference path: MF9 not applied, must FAIL by name
        rc, proof = run(td, 'refpath', [1, 8], reference[:8].copy())
        print('plant reference-path rc', rc, proof['failure_kinds'])
        assert rc == 1 and 'camera-not-on-mf9-intended-path' in proof['failure_kinds'], proof
        # camera off the mf9 path
        off = good.copy(); off[:, 0, 3] += 0.01
        rc, proof = run(td, 'offpath', [1, 8], off)
        print('plant off-mf9-path rc', rc, proof['failure_kinds'])
        assert rc == 1 and 'camera-not-on-mf9-intended-path' in proof['failure_kinds'], proof
        # NaN camera fails closed (a bare d > tol mask would pass it)
        nan = good.copy(); nan[3, 1, 3] = np.nan
        rc, proof = run(td, 'nan', [1, 8], nan)
        print('plant nan-camera rc', rc, proof['failure_kinds'],
              'camera_worst_err', proof['camera_worst_err'])
        assert rc == 1 and 'camera-not-on-mf9-intended-path' in proof['failure_kinds'], proof
        # past the mf9 scope there is no reviewed intended path: fail by name
        rc, proof = run(td, 'scope', [scope[1] + 1, scope[1] + 8],
                        np.tile(intended[-1], (8, 1, 1)))
        print('plant out-of-scope rc', rc, proof['failure_kinds'])
        assert rc == 1 and 'camera-mf9-out-of-scope' in proof['failure_kinds'], proof
        # spec copies: mf9 deleted refuses by name; declaration deleted FAILs
        for name, mutate, want_rc, want in (
                ('nomf9', lambda c, e: c['rig'].pop('mf9'), 2, 'rig.mf9'),
                ('undeclared', lambda c, e: e.update(entries=[
                    x for x in e['entries'] if x['object'] != cam_name]),
                 1, 'camera-mf9-undeclared')):
            spec_dir = os.path.join(td, name + '-spec')
            os.makedirs(spec_dir)
            c = json.loads(json.dumps(cam_spec))
            e = strip_new(json.load(open(os.path.join(
                ROOT, 'unit6-build/spec/intended-differences.json'))))
            mutate(c, e)
            json.dump(c, open(os.path.join(spec_dir, 'camera.json'), 'w'))
            json.dump(e, open(os.path.join(spec_dir, 'intended-differences.json'), 'w'))
            rc, proof = run(td, name, [1, 8], good, spec_dir)
            print('plant', name, 'rc', rc, proof.get('input_malformed')
                  or proof['failure_kinds'])
            assert rc == want_rc and want in json.dumps(proof), proof
        # gen_only presence requirement (REV-U6-AXIS-DASH-2): live spec spans
        # Axis dash axis-0 340-699, axis-1 349-699, axis-2 359-699
        dashes = ['Axis dash | axis-%d' % j for j in range(3)]
        ident8 = np.tile(np.eye(3, 4), (8, 1, 1))
        drawn8 = [(d, 'MESH', np.ones(8, np.uint8), ident8) for d in dashes]
        rc, proof = run(td, 'genonly-good', [359, 366], intended[358:366].copy(),
                        gen_extra=drawn8)
        print('plant gen-only drawn in span rc', rc, proof['verdict'],
              proof['judged'])
        assert rc == 0 and proof['judged']['gen_only_declared'] == 3, proof
        rc, proof = run(td, 'genonly-absent', [359, 366], intended[358:366].copy())
        print('plant gen-only absent rc', rc, proof['failure_kinds'])
        assert rc == 1 and proof['failure_kinds'] == {'gen-only-absent': 3} \
            and sorted(f['object'] for f in proof['failures']) == dashes, proof
        undrawn8 = [(d, 'MESH', np.zeros(8, np.uint8), ident8) for d in dashes]
        rc, proof = run(td, 'genonly-undrawn', [359, 366],
                        intended[358:366].copy(), gen_extra=undrawn8)
        print('plant gen-only present-undrawn rc', rc, proof['failure_kinds'])
        assert rc == 1 and proof['failure_kinds'] == {'gen-only-undrawn': 3}, proof
        # alpha-0 in span (REV-U6-AXIS-DASH-3): present, pres=1, scale 1,
        # colour alpha 0 is invisible axes, FAIL gen-only-alpha by name;
        # the declared alpha_keys minimum 0.0015 still PASSes (fade tail)
        alpha0 = [(d, 'MESH', np.ones(8, np.uint8), ident8, 0.0) for d in dashes]
        rc, proof = run(td, 'genonly-alpha0', [359, 366],
                        intended[358:366].copy(), gen_extra=alpha0)
        print('plant gen-only alpha-0 in span rc', rc, proof['failure_kinds'])
        assert rc == 1 and proof['failure_kinds'] == {'gen-only-alpha': 3} \
            and sorted(f['object'] for f in proof['failures']) == dashes, proof
        alpha_min = [(d, 'MESH', np.ones(8, np.uint8), ident8, 0.0015)
                     for d in dashes]
        rc, proof = run(td, 'genonly-alpha-min', [359, 366],
                        intended[358:366].copy(), gen_extra=alpha_min)
        print('plant gen-only alpha 0.0015 in span rc', rc, proof['verdict'])
        assert rc == 0 and proof['verdict'] == 'PASS', proof
        # partial alpha: axis-2 alpha 0 on 361-362 only FAILs those frames
        partial_alpha = [(dashes[0], 'MESH', np.ones(8, np.uint8), ident8),
                         (dashes[1], 'MESH', np.ones(8, np.uint8), ident8),
                         (dashes[2], 'MESH', np.ones(8, np.uint8), ident8,
                          np.array([1, 1, 0, 0, 1, 1, 1, 1], np.float32))]
        rc, proof = run(td, 'genonly-alpha-partial', [359, 366],
                        intended[358:366].copy(), gen_extra=partial_alpha)
        print('plant gen-only alpha partial rc', rc, proof['failures'])
        assert rc == 1 and len(proof['failures']) == 1 \
            and proof['failures'][0]['kind'] == 'gen-only-alpha' \
            and proof['failures'][0]['object'] == dashes[2] \
            and proof['failures'][0]['frames'] == 2 \
            and proof['failures'][0]['first_gen'] == 361 \
            and proof['failures'][0]['last_gen'] == 362, proof
        # partial span: judged 355-362, axis-2 span starts 359; undrawn before
        # span is not judged, undrawn 361-362 inside span FAILs by name only
        partial = [(dashes[0], 'MESH', np.ones(8, np.uint8), ident8),
                   (dashes[1], 'MESH', np.ones(8, np.uint8), ident8),
                   (dashes[2], 'MESH',
                    np.array([0, 0, 0, 0, 1, 1, 0, 0], np.uint8), ident8)]
        rc, proof = run(td, 'genonly-partial', [355, 362],
                        intended[354:362].copy(), gen_extra=partial)
        print('plant gen-only partial-span rc', rc, proof['failures'])
        assert rc == 1 and len(proof['failures']) == 1 \
            and proof['failures'][0]['kind'] == 'gen-only-undrawn' \
            and proof['failures'][0]['object'] == dashes[2] \
            and proof['failures'][0]['frames'] == 2 \
            and proof['failures'][0]['first_gen'] == 361 \
            and proof['failures'][0]['last_gen'] == 362, proof
        # exact kind match: substring kinds refuse by name, never permission
        for name, bad_kind in (('kind-substring', 'not_gen_only'),
                               ('kind-padded', 'gen_only ')):
            spec_dir = os.path.join(td, name + '-spec')
            os.makedirs(spec_dir)
            e = strip_new(json.load(open(os.path.join(
                ROOT, 'unit6-build/spec/intended-differences.json'))))
            for x in e['entries']:
                if x.get('kind') == 'gen_only':
                    x['kind'] = bad_kind
            json.dump(cam_spec, open(os.path.join(spec_dir, 'camera.json'), 'w'))
            json.dump(e, open(os.path.join(spec_dir,
                                           'intended-differences.json'), 'w'))
            rc, proof = run(td, name, [359, 366], intended[358:366].copy(),
                            spec_dir, gen_extra=drawn8)
            print('plant', name, 'rc', rc, proof.get('input_malformed'))
            assert rc == 2 and 'kind not in vocabulary' in \
                proof.get('input_malformed', ''), proof
        # intended rotation (KIT-TEXT-FACING): ID cutter span 82-1319 in the
        # overlay; declare it here so the plant holds before/after merge
        spec_dir = os.path.join(td, 'rotation-spec')
        os.makedirs(spec_dir)
        e = strip_new(json.load(open(os.path.join(
            ROOT, 'unit6-build/spec/intended-differences.json'))))
        e['entries'] = [x for x in e['entries']
                        if not (x['object'] == 'ID cutter'
                                and x.get('channel') == 'rotation')]
        e['entries'].append({'object': 'ID cutter', 'channel': 'rotation',
                             'kind': 'intended', 'span_gen': [82, 1319],
                             'reason': 'selftest facing plant'})
        json.dump(cam_spec, open(os.path.join(spec_dir, 'camera.json'), 'w'))
        json.dump(e, open(os.path.join(spec_dir,
                                       'intended-differences.json'), 'w'))

        def label_pos(cm):
            # near the camera aim, offset sideways: reference label is
            # screen-parallel (basis = camera basis), facing deviates ~14deg
            return cm[:, 3] - 2.0 * cm[:, 2] + 0.5 * cm[:, 0]

        def facing_mw(cam_mw, shift=np.zeros(3), scale=1.0, roll180=False):
            out = np.zeros((len(cam_mw), 3, 4))
            for i, cm in enumerate(cam_mw):
                pos = label_pos(cm) + shift
                z = cm[:, 3] - pos
                z = z / np.linalg.norm(z)
                x = cm[:, 0] - z * float(cm[:, 0] @ z)
                x = x / np.linalg.norm(x)
                y = np.cross(z, x)
                if roll180:
                    x, y = -x, -y
                out[i, :, 0], out[i, :, 1], out[i, :, 2] = \
                    x * scale, y * scale, z * scale
                out[i, :, 3] = pos
            return out

        cam82 = intended[81:89].copy()
        ref_mw = np.zeros((8, 3, 4))
        for i, cm in enumerate(cam82):
            ref_mw[i, :, :3] = cm[:, :3]
            ref_mw[i, :, 3] = label_pos(cm)
        ref_label = [('ID cutter', 'FONT', np.ones(8, np.uint8), ref_mw)]
        for name, gen_mw, want_rc, want in (
                ('rotation-facing', facing_mw(cam82), 0, None),
                ('rotation-ref-parallel', ref_mw, 1,
                 'rotation-not-facing-camera'),
                ('rotation-roll', facing_mw(cam82, roll180=True), 1,
                 'rotation-roll-vs-camera'),
                ('rotation-shifted',
                 facing_mw(cam82, shift=np.array([0.01, 0.0, 0.0])), 1, 'matrix'),
                ('rotation-scaled', facing_mw(cam82, scale=1.1), 1, 'matrix')):
            rc, proof = run(td, name, [82, 89], cam82, spec_dir,
                            gen_extra=[('ID cutter', 'FONT',
                                        np.ones(8, np.uint8), gen_mw)],
                            ref_extra=ref_label)
            print('plant', name, 'rc', rc, proof.get('failure_kinds'))
            assert rc == want_rc and (want is None
                                       or want in proof['failure_kinds']), proof
        # declared pairs (U6-COMPARE-DECLARATIONS): kit-geometry /
        # presence-scale / duplicate-of / origin-grid gen_only. Absent,
        # undrawn, alpha-0 and shifted plants FAIL by name; good pair PASSes.
        def pair_spec(name, extra_entries):
            d = os.path.join(td, name + '-spec')
            os.makedirs(d)
            e = strip_new(json.load(open(os.path.join(
                ROOT, 'unit6-build/spec/intended-differences.json'))))
            e['entries'] += extra_entries
            json.dump(cam_spec, open(os.path.join(d, 'camera.json'), 'w'))
            json.dump(e, open(os.path.join(d, 'intended-differences.json'), 'w'))
            return d

        head_e = {'object': 'Head | canoe', 'ref_object': 'Head | canoe',
                  'channel': 'kit-geometry', 'kind': 'intended',
                  'span_gen': [1, 8], 'axis_gen': 0, 'axis_ref': 2,
                  'origin_along': -0.002887, 'origin_tol': 0.0001,
                  'norm_ratio': 1.0 / 0.002887, 'norm_ratio_tol': 0.001,
                  'reason': 'selftest plant'}
        pin_e = {'object': 'Pin | canoe', 'ref_object': 'Pin | canoe',
                 'channel': 'presence-scale', 'kind': 'intended',
                 'span_gen': [1, 8], 'translation_tol': 0.001,
                 'norm_ratio': 1.0 / 0.00091, 'norm_ratio_tol': 0.005,
                 'reason': 'selftest plant'}
        dup_e = {'object': 'Follow cutter#2', 'base': 'Follow cutter',
                 'channel': 'duplicate-of', 'kind': 'intended',
                 'span_gen': [1, 8], 'reason': 'selftest plant'}
        grid_e = {'object': 'Origin grid | Grid \u2022 local 1',
                  'channel': 'presence', 'kind': 'gen_only',
                  'span_gen': [1, 8], 'reason': 'selftest plant'}
        pair_dir = pair_spec('pairs', [head_e, pin_e, dup_e, grid_e])
        ident8 = np.tile(np.eye(3, 4), (8, 1, 1))
        # GEN head: col0 = +Z (arrow dir), origin inset along -Z from ref
        gen_head = ident8.copy(); gen_head[:, :, 0] = [0, 0, 1]
        gen_head[:, :, 2] = [1, 0, 0]; gen_head[:, 2, 3] = -0.002887
        ref_head = ident8.copy(); ref_head[:, :, 2] = [0, 0, 0.002887]
        gen_pin = ident8.copy()
        ref_pin = ident8.copy(); ref_pin[:, :, :3] *= 0.00091
        grid8 = [('Origin grid | Grid \u2022 local 1', 'MESH',
                  np.ones(8, np.uint8), ident8)]
        good_gen = [('Head | canoe', 'MESH', np.ones(8, np.uint8), gen_head),
                    ('Pin | canoe', 'MESH', np.ones(8, np.uint8), gen_pin),
                    ('Follow cutter', 'FONT', np.ones(8, np.uint8), ident8),
                    ('Follow cutter#2', 'FONT', np.ones(8, np.uint8), ident8)] + grid8
        good_ref = [('Head | canoe', 'MESH', np.ones(8, np.uint8), ref_head),
                    ('Pin | canoe', 'MESH', np.ones(8, np.uint8), ref_pin),
                    ('Follow cutter', 'FONT', np.ones(8, np.uint8), ident8),
                    ('Follow cutter#2', 'FONT', np.ones(8, np.uint8), ident8)]
        rc, proof = run(td, 'pairs-good', [1, 8], good, pair_dir,
                        gen_extra=good_gen, ref_extra=good_ref)
        print('plant pairs good rc', rc, proof['verdict'], proof['judged'])
        assert rc == 0 and proof['verdict'] == 'PASS', proof
        shifted = gen_head.copy(); shifted[:, 0, 3] += 0.01
        dup_shifted = ident8.copy(); dup_shifted[:, 0, 3] += 0.01
        for name, gen_x, want in (
                ('pairs-absent', good_gen[1:], 'kit-geometry-absent'),
                ('pairs-undrawn',
                 [('Head | canoe', 'MESH', np.zeros(8, np.uint8), gen_head)]
                 + good_gen[1:], 'kit-geometry-undrawn'),
                ('pairs-alpha0',
                 [('Head | canoe', 'MESH', np.ones(8, np.uint8), gen_head, 0.0)]
                 + good_gen[1:], 'kit-geometry-alpha'),
                ('pairs-shifted',
                 [('Head | canoe', 'MESH', np.ones(8, np.uint8), shifted)]
                 + good_gen[1:], 'kit-geometry-origin'),
                ('pairs-pin-absent', good_gen[:1] + good_gen[2:],
                 'presence-scale-absent'),
                ('pairs-pin-alpha0',
                 good_gen[:1] + [('Pin | canoe', 'MESH', np.ones(8, np.uint8),
                                  gen_pin, 0.0)] + good_gen[2:],
                 'presence-scale-alpha'),
                ('pairs-dup-shifted',
                 good_gen[:3] + [('Follow cutter#2', 'FONT',
                                  np.ones(8, np.uint8), dup_shifted)] + grid8,
                 'duplicate-not-identical-gen'),
                ('pairs-grid-absent', good_gen[:-1], 'gen-only-absent')):
            rc, proof = run(td, name, [1, 8], good, pair_dir,
                            gen_extra=gen_x, ref_extra=good_ref)
            print('plant', name, 'rc', rc, proof.get('failure_kinds'))
            assert rc == 1 and want in proof['failure_kinds'], proof
        # malformed pair declaration refuses by name (inert-entry plant)
        bad_dir = pair_spec('pairs-bad', [dict(head_e, origin_along='x')])
        rc, proof = run(td, 'pairs-bad', [1, 8], good, bad_dir,
                        gen_extra=good_gen, ref_extra=good_ref)
        print('plant pairs-bad rc', rc, proof.get('input_malformed'))
        assert rc == 2 and 'kit-geometry entry malformed' in \
            proof.get('input_malformed', ''), proof
        # magnitude plants (U6-COMPARE-DECLARATIONS-2 reviewer plant):
        # halved head axis and Pin x3 must FAIL by name, not pass on
        # direction/origin/Gram alone
        halved = gen_head.copy(); halved[:, :, 0] *= 0.5
        pin3 = gen_pin.copy(); pin3[:, :, :3] *= 3.0
        for name, gen_x, want in (
                ('pairs-head-halved',
                 [('Head | canoe', 'MESH', np.ones(8, np.uint8), halved)]
                 + good_gen[1:], 'kit-geometry-magnitude'),
                ('pairs-pin-x3',
                 good_gen[:1] + [('Pin | canoe', 'MESH',
                                  np.ones(8, np.uint8), pin3)]
                 + good_gen[2:], 'presence-scale-magnitude')):
            rc, proof = run(td, name, [1, 8], good, pair_dir,
                            gen_extra=gen_x, ref_extra=good_ref)
            print('plant', name, 'rc', rc, proof.get('failure_kinds'))
            assert rc == 1 and want in proof['failure_kinds'] \
                and any(f['kind'] == want and f['object'].endswith('canoe')
                        for f in proof['failures']), proof
        # unknown channel spelling refuses by name at validation
        unk_dir = pair_spec('channel-unknown',
                            [dict(head_e, channel='kit-geometery')])
        rc, proof = run(td, 'channel-unknown', [1, 8], good, unk_dir,
                        gen_extra=good_gen, ref_extra=good_ref)
        print('plant channel-unknown rc', rc, proof.get('input_malformed'))
        assert rc == 2 and 'channel not in vocabulary' in \
            proof.get('input_malformed', ''), proof
        # bounded residuals: inside span+max passes, above max or outside
        # span FAILs; presence bound caps frames and ref alpha
        resid_e = {'object': 'Resid', 'channel': 'bounded-residual',
                   'kind': 'intended', 'span_gen': [1, 8],
                   'residual_kind': 'colour', 'max_err': 0.0003,
                   'reason': 'selftest plant'}
        pres_e = {'object': 'Pres', 'channel': 'bounded-residual',
                  'kind': 'intended', 'span_gen': [1, 8],
                  'residual_kind': 'presence', 'direction': 'ref-only',
                  'max_frames': 1, 'max_ref_alpha': 0.03,
                  'reason': 'selftest plant'}
        resid_dir = pair_spec('residuals', [resid_e, pres_e])
        resid_ref = [('Resid', 'MESH', np.ones(8, np.uint8), ident8),
                     ('Pres', 'MESH', np.ones(8, np.uint8), ident8, 0.02)]
        pres_gen = np.array([0, 1, 1, 1, 1, 1, 1, 1], np.uint8)
        rc, proof = run(td, 'residuals-good', [1, 8], good, resid_dir,
                        gen_extra=[('Resid', 'MESH', np.ones(8, np.uint8),
                                    ident8, 0.9998),
                                   ('Pres', 'MESH', pres_gen, ident8, 0.02)],
                        ref_extra=resid_ref)
        print('plant residuals within bound rc', rc, proof['verdict'])
        assert rc == 0 and proof['verdict'] == 'PASS', proof
        narrow_dir = pair_spec('residuals-narrow',
                               [dict(resid_e, span_gen=[1, 4]), pres_e])
        for name, spec_dir, gen_x, want in (
                ('residuals-colour-over', resid_dir,
                 [('Resid', 'MESH', np.ones(8, np.uint8), ident8, 0.999),
                  ('Pres', 'MESH', pres_gen, ident8, 0.02)], 'colour'),
                ('residuals-colour-outside-span', narrow_dir,
                 [('Resid', 'MESH', np.ones(8, np.uint8), ident8, 0.9998),
                  ('Pres', 'MESH', pres_gen, ident8, 0.02)], 'colour'),
                ('residuals-presence-over-frames', resid_dir,
                 [('Resid', 'MESH', np.ones(8, np.uint8), ident8, 0.9998),
                  ('Pres', 'MESH',
                   np.array([0, 0, 1, 1, 1, 1, 1, 1], np.uint8),
                   ident8, 0.02)], 'presence-mismatch')):
            rc, proof = run(td, name, [1, 8], good, spec_dir,
                            gen_extra=gen_x, ref_extra=resid_ref)
            print('plant', name, 'rc', rc, proof.get('failure_kinds'))
            assert rc == 1 and want in proof['failure_kinds'], proof
        # presence residual with ref alpha above the bound FAILs
        rc, proof = run(td, 'residuals-presence-alpha', [1, 8], good,
                        resid_dir,
                        gen_extra=[('Resid', 'MESH', np.ones(8, np.uint8),
                                    ident8, 0.9998),
                                   ('Pres', 'MESH', pres_gen, ident8, 0.5)],
                        ref_extra=[resid_ref[0],
                                   ('Pres', 'MESH', np.ones(8, np.uint8),
                                    ident8, 0.5)])
        print('plant residuals-presence-alpha rc', rc,
              proof.get('failure_kinds'))
        assert rc == 1 and 'presence-mismatch' in proof['failure_kinds'], \
            proof
        # malformed bounded-residual declaration refuses by name
        bad_resid = pair_spec('residuals-bad',
                              [dict(resid_e, max_err='x')])
        rc, proof = run(td, 'residuals-bad', [1, 8], good, bad_resid,
                        gen_extra=[], ref_extra=[])
        print('plant residuals-bad rc', rc, proof.get('input_malformed'))
        assert rc == 2 and 'bounded-residual entry malformed' in \
            proof.get('input_malformed', ''), proof
    print('compare_u6 selftest PASS (mf9 intended path, reference-path/off-path/'
          'NaN/out-of-scope/no-mf9/undeclared plants fail by name, retime hold, '
          'gen-only absent/undrawn/alpha-0/alpha-min/partial-span, exact kind, '
          'rotation facing, kit-geometry/presence-scale/duplicate-of/grid '
          'absent/undrawn/alpha-0/shifted plants, halved-head/Pin-x3 '
          'magnitude, unknown channel, bounded-residual plants)')
    return 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    sys.exit(main())
