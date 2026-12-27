"""U4-COMPARE-GATE-AUDIO: every-frame compare of the Unit 4 GEN scene against the Blender-produced v3 dump.

Ported from unit3-build/compare_gen_u3.py (Unit 3 as built, U3-COMPARE-HARDEN-2) -- same model,
same hardening; only the unit-specific inputs change:
  * reference = unit4-build/dump/v3 (Picture-04-Ravi-v3.blend, 1,962 frames), spec dir =
    unit4-build/spec (override with --spec DIR; the pin passes the same args as Unit 3's).
  * every spec file the compare reads (intended-differences, leaders, arrows, boats_map, sets,
    look) and the reference sdna-<ref>.json are loaded inside the input guard: a missing or
    malformed one refuses by name (input-malformed), never a traceback.
  * boat arrowhead names (v3 'Arrowhead.0NN' -> GEN 'Arrowhead | <boat>') are DERIVED from the
    reference dump's own parentage (sdna-<ref>.json: parent == 'Head | <boat>') for every boat in
    arrows.json map_arrows, instead of Unit 3's typed table (v3 adds the cutter, Arrowhead.015,
    and Arrowhead/.001/.014 are axis heads, not boat heads). Every map_arrows boat must get exactly
    one mapping (FAIL by name); a drawn v3 Arrowhead.NNN with no mapping FAILs by name.
  * the reference header's `unreadable` channels (10, all from f1865, C3 only) are NOT exempted:
    a GEN range touching them FAILs closed by name (non-finite / channel), so C3 needs an owner
    decision; C1/C2 never touch them.
  * head-geometry dispatch (U4-COMPARE-FIX): a declared head (axis-head-size-lift /
    arrow-world-size) is judged only as a boat head ('Arrowhead | <boat>', boat in
    arrows.json map_arrows) or a history rod head ('Arrowhead | <rod>', rod in
    history_axis). Unit 4 also declares same-name axis heads GEN keeps unrenamed
    ('Arrowhead' = B036 speed-axis head, drawn f58-514; 'Arrowhead.001' / '.014',
    'History | Arrow' / 'Size | Arrow' / 'Speed | Arrow' cones): no judge and no
    declared dims exist for them, so each drawn one FAILs once by name
    (head-geometry-refused, object + GEN name + entry + drawn-frame count) instead
    of crashing on the missing ' | ' (U4-GEN-C1 IndexError) or silently skipping
    its geometry. The declaration owner gives them a judge or a built name.

Usage: python3 unit4-build/compare_gen_u4.py DUMPDIR --gen gen --ref unit4-build/dump/v3 --out PROOF.json
  * a presence value other than 0/1 (dumper's 255 = unreadable) FAILs by name (presence-unreadable).
Exit 0 = PASS, 1 = FAIL.

--- Unit 3 model notes (unchanged; read 'v6' as the reference dump, here v3) ---
U3-GEN-BUILD: every-frame compare of the Unit 3 GEN scene against the Blender-produced v6 dump.

Usage: python3 unit3-build/compare_gen_u3.py DUMPDIR --gen gen --ref v6 --out PROOF.json
Exit 0 = PASS, 1 = FAIL. The pin (draft/u3/compare.json) passes exactly these args.

Both dumps come from unit1-build/gen_proof_dump.py (depsgraph evaluated). The GEN dump may live in
its own directory (unit3-build/dump-gen/gen.*); --ref may name a path prefix (unit3-build/dump/v6).

Model (Unit 2 lesson, U2-COMPARE-BLINDSPOT): judge every DRAWN object's world matrix and object
colour on every frame of the GEN dump range. Drawn = render presence AND world scale > 1e-3
(kit/chunk_scope's rule): v6 hides by scaling to 1e-5 with hide_render False, GEN hides with
hide_render, so presence alone compares the hiding mechanism, not the picture. EMPTYs are not
judged: their rendered descendants are judged individually, so a moved parent shows in every child. The camera is judged
in pixels (projected reference points), because a rig reproduces the reference camera to ~0.03 px,
not to matrix equality.

Declared differences are DATA in unit3-build/spec/intended-differences.json:
  built_names  v6 name -> GEN name for objects the kit rebuilds (arrowheads, leaders). The GEN
               object is judged against the v6 object it replaces; where the entry also declares
               a geometry change (axis-head-size-lift / arrow-world-size: standard head dims,
               seated on the tray) the head is judged by that declared geometry instead of matrix
               equality: the arrow rig's draw-on scales (axial q, cross-section p) equal v6's
               on every frame, the head base rides the shaft end, axis = rod axis, settled cone
               length/base from arrows.json head_dims, lowest point >= tray.
  replaced_by  v6 rendered keys the GEN build replaces with kit objects (grid lines, rods, leader
               threads): each replacement is listed and must exist in GEN; the v6 key is not
               matrix-judged. Anything rendered in v6 in range that is neither in GEN nor declared
               here FAILS by name; anything rendered in GEN that v6 does not have and is not
               declared FAILS by name. No silent drops either way.
  entries whose span does not touch the GEN range are not judged (later chunks judge them).

Finite guard (REV-U3-COMPARE-NAN-FIX): every drawn rendered key on both sides must carry a finite
world matrix and colour on every frame of the GEN range, whatever branch or declaration covers it.

Hardening (U3-COMPARE-HARDEN, Dec 26 2026; REV-U3-GEN-BUILD archive + REV-U3-GEN-C6 plant):
  declarations   shape-validated, refused by name: a replaced_by entry with an empty (or non-list)
                 replacement list silently dropped the v6 key; objects as a string substring-matched;
                 a garbage span judged nothing. An entry with objects=[] judges nothing and is named
                 in the proof's declared_unjudged, never silent.
  presence       a presence difference is covered only by an entry that declares it
                 (presence_difference: true, e.g. the linked sign) or a judge branch; any other
                 entry covering presence was a silent exemption (leader thread dropped a frame
                 PASSed). presence_judged: true judges presence outright (bead, leaders).
                 judge + presence_difference on one entry refuses by name (the judge branch
                 judges presence, the difference exempts it). removed_v6 / must_not_draw_gen
                 are validated as lists of names like every other declaration field (a string
                 iterated as characters PASSed; an int trace-backed with no FAIL proof).
                 The sign's declared proof is judged outright: drawn in GEN every frame of its
                 span at y > 3.5, whatever v6 does -- absent from both sides PASSed before
                 (U3-COMPARE-HARDEN-2, REV-U3-COMPARE-HARDEN plants).
  judge branch   an entry may declare judge {kind: time-shift, shift_frames: N}: its objects'
                 presence/matrix/colour on frame f are judged against v6 frame f-N (a retimed
                 emphasis pulse / exit). Unknown kinds refuse by name: a declared difference is
                 judged by its declared transform or not at all, never exempted. Other kinds
                 (face-camera, scale-warp) are added by the job that builds that change, with
                 its parameters, in the same edit that fills the entry.
  camera         lens/sensor/shift are read from each dump's camera channels and judged equal
                 every frame; projection uses each side's own lens. (Was: _chan stub returned
                 None and 35 mm was hardcoded both sides, so a lens change PASSed.)
  channels       what matrix/colour/presence cannot see, judged from ch.f32: shared non-look
                 channels by exact name every frame (curve bevel trim, FONT body_hash, shape
                 keys, deforming-mesh geo summary, light energy/colour, camera clip); a one-sided
                 non-look channel whose owner is drawn and undeclared FAILs by name; look
                 (material node) params judged through spec/look.json's owner/path/index mapping
                 to both dumps' channel names (GEN all-NaN = material absent from the chunk,
                 counted in declared_unjudged; partial NaN FAILs). Unmapped look channels and
                 GEN sz_fade (opacity mechanism; v6 fades are look alpha, judged above; GEN
                 fade timing is judged by the fades checks) are counted in declared_unjudged.
"""
import argparse, json, math, os, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'unit4-build', 'spec')   # --spec overrides (main sets the global)
TOL = 2e-5          # world-matrix element tolerance (same as builder composition COMP_TOL)
COL_TOL = 1e-4
CAM_PX = 0.05       # camera projected-point tolerance (Unit 2 U2-CAM-RIG)
RENDERED = ('MESH', 'FONT', 'CURVE', 'LIGHT')


