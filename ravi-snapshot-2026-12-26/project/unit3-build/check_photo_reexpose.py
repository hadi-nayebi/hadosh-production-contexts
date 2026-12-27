"""U3-PHOTO-REEXPOSE proof (plain Python, no Blender): the re-exposed B033
print's map pins sit where the GEN scene puts them.

Usage:
  python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json \
      --gen unit3-build/dump-gen/gen --ref unit3-build/dump-gen/v6
  python3 unit3-build/check_photo_reexpose.py --selftest

Judges (G2, SCREENSHOT-TRACE.md; redo U3-PHOTO-REEXPOSE-2 after
REV-U3-PHOTO-REEXPOSE M1/M2):
- capture frame DERIVED from the v6 dump's shutter-blade motion
  (derive_capture_frame): the blades are the children of Flash in the v6
  parent graph (dump/dump-v6.json), their flat quad is the Blender-evaluated
  mesh bbox (dump/geom-v6.json), their world matrices and the camera
  (matrix, lens, sensor width) come from the v6 evaluated dump. For every
  frame of Flash's drawn span the fraction of the 1280x720 view the blades
  cover is rasterised; capture = the last frame before the blades first enter
  the view = the instant the shutter fires, i.e. the unobstructed view the
  viewer last saw. On v6: 2965-2966 clear, 2967 blades enter, closed most at
  2970, clear again 2975 -> capture 2966. (Old exposure.py peak-4 = 2972 is
  mid-sweep, ~60% covered; it is the known-bad.)
- the whole camera rig is hidden structurally: manifest 'rig' must contain
  every v6 descendant of Flash, B033 and B033 | Photograph (plus the roots)
  that exists in the GEN dump, and 'rig_visibility' must record every rig
  member's EVALUATED hide_render == True at capture after the final frame
  jump; any visible rig member FAILS (known-bad: 2972 with blades visible).
- every manifest pin projected through the manifest camera vs the GEN dump pin
  at the capture frame <= 2 px at 1280x720; image SHAs match the files; blend
  SHA matches the GEN dump header source SHA (a header carrying none FAILs
  by name: the binding would be unproven) --
  directly in the pre-apply state, or through the photo-apply record after
  apply + re-dump (REDO-U3-GEN-C5-PHOTO-CHECK, REV-U3-GEN-C5: the exposure is
  rendered from the pre-apply blend, apply rewrites the blend, and the
  re-dump binds the applied blend, so manifest blend != GEN dump SHA is the
  CORRECT applied state; it is accepted only when the record beside the GEN
  dump's source blend binds both: manifest blend_sha256 ==
  record blend_sha256_before and GEN dump sha256_before ==
  record blend_sha256_after; a missing/malformed record or a wrong
  before/after FAILs by name, so this check stays re-runnable at the
  code-done state instead of invalidating itself). Every SHA in the
  binding must first be a non-empty string on BOTH sides of each
  equality: two missing/empty/non-SHA values compare equal and would
  otherwise PASS the unproven binding vacuously
  (REV-REDO-U3-GEN-C5-PHOTO-CHECK).
Refuses by name (never passes) when the capture frame is outside the GEN dump
range, a pin is missing/extra/non-finite, or evidence is empty.
Limit: horizontal sensor fit assumed (Blender AUTO on a landscape frame);
photo_reexpose.py refuses a VERTICAL fit in Blender.
Exit 0 PASS, 1 FAIL/REFUSE.
"""
import argparse, hashlib, json, math, os, sys

import numpy as np

PX_TOL = 2.0
RES = (1280, 720)


def load_dump(prefix):
    h = json.load(open(prefix + '.json'))
    nf, no = h['n_frames'], len(h['keys'])
    mw = np.memmap(prefix + '.mw.f32', dtype='<f4', mode='r').reshape(nf, no, 3, 4)
    pres = np.memmap(prefix + '.pres.u8', dtype='u1', mode='r').reshape(nf, no)
    return h, mw, pres, {k: i for i, k in enumerate(h['keys'])}