def err(v):
    """Every error value fails closed on non-finite input: abs(nan) > tol is False, so a NaN
    object colour once PASSed this judge (REV-U3-GEN-BUILD). Non-finite error = inf = FAIL."""
    v = float(v)
    return v if math.isfinite(v) else float('inf')


def _finite_num(v):
    """A declared JSON number: int/float, never bool, finite (a huge int is
    not finite here -- math.isfinite raises OverflowError on it)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:
        return False


def _axis_err(vec, ref_vec):
    """Max component difference of two axis vectors, normalised. A degenerate or non-finite
    vector on either side is inf (FAIL by name), never a vacuous 0: dividing by max(norm, eps)
    would let a zero reference axis pass against a zero GEN axis."""
    n, rn = float(np.linalg.norm(vec)), float(np.linalg.norm(ref_vec))
    if not (math.isfinite(n) and math.isfinite(rn)) or n <= 1e-12 or rn <= 1e-12:
        return float('inf')
    return err(np.abs(vec / n - ref_vec / rn).max())


def load(prefix):
    h = json.load(open(prefix + '.json'))
    NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
    out = {}
    for key, suffix, dtype, shape in (
            ('mw', '.mw.f32', '<f4', (NF, NO, 3, 4)), ('col', '.col.f32', '<f4', (NF, NO, 4)),
            ('pres', '.pres.u8', 'u1', (NF, NO)), ('ch', '.ch.f32', '<f4', (NF, NC))):
        raw = np.fromfile(prefix + suffix, dtype=dtype)
        want = int(np.prod(shape)) if shape else 0
        if raw.size != want:
            raise ValueError('%s%s has %d values, header shape %s wants %d'
                             % (prefix, suffix, raw.size, shape, want))
        out[key] = raw.reshape(shape).astype(float) if dtype == '<f4' else raw.reshape(shape)
    return h, out


def _is_str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) and x.strip() == x and x for x in v)


def validate_decl(decl, fails, gf0):
    """Declaration shape, refused by name (U3-COMPARE-HARDEN). Returns
    (built, replaced, entries, unjudged_entry_ids) with invalid pieces excluded
    from judging, so their objects fall back to plain judging (fail-closed)."""
    built, replaced, entries, unjudged = {}, {}, [], []
    if not isinstance(decl, dict):
        fails.append((gf0, 'intended-differences', 'declaration-shape', 'not an object'))
        return built, replaced, entries, unjudged
    raw_built = decl.get('built_names')
    if not isinstance(raw_built, dict):
        fails.append((gf0, 'built_names', 'declaration-shape', 'missing or not an object'))
    else:
        for k, v in raw_built.items():
            if k.startswith('_'):
                continue
            if not (isinstance(v, str) and v.strip() == v and v):
                fails.append((gf0, k, 'built-name-shape', repr(v)))
            else:
                built[k] = v
    raw_replaced = decl.get('replaced_by')
    if not isinstance(raw_replaced, dict):
        fails.append((gf0, 'replaced_by', 'declaration-shape', 'missing or not an object'))
    else:
        for k, v in raw_replaced.items():
            if k.startswith('_'):
                continue
            if not _is_str_list(v) or not v:
                fails.append((gf0, k, 'replaced-by-empty',
                              'replacement list %r: an empty or non-list entry silently '
                              'drops the v6 key' % (v,)))
            else:
                replaced[k] = v
    raw_entries = decl.get('differences')
    if not isinstance(raw_entries, list):
        fails.append((gf0, 'differences', 'declaration-shape', 'missing or not a list'))
        return built, replaced, entries, unjudged
    seen_ids = set()
    for e in raw_entries:
        if not isinstance(e, dict) or not (isinstance(e.get('id'), str) and e['id']):
            fails.append((gf0, 'differences', 'declaration-shape', 'entry without id: %r' % (e,)))
            continue
        eid = e['id']
        bad = []
        if eid in seen_ids:
            bad.append('duplicate id')
        seen_ids.add(eid)
        if not _is_str_list(e.get('objects')):
            bad.append('objects %r is not a list of names' % (e.get('objects'),))
        span = e.get('span')
        m = re.fullmatch(r'(\d+)-(\d+)', span) if isinstance(span, str) else None
        if not m or int(m.group(1)) > int(m.group(2)):
            bad.append('span %r is not lo-hi' % (span,))
        for flag in ('presence_judged', 'presence_difference'):
            if flag in e and not isinstance(e[flag], bool):
                bad.append('%s %r is not a bool' % (flag, e[flag]))
        if e.get('presence_judged') and e.get('presence_difference'):
            bad.append('presence_judged and presence_difference contradict')
        for field in ('removed_v6', 'must_not_draw_gen'):
            if field in e and not _is_str_list(e[field]):
                bad.append('%s %r is not a list of names' % (field, e[field]))
        if e.get('judge') is not None and e.get('presence_difference'):
            bad.append('judge and presence_difference contradict: a judge branch '
                       'judges presence against the shifted frame, a presence '
                       'difference exempts it')
        judge = e.get('judge')
        if judge is not None:
            if not isinstance(judge, dict) or judge.get('kind') != 'time-shift':
                bad.append('judge %r: unknown kind (only time-shift is implemented; '
                           'add the kind with the job that builds the change)' % (judge,))
            elif not (isinstance(judge.get('shift_frames'), int)
                      and not isinstance(judge.get('shift_frames'), bool)
                      and judge['shift_frames'] != 0):
                bad.append('judge shift_frames %r is not a non-zero int'
                           % (judge.get('shift_frames'),))
            elif not e.get('objects'):
                bad.append('judge declared with objects=[] judges nothing')
        if bad:
            for b in bad:
                fails.append((gf0, eid, 'declaration-shape', b))
            continue
        entries.append(e)
        if not e['objects']:
            unjudged.append(eid)
    return built, replaced, entries, unjudged


def _chan_owner(name):
    """Owner key of a non-look channel name (owner may itself contain '|')."""
    name = re.sub(r'\|(bevel_start|bevel_end|body_hash|energy|color[012])$', '', name)
    name = re.sub(r'\|sk\|[^|]*$', '', name)
    return re.sub(r'\|geo\|(n|cx|cy|cz|ex|ey|ez)$', '', name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dumpdir'); ap.add_argument('--gen', required=True)
    ap.add_argument('--ref', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--spec', default=None, help='spec dir (default unit4-build/spec)')
    a = ap.parse_args()
    global SPEC
    if a.spec:
        SPEC = os.path.abspath(a.spec)
    gen_prefix = os.path.join(a.dumpdir, a.gen)
    ref_prefix = a.ref if os.path.exists(a.ref + '.json') else os.path.join(a.dumpdir, a.ref)
    try:
        gh, g = load(gen_prefix); rh, r = load(ref_prefix)
        decl = json.load(open(os.path.join(SPEC, 'intended-differences.json')))
        _ls = json.load(open(os.path.join(SPEC, 'leaders.json')))
        arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))
        _bm = json.load(open(os.path.join(SPEC, 'boats_map.json')))['boats']
        hub = json.load(open(os.path.join(SPEC, 'sets.json')))['grid']['instance']['origin']
        _rd, _rb = os.path.split(ref_prefix)
        ref_sdna = json.load(open(os.path.join(_rd, 'sdna-%s.json' % _rb)))['objects']
        if not isinstance(ref_sdna, dict):
            raise ValueError('sdna objects is not an object')
        hist = {x['id']: x for x in arrows['history_axis']}
        map_items = {x['id']: x for x in arrows['map_arrows']['items']}
        boats_map = {b['boat']: b for b in _bm}
    except Exception as exc:   # malformed/missing input refuses by name, never a traceback PASS
        proof = {'job': 'U4-COMPARE', 'verdict': 'FAIL', 'n_fails': 1, 'frames': [0, 0],
                 'gen_sha256': None, 'ref_source_sha256': None, 'judged': {},
                 'camera_worst_px': None,
                 'fails': [[0, 'input', 'input-malformed', '%s: %s' % (type(exc).__name__, exc)]]}
        with open(a.out, 'w') as fh:
            json.dump(proof, fh, indent=1)
        print('U4-COMPARE FAIL input-malformed', exc)
        return 1
    gen_keys = {k: i for i, k in enumerate(gh['keys'])}
    ref_keys = {k: i for i, k in enumerate(rh['keys'])}
    gf0, gf1 = gh['frames']; rf0, rf1 = rh['frames']
    frames = list(range(gf0, gf1 + 1))
    fails = []          # (frame, key, kind, detail)
    judged = {'matrix': 0, 'presence': 0, 'colour': 0, 'head_geometry': 0, 'camera_px': 0}
    built, replaced, entries, unjudged_entries = validate_decl(decl, fails, gf0)
    declared_unjudged = {'entries': unjudged_entries}

    def gidx(f): return f - gf0
    def ridx(f): return f - rf0
    def drawn_mask(h, d):
        sc = np.linalg.norm(d['mw'][:, :, :3, :3], axis=2).max(2)
        # non-finite scale counts as drawn, so it is judged (and fails) instead of hidden
        return (d['pres'] == 1) & ((sc > 1e-3) | ~np.isfinite(sc))
    gdrawn, rdrawn = drawn_mask(gh, g), drawn_mask(rh, r)
    # U4 port: a presence value other than 0/1 is UNREADABLE (gen_proof_dump writes 255 where it
    # could not read a key; v3 f1865+). drawn_mask reads it as hidden, so an unreadable key would
    # silently drop out of every judge: FAIL by name on each rendered key, either side, in range.
    judged['presence_readable'] = 0
    for side, h, d, f0, keys in (('gen', gh, g, gf0, gen_keys), ('ref', rh, r, rf0, ref_keys)):
        lo_, hi_ = gf0 - f0, gf1 - f0 + 1
        for name, i in keys.items():
            if h['types'][name] not in RENDERED:
                continue
            pv = d['pres'][lo_:hi_, i]
            judged['presence_readable'] += int(pv.size)
            badp = (pv != 0) & (pv != 1)
            if badp.any():
                fb = np.nonzero(badp)[0]
                fails.append((int(fb[0]) + gf0, name, 'presence-unreadable',
                              '%s presence value %d on %d frame(s): unreadable, never judged as hidden'
                              % (side, int(pv[fb[0]]), len(fb))))
    def present(h, d, f, i):
        fi = (f - h['frames'][0])
        m = gdrawn if h is gh else rdrawn
        return 0 <= fi < h['n_frames'] and bool(m[fi, i])

    # head-geometry entries: v6 heads whose declared difference is the standard head geometry
    head_entries = {}
    for e in entries:
        if e['id'] in ('axis-head-size-lift', 'arrow-world-size'):
            for o in e['objects']:
                head_entries[o] = e
    leader_objects = set()
    for e in entries:
        if e['id'] == 'leader-rig-ends':
            leader_objects = set(e['objects'])
    leaders_spec = {}
    for it in (_ls.get('items') or []) + (_ls.get('more_items') or []):
        leaders_spec[it['id']] = it

    def leader_fail(f, name):
        it = leaders_spec.get(name)
        if it is None:
            return 'no leaders.json item'
        M = g['mw'][gidx(f), gen_keys[name]]
        start = M[:3, 3]
        axis = M[:3, 1]; length = float(np.linalg.norm(axis))
        if not math.isfinite(length):
            return 'leader ends non-finite'
        if length <= 1e-9:
            return 'zero length'
        end = start + axis
        errs = {}
        for tag, pt, spec_end in (('start', start, it['from']), ('end', end, it['to'])):
            anchor = spec_end['obj']
            if anchor not in gen_keys:
                return 'anchor %r missing' % anchor
            A = np.vstack([g['mw'][gidx(f), gen_keys[anchor]], [0, 0, 0, 1]])
            want = (A @ np.append(spec_end['local'], 1.0))[:3]
            errs[tag] = err(np.linalg.norm(pt - want))
        # radius is baked into the mesh (unit_cylinder_y(radius)); object scale must stay 1 in X/Z
        errs['radius'] = err(max(abs(float(np.linalg.norm(M[:3, 0])) - 1.0), abs(float(np.linalg.norm(M[:3, 2])) - 1.0)))
        bad = {k: round(v, 6) for k, v in errs.items() if v > (0.05 if k == 'radius' else 2e-3)}
        return ('leader ends %s' % bad) if bad else None

    sign_objects = set()
    for e in entries:
        if e['id'] == 'workshop-sign-linked':
            sign_objects = set(e['objects'])
    # The sign's declared proof is judged outright (U3-COMPARE-HARDEN-2): drawn in
    # GEN on every frame of the entry span at the back of the workshop (y > 3.5),
    # whatever v6 does. Judging it only inside the presence-difference branch let
    # a sign absent from BOTH sides PASS with 0 frames judged (presence equal,
    # sign-place never ran) -- Hadi's rule is the sign never disappears.
    judged['sign'] = 0
    for e in entries:
        if e['id'] != 'workshop-sign-linked':
            continue
        slo, shi = (int(x) for x in e['span'].split('-'))
        for name in e['objects']:
            genname = built.get(name, name)
            absent, misplaced = [], []
            for f in frames:
                if not slo <= f <= shi:
                    continue
                judged['sign'] += 1
                if genname not in gen_keys or not gdrawn[gidx(f), gen_keys[genname]]:
                    absent.append(f)
                elif not g['mw'][gidx(f), gen_keys[genname]][1, 3] > 3.5:
                    misplaced.append(f)
            if absent:
                fails.append((absent[0], name, 'sign-absent',
                              'sign not drawn in GEN on %d of %d span frame(s) in range; '
                              'declared drawn every frame at the back of the workshop'
                              % (len(absent), sum(1 for f in frames if slo <= f <= shi))))
            if misplaced:
                fails.append((misplaced[0], name, 'sign-place',
                              'y<=3.5 on %d span frame(s), first y=%.3f'
                              % (len(misplaced),
                                 g['mw'][gidx(misplaced[0]), gen_keys[genname]][1, 3])))
    bead_objects = set()
    for e in entries:
        if e['id'] == 'bead-on-arrow':
            bead_objects = set(e['objects'])

    def bead_fail(f, name):
        """U3-BEAD-ON-ARROW: the bead rides the built speedboat arrow, seated at hub
        height where v6 sat lower, so matrix equality would judge the lift as a defect
        and a bead left at the v6 height (off the GEN shaft) as correct. Judged by
        geometry instead: GEN position = GEN shaft tail + GEN axis x the v6
        along-distance (from the v6 Vector origin along the v6 shaft axis) + up x the
        v6 height above its hub; GEN basis = axis/perp/up frame x v6 basis norms.
        Presence is judged separately (the entry declares presence_judged), so a bead
        missing on a drawn frame still FAILs."""
        for need, keys in (('Shaft | speedboat', gen_keys), ('Shaft | speedboat', ref_keys),
                           ('Vector | speedboat', ref_keys)):
            if need not in keys:
                return '%r missing' % need
        Sm = g['mw'][gidx(f), gen_keys['Shaft | speedboat']]
        tail = Sm[:3, 3]; axis = Sm[:3, 0]
        n = float(np.linalg.norm(axis))
        if not math.isfinite(n) or n <= 1e-12:
            return 'bead geometry shaft axis degenerate'
        axis = axis / n
        Vm_shaft = r['mw'][ridx(f), ref_keys['Shaft | speedboat']]
        vaxis = Vm_shaft[:3, 2]; vn = float(np.linalg.norm(vaxis))
        if not math.isfinite(vn) or vn <= 1e-12:
            return 'bead geometry v6 shaft axis degenerate'
        vaxis = vaxis / vn
        hub = r['mw'][ridx(f), ref_keys['Vector | speedboat']][:3, 3]
        Bm = g['mw'][gidx(f), gen_keys[name]]; Vm = r['mw'][ridx(f), ref_keys[name]]
        along = float(np.dot(Vm[:3, 3] - hub, vaxis))
        want_pos = tail + axis * along + np.array([0.0, 0.0, Vm[2, 3] - hub[2]])
        perp = np.array([-axis[1], axis[0], 0.0])
        scales = np.linalg.norm(Vm[:3, :3], axis=0)
        want_basis = np.column_stack([axis * scales[0], perp * scales[1],
                                      np.array([0.0, 0.0, scales[2]])])
        errs = {'pos': float(np.linalg.norm(Bm[:3, 3] - want_pos)),
                'basis': float(np.abs(Bm[:3, :3] - want_basis).max())}
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: round(v, 6) for k, v in errs.items() if v > 1e-3}
        return ('bead geometry %s' % bad) if bad else None
    hist_place = arrows.get('history_axis_placement', {})

    # --- boat arrowheads (U3-C3-MAP-ARROWS-PREP, Dec 26 2026): v6 cone name -> GEN name, derived from
    # the v6 dump parentage (sdna-v6.json objects: Arrowhead.0NN parent == 'Head | <boat>'), checked
    # against settled head positions. Declared here while intended-differences.json is owned by the
    # lines fix; a built_names entry there for the same v6 name must agree, else FAIL by name. Every
    # map_arrows boat must have exactly one mapping, and a drawn v6 Arrowhead.NNN with no mapping
    # FAILs by name below -- never a KeyError, never silently unjudged (REV-U3-GEN-BUILD archive 4).
    # U4: derived from the reference dump's parentage, never typed (rule 1); only boats the
    # spec builds as map arrows are mapped.
    BOAT_BUILT_NAMES = {}
    for _k, _o in sorted(ref_sdna.items()):
        _par = _o.get('parent') if isinstance(_o, dict) else None
        if (re.fullmatch(r'Arrowhead(\.\d+)?', _k) and isinstance(_par, str)
                and _par.startswith('Head | ') and _par[len('Head | '):] in map_items):
            BOAT_BUILT_NAMES[_k] = 'Arrowhead | ' + _par[len('Head | '):]
    mapped_boats = []
    for v6name, genname in sorted(BOAT_BUILT_NAMES.items()):
        boat = genname.split('| ', 1)[1] if genname.startswith('Arrowhead | ') else None
        if boat not in map_items:
            fails.append((gf0, v6name, 'boat-built-name-unknown-boat', genname)); continue
        if v6name in built and built[v6name] != genname:
            fails.append((gf0, v6name, 'boat-built-name-conflict',
                          'intended-differences %r vs compare %r' % (built[v6name], genname))); continue
        mapped_boats.append(boat)
        built.setdefault(v6name, genname)
    for boat in sorted(map_items):
        if mapped_boats.count(boat) != 1:
            fails.append((gf0, boat, 'boat-no-built-name',
                          'map_arrows boat has %d built_names mappings' % mapped_boats.count(boat)))

    def head_judge(v6name, genname):
        """Which geometry judge a declared head gets, by GEN name shape alone
        (U4-COMPARE-FIX). Returns ('boat', boat), ('rod', rod_id), or
        (None, refusal detail naming the object): every other shape -- no ' | '
        (same-name axis head), wrong prefix, empty/padded suffix, a suffix that
        is neither a map_arrows boat nor a history_axis rod -- is refused by
        name, never crashed on and never silently unjudged."""
        prefix = 'Arrowhead | '
        if not isinstance(genname, str) or not genname.startswith(prefix):
            return None, ('declared head %r has GEN name %r: not %r<boat|rod>, so no '
                          'head judge applies; declare its geometry or a built name'
                          % (v6name, genname, prefix))
        suffix = genname[len(prefix):]
        if suffix in map_items:
            return 'boat', suffix
        if suffix in hist:
            return 'rod', suffix
        return None, ('declared head %r has GEN name %r: suffix %r is neither a '
                      'map_arrows boat nor a history_axis rod; declare its geometry '
                      'or a built name' % (v6name, genname, suffix))

    def head_geometry_fail(f, v6name, genname):
        """Declared standard head, judged through its draw-on, not as a static arrow.

        Rig grammar (kit/arrow_layer, anim.json History vector scale keys, same keys v6 carries):
        the Vector root scales anisotropically -- local X by the draw-on fraction q (0 -> 1 over
        the grow), local Y/Z by the cross-section pop p (1e-5 -> 1 in 3 frames, then 1). So on a
        grow frame the evaluated cone is head_len*q long and base_d*p across: a squat cone at the
        shaft end, exactly as v6 draws it. What must hold every drawn frame: q and p equal v6's
        own basis scales (v6 head local Z = axial, X/Y = cross-section), shaft length =
        (length - head_len)*q, head base on the rod axis at the shaft end, cone tip at
        tail + length*q, axis = rod axis, cone seated (lowest point >= tray). At q = p = 1 these
        are the declared settled dims (head_len = 8.5*shaft_d capped, base = 0.80*head_len).
        Returns None, ('fail', detail) for measured geometry, or ('refused', detail)
        when the shape/inputs have no judge (reported once per object by the caller)."""
        kind, rod_id = head_judge(v6name, genname)
        if kind != 'rod':
            return 'refused', (rod_id if kind is None else
                               'declared head %r GEN name %r is a boat head, not a rod head'
                               % (v6name, genname))
        rod = 'Rod | ' + rod_id
        for need, keys in ((genname, gen_keys), (rod, gen_keys), (v6name, ref_keys)):
            if need not in keys:
                return 'refused', 'declared head %r: %r missing from dump' % (v6name, need)
        rod_spec = hist[rod_id] if isinstance(hist[rod_id], dict) else {}
        missing = [k for k in ('shaft_d', 'length', 'surface_z')
                   if not isinstance(rod_spec.get(k), (int, float))
                   or isinstance(rod_spec.get(k), bool)
                   or not math.isfinite(rod_spec[k])]
        if missing:
            return 'refused', ('declared head %r: history_axis rod %r lacks finite %s'
                               % (v6name, rod_id, missing))
        # nested declaration this judge dereferences (REV-U4-COMPARE-FIX): a declared
        # placement must carry start/end as finite pairs, else refused by name --
        # never a KeyError/TypeError with no verdict. No placement entry at all
        # stays undeclared (relative geometry only), as before.
        if not isinstance(hist_place, dict):
            return 'refused', ('declared head %r: history_axis_placement is not an '
                               'object, so rod %r placement cannot be judged'
                               % (v6name, rod_id))
        place = hist_place.get(rod_id)
        if rod_id in hist_place:
            def _pair(v):
                return (isinstance(v, (list, tuple)) and len(v) == 2
                        and all(_finite_num(x) for x in v))
            if not isinstance(place, dict) or not _pair(place.get('start')) \
                    or not _pair(place.get('end')) \
                    or list(place['start']) == list(place['end']):
                return 'refused', ('declared head %r: history_axis_placement rod %r '
                                   'lacks start/end finite pairs with distinct ends '
                                   '(got %r)' % (v6name, rod_id, place))
        shaft_d = rod_spec['shaft_d']; length = rod_spec['length']
        head_len = min(8.5 * shaft_d, 0.35 * length); base_d = 0.80 * head_len
        Rm = g['mw'][gidx(f), gen_keys[rod]]; Hm = g['mw'][gidx(f), gen_keys[genname]]
        Vm = r['mw'][ridx(f), ref_keys[v6name]]
        # GEN head local +X = arrow direction; Rod origin = tail, basis X = shaft length;
        # Arrowhead origin = cone base centre, tip at +head_len in local X (mesh-baked dims).
        axis = Rm[:3, 0] / max(np.linalg.norm(Rm[:3, 0]), 1e-12)
        shaft_len = float(np.linalg.norm(Rm[:3, 0]))
        q = float(np.linalg.norm(Hm[:3, 0]))        # axial draw-on fraction
        p = float(np.linalg.norm(Hm[:3, 1]))        # cross-section pop
        haxis = Hm[:3, 0] / max(q, 1e-12)
        base_c = Hm[:3, 3]
        tip = Rm[:3, 3] + axis * length * q
        errs = {
            'axis': float(np.abs(haxis - axis).max()),
            'base_off_axis': float(np.linalg.norm((base_c - Rm[:3, 3]) - axis * np.dot(base_c - Rm[:3, 3], axis))),
            'base_at_shaft_end': abs(float(np.dot(base_c - Rm[:3, 3], axis)) - shaft_len),
            'tip_gap': float(np.linalg.norm((base_c + haxis * head_len * q) - tip)),
            'shaft_len': abs(shaft_len - (length - head_len) * q),
            'axial_scale_vs_v6': abs(q - float(np.linalg.norm(Vm[:3, 2]))),
            'cross_scale_vs_v6': abs(p - float(np.linalg.norm(Vm[:3, 0]))),
            'cross_z_vs_y': abs(float(np.linalg.norm(Hm[:3, 2])) - p),
            'rod_cross_vs_v6': abs(float(np.linalg.norm(Rm[:3, 1])) - float(np.linalg.norm(Vm[:3, 0]))),
        }
        # absolute placement (a whole-arrow shift must fail, not just head-vs-rod relations);
        # place was validated above when declared:
        if rod_id in hist_place:
            sx, sy = place['start']; ex, ey = place['end']
            want_tail = np.array([sx, sy, rod_spec['surface_z'] + base_d / 2.0])
            want_axis = np.array([ex - sx, ey - sy, 0.0]); want_axis = want_axis / np.linalg.norm(want_axis)
            errs['tail_pos'] = float(np.linalg.norm(Rm[:3, 3] - want_tail))
            errs['axis_vs_placement'] = float(np.abs(axis - want_axis).max())
        low = base_c[2] - (base_d / 2.0) * p
        if not math.isfinite(low) or low < rod_spec['surface_z'] - 1e-4:
            errs['sunk'] = rod_spec['surface_z'] - low
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('fail', 'head geometry %s' % bad) if bad else None

    def boat_plan_refusal(boat):
        """Why boat_plan cannot run for this boat, or None (U4-COMPARE-FIX): a
        missing/malformed declaration refuses by name, never a KeyError."""
        e = map_items.get(boat)
        if not isinstance(e, dict):
            return 'boat %r missing from arrows.json map_arrows' % boat
        missing = [k for k in ('shaft_d', 'length', 'surface_z')
                   if not isinstance(e.get(k), (int, float))
                   or isinstance(e.get(k), bool) or not math.isfinite(e[k])]
        if missing:
            return 'boat %r map_arrows entry lacks finite %s' % (boat, missing)
        b = boats_map.get(boat)
        if not isinstance(b, dict) or not isinstance(b.get('angle_deg'), (int, float)) \
                or isinstance(b.get('angle_deg'), bool) \
                or not math.isfinite(b['angle_deg']):
            return 'boat %r missing finite angle_deg in boats_map.json' % boat
        # nested/other declaration inputs boat_plan dereferences (REV-U4-COMPARE-FIX):
        # clearance arithmetic and overlap['factor'] for a static overlap. A declared
        # overlap must be a dict with timing static|episode (kit arrow_seat vocabulary;
        # an unknown timing would silently drop the factor), and a static factor must
        # be finite -- else refused by name, never a KeyError/TypeError. Overlap None
        # or absent stays undeclared, as before.
        if 'clearance' in e and not _finite_num(e['clearance']):
            return 'boat %r map_arrows entry lacks finite clearance' % boat
        ov = e.get('overlap')
        if ov is not None:
            if not isinstance(ov, dict):
                return 'boat %r overlap is not an object (got %r)' % (boat, ov)
            if ov.get('timing') not in ('static', 'episode'):
                return ('boat %r overlap timing %r is not static|episode'
                        % (boat, ov.get('timing')))
            if ov['timing'] == 'static' and not _finite_num(ov.get('factor')):
                return ('boat %r static overlap lacks finite factor (got %r)'
                        % (boat, ov.get('factor')))
        return None

    def boat_plan(boat):
        """Declared boat arrow geometry: standard head (static overlap factor applied), tail at the
        hub on the seat height, axis from the story angle. One source: arrows.json + boats_map.json.
        Callers check boat_plan_refusal first."""
        e = map_items[boat]
        ov = e.get('overlap')
        factor = ov['factor'] if ov and ov.get('timing') == 'static' else 1.0
        hl = min(8.5 * e['shaft_d'], 0.35 * e['length']) * factor
        hb = 0.80 * min(8.5 * e['shaft_d'], 0.35 * e['length']) * factor
        ang = math.radians(boats_map[boat]['angle_deg'])
        axis = np.array([math.cos(ang), math.sin(ang), 0.0])
        tail = np.array([hub[0], hub[1], e['surface_z'] + hb / 2.0 + e.get('clearance', 0.0)])
        return e, hl, hb, axis, tail

    def boat_shaft_fail(f, boat):
        """GEN shaft construction differs from v6 (origin at the tail, basis X = drawn shaft length,
        radius baked) so it is judged by geometry, not matrix equality: tail at the hub seat, axis =
        v6's own shaft axis (basis Z normalised) on that frame, cross-section basis 1, drawn-length
        fraction equal to v6's (shaft basis Z / length) on every drawn frame. The axis is judged
        against v6, never the story angle: a heading episode turns the arrow off its story angle
        (speedboat f3706-3847, -61.0 to -37.6 deg, deviation max 0.3079) and a correct GEN build
        of it FAILed the story-angle judge while a heading frozen at the story angle PASSed
        (U3-COMPARE-EPISODE-AXIS, Dec 26 2026). Outside episodes v6 sits on the story angle, so
        the two judges coincide there."""
        refusal = boat_plan_refusal(boat)
        if refusal:
            return refusal
        shaft = 'Shaft | ' + boat
        for need, keys in ((shaft, gen_keys), (shaft, ref_keys)):
            if need not in keys:
                return 'boat shaft %r missing from dump' % need
        e, hl, hb, axis, tail = boat_plan(boat)
        Sm = g['mw'][gidx(f), gen_keys[shaft]]
        Vm = r['mw'][ridx(f), ref_keys[shaft]]
        drawn = float(np.linalg.norm(Sm[:3, 0]))
        errs = {
            'tail_pos': float(np.linalg.norm(Sm[:3, 3] - tail)),
            'shaft_axis': _axis_err(Sm[:3, 0], Vm[:3, 2]),
            # cross-section basis = root pop (Vector scale 1e-5 -> 1 over the first 2 drawn frames),
            # equal to v6's shaft cross basis on every frame, 1.0 once settled
            'shaft_cross': max(abs(float(np.linalg.norm(Sm[:3, 1])) - float(np.linalg.norm(Vm[:3, 0]))),
                               abs(float(np.linalg.norm(Sm[:3, 2])) - float(np.linalg.norm(Vm[:3, 1])))),
            'drawn_fraction_vs_v6': abs(drawn / (e['length'] - hl)
                                        - float(np.linalg.norm(Vm[:3, 2])) / e['length']) * e['length'],
        }
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('boat shaft geometry %s' % bad) if bad else None

    def boat_head_fail(f, boat, v6name):
        """GEN cone (origin = base centre, local +X = axis, mesh dims = declared head) judged through
        its pop: base on the GEN shaft end (tail + GEN shaft basis X, which is GEN axis x drawn),
        axis = v6's shaft axis on that frame (heading episodes, see boat_shaft_fail), basis pop
        equal to v6's head basis scale on every drawn frame, cone seated on the tray. Settled dims
        are the declared head_len/base_d (static overlap factor included, e.g. canoe/kayak x0.826
        in C3 as in v6). Returns None, ('fail', detail), or ('refused', detail)
        like head_geometry_fail."""
        refusal = boat_plan_refusal(boat)
        if refusal:
            return 'refused', 'declared head %r: %s' % (v6name, refusal)
        shaft = 'Shaft | ' + boat
        for need, keys in ((shaft, gen_keys), (shaft, ref_keys),
                           ('Arrowhead | ' + boat, gen_keys), (v6name, ref_keys)):
            if need not in keys:
                return 'refused', 'declared head %r: %r missing from dump' % (v6name, need)
        e, hl, hb, axis, tail = boat_plan(boat)
        Sm = g['mw'][gidx(f), gen_keys[shaft]]
        Hm = g['mw'][gidx(f), gen_keys['Arrowhead | ' + boat]]
        Vm = r['mw'][ridx(f), ref_keys[v6name]]
        Vm_shaft = r['mw'][ridx(f), ref_keys[shaft]]
        p = float(np.linalg.norm(Hm[:3, 1]))
        errs = {
            'head_axis': _axis_err(Hm[:3, 0], Vm_shaft[:3, 2]),
            'base_at_shaft_end': float(np.linalg.norm(Hm[:3, 3] - (tail + Sm[:3, 0]))),
            'pop_vs_v6': abs(p - float(np.linalg.norm(Vm[:3, 0]))),
            'cross_z_vs_y': abs(float(np.linalg.norm(Hm[:3, 2])) - p),
            'axial_vs_pop': abs(float(np.linalg.norm(Hm[:3, 0])) - p),
        }
        low = Hm[2, 3] - (hb / 2.0) * p
        if not math.isfinite(low) or low < e['surface_z'] - 1e-4:
            errs['sunk'] = e['surface_z'] - low
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('fail', 'boat head geometry %s' % bad) if bad else None

    # --- finite guard, independent of every branch below (REV-U3-COMPARE-NAN-FIX must-fix):
    # some drawn objects get no error computed (presence difference declared, e.g. the sign drawn
    # in GEN but hidden in v6; replaced_by replacements judged by existence only; GEN-only declared
    # objects). A NaN there must still FAIL. Every DRAWN rendered key on both sides, every frame of
    # the GEN range: world matrix and object colour all finite, else one FAIL per key by name.
    judged['finite'] = 0
    for side, h, d, m, f0 in (('gen', gh, g, gdrawn, gf0), ('ref', rh, r, rdrawn, rf0)):
        lo, hi = gf0 - f0, gf1 - f0 + 1
        for name, i in (gen_keys if side == 'gen' else ref_keys).items():
            if h['types'][name] not in RENDERED:
                continue
            dm = m[lo:hi, i]
            if not dm.any():
                continue
            judged['finite'] += int(dm.sum())
            bad = dm & ~(np.isfinite(d['mw'][lo:hi, i]).all(axis=(1, 2)) &
                         np.isfinite(d['col'][lo:hi, i]).all(axis=1))
            if bad.any():
                fb = np.nonzero(bad)[0]
                fails.append((int(fb[0]) + gf0, name, 'non-finite',
                              '%s matrix/colour non-finite on %d drawn frame(s)' % (side, len(fb))))

    # --- story-order removals (U3-NO-ZAXIS-LEADER, Hadi Dec 26 2026 01:02/01:05): a difference entry may declare
    # `removed_v6` (v6 keys the story removes) and `must_not_draw_gen` (GEN keys the story forbids, e.g. the Z
    # spindle before the Z axis is introduced). Judged, never exempted: each such name drawn in GEN on ANY frame of
    # the range FAILs; a removed_v6 name absent from v6 FAILs (stale entry).
    removed_v6, forbid_gen = set(), set()
    for e in entries:
        removed_v6.update(e.get('removed_v6', [])); forbid_gen.update(e.get('must_not_draw_gen', []))
    judged['removed'] = 0
    for name in sorted(removed_v6):
        if name not in ref_keys:
            fails.append((gf0, name, 'removed-not-in-v6', 'stale removed_v6 entry'))
    for name in sorted(removed_v6 | forbid_gen):
        judged['removed'] += 1
        if name in gen_keys and gdrawn[:, gen_keys[name]].any():
            fb = np.nonzero(gdrawn[:, gen_keys[name]])[0]
            fails.append((int(fb[0]) + gf0, name, 'drawn-but-removed', 'drawn on %d GEN frame(s)' % len(fb)))

    # --- declared judge branches (U3-COMPARE-HARDEN): object -> entry with a judge declaration
    judge_entries = {}
    for e in entries:
        if e.get('judge'):
            for o in e['objects']:
                if o in judge_entries:
                    fails.append((gf0, o, 'declaration-shape',
                                  'two judge entries cover one object'))
                judge_entries[o] = e
    judged['judged_difference'] = 0

    # --- every rendered v6 key present in range: judged, mapped, or declared replaced
    declared_gen = set()
    for v6name, genname in built.items():
        declared_gen.add(genname)
    for v6name, gens in replaced.items():
        declared_gen.update(gens)
    head_refused = {}   # name -> [first drawn frame, drawn frames, refusal detail]
    for name, ri in ref_keys.items():
        if rh['types'][name] not in RENDERED:
            continue
        pres_frames = [f for f in frames if rdrawn[f - rf0, ri]]
        genname0 = built.get(name, name)
        if not pres_frames and name not in judge_entries and not (
                genname0 in gen_keys and gdrawn[:, gen_keys[genname0]].any()):
            continue   # drawn on neither side in range: nothing to judge
        # (drawn in GEN only still enters: the linked sign is drawn in GEN and
        # scale-hidden in v6, so a ref-only gate never judged it at all)
        if name in removed_v6:              # judged above: must not be drawn in GEN
            continue
        if name in replaced:
            for gn in replaced[name]:
                if gn not in gen_keys:
                    fails.append((pres_frames[0] if pres_frames else gf0, name, 'replacement-missing', gn))
            continue
        genname = built.get(name, name)
        if genname not in gen_keys:
            kind = ('boat-arrowhead-no-built-name' if re.fullmatch(r'Arrowhead\.\d+', name)
                    else 'missing-in-gen')
            fails.append((pres_frames[0] if pres_frames else gf0, name, kind, genname)); continue
        gi = gen_keys[genname]
        for f in frames:
            je = judge_entries.get(name)
            je = je if (je is not None and _span(je, f)) else None
            rf = f - je['judge']['shift_frames'] if je else f
            if je and not (rf0 <= rf <= rf1):
                fails.append((f, name, 'judge-shift-range',
                              'shifted ref frame %d outside v6 %d-%d' % (rf, rf0, rf1)))
                continue
            rp = present(rh, r, rf, ri); gp = present(gh, g, f, gi)
            judged['presence'] += 1
            if rp != gp:
                # presence may differ only where an entry DECLARES the difference
                # (presence_difference) for this object+frame; any other entry covering
                # presence was a silent exemption (U3-COMPARE-HARDEN)
                covered = any(name in e['objects'] and _span(e, f)
                              and e.get('presence_difference')
                              for e in entries)
                if not covered:
                    fails.append((f, name, 'presence', 'ref %s gen %s' % (rp, gp)))
                # a covered sign difference is still judged on the GEN side by
                # the sign loop above (drawn every span frame, y > 3.5)
                continue
            if not rp:
                continue
            if je:
                judged['judged_difference'] += 1
                judged['matrix'] += 1
                e = err(np.abs(g['mw'][gidx(f), gi] - r['mw'][ridx(rf), ri]).max())
                if e > TOL:
                    fails.append((f, name, 'matrix',
                                  'judged time-shift %+d err %.3e'
                                  % (je['judge']['shift_frames'], e)))
                judged['colour'] += 1
                ce = err(np.abs(g['col'][gidx(f), gi] - r['col'][ridx(rf), ri]).max())
                if ce > COL_TOL:
                    fails.append((f, name, 'colour', 'judged time-shift err %.3e' % ce))
                continue
            if name in leader_objects:
                judged['leader'] = judged.get('leader', 0) + 1
                why = leader_fail(f, name)
                if why:
                    fails.append((f, name, 'leader-ends', why))
            elif name in sign_objects:
                pass   # judged outright by the sign loop above, every span frame
            elif name in bead_objects:
                judged['bead'] = judged.get('bead', 0) + 1
                why = bead_fail(f, name)
                if why:
                    fails.append((f, name, 'bead-geometry', why))
            elif name.startswith('Shaft | ') and name.split('| ', 1)[1] in map_items:
                judged['boat_arrow'] = judged.get('boat_arrow', 0) + 1
                why = boat_shaft_fail(f, name.split('| ', 1)[1])
                if why:
                    fails.append((f, name, 'boat-shaft-geometry', why))
            elif name in head_entries and genname in gen_keys and _span(head_entries[name], f):
                judged['head_geometry'] += 1
                kind, who = head_judge(name, genname)
                if kind == 'boat':
                    why = boat_head_fail(f, who, name)
                elif kind == 'rod':
                    why = head_geometry_fail(f, name, genname)
                else:
                    why = ('refused', '%s (entry %s)' % (who, head_entries[name]['id']))
                if why and why[0] == 'refused':
                    # one named refusal per object, with its drawn-frame count
                    # (flushed after the loop), not one fail per frame
                    rec = head_refused.setdefault(name, [f, 0, why[1]])
                    rec[1] += 1
                elif why:
                    fails.append((f, name, 'head-geometry', why[1]))
            else:
                judged['matrix'] += 1
                e = err(np.abs(g['mw'][gidx(f), gi] - r['mw'][ridx(f), ri]).max())
                if e > TOL:
                    fails.append((f, name, 'matrix', 'err %.3e' % e))
            judged['colour'] += 1
            ce = err(np.abs(g['col'][gidx(f), gi] - r['col'][ridx(f), ri]).max())
            if ce > COL_TOL:
                fails.append((f, name, 'colour', 'err %.3e' % ce))

    for name in sorted(head_refused):
        first, count, detail = head_refused[name]
        fails.append((first, name, 'head-geometry-refused',
                      '%s; drawn on %d frame(s) in range, geometry not judged '
                      'until declared' % (detail, count)))

    # --- every rendered GEN key present in range must be declared or in v6
    for name, gi in gen_keys.items():
        if gh['types'][name] not in RENDERED:
            continue
        if not gdrawn[:, gi].any():
            continue
        if name in declared_gen or name in ref_keys:
            continue
        fails.append((gf0, name, 'undeclared-in-gen', ''))

    # --- channels (U3-COMPARE-HARDEN): what matrix/colour/presence cannot see.
    # Shared non-look channels judged by exact name every frame; one-sided non-look
    # channel of a drawn, undeclared owner FAILs by name; look params judged through
    # spec/look.json's owner/path/index mapping to both dumps' channel names.
    judged['channels'] = 0; judged['look'] = 0
    gchan = {c: i for i, c in enumerate(gh['channels'])}
    rchan = {c: i for i, c in enumerate(rh['channels'])}
    glo, rlo = 0, gf0 - rf0
    for name in sorted(set(gchan) & set(rchan)):
        if name.startswith('look|'):
            continue
        gv = g['ch'][glo:glo + len(frames), gchan[name]]
        rv = r['ch'][rlo:rlo + len(frames), rchan[name]]
        judged['channels'] += len(frames)
        tol = 0.0 if name.endswith('|body_hash') or name.endswith('|geo|n') else 1e-4
        bad = ~np.isfinite(gv) | ~np.isfinite(rv) | (np.abs(gv - rv) > tol)
        if bad.any():
            fb = np.nonzero(bad)[0]
            fails.append((int(fb[0]) + gf0, name, 'channel',
                          'gen/ref channel differs or non-finite on %d frame(s)' % len(fb)))
    declared_names = set(built) | set(built.values()) | set(replaced)
    for gens in replaced.values():
        declared_names.update(gens)
    for e in entries:
        declared_names.update(e['objects'])
        declared_names.update(e.get('removed_v6') or [])
        declared_names.update(e.get('must_not_draw_gen') or [])
    owner_missing = 0
    for side, h, d, m, keys, other in (
            ('gen', gh, g, gdrawn, gen_keys, rchan), ('ref', rh, r, rdrawn, ref_keys, gchan)):
        lo = 0 if side == 'gen' else rlo
        for name in h['channels']:
            if name.startswith('look|') or name in other:
                continue
            owner = _chan_owner(name)
            if owner not in keys:
                owner_missing += 1
                continue
            if owner in declared_names:
                continue
            if m[lo:lo + len(frames), keys[owner]].any():
                fails.append((gf0, name, 'channel-unjudged',
                              '%s channel of drawn undeclared owner %r has no counterpart'
                              % (side, owner)))
    declared_unjudged['channel_owner_missing'] = owner_missing
    # look (material node) params: spec/look.json is the mapping both dumps were read with
    try:
        look_params = json.load(open(os.path.join(SPEC, 'look.json')))['params']
        if not isinstance(look_params, list):
            raise ValueError('look.json params is not a list')
    except Exception as exc:
        look_params = []
        fails.append((gf0, 'look.json', 'look-spec', '%s: %s' % (type(exc).__name__, exc)))
    mapped_gen, mapped_ref, look_absent = set(), set(), 0
    for p in look_params:
        m = re.fullmatch(r'nodes\["(.*)"\]\.inputs\[(\d+)\]\.default_value',
                         p.get('path') or '') if isinstance(p, dict) else None
        if not m or not isinstance(p.get('owner'), str) \
                or not isinstance(p.get('index'), int):
            fails.append((gf0, 'look.json', 'look-spec', 'unmappable param %r' % (p,)))
            continue
        gn = 'look|%s|%s|%s|%d' % (p['owner'], m.group(1), m.group(2), p['index'])
        vn = 'look|mat|%s|%s|%d' % (p['owner'], p['path'], p['index'])
        mapped_gen.add(gn); mapped_ref.add(vn)
        if gn not in gchan or vn not in rchan:
            fails.append((gf0, gn, 'look-channel-missing',
                          'gen %s ref %s' % (gn in gchan, vn in rchan)))
            continue
        gv = g['ch'][glo:glo + len(frames), gchan[gn]]
        rv = r['ch'][rlo:rlo + len(frames), rchan[vn]]
        finite = np.isfinite(gv)
        if not finite.any():
            look_absent += 1   # material absent from this chunk's GEN scene; counted, not silent
            continue
        if not finite.all():
            fails.append((int(np.nonzero(~finite)[0][0]) + gf0, gn, 'look-channel',
                          'GEN look value non-finite on %d of %d frames'
                          % (int((~finite).sum()), len(frames))))
        judged['look'] += int(finite.sum())
        bad = finite & (~np.isfinite(rv) | (np.abs(gv - rv) > 1e-4))
        if bad.any():
            fb = np.nonzero(bad)[0]
            fails.append((int(fb[0]) + gf0, gn, 'look-channel',
                          'gen/ref look value differs on %d frame(s)' % len(fb)))
    declared_unjudged['look_absent_gen'] = look_absent
    declared_unjudged['look_unmapped_gen'] = sum(
        1 for c in gh['channels'] if c.startswith('look|') and c not in mapped_gen)
    declared_unjudged['look_unmapped_ref'] = sum(
        1 for c in rh['channels'] if c.startswith('look|') and c not in mapped_ref)
    declared_unjudged['sz_fade_gen'] = sum(
        1 for c in gh['channels'] if 'sz_fade' in c)

    # --- camera in pixels: project reference origins through both cameras, each with
    # its own lens/sensor/shift read from the dump channels and judged equal
    # (U3-COMPARE-HARDEN: was a _chan stub + hardcoded 35 mm both sides).
    cam = rh['camera_key']
    gcam = gh.get('camera_key_exact') or cam   # the scene camera's own row (a linked set may carry a same-named rest camera first)
    rcam = rh.get('camera_key_exact') or cam
    judged['camera_lens'] = 0
    cam_par = {}
    for side, h, d in (('gen', gh, g), ('ref', rh, r)):
        cam_par[side] = {}
        for nm in ('lens', 'sensor_width', 'shift_x', 'shift_y'):
            arr = _chan(h, d, 'camera|' + nm)
            if arr is None:
                fails.append((gf0, 'camera|' + nm, 'camera-lens',
                              '%s dump has no camera|%s channel' % (side, nm)))
            cam_par[side][nm] = arr
    if all(cam_par[s][nm] is not None for s in ('gen', 'ref')
           for nm in ('lens', 'sensor_width', 'shift_x', 'shift_y')):
        for nm in ('lens', 'sensor_width', 'shift_x', 'shift_y'):
            gv = cam_par['gen'][nm][glo:glo + len(frames)]
            rv = cam_par['ref'][nm][rlo:rlo + len(frames)]
            judged['camera_lens'] += len(frames)
            bad = ~np.isfinite(gv) | ~np.isfinite(rv) | (np.abs(gv - rv) > 1e-4)
            if nm in ('lens', 'sensor_width'):
                bad = bad | (gv <= 0) | (rv <= 0)
            if bad.any():
                fb = np.nonzero(bad)[0]
                fails.append((int(fb[0]) + gf0, 'camera|' + nm, 'camera-lens',
                              'gen %s vs ref %s on %d frame(s)'
                              % (gv[fb[0]], rv[fb[0]], len(fb))))
    if gcam in gen_keys and rcam in ref_keys:
        res = rh.get('res') or [1280, 720]
        worst = (0.0, None)
        sample = [n for n, i in ref_keys.items() if rh['types'][n] in RENDERED]
        for f in frames:
            def par(side, idx):
                return tuple(float(cam_par[side][nm][idx]) if cam_par[side][nm] is not None
                             else float('nan')
                             for nm in ('lens', 'sensor_width', 'shift_x', 'shift_y'))
            for name in sample[::37]:   # deterministic spread of reference points
                if not present(rh, r, f, ref_keys[name]):
                    continue
                p = r['mw'][ridx(f), ref_keys[name]][:3, 3]
                pr = _project(p, r['mw'][ridx(f), ref_keys[rcam]], par('ref', ridx(f)), res)
                pg = _project(p, g['mw'][gidx(f), gen_keys[gcam]], par('gen', gidx(f)), res)
                if pr is None or pg is None:
                    continue
                judged['camera_px'] += 1
                d = err(np.linalg.norm(np.array(pr) - np.array(pg)))
                if d > worst[0]:
                    worst = (d, (f, name))
        if worst[0] > CAM_PX:
            fails.append((worst[1][0], cam, 'camera-px', '%.4f px at %s' % (worst[0], worst[1][1])))
        cam_worst = worst[0] if math.isfinite(worst[0]) else 1e30
    else:
        cam_worst = None
        fails.append((gf0, cam, 'camera-missing', ''))

    verdict = 'PASS' if not fails else 'FAIL'
    # once-per-object refusals lead the capped list (U4-COMPARE-FIX): a named
    # refusal buried past 200 per-frame matrix fails is a silent skip in practice
    refused = [x for x in fails if x[2] == 'head-geometry-refused']
    proof = {'job': 'U4-COMPARE', 'verdict': verdict, 'n_fails': int(len(fails)),
             'fails_by_kind': {k: sum(1 for x in fails if x[2] == k)
                               for k in sorted({x[2] for x in fails})},
             'frames': [gf0, gf1], 'gen_sha256': gh.get('sha256_before'),
             'ref_source_sha256': rh.get('sha256_before'), 'judged': judged,
             'declared_unjudged': declared_unjudged,
             'camera_worst_px': cam_worst,
             'fails': [list(x) for x in (refused + [x for x in fails
                                                    if x[2] != 'head-geometry-refused'])[:200]]}
    with open(a.out, 'w') as fh:
        json.dump(proof, fh, indent=1)
    print('U4-COMPARE', verdict, 'fails', len(fails), 'frames', gf0, gf1, 'judged', judged,
          'camera worst px', cam_worst)
    for x in fails[:30]:
        print(' FAIL', x)
    for x in refused:
        print(' REFUSED', x)
    return 0 if verdict == 'PASS' else 1


def _span(entry, f):
    s = entry.get('span', '')
    try:
        lo, hi = s.split('-'); return int(lo) <= f <= int(hi)
    except Exception:
        return False


def _chan(h, d, name):
    """One scalar channel's per-frame values from the dump, or None if the dump
    carries no such channel (the caller FAILs by name; U3-COMPARE-HARDEN)."""
    if name not in h['channels']:
        return None
    return d['ch'][:, h['channels'].index(name)]


def _project(p, cam_mw, cam_par, res):
    """Project p through a camera with its own (lens, sensor_width, shift_x,
    shift_y) read from the dump channels; focal in px = lens/sensor * width."""
    lens, sensor, shift_x, shift_y = cam_par
    if not (np.isfinite(p).all() and np.isfinite(cam_mw).all()
            and all(math.isfinite(v) for v in cam_par) and sensor > 0):
        return (float('nan'), float('nan'))   # judged as inf px error, never skipped
    C = np.vstack([cam_mw, [0, 0, 0, 1]])
    q = np.linalg.inv(C) @ np.append(p, 1.0)
    if q[2] >= -0.1:
        return None
    focal = lens / sensor * res[0]
    x = res[0] / 2.0 + focal * q[0] / -q[2] + shift_x * res[0]
    y = res[1] / 2.0 - focal * q[1] / -q[2] + shift_y * res[0]
    if abs(x - res[0] / 2.0) > res[0] / 2.0 + 100 or abs(y - res[1] / 2.0) > res[1] / 2.0 + 100:
        return None
    return (x, y)


if __name__ == '__main__':
    sys.exit(main())