def drawn_span(h, mw, pres, idx, name):
    i = idx[name]
    sc = np.linalg.norm(np.asarray(mw[:, i, :3, :3], float), axis=2).max(1)
    f = np.where((pres[:, i] == 1) & (sc > 1e-3))[0]
    if len(f) == 0:
        return None
    return int(f[0]) + h['frames'][0], int(f[-1]) + h['frames'][0]


def project(cam_matrix, lens_mm, sensor_w_mm, point):
    """Blender camera: looks down -Z, +X right, +Y up. Horizontal sensor fit
    (1280x720 landscape). Returns (px, py) or None behind the camera."""
    m = np.asarray(cam_matrix, float)
    if m.shape != (4, 4) or not np.all(np.isfinite(m)):
        return None
    p = np.append(np.asarray(point, float), 1.0)
    c = np.linalg.inv(m) @ p
    if c[2] >= -1e-9 or not np.all(np.isfinite(c)):
        return None
    f = lens_mm / sensor_w_mm
    return ((0.5 + f * c[0] / -c[2]) * RES[0], (0.5 - f * RES[0] / RES[1] * c[1] / -c[2]) * RES[1])


HERE = os.path.dirname(os.path.abspath(__file__))
REF_GRAPH = os.path.join(HERE, 'dump', 'dump-v6.json')
REF_GEOM = os.path.join(HERE, 'dump', 'geom-v6.json')
RIG_ROOTS = ('Flash', 'B033', 'B033 | Photograph')
GRID = (320, 180)   # 4 px cells at 1280x720: a blade edge entering the view by >4 px counts


def ref_parents(graph_path=REF_GRAPH):
    """name -> parent name, from the Blender dump of the v6 scene."""
    d = json.load(open(graph_path))
    out = {}

    def walk(o):
        if isinstance(o, dict):
            if 'name' in o and 'parent' in o and 'type' in o:
                out[o['name']] = o['parent']
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    return out


def descendants(parents, root):
    out, frontier = set(), [root]
    while frontier:
        x = frontier.pop()
        kids = [n for n, p in parents.items() if p == x and n not in out]
        out.update(kids)
        frontier.extend(kids)
    return out


def ref_rig(graph_path=REF_GRAPH):
    """Structural rig: the roots and every descendant (never a name list)."""
    parents = ref_parents(graph_path)
    rig = set()
    for r in RIG_ROOTS:
        if r not in parents:
            raise ValueError('rig root %r not in reference graph' % r)
        rig.add(r)
        rig |= descendants(parents, r)
    return rig, parents


def _channel(h, prefix, name):
    i = h['channels'].index(name)
    ch = np.memmap(prefix + '.ch.f32', dtype='<f4', mode='r').reshape(h['n_frames'], len(h['channels']))
    return ch[:, i]


def _cover(polys):
    """Fraction of the view covered by the union of projected convex quads
    (pixel coords at 1280x720), on a GRID raster of pixel centres."""
    xs = (np.arange(GRID[0]) + 0.5) * RES[0] / GRID[0]
    ys = (np.arange(GRID[1]) + 0.5) * RES[1] / GRID[1]
    X, Y = np.meshgrid(xs, ys)
    hit = np.zeros(X.shape, bool)
    for poly in polys:
        inside = np.ones(X.shape, bool)
        sgn = None
        n = len(poly)
        area = sum(poly[k][0] * poly[(k + 1) % n][1] - poly[(k + 1) % n][0] * poly[k][1] for k in range(n))
        if abs(area) < 1e-9:
            continue
        sgn = 1.0 if area > 0 else -1.0
        for k in range(n):
            (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % n]
            inside &= sgn * ((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)) >= 0
        hit |= inside
    return float(hit.mean())


def derive_capture_frame(ref_prefix, graph_path=REF_GRAPH, geom_path=REF_GEOM):
    """Returns (frame, table) where table = [(frame, coverage)] over Flash's
    drawn span. Raises ValueError (refuse by name) when the motion does not
    give a clear firing instant."""
    h, mw, pres, idx = load_dump(ref_prefix)
    rig, parents = ref_rig(graph_path)
    blades = sorted(descendants(parents, 'Flash'))
    if not blades:
        raise ValueError('Flash has no children in the reference graph (no blades)')
    geom = json.load(open(geom_path))['meshes']
    quads = {}
    for b in blades:
        g = geom.get(b)
        if not g or not g.get('evaluated'):
            raise ValueError('no evaluated mesh bbox for blade %r' % b)
        lo, hi = g['evaluated']['bbox_min'], g['evaluated']['bbox_max']
        if not all(math.isfinite(v) for v in lo + hi):
            raise ValueError('blade %r bbox not finite' % b)
        if (hi[2] - lo[2]) > 0.05 * min(hi[0] - lo[0], hi[1] - lo[1]):
            raise ValueError('blade %r is not a flat XY plate; quad model does not hold' % b)
        z = 0.5 * (lo[2] + hi[2])
        quads[b] = [(lo[0], lo[1], z), (hi[0], lo[1], z), (hi[0], hi[1], z), (lo[0], hi[1], z)]
    span = drawn_span(h, mw, pres, idx, 'Flash')
    if span is None:
        raise ValueError('Flash never drawn in reference dump')
    lens = _channel(h, ref_prefix, 'camera|lens')
    sensor = _channel(h, ref_prefix, 'camera|sensor_width')
    ci = idx[h['camera_key_exact']]
    f0 = h['frames'][0]
    table = []
    for f in range(span[0], span[1] + 1):
        cam = np.vstack([np.asarray(mw[f - f0, ci], float), [0, 0, 0, 1]])
        polys = []
        for b in blades:
            i = idx[b]
            if pres[f - f0, i] != 1:
                continue
            M = np.vstack([np.asarray(mw[f - f0, i], float), [0, 0, 0, 1]])
            if np.linalg.norm(M[:3, :3], axis=0).max() <= 1e-3:
                continue
            pts = []
            for c in quads[b]:
                w = (M @ np.append(c, 1.0))[:3]
                pr = project(cam, float(lens[f - f0]), float(sensor[f - f0]), w)
                if pr is None:
                    pts = None
                    break
                pts.append(pr)
            if pts is None:
                raise ValueError('blade %r corner behind camera at frame %d' % (b, f))
            polys.append(pts)
        table.append((f, round(_cover(polys), 4)))
    if table[0][1] > 0:
        raise ValueError('blades already in view at Flash span start %d (coverage %.3f); '
                         'no unobstructed firing instant' % table[0])
    first_cover = next((f for f, c in table if c > 0), None)
    if first_cover is None:
        raise ValueError('blades never enter the view in span %s; shutter motion not found' % (span,))
    return first_cover - 1, table


def blend_binding_problems(manifest, gen_header, apply_record='discover'):
    """Blend-SHA binding between the exposure manifest and the GEN dump.

    Pre-apply: manifest blend_sha256 == GEN dump sha256_before directly.
    Applied (apply rewrote the blend, re-dump binds the applied blend): the
    two differ, and the binding is proven through the photo-apply record --
    manifest blend == record blend_sha256_before AND GEN dump sha ==
    record blend_sha256_after. apply_record='discover' reads the record
    kit/photo_apply.py writes beside the GEN dump's source blend
    (<source>.photo-apply.json); a dict is judged as given (selftest
    plants); None means explicitly no record. Every other shape FAILs by
    name. A GEN dump header carrying no sha256_before FAILs by name: every
    sealed dump header carries one, and without it the binding is unproven.
    The same non-empty-string guard applies to the manifest blend_sha256
    and to each record SHA compared: equal missing/empty/non-SHA values
    on both sides of an equality must never PASS vacuously."""
    gen_sha = gen_header.get('sha256_before') if isinstance(gen_header, dict) else None
    if not isinstance(gen_sha, str) or not gen_sha:
        return ['FAIL: GEN dump header carries no sha256_before (%r); the blend '
                'binding is unproven' % (gen_sha,)]
    manifest_sha = manifest.get('blend_sha256') if isinstance(manifest, dict) else None
    if not isinstance(manifest_sha, str) or not manifest_sha:
        return ['FAIL: manifest carries no blend_sha256 (%r); the blend '
                'binding is unproven' % (manifest_sha,)]
    if manifest_sha == gen_sha:
        return []
    record, record_name = apply_record, 'photo-apply record'
    if apply_record == 'discover':
        source = gen_header.get('source')
        if not isinstance(source, str) or not source:
            return ['FAIL: manifest blend_sha256 %r != GEN dump source sha256 %r and the '
                    'GEN dump header names no source blend to find a photo-apply record '
                    'beside' % (manifest_sha, gen_sha)]
        record_name = source + '.photo-apply.json'
        try:
            record = json.load(open(record_name))
        except (OSError, ValueError) as e:
            return ['FAIL: manifest blend_sha256 %r != GEN dump source sha256 %r and no '
                    'readable photo-apply record at %s binds them (%s)'
                    % (manifest_sha, gen_sha, record_name, e)]
    if record is None:
        return ['FAIL: manifest blend_sha256 %r != GEN dump source sha256 %r and no '
                'photo-apply record binds them' % (manifest_sha, gen_sha)]
    if not isinstance(record, dict):
        return ['FAIL: %s is not a JSON object (%r); it cannot bind manifest '
                'blend_sha256 %r to GEN dump source sha256 %r'
                % (record_name, type(record).__name__, manifest_sha, gen_sha)]
    problems = []
    before = record.get('blend_sha256_before')
    if not isinstance(before, str) or not before:
        problems.append('FAIL: %s carries no blend_sha256_before (%r); the blend '
                        'binding is unproven' % (record_name, before))
    elif before != manifest_sha:
        problems.append('FAIL: %s blend_sha256_before %r != manifest blend_sha256 %r '
                        '(the exposure was not rendered from the blend this record '
                        'applied to)' % (record_name, before, manifest_sha))
    after = record.get('blend_sha256_after')
    if not isinstance(after, str) or not after:
        problems.append('FAIL: %s carries no blend_sha256_after (%r); the blend '
                        'binding is unproven' % (record_name, after))
    elif after != gen_sha:
        problems.append('FAIL: %s blend_sha256_after %r != GEN dump source sha256 %r '
                        '(the GEN dump was not taken from the blend this record '
                        'produced)' % (record_name, after, gen_sha))
    return problems


def judge(manifest, gen_prefix, ref_prefix, manifest_dir, graph_path=REF_GRAPH, geom_path=REF_GEOM,
          apply_record='discover'):
    """Returns (ok, problems, rows). Pure over files; selftest feeds temp data."""
    problems, rows = [], []
    pins = manifest.get('pins_world') or {}
    if not pins:
        return False, ['REFUSE: manifest has no pins (empty evidence)'], rows
    for name, loc in pins.items():
        if (not isinstance(loc, (list, tuple)) or len(loc) != 3
                or not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                           and math.isfinite(v) for v in loc)):
            problems.append('REFUSE: pin %r loc not 3 finite numbers: %r' % (name, loc))
    if problems:
        return False, problems, rows
    if manifest.get('photograph_parent') is not None:
        problems.append('FAIL: photograph_parent %r, print must be a world object'
                        % (manifest.get('photograph_parent'),))
    try:
        want_frame, table = derive_capture_frame(ref_prefix, graph_path, geom_path)
    except (ValueError, KeyError) as e:
        return False, problems + ['REFUSE: capture frame not derivable from reference: %s' % e], rows
    if manifest.get('capture_frame') != want_frame:
        cov = dict(table).get(manifest.get('capture_frame'))
        problems.append('FAIL: capture_frame %r != %d (last frame before the shutter blades enter '
                        'the view; blade coverage at %r = %s)'
                        % (manifest.get('capture_frame'), want_frame, manifest.get('capture_frame'), cov))
    frame = manifest.get('capture_frame')
    gh, gmw, gpres, gidx = load_dump(gen_prefix)
    f0, f1 = gh['frames']
    if not isinstance(frame, int) or not (f0 <= frame <= f1):
        return False, problems + ['REFUSE: capture frame %r outside GEN dump range %d-%d '
                                  '(dump the chunk containing it first)' % (frame, f0, f1)], rows
    problems += blend_binding_problems(manifest, gh, apply_record)
    dump_pins = {k for k in gidx if k.startswith('Map pin | ')}
    if set(pins) != dump_pins:
        problems.append('FAIL: pin set mismatch manifest-only %s dump-only %s'
                        % (sorted(set(pins) - dump_pins), sorted(dump_pins - set(pins))))
    try:
        want_rig, _ = ref_rig(graph_path)
    except ValueError as e:
        return False, problems + ['REFUSE: %s' % e], rows
    rig = manifest.get('rig')
    vis = manifest.get('rig_visibility')
    if not isinstance(rig, list) or not rig or not isinstance(vis, dict) or not vis:
        problems.append('REFUSE: manifest has no rig / rig_visibility (empty evidence)')
    else:
        need = sorted(n for n in want_rig if n in gidx)
        missing = [n for n in need if n not in rig]
        if missing:
            problems.append('FAIL: rig misses structural members %s (v6 descendants of %s present in GEN)'
                            % (missing, list(RIG_ROOTS)))
        absent = sorted(n for n in want_rig if n not in gidx)
        if absent:
            problems.append('REFUSE: v6 rig members %s absent from GEN dump' % absent)
        for n in sorted(set(rig) | set(vis)):
            v = vis.get(n)
            if not isinstance(v, dict) or v.get('hide_render_eval') is not True:
                problems.append('FAIL: rig object %r visible or unrecorded at capture (%r)' % (n, v))
    for name in sorted(set(pins) & dump_pins):
        i = gidx[name]
        dump_loc = np.asarray(gmw[frame - f0, i, :, 3], float)
        a = project(manifest['camera_matrix_world'], manifest['lens_mm'],
                    manifest['sensor_width_mm'], pins[name])
        b = project(manifest['camera_matrix_world'], manifest['lens_mm'],
                    manifest['sensor_width_mm'], dump_loc)
        if a is None or b is None:
            problems.append('FAIL: %r does not project (behind camera)' % name)
            continue
        px = math.hypot(a[0] - b[0], a[1] - b[1])
        world = float(np.linalg.norm(np.asarray(pins[name], float) - dump_loc))
        rows.append((name, round(px, 4), round(world, 6)))
        if px > PX_TOL:
            problems.append('FAIL: %r pin %.3f px from GEN dump (tol %.1f), world %.4f u'
                            % (name, px, PX_TOL, world))
    for tag, img in (manifest.get('images') or {}).items():
        path = os.path.join(manifest_dir, img.get('path', ''))
        if not os.path.exists(path):
            problems.append('REFUSE: image %s missing at %s' % (tag, path))
            continue
        digest = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        if digest != img.get('sha256'):
            problems.append('FAIL: image %s sha256 mismatch (stale or swapped file)' % tag)
    if not manifest.get('images'):
        problems.append('REFUSE: manifest names no images')
    return not problems, problems, rows


def selftest():
    """Planted shapes on the real v6 dump (v6 as its own GEN stand-in; pins,
    blades and camera all come from the Blender-evaluated dump, nothing is
    modelled): the honest manifest passes; each known-bad fails/refuses by
    name, including the round-1 shape (capture 2972 with blades visible, rig
    from a name list)."""
    import tempfile
    ref = os.path.join(HERE, 'dump-gen', 'v6')
    h, mw, pres, idx = load_dump(ref)
    frame, table = derive_capture_frame(ref)
    pins = {k: np.asarray(mw[frame - 1, idx[k], :, 3], float).tolist()
            for k in idx if k.startswith('Map pin | ')}
    ci = idx[h['camera_key_exact']]
    cam = np.vstack([np.asarray(mw[frame - 1, ci], float), [0, 0, 0, 1]]).tolist()
    rig = sorted(ref_rig()[0])
    with tempfile.TemporaryDirectory(prefix='photo-reexpose-selftest-') as tmp:
        img = os.path.join(tmp, 'B033-exposure-final.png')
        open(img, 'wb').write(b'planted')
        base = {'capture_frame': frame, 'photograph_parent': None, 'pins_world': pins,
                'camera_matrix_world': cam, 'lens_mm': 35.0, 'sensor_width_mm': 36.0,
                'blend_sha256': h['sha256_before'],
                'rig': rig, 'rig_visibility': {n: {'hide_render_eval': True} for n in rig},
                'images': {'final': {'path': os.path.basename(img),
                                     'sha256': hashlib.sha256(b'planted').hexdigest()}}}

        def copy():
            return json.loads(json.dumps(base))
        cases = [('honest', base, True, {})]
        m = copy()
        for k in m['pins_world']:
            m['pins_world'][k][0] += 0.05     # old-position shape: 5 cm off
        cases.append(('shifted-pins', m, False, {}))
        m = copy(); m['pins_world']['Map pin | canoe'][0] = float('nan')
        cases.append(('nan-pin', m, False, {}))
        m = copy(); m['pins_world'] = {}
        cases.append(('empty-pins', m, False, {}))
        m = copy(); m['capture_frame'] = frame - 30
        cases.append(('wrong-frame', m, False, {}))
        m = copy(); m['images']['final']['sha256'] = '0' * 64
        cases.append(('swapped-image', m, False, {}))
        m = copy(); m['photograph_parent'] = 'Camera | Wide → Tray'
        cases.append(('camera-parented-print', m, False, {}))
        # round-1 known-bad: stale peak-4 frame with the blades left visible
        m = copy(); m['capture_frame'] = 2972
        m['rig_visibility']['Shutter blade']['hide_render_eval'] = False
        m['rig_visibility']['Shutter blade.001']['hide_render_eval'] = False
        cases.append(('stale-2972-blades-visible', m, False, {}))
        m = copy(); m['capture_frame'] = 2972
        cases.append(('stale-2972-frame-only', m, False, {}))
        m = copy(); m['rig_visibility']['Shutter blade']['hide_render_eval'] = False
        cases.append(('blade-visible-right-frame', m, False, {}))
        # round-1 name list: print root, B033, Flash, Photo |*, Viewfinder corner*
        names = [n for n in rig if n in ('B033 | Photograph', 'B033', 'Flash')
                 or n.startswith(('Photo |', 'Viewfinder corner'))]
        m = copy(); m['rig'] = names
        m['rig_visibility'] = {n: {'hide_render_eval': True} for n in names}
        cases.append(('rig-from-name-list', m, False, {}))
        m = copy(); m['rig_visibility'] = {}
        cases.append(('rig-visibility-empty', m, False, {}))
        m = copy(); del m['rig']
        cases.append(('rig-missing', m, False, {}))
        m = copy(); m['rig_visibility']['Tag | 01'] = {'hide_render_eval': 1}
        cases.append(('visibility-truthy-not-bool', m, False, {}))
        m = copy(); m['rig_visibility']['Ink | 01'] = True
        cases.append(('visibility-bare-bool', m, False, {}))
        # applied binding (REDO-U3-GEN-C5-PHOTO-CHECK): manifest blend is the
        # pre-apply blend, GEN dump binds the applied blend; only the record
        # binding both (before == manifest, after == GEN dump) passes.
        pre, applied = 'b' * 64, h['sha256_before']
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-honest-record', m, True,
                      {'apply_record': {'blend_sha256_before': pre,
                                        'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-wrong-before', m, False,
                      {'apply_record': {'blend_sha256_before': 'c' * 64,
                                        'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-wrong-after', m, False,
                      {'apply_record': {'blend_sha256_before': pre,
                                        'blend_sha256_after': 'd' * 64}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-swapped-before-after', m, False,
                      {'apply_record': {'blend_sha256_before': applied,
                                        'blend_sha256_after': pre}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-no-record', m, False, {'apply_record': None}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-missing-after', m, False,
                      {'apply_record': {'blend_sha256_before': pre}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-not-object', m, False,
                      {'apply_record': 'photo-apply'}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-bool-before', m, False,
                      {'apply_record': {'blend_sha256_before': True,
                                        'blend_sha256_after': applied}}))
        # vacuous equalities (REV-REDO-U3-GEN-C5-PHOTO-CHECK): manifest
        # blend and record before both missing/empty/non-SHA compare
        # equal; each must FAIL by name, never PASS unproven.
        m = copy(); del m['blend_sha256']
        cases.append(('both-before-missing', m, False,
                      {'apply_record': {'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = ''
        cases.append(('both-before-empty', m, False,
                      {'apply_record': {'blend_sha256_before': '',
                                        'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = 7
        cases.append(('both-before-int', m, False,
                      {'apply_record': {'blend_sha256_before': 7,
                                        'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = ['x']
        cases.append(('both-before-list', m, False,
                      {'apply_record': {'blend_sha256_before': ['x'],
                                        'blend_sha256_after': applied}}))
        # record-side guard alone: honest manifest, empty/non-SHA record SHA
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-empty-before', m, False,
                      {'apply_record': {'blend_sha256_before': '',
                                        'blend_sha256_after': applied}}))
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-empty-after', m, False,
                      {'apply_record': {'blend_sha256_before': pre,
                                        'blend_sha256_after': ''}}))
        # discovery: no record beside the v6 source blend -> FAIL by name
        m = copy(); m['blend_sha256'] = pre
        cases.append(('applied-record-undiscoverable', m, False, {}))
        # derivation known-bads on planted reference files
        geom = json.load(open(REF_GEOM))
        g2 = json.loads(json.dumps(geom))
        for b in ('Shutter blade', 'Shutter blade.001'):
            e = g2['meshes'][b]['evaluated']
            e['bbox_min'][1], e['bbox_max'][1] = -2.0, 2.0     # tall blades: in view at span start
        gp = os.path.join(tmp, 'geom-tall.json'); json.dump(g2, open(gp, 'w'))
        cases.append(('blades-in-view-at-start', base, False, {'geom_path': gp}))
        g3 = json.loads(json.dumps(geom)); del g3['meshes']['Shutter blade']
        gp3 = os.path.join(tmp, 'geom-noblade.json'); json.dump(g3, open(gp3, 'w'))
        cases.append(('blade-bbox-missing', base, False, {'geom_path': gp3}))
        graph = json.load(open(REF_GRAPH))
        gs = json.dumps(graph).replace('"parent": "Flash"', '"parent": null')
        grp = os.path.join(tmp, 'graph-noblades.json'); open(grp, 'w').write(gs)
        cases.append(('flash-without-children', base, False, {'graph_path': grp}))
        ok_all = True
        for name, man, want, kw in cases:
            ok, problems, rows = judge(man, ref, ref, tmp, **kw)
            verdict = 'PASS' if ok == want else 'SELFTEST-FAIL'
            if ok != want:
                ok_all = False
            print('%s %-28s judge=%s want=%s pins=%d %s' % (verdict, name, ok, want, len(rows),
                                                           problems[:1]))
        print('capture', frame, 'coverage', table)
        print('SELFTEST', 'PASS' if ok_all else 'FAIL', len(cases), 'cases')
        return 0 if ok_all else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest'); ap.add_argument('--gen'); ap.add_argument('--ref')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.manifest and a.gen and a.ref):
        ap.error('--manifest, --gen and --ref required (or --selftest)')
    manifest = json.load(open(a.manifest))
    ok, problems, rows = judge(manifest, a.gen, a.ref, os.path.dirname(os.path.abspath(a.manifest)))
    for name, px, world in rows:
        print('%-24s %.4f px  %.6f u' % (name, px, world))
    for p in problems:
        print(p)
    print('PHOTO-REEXPOSE CHECK', 'PASS' if ok else 'FAIL', 'pins', len(rows))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
