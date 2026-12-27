"""U2-COMPARE: plain-Python every-frame compare of GEN vs FIX1 evaluated render-state dumps.

Usage: python3 unit2-build/compare_gen_fix1.py DUMPDIR [--gen gen] [--ref fix1]
       [--out unit2-build/proof/gen-vs-fix1.json]
       python3 unit2-build/compare_gen_fix1.py --selftest
Exit 0 = PASS (every difference maps to a declared intended difference, and every
required fix is present in GEN in the right direction), 1 = FAIL.

Dumps come from unit1-build/gen_proof_dump.py (depsgraph evaluated, same schema both
files). GEN dump must use the spec look reader so the 48 look params read as
rest + view-layer prop under their spec prop names:
  blender -b unit2-build/Picture-02-GEN.blend --factory-startup -t 1 \
    --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- \
    unit2-build/dump gen --look spec:unit2-build/spec/look.json
(FIX1 dump already exists: unit2-build/dump/fix1.*, --look auto.)

Intended differences are read as DATA from unit2-build/spec/intended-differences.json
(+ spec/layout.json, spec/fades.json, spec/look.json), never re-typed here:
  U2-DELETE-CLEAR / U2-DELETE-LEFTOVER  Clear plate copies and 77 leftovers
      (base keys not in layout and not declared U2-SET-LINK members); any of
      them rendered in GEN is a FAIL, not a mapping. A '#N' duplicate-instance
      key (depsgraph instance of its base, present in BOTH dumps: 80 live,
      identical to base both sides) is NOT deleted: it compares '#N'-to-'#N'
      under its base's intended mappings (label factor / flight / pacing by
      base name). Deleted '#N' = instance of a deleted base (Clear plate or
      leftover/undeclared non-layout base); required U2-DELETE-CLEAR counts
      Clear plate keys + those only, never every '#' key.
  PACING-P1       number-row subtree retimed -24 f: diffs allowed up to f1512;
      required per declared shifted_objects: GEN first-present = FIX1
      first-present - 24; per declared unshifted_objects (the EMPTY root
      B009 | Traced baseline, present f1-1511 in both dumps) first-present
      is unchanged and present in both. shifted + unshifted must partition
      objects exactly, both non-empty, or the declaration is refused.
  U2-FLIGHT-APEX  7 flights: the intended set is subtree(owner + companions)
      from layout parents (76 members). Inside [launch, land) a member's GEN
      matrix must equal the flight root's GEN-vs-FIX1 delta applied to its
      FIX1 matrix (label basis factor first for labels): rigid following is
      proven, not exempted -- a non-rigid child in span, any member diff at
      the land frame or outside the span, fails. Spans are bounded by the
      unit frame range in spec/render.json (frame_start <= launch < land
      <= frame_end) and flight roots' subtrees are disjoint (no root
      inside another root's subtree), both refused by name. Required per
      owner/companion:
      GEN actually differs in flight and lands on the FIX1 pose.
  U2-LABEL-SIZES  12 labels: GEN matrix = FIX1 matrix with basis scaled by the
      declared label_rescale factor, same origin; body_hash may differ.
  U2-DISSOLVE     29 walnut members: colour diff f1453-1468, presence diff f1453
      (alpha 0 both); required: control sz_fade opacity == measured_alpha curve.
  U2-CAM-RIG      render camera: projected difference <= 0.05 px on FIX1 origins
      passing the rig-proof point filter (fit_cam_rig.proof: FIX1 depth
      > 0.1 and projected within frame+100 px). Off-frame origins amplify
      a tiny rotation diff without bound (live f58: Hanging ivy origin at
      (-4175,-3327) px read 0.1744 px, in-frame worst 0.0076 px), so
      only in-frame points are evidence about the picture. No judged
      point, or a non-finite judged diff, fails by name (never vacuous).
  U2-HIDE-PRESENCE absence equivalence: hide_render (GEN) vs scale <= 1e-3 (FIX1)
      are both absent, not a difference.
  Look            FIX1 look|mat|... channels vs GEN spec-prop channels, same values;
      FIX1 alpha components (no GEN param, Combine Color alpha = 1) must be
      constant 1.0 in FIX1 or the mapping is refused.
  U2-SET-LINK     declared linked-set instance members (objects in
      intended-differences.json, absent from layout): GEN sign restored
      full-size present all frames vs FIX1 shrunk ~1e-4 absent is the
      intended restoration, mapped by presence; required per
      member (and its '#N' instances): in GEN at the declared
      gen_basis_norms (per-axis column norms -- the sign basis is
      anisotropic, 0.7675/1.0411/0.7675, so a max-scale declaration
      cannot see a squash) / gen_origin, matrix constant all frames,
      basis determinant > 0 and orthonormal (no reflection/shear,
      gen-only included), basis
      direction and colour equal to FIX1 (a GEN-only instance is judged
      against the member's FIX1 direction/colour), FIX1 never rendered.
      Required enumerates member keys in BOTH dumps: a FIX1-only
      rendered instance fails by name, never maps as restoration
      (restoration is GEN-present / FIX1-absent only). A shrunk,
      squashed, reflected, moved or recoloured sign fails by name. EMPTY keys not in layout (camera rig aim/
      controller, DICT | controls, Set rest empties) map NON-RENDERING
      like layout empties; an undeclared renderable non-layout key
      rendered in GEN still fails as deleted.
  FA-J22          already in FIX1, so equality proves it; required explicitly:
      'B016 | Right means larger' subtree present at full scale f1697, absent f1712.
Types are compared per dump, never merged: a key in both dumps must carry
the same type in both (missing type fails by name), and a mismatched key is
compared as rendering, never skipped as EMPTY/CAMERA non-rendering. Colour
diff maps non-finite to inf like matrix/channel (NaN/inf colour fails, never
an intended difference). An instance suffix is ASCII digits only. A declared
U2-SET-LINK entry must be a dict and its 'objects', when present, a non-empty
list of names, with gen_basis_norms/gen_origin declared for exactly
those names (3 finite positive per-axis norms, 3 finite origin
numbers); entry, 'objects'
or pose absent/malformed fails by name (declared-but-missing).
Provenance fail-closed: eval_mode='depsgraph', not_evaluated only Clear plate copies (second layer;
GEN rendering one fails the required check), no late keys, no unreadable
channels, source sha256 unchanged across each dump session.
"""
import json, os, sys
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
P = lambda *a: os.path.join(ROOT, *a)
TOL_U, TOL_COL, TOL_CH, TOL_GEO = 2e-5, 1e-5, 1e-5, 1e-4
TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
CAM_MIN_DEPTH, CAM_FRAME_MARGIN_PX = 0.1, 100.0


def camera_point_filter(px_ref, z_ref, res):
    """Rig-proof point filter (fit_cam_rig.proof): a FIX1 origin is judged
    only in front of the FIX1 camera (depth > 0.1) and projected within
    frame+100 px, strict bounds as in proof(). Non-finite projection or
    depth never judges."""
    px_ref = np.asarray(px_ref, dtype=np.float64)
    z_ref = np.asarray(z_ref, dtype=np.float64)
    return np.isfinite(z_ref) & (z_ref > CAM_MIN_DEPTH) \
        & np.isfinite(px_ref[..., 0]) & np.isfinite(px_ref[..., 1]) \
        & (px_ref[..., 0] > -CAM_FRAME_MARGIN_PX) \
        & (px_ref[..., 0] < res[0] + CAM_FRAME_MARGIN_PX) \
        & (px_ref[..., 1] > -CAM_FRAME_MARGIN_PX) \
        & (px_ref[..., 1] < res[1] + CAM_FRAME_MARGIN_PX)


def split_instance(key):
    """'Ink | canoe#2' -> ('Ink | canoe', '2'). A '#' that is not a trailing
    ASCII-digit suffix is part of the name, not an instance marker
    (str.isdigit also accepts Arabic/superscript digits the dumper never
    emits, so it must not decide this)."""
    base, sep, suf = key.rpartition('#')
    if sep and suf and all('0' <= c <= '9' for c in suf):
        return base, suf
    return key, None


def load(dd, label):
    h = json.load(open(os.path.join(dd, label + '.json')))
    a = {}
    for ext, shape in h['shapes'].items():
        dt = np.uint8 if ext.endswith('u8') else np.float32
        a[ext.split('.')[0]] = np.memmap(os.path.join(dd, '%s.%s' % (label, ext)),
                                         dtype=dt, mode='r').reshape(tuple(shape))
    return h, a


def subtree(layout, roots):
    ch = {}
    for n, o in layout.items():
        if o.get('parent'):
            ch.setdefault(o['parent'], []).append(n)
    out, st = set(), list(roots)
    while st:
        n = st.pop()
        if n in out:
            continue
        out.add(n)
        st += ch.get(n, [])
    return out


def intended_sets(spec_dir=None):
    sd = spec_dir or P('unit2-build', 'spec')
    layout = json.load(open(os.path.join(sd, 'layout.json')))['objects']
    diff_list = json.load(open(os.path.join(
        sd, 'intended-differences.json')))['differences']
    if not isinstance(diff_list, list):
        raise ValueError('intended-differences differences %r is not a list'
                         % (diff_list,))
    diffs = {}
    for entry in diff_list:
        if not isinstance(entry, dict) or not isinstance(entry.get('id'), str) \
                or not entry['id']:
            raise ValueError('intended-differences entry %r is not a dict '
                             'with an id name' % (entry,))
        if entry['id'] in diffs:
            raise ValueError('intended-differences entry %r declared twice'
                             % entry['id'])
        diffs[entry['id']] = entry
    fades = json.load(open(os.path.join(sd, 'fades.json')))
    look = json.load(open(os.path.join(sd, 'look.json')))['params']
    # unit frame range bounds every flight span: a launch before frame 1
    # would silently widen the rigid-following exemption (the matrix
    # branch clamps the span) and a land past the last frame maps rigid
    # diffs after landing. Declared-but-missing/malformed range fails by
    # name, never an unbounded span.
    try:
        render = json.load(open(os.path.join(sd, 'render.json')))
    except (OSError, ValueError) as exc:
        raise ValueError('U2-FLIGHT-APEX unit frame range: render.json '
                         'unreadable (%s)' % exc)
    frame_start = render.get('frame_start') if isinstance(render, dict) \
        else None
    frame_end = render.get('frame_end') if isinstance(render, dict) else None
    if not (isinstance(frame_start, int) and isinstance(frame_end, int)
            and not isinstance(frame_start, bool)
            and not isinstance(frame_end, bool)
            and frame_start < frame_end):
        raise ValueError('U2-FLIGHT-APEX unit frame range: render.json '
                         'frame_start/frame_end %r/%r is not an integer '
                         'range start < end' % (frame_start, frame_end))
    if 'PACING-P1' not in diffs:
        raise ValueError('PACING-P1 entry missing from intended-differences')
    p1 = diffs['PACING-P1']
    # Shifted vs unshifted is DECLARED, never inferred from first-present
    # frames: B009 | Traced baseline is the EMPTY root, present f1-1511 in
    # both dumps, and demanding fg = fr - 24 of it was the false required
    # fail (U2-COMPARE-CLASSIFY). Inferring "fr == frame_start means
    # unshifted" would exempt any object that happens to start at frame 1
    # and demand a shift of any later-starting root, so the partition is
    # data and must be exact, both sides non-empty.
    def _p1_names(field):
        v = p1.get(field)
        if not isinstance(v, list) or not v or \
                not all(isinstance(n, str) and n for n in v) or \
                len(set(v)) != len(v):
            raise ValueError('PACING-P1 %s %r is not a non-empty list of '
                             'unique names' % (field, v))
        return v
    p1_objects = _p1_names('objects')
    p1_shifted = _p1_names('shifted_objects')
    p1_unshifted = _p1_names('unshifted_objects')
    if set(p1_shifted) & set(p1_unshifted) or \
            set(p1_shifted) | set(p1_unshifted) != set(p1_objects):
        raise ValueError('PACING-P1 shifted_objects %r + unshifted_objects '
                         '%r do not partition objects %r exactly'
                         % (p1_shifted, p1_unshifted, p1_objects))
    p1_shift = p1.get('shift_frames')
    if not isinstance(p1_shift, int) or isinstance(p1_shift, bool) \
            or p1_shift == 0:
        raise ValueError('PACING-P1 shift_frames %r is not a non-zero '
                         'integer' % (p1_shift,))
    for name in p1_objects:
        if name not in layout:
            raise ValueError('PACING-P1 object %r not in layout '
                             '(declared-but-missing)' % name)
    flights = {}
    flight_subtree = {}
    root_subtrees = {}   # root name -> its layout subtree, for disjointness
    flight_decls = diffs['U2-FLIGHT-APEX'].get('flights')
    if not isinstance(flight_decls, list) or not flight_decls:
        raise ValueError('U2-FLIGHT-APEX flights %r is not a non-empty list'
                         % (flight_decls,))
    for fl in flight_decls:
        if not isinstance(fl, dict) or not isinstance(fl.get('owner'), str) \
                or not fl['owner']:
            raise ValueError('U2-FLIGHT-APEX flight %r has no owner name'
                             % (fl,))
        launch, land = fl.get('launch'), fl.get('land')
        if not (isinstance(launch, int) and isinstance(land, int)
                and not isinstance(launch, bool) and not isinstance(land, bool)
                and launch < land):
            raise ValueError('U2-FLIGHT-APEX flight %r: launch/land %r/%r '
                             'is not an integer span launch < land'
                             % (fl['owner'], launch, land))
        if not frame_start <= launch < land <= frame_end:
            raise ValueError('U2-FLIGHT-APEX flight %r: launch/land %r/%r '
                             'outside unit frame range %d..%d '
                             '(frame_start <= launch < land <= frame_end)'
                             % (fl['owner'], launch, land,
                                frame_start, frame_end))
        companions = fl.get('companions', [])
        if not isinstance(companions, list) or not all(
                isinstance(c, dict) and isinstance(c.get('owner'), str)
                and c['owner'] for c in companions):
            raise ValueError('U2-FLIGHT-APEX flight %r: companions %r is not '
                             'a list of {owner: name}' % (fl['owner'],
                                                          companions))
        roots = [fl['owner']] + [c['owner'] for c in companions]
        for name in roots:
            if name not in layout:
                raise ValueError('U2-FLIGHT-APEX flight root %r not in layout '
                                 '(declared-but-missing)' % name)
            if name in flights:
                raise ValueError('U2-FLIGHT-APEX flight root %r declared in '
                                 'two flights' % name)
            # roots' subtrees disjoint: a companion descendant of the
            # owner (or any root inside another root's subtree) is an
            # overlapping subtree and an extra free root, refused by name
            sub = subtree(layout, [name])
            for prev, prev_sub in root_subtrees.items():
                overlap = sub & prev_sub
                if overlap:
                    raise ValueError(
                        'U2-FLIGHT-APEX flight roots %r and %r subtrees '
                        'overlap at %r; roots must be disjoint (no root '
                        'inside another root subtree)'
                        % (prev, name, sorted(overlap)[0]))
            root_subtrees[name] = sub
            flights[name] = (launch, land, fl['owner'])
        for name in subtree(layout, roots):
            if name in flight_subtree:
                raise ValueError('U2-FLIGHT-APEX member %r in two flight '
                                 'subtrees' % name)
            # nearest flight-root ancestor (itself included): the root whose
            # delta this member must rigidly follow
            root, seen, n = None, set(), name
            while n is not None and n not in seen:
                if n in roots:
                    root = n
                    break
                seen.add(n)
                n = layout.get(n, {}).get('parent')
            if root is None:
                raise ValueError('U2-FLIGHT-APEX member %r has no flight-root '
                                 'ancestor in layout parents' % name)
            flight_subtree[name] = (launch, land, root)
    grp = fades['groups'][0]
    # U2-SET-LINK declaration (U2-COMPARE-SET-INSTANCE): the linked-set
    # instance members are declared as data with their GEN pose. Entry,
    # 'objects', gen_basis_norms or gen_origin absent/malformed is
    # declared-but-missing and fails by name, never silently no members
    # (which would map the restored sign as deleted-rendered or, worse,
    # let an undeclared set member through unjudged).
    if 'U2-SET-LINK' not in diffs:
        raise ValueError('U2-SET-LINK entry missing from '
                         'intended-differences (declared-but-missing)')
    set_entry = diffs['U2-SET-LINK']
    if not isinstance(set_entry, dict):
        raise ValueError('U2-SET-LINK entry %r is not a dict' % (set_entry,))
    set_decl = set_entry.get('objects')
    if not isinstance(set_decl, list) or not set_decl or \
            not all(isinstance(n, str) and n for n in set_decl) or \
            len(set(set_decl)) != len(set_decl):
        raise ValueError('U2-SET-LINK objects %r is not a non-empty '
                         'list of names' % (set_decl,))
    overlap = [n for n in set_decl if n in layout]
    if overlap:
        raise ValueError('U2-SET-LINK objects %r are in layout; declared '
                         'set members are instance members absent from '
                         'layout' % (overlap,))
    set_basis = set_entry.get('gen_basis_norms')
    set_origin = set_entry.get('gen_origin')
    def _finite_num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) \
            and v == v and abs(v) != float('inf')
    # per-axis basis norms, never max scale alone: the sign basis is
    # anisotropic (0.7675/1.0411/0.7675), so diag(0.5,1.041,1.041) kept
    # the declared max and passed required (REV-U2-COMPARE-SET-INSTANCE)
    if not isinstance(set_basis, dict) or set(set_basis) != set(set_decl) \
            or not all(isinstance(v, list) and len(v) == 3
                       and all(_finite_num(x) and x > 0 for x in v)
                       for v in set_basis.values()):
        raise ValueError('U2-SET-LINK gen_basis_norms %r does not declare '
                         '3 finite positive per-axis basis norms for '
                         'exactly the objects' % (set_basis,))
    if not isinstance(set_origin, dict) or set(set_origin) != set(set_decl) \
            or not all(isinstance(v, list) and len(v) == 3
                       and all(_finite_num(x) for x in v)
                       for v in set_origin.values()):
        raise ValueError('U2-SET-LINK gen_origin %r does not declare a '
                         '3-number finite origin for exactly the objects'
                         % (set_origin,))
    return dict(layout=layout, diffs=diffs, set_members=set(set_decl),
                set_basis_norms={k: list(v) for k, v in set_basis.items()},
                set_origin={k: list(v) for k, v in set_origin.items()},
                p1_objects=p1_objects, p1_shift=p1_shift,
                p1_shifted=p1_shifted, p1_unshifted=p1_unshifted,
                p1_subtree=subtree(layout, p1_objects),
                flights=flights, flight_subtree=flight_subtree,
                frame_range=(frame_start, frame_end),
                labels=diffs['U2-LABEL-SIZES']['label_rescale'],
                fade_members=set(grp['members']), fade_control=grp['control'],
                fade_frames=(grp['first'], grp['last']) if 'first' in grp else (1453, 1468),
                measured_alpha=fades['measured_alpha'],
                look=look,
                fa_j22=subtree(layout, ['B016 | Right means larger']))


def render_camera_key(h):
    if h.get('camera_key_exact'):
        return h['camera_key_exact']
    types = h.get('types') if isinstance(h.get('types'), dict) else {}
    cands = [k for k in h['keys'] if split_instance(k)[0] == h['camera_key']
             and types.get(k) == 'CAMERA']
    return cands[0] if len(cands) == 1 else None


def compare(dd, gen='gen', ref='fix1', sets=None, require_fixes=True):
    hg, G = load(dd, gen)
    hr, R = load(dd, ref)
    sets = sets or intended_sets()
    layout = sets['layout']
    set_members = sets.get('set_members') or set()

    def base_of(key):
        # a key that is itself declared (layout / set member) is its own
        # base even if its name ends in '#N'; otherwise the instance base
        return key if key in layout or key in set_members \
            else split_instance(key)[0]

    def inst_of(key):
        return None if key in layout or key in set_members \
            else split_instance(key)[1]

    def deleted_key(key):
        # deleted = base neither in layout nor a declared U2-SET-LINK
        # member: Clear plate copies, leftovers, undeclared non-layout
        # keys, and '#N' instances of those. '#N' of a kept base is a
        # duplicate instance and compares '#N'-to-'#N', never deleted.
        return base_of(key) not in layout and base_of(key) not in set_members

    fails, rows, mapped = [], [], {}

    def note(fix, key, a, b, detail):
        mapped.setdefault(fix, []).append(
            dict(key=key, frames=[int(a), int(b)], detail=detail))

    def fail(kind, key, a, b, detail):
        r = dict(kind=kind, key=key, frames=[int(a), int(b)], detail=detail)
        rows.append(r)
        fails.append(dict(r, why='UNMAPPED'))

    # provenance (fail closed)
    for h, is_gen in ((hg, True), (hr, False)):
        if h.get('eval_mode') != 'depsgraph' or h.get('not_evaluated') is None:
            fails.append(dict(kind='provenance', dump=h['label'],
                              why='eval_mode/not_evaluated missing'))
        for n in h.get('not_evaluated') or []:
            if n.startswith('Clear plate | '):
                continue  # second view layer; GEN rendering one fails required check
            fails.append(dict(kind='provenance', dump=h['label'],
                              why='not evaluated: ' + n))
        for n, f in (h.get('late_keys') or {}).items():
            fails.append(dict(kind='late key', dump=h['label'], key=n, frame=f))
        for n, why in (h.get('unreadable') or {}).items():
            fails.append(dict(kind='unreadable channel', dump=h['label'],
                              channel=n, why=why))
        if h.get('sha256_before') != h.get('sha256_after'):
            fails.append(dict(kind='source changed', dump=h['label']))
    if hg['frames'] != hr['frames']:
        fails.append(dict(kind='frame range', gen=hg['frames'], ref=hr['frames']))
    F = min(hg['n_frames'], hr['n_frames'])
    f0 = hg['frames'][0]
    frames = np.arange(f0, f0 + F)
    gk = {k: i for i, k in enumerate(hg['keys'])}
    rk = {k: i for i, k in enumerate(hr['keys'])}
    # Types are per dump and COMPARED, never merged: merging GEN over FIX1
    # let a rendered key typed EMPTY/CAMERA in GEN vs MESH in FIX1 skip as
    # non-rendering (a missing rendered object through the gate).
    types_g = hg.get('types') if isinstance(hg.get('types'), dict) else {}
    types_r = hr.get('types') if isinstance(hr.get('types'), dict) else {}

    def type_of(types, key):
        t = types.get(key)
        return t if isinstance(t, str) and t else None

    def agreed_type(key):
        """The type both dumps agree on (the only side's type for a
        one-sided key), or None when missing/mismatched -- None never
        skips as EMPTY/CAMERA, so the key is compared as rendering."""
        tg = type_of(types_g, key) if key in gk else None
        tr = type_of(types_r, key) if key in rk else None
        if key in gk and key in rk:
            return tg if tg is not None and tg == tr else None
        return tg if key in gk else tr
    gch = {n: i for i, n in enumerate(hg['channels'])}
    rch = {n: i for i, n in enumerate(hr['channels'])}
    res = hr['res']
    camk_g, camk_r = render_camera_key(hg), render_camera_key(hr)
    if camk_g is None or camk_r is None:
        fails.append(dict(kind='camera', why='render camera unresolved gen=%s ref=%s'
                          % (camk_g, camk_r)))

    def eff(A, i):
        mw = np.asarray(A['mw'][:F, i], dtype=np.float64).reshape(F, 3, 4)
        sc = np.linalg.norm(mw[:, :, :3], axis=1).max(1)
        return (np.asarray(A['pres'][:F, i]) == 1) & (sc >= ABSENT_SCALE), mw

    def runs(mask):
        idx = np.flatnonzero(mask)
        if not len(idx):
            return []
        cut = np.flatnonzero(np.diff(idx) > 1)
        st = np.r_[idx[0], idx[cut + 1]]; en = np.r_[idx[cut], idx[-1]]
        return [(int(frames[s]), int(frames[e])) for s, e in zip(st, en)]

    ff, fl_ = sets['fade_frames']

    def classify(key, a, b, kind, detail):
        base = base_of(key)
        if base in set_members and kind == 'presence':
            return note('U2-SET-LINK', key, a, b, kind + ' ' + detail)
        if base in sets['p1_subtree'] and b <= 1512:
            return note('PACING-P1', key, a, b, kind + ' ' + detail)
        # flight matrix diffs are NOT classified here: the matrix branch maps
        # them only where the rigid-following model holds (see below), so an
        # err run reaching classify is unmapped by construction
        if base in sets['fade_members'] and kind == 'colour' and ff <= a and b <= fl_:
            return note('U2-DISSOLVE', key, a, b, kind + ' ' + detail)
        if base in sets['fade_members'] and kind == 'presence' and a == b == ff:
            return note('U2-DISSOLVE', key, a, b, kind + ' ' + detail)
        fail(kind, key, a, b, detail)

    # objects
    stats = dict(keys_gen=len(gk), keys_ref=len(rk), compared=0, object_frames=0)
    eff_cache = {}

    def eff_key(A, kk, key):
        tag = (id(A), key)
        if tag not in eff_cache:
            eff_cache[tag] = eff(A, kk[key]) if key in kk else (
                np.zeros(F, bool), np.zeros((F, 3, 4)))
        return eff_cache[tag]

    for key in sorted(set(gk) | set(rk)):
        tg = type_of(types_g, key) if key in gk else None
        tr = type_of(types_r, key) if key in rk else None
        if (key in gk and tg is None) or (key in rk and tr is None):
            fail('type missing', key, frames[0], frames[-1],
                 'no type in %s dump (gen=%r fix1=%r)'
                 % ('gen' if key in gk and tg is None else 'fix1',
                    types_g.get(key), types_r.get(key)))
        elif key in gk and key in rk and tg != tr:
            fail('type mismatch', key, frames[0], frames[-1],
                 'gen type %r != fix1 type %r; compared as rendering, '
                 'never skipped as non-rendering' % (tg, tr))
        base = base_of(key)
        deleted = deleted_key(key)
        if agreed_type(key) == 'EMPTY' and (not deleted or key in gk):
            # EMPTY renders nothing, in layout or not (camera rig aim/
            # controller, DICT | controls, Set rest empties): NON-RENDERING
            # like layout empties. A FIX1-only deleted EMPTY keeps its
            # DELETE mapping below; a declared member's pose is judged by
            # the required U2-SET-LINK check, an undeclared renderable
            # non-layout key still fails as deleted-rendered.
            if base not in layout:
                note('NON-RENDERING', key, frames[0], frames[-1],
                     'EMPTY key not in layout; renders nothing')
            continue
        if agreed_type(key) == 'CAMERA':
            extra = [lab for lab, kk, ck in (('gen', gk, camk_g), ('fix1', rk, camk_r))
                     if key in kk and key != ck]
            if extra:
                note('NON-RENDERING', key, frames[0], frames[-1],
                     'camera that is not scene.camera in ' + '+'.join(extra))
            continue
        eg, mg = eff_key(G, gk, key)
        er, mr = eff_key(R, rk, key)
        if deleted:
            if eg.any() and require_fixes:
                fail('deleted object rendered in GEN', key,
                     frames[np.flatnonzero(eg)[0]], frames[np.flatnonzero(eg)[-1]],
                     'Clear/leftover/undeclared key (or its duplicate '
                     'instance) must not render in GEN')
            elif key in rk:
                fix = 'U2-DELETE-CLEAR' if (inst_of(key) or
                                             base.startswith('Clear plate | ')) \
                    else 'U2-DELETE-LEFTOVER'
                note(fix, key, frames[0], frames[-1],
                     'deleted-base key; GEN rendering judged by required check')
            else:
                note('NON-RENDERING', key, frames[0], frames[-1],
                     'deleted-base key only in GEN, never rendered')
            continue
        if not eg.any() and not er.any():
            if (key in gk) != (key in rk):
                note('NON-RENDERING', key, frames[0], frames[-1],
                     'never rendered; only in ' + ('gen' if key in gk else 'fix1'))
            continue
        stats['compared'] += 1
        stats['object_frames'] += int((eg | er).sum())
        for a, b in runs(eg != er):
            if base in set_members and er[a - f0] and not eg[a - f0]:
                # restoration is GEN-present / FIX1-absent only: a
                # declared member/instance FIX1 rendered and GEN lacks
                # is a missing rendered object, never U2-SET-LINK
                fail('presence', key, a, b,
                     'FIX1 rendered, GEN absent: declared set '
                     'member/instance missing in GEN')
            else:
                classify(key, a, b, 'presence',
                         'gen=%s fix1=%s' % (bool(eg[a - f0]),
                                             bool(er[a - f0])))
        both = eg & er
        if not both.any() and not (base in set_members
                                   and key in gk and key in rk):
            continue
        # expected GEN matrix: FIX1 matrix (label basis x declared factor),
        # with the flight root's GEN-vs-FIX1 delta applied inside
        # [launch, land) for subtree members -- rigid following proven
        # against the root, never a blanket span exemption
        factor = sets['labels'].get(base)
        expect = mr.copy()
        if factor is not None:
            expect[:, :, :3] *= factor
        flight = sets.get('flight_subtree', {}).get(base)
        if flight is not None:
            lo, hi, root = flight
            s, e = max(lo - f0, 0), min(hi - f0, F)   # span [launch, land)
            if root in gk and root in rk and e > s:
                _, og = eff_key(G, gk, root)
                _, orr = eff_key(R, rk, root)
                og4 = np.tile(np.eye(4), (e - s, 1, 1)); og4[:, :3, :] = og[s:e]
                or4 = np.tile(np.eye(4), (e - s, 1, 1)); or4[:, :3, :] = orr[s:e]
                ex4 = np.tile(np.eye(4), (e - s, 1, 1)); ex4[:, :3, :] = expect[s:e]
                try:
                    delta = og4 @ np.linalg.inv(or4)
                except np.linalg.LinAlgError:
                    delta = None
                if delta is not None and np.isfinite(delta).all():
                    expect[s:e] = (delta @ ex4)[:, :3, :]
                else:
                    # root pose singular/non-finite in span: rigid following
                    # cannot be proven, so no exemption (err forced below)
                    expect[s:e] = np.nan
            elif e > s:
                expect[s:e] = np.nan   # flight root missing from a dump
        err = np.abs(mg - expect).max(axis=(1, 2))
        err[~np.isfinite(err)] = np.inf
        err[~both] = 0
        di = np.abs(mg - mr).max(axis=(1, 2))
        di[~np.isfinite(di)] = np.inf
        di[~both] = 0
        if flight is not None:
            lo, hi, root = flight
            span = np.zeros(F, bool)
            span[max(lo - f0, 0):min(hi - f0, F)] = True
            for a, b in runs((di > TOL_U) & (err <= TOL_U) & span):
                note('U2-FLIGHT-APEX', key, a, b,
                     'rigid with flight root %r in [%d,%d)' % (root, lo, hi))
            if base in sets['flights'] and 0 <= hi - f0 < F \
                    and both[hi - f0] and di[hi - f0] > TOL_U:
                fail('flight landing', key, hi, hi,
                     'flight root not on FIX1 pose at land f%d (err %.3g u)'
                     % (hi, di[hi - f0]))
        if factor is not None:
            for a, b in runs((err > TOL_U) & (di > TOL_U)):
                fail('label matrix', key, a, b,
                     'GEN != FIX1 basis x declared factor %.6f%s (max %.3g u)'
                     % (factor,
                        ' + flight-root delta in span' if flight else '',
                        err[a - f0:b - f0 + 1].max()))
            if require_fixes:
                for a, b in runs((err > TOL_U) & (di <= TOL_U)):
                    fail('label rescale absent', key, a, b,
                         'GEN label still at FIX1 size, factor %.6f not applied' % factor)
            if (di[both] > TOL_U).any():
                note('U2-LABEL-SIZES', key, frames[np.flatnonzero(both)[0]],
                     frames[np.flatnonzero(both)[-1]],
                     'basis scaled by declared factor %.6f, origin held' % factor)
        else:
            # non-finite err (NaN/inf matrix) is never an intended
            # difference: fail it directly, classify only finite diffs
            for a, b in runs(np.isinf(err)):
                fail('matrix', key, a, b, 'non-finite matrix diff (NaN/inf)')
            for a, b in runs((err > TOL_U) & np.isfinite(err)):
                classify(key, a, b, 'matrix',
                         'max %.3g u%s' % (err[a - f0:b - f0 + 1].max(),
                                           ' vs rigid flight model'
                                           if flight else ''))
        if key not in gk or key not in rk:
            continue   # one-sided declared member: pose judged by required
        cg = np.asarray(G['col'][:F, gk[key]], dtype=np.float64)
        cr = np.asarray(R['col'][:F, rk[key]], dtype=np.float64)
        dc = np.abs(cg - cr).max(1)
        dc[~np.isfinite(dc)] = np.inf   # NaN/inf colour, like matrix/channel
        if base not in set_members:
            dc[~both] = 0
        # declared set member: colour judged every frame (FIX1 shrunk
        # absent still carries the sign colour GEN must keep)
        for a, b in runs(np.isinf(dc)):
            fail('colour', key, a, b, 'non-finite colour diff (NaN/inf)')
        for a, b in runs((dc > TOL_COL) & np.isfinite(dc)):
            classify(key, a, b, 'colour', 'max %.3g' % dc[a - f0:b - f0 + 1].max())

    # channels
    look_map = {}   # ref channel name -> gen channel name (spec prop)
    for p in sets['look']:
        ref_name = 'look|mat|%s|%s|%d' % (p['owner'], p['path'], p['index'])
        look_map[ref_name] = p['prop']
    handled_gen = set()
    for n in sorted(set(gch) | set(rch)):
        if n.startswith('camera|'):
            continue
        if n in look_map and n in rch:
            gn = look_map[n]
            if gn not in gch:
                if require_fixes:
                    fail('look channel missing in GEN', n, frames[0], frames[-1],
                         'spec prop channel %r absent from GEN dump' % gn)
                else:
                    note('NON-RENDERING', n, frames[0], frames[-1],
                         'spec prop channel absent (reference-vs-itself)')
                continue
            handled_gen.add(gn)
            vg = np.asarray(G['ch'][:F, gch[gn]], dtype=np.float64)
            vr = np.asarray(R['ch'][:F, rch[n]], dtype=np.float64)
            d = np.abs(vg - vr); d[np.isnan(d)] = np.inf
            for a, b in runs(d > TOL_CH):
                fail('look channel', n, a, b, 'max %.3g' % d[a - f0:b - f0 + 1].max())
            continue
        if n in handled_gen or n in look_map.values():
            continue
        if n.startswith('look|obj-prop|') and n.endswith('|["sz_fade"]|0'):
            note('U2-DISSOLVE', n, frames[0], frames[-1],
                 'GEN-only sz_fade channel (kit/fades)')
            continue
        if n.startswith('look|mat|') and n in rch and n not in gch \
                and n.rsplit('|', 1)[-1] == '3':
            vr = np.asarray(R['ch'][:F, rch[n]], dtype=np.float64)
            if np.abs(vr - 1.0).max() <= TOL_CH:
                note('U2-LABEL-SIZES', n, frames[0], frames[-1],
                     'FIX1 look alpha constant 1.0; GEN Combine Color alpha = 1')
            else:
                fail('look alpha not constant 1', n, frames[0], frames[-1],
                     'FIX1 alpha range %.3g..%.3g has no GEN param'
                     % (vr.min(), vr.max()))
            continue
        key = n.split('|bevel_')[0].split('|sk|')[0].split('|geo|')[0] \
               .split('|body_hash')[0] if not n.startswith('look|') else None
        if n not in gch or n not in rch:
            if key is not None:
                base = base_of(key)
                if deleted_key(key):
                    if n in rch and n not in gch:
                        note('U2-DELETE-CLEAR' if base.startswith('Clear plate | ')
                             or inst_of(key) else 'U2-DELETE-LEFTOVER',
                             n, frames[0], frames[-1], 'channel of deleted object')
                        continue
                kin = (key in gk and eff_key(G, gk, key)[0].any()) or \
                      (key in rk and eff_key(R, rk, key)[0].any())
                if not kin:
                    note('NON-RENDERING', n, frames[0], frames[-1],
                         'channel of a never-rendered key')
                    continue
                if base in sets['labels'] and n.endswith('body_hash'):
                    note('U2-LABEL-SIZES', n, frames[0], frames[-1],
                         'label geometry rescaled/case changed')
                    continue
            fail('channel missing', key or n, frames[0], frames[-1],
                 'only in ' + ('gen' if n in gch else 'fix1'))
            continue
        vg = np.asarray(G['ch'][:F, gch[n]], dtype=np.float64)
        vr = np.asarray(R['ch'][:F, rch[n]], dtype=np.float64)
        tol = TOL_GEO if '|geo|' in n else (0 if n.endswith('body_hash') else TOL_CH)
        d = np.abs(vg - vr); d[np.isnan(d)] = np.inf
        if key is not None:
            m = np.zeros(F, bool)
            if key in gk:
                m |= eff_key(G, gk, key)[0]
            if key in rk:
                m |= eff_key(R, rk, key)[0]
            d[~m] = 0
        for a, b in runs(d > tol):
            if key and base_of(key) in sets['labels'] and n.endswith('body_hash'):
                note('U2-LABEL-SIZES', n, a, b, 'label geometry rescaled/case changed')
            elif key and base_of(key) in sets['p1_subtree'] and b <= 1512:
                note('PACING-P1', n, a, b, 'channel ' + n)
            else:
                fail('channel ' + n, key or n, a, b,
                     'max %.3g' % d[a - f0:b - f0 + 1].max())

    # required intended fixes present in GEN, right direction
    req = []

    def require(fix, ok, check):
        req.append(dict(fix=fix, ok=bool(ok), check=check))
        if require_fixes and not ok:
            fails.append(dict(kind='required fix missing', fix=fix, check=check))

    clear_in_gen = [k for k in gk if base_of(k).startswith('Clear plate | ')
                    or (inst_of(k) and deleted_key(k))]
    require('U2-DELETE-CLEAR', not clear_in_gen,
            'no Clear plate keys or duplicate instances of deleted bases '
            'in GEN (%d present)' % len(clear_in_gen))
    # PACING-P1 required: the -24 first-present test applies only to the
    # declared shifted objects; declared unshifted objects (the root) must
    # be present in both dumps with first-present unchanged. A hand-built
    # sets whose partition does not cover p1_objects exactly fails by name
    # here too, never silently exempts an object from the shift test.
    p1_objects = sets.get('p1_objects') or []
    p1_shifted = sets.get('p1_shifted')
    p1_unshifted = sets.get('p1_unshifted')
    p1_shift = sets.get('p1_shift')

    def _name_list(v):
        return isinstance(v, (list, tuple, set)) and bool(v) and \
            all(isinstance(n, str) and n for n in v) and \
            len(set(v)) == len(v)
    if p1_objects and not (
            _name_list(p1_shifted) and _name_list(p1_unshifted)
            and not set(p1_shifted) & set(p1_unshifted)
            and set(p1_shifted) | set(p1_unshifted) == set(p1_objects)
            and isinstance(p1_shift, int)
            and not isinstance(p1_shift, bool) and p1_shift != 0):
        require('PACING-P1', False,
                'shifted_objects %r + unshifted_objects %r (shift %r) do '
                'not partition objects %r exactly'
                % (p1_shifted, p1_unshifted, p1_shift, p1_objects))
    elif p1_objects:
        for name in p1_objects:
            want = p1_shift if name in set(p1_shifted) else 0
            kind = 'shifted' if want else 'unshifted root'
            if name in gk and name in rk:
                eg = eff_key(G, gk, name)[0]; er = eff_key(R, rk, name)[0]
                fg = frames[np.flatnonzero(eg)[0]] if eg.any() else None
                fr = frames[np.flatnonzero(er)[0]] if er.any() else None
                require('PACING-P1', fg is not None and fr is not None
                        and fg == fr + want,
                        '%s (%s) first present GEN f%s = FIX1 f%s %+d'
                        % (name, kind, fg, fr, want))
            else:
                require('PACING-P1', False,
                        '%s (%s) missing from a dump' % (name, kind))
    for name, (lo, hi, owner) in sorted(sets['flights'].items()):
        if name in gk and name in rk:
            _, mg = eff_key(G, gk, name); _, mr = eff_key(R, rk, name)
            du = np.abs(mg - mr).max(axis=(1, 2))
            # span already bounded by intended_sets; guard anyway so a
            # hand-built sets / shorter dump fails named, never IndexError
            span_du = du[max(lo - f0, 0):min(hi - f0, F)]
            moved = span_du.size > 0 and span_du.max() > 1e-3
            landed = 0 <= hi - f0 < F and du[hi - f0] <= TOL_U
            require('U2-FLIGHT-APEX', moved and landed,
                    '%s differs in flight f%d-%d (max %.3g u) and lands on FIX1 '
                    'pose f%d (err %.3g u)'
                    % (name, lo, hi,
                       span_du.max() if span_du.size else float('nan'), hi,
                       du[hi - f0] if 0 <= hi - f0 < F else float('nan')))
        else:
            require('U2-FLIGHT-APEX', False, '%s missing from a dump' % name)
    for name, factor in sorted(sets['labels'].items()):
        require('U2-LABEL-SIZES', name in gk,
                '%s in GEN with declared factor %.6f (matrix checked above)'
                % (name, factor))
    sz = 'look|obj-prop|%s|["sz_fade"]|0' % sets['fade_control']
    if sz in gch:
        v = np.asarray(G['ch'][:F, gch[sz]], dtype=np.float64)
        ma = sets['measured_alpha']
        got = 1.0 - v[ma['frames'][0] - f0:ma['frames'][1] - f0 + 1]
        err = float(np.abs(got - np.asarray(ma['alpha'])).max())
        require('U2-DISSOLVE', err <= 1e-5,
                'control sz_fade opacity == measured_alpha f%d-%d (max err %.3g)'
                % (ma['frames'][0], ma['frames'][1], err))
    else:
        require('U2-DISSOLVE', False, 'GEN dump has no sz_fade channel %r' % sz)
    # FA-J22: gold arrow holds full size to f1697, hidden f1712
    fa = [n for n in sets['fa_j22'] if n in gk
          and type_of(types_g, n) != 'EMPTY']
    if fa:
        present_1697 = [n for n in fa if eff_key(G, gk, n)[0][1697 - f0]]
        present_1712 = [n for n in fa if eff_key(G, gk, n)[0][1712 - f0]]
        require('FA-J22', bool(present_1697) and not present_1712,
                'gold arrow subtree rendered f1697 (%d objects), absent f1712 (%d)'
                % (len(present_1697), len(present_1712)))
    else:
        require('FA-J22', False, 'gold arrow subtree missing from GEN dump')

    # U2-SET-LINK required: declared linked-set members restored in GEN at
    # the declared pose (sign full-size, never shrunk/squashed/reflected/
    # moved/recoloured), FIX1 never rendered them. Judged per member and
    # its '#N' instances, enumerating member keys in BOTH dumps: a
    # FIX1-only rendered instance fails by name (required looping GEN
    # keys only mapped it away, REV-U2-COMPARE-SET-INSTANCE), and a
    # GEN-only instance's basis direction/colour are judged against the
    # member's FIX1 basis/colour.
    set_basis = sets.get('set_basis_norms') or {}
    set_origin = sets.get('set_origin') or {}

    def _basis_decl(name):
        v = set_basis.get(name)
        if isinstance(v, (list, tuple)) and len(v) == 3 and all(
                isinstance(x, (int, float)) and not isinstance(x, bool)
                and np.isfinite(x) and x > 0 for x in v):
            return [float(x) for x in v]
        return None

    for name in sorted(set_members):
        keys_g = [k for k in sorted(gk) if base_of(k) == name]
        keys_r = [k for k in sorted(rk) if base_of(k) == name]
        if name not in gk:
            require('U2-SET-LINK', False,
                    '%s declared set member missing from GEN dump' % name)
        for key in sorted(set(keys_g) | set(keys_r)):
            if key not in gk:
                # FIX1-only member key: rendered there and missing in
                # GEN is a missing rendered object; dark there (the
                # shrunk sign) is the intended restoration, named ok
                er_r = eff_key(R, rk, key)[0]
                require('U2-SET-LINK', not er_r.any(),
                        '%s FIX1-only declared set key: rendered %d '
                        'frames in FIX1, missing in GEN%s'
                        % (key, int(er_r.sum()),
                           '' if not er_r.any() else
                           '; FIX1-only rendered instance fails'))
                continue
            eg, mg = eff_key(G, gk, key)
            pres_g = np.asarray(G['pres'][:F, gk[key]]) == 1
            want_basis = _basis_decl(name)
            want_or = set_origin.get(name)
            problems = []
            if type_of(types_g, key) is None or (key in rk and
                    type_of(types_g, key) != type_of(types_r, key)):
                problems.append('type gen %r != fix1 %r'
                                % (types_g.get(key), types_r.get(key)))
            if not pres_g.all():
                problems.append('present %d/%d frames' % (pres_g.sum(), F))
            if type_of(types_g, key) != 'EMPTY' and not eg.all():
                problems.append('rendered %d/%d frames' % (eg.sum(), F))
            if key in rk and eff_key(R, rk, key)[0].any():
                problems.append('FIX1 rendered it %d frames'
                                % eff_key(R, rk, key)[0].sum())
            # full basis, per axis: every column norm against the
            # declared norms, determinant > 0 (a gen-only reflection
            # has no FIX1 direction to differ from, so det is its gate)
            basis_g = mg[0, :, :3]
            norms_g = np.linalg.norm(basis_g, axis=0)
            if want_basis is None or not np.isfinite(mg).all() \
                    or np.abs(norms_g - np.asarray(want_basis)).max() > TOL_U:
                problems.append('basis norms %r != declared '
                                'gen_basis_norms %r'
                                % (norms_g.tolist(), set_basis.get(name)))
            det_g = float(np.linalg.det(basis_g)) \
                if np.isfinite(basis_g).all() else float('nan')
            if not np.isfinite(det_g) or det_g <= 0:
                problems.append('basis determinant %r <= 0 '
                                '(reflection/improper basis)' % det_g)
            # rigid set instance: normalised columns orthonormal, so a
            # shear preserving every column norm (gen-only, no FIX1
            # direction to differ from) still fails by name
            with np.errstate(divide='ignore', invalid='ignore'):
                unit_g = basis_g / norms_g
            orth = np.abs(unit_g.T @ unit_g - np.eye(3)).max() \
                if np.isfinite(unit_g).all() else float('nan')
            if not np.isfinite(orth) or orth > 1e-5:
                problems.append('basis not orthonormal (shear, max %.3g)'
                                % orth)
            if want_or is None or not np.isfinite(mg).all() \
                    or np.abs(mg[:, :, 3] - np.asarray(want_or)).max() > TOL_U:
                problems.append('origin %r != declared gen_origin %r'
                                % (mg[0, :, 3].tolist(), want_or))
            if np.abs(mg - mg[0]).max() > TOL_U:
                problems.append('matrix not constant (max dev %.3g u)'
                                % np.abs(mg - mg[0]).max())
            # direction/colour reference: this key in FIX1, else the
            # member itself in FIX1 (GEN-only instance), else none
            ref_key = key if key in rk else (name if name in rk else None)
            if ref_key is not None:
                _, mr = eff_key(R, rk, ref_key)
                with np.errstate(divide='ignore', invalid='ignore'):
                    bg = basis_g / norms_g
                    br = mr[0, :, :3] / np.linalg.norm(mr[0, :, :3], axis=0)
                if not np.isfinite(bg).all() or not np.isfinite(br).all() \
                        or np.abs(bg - br).max() > 1e-5:
                    problems.append('basis direction differs from FIX1 '
                                    '%r (max %.3g)'
                                    % (ref_key, np.abs(bg - br).max()))
                dc = np.abs(np.asarray(G['col'][:F, gk[key]], dtype=np.float64)
                            - np.asarray(R['col'][:F, rk[ref_key]],
                                         dtype=np.float64)).max()
                if not np.isfinite(dc) or dc > TOL_COL:
                    problems.append('colour differs from FIX1 %r '
                                    '(max %.3g)' % (ref_key, dc))
            require('U2-SET-LINK', not problems,
                    '%s restored in GEN at declared basis norms %r '
                    'origin %r, constant, FIX1 absent%s'
                    % (key, want_basis, want_or,
                       ('; ' + '; '.join(problems)) if problems else ''))

    # camera: projected difference on FIX1 origins, rig-proof filter
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None,
               filter='FIX1 depth>0.1 and within frame+100px '
                      '(fit_cam_rig.proof)',
               points_judged=0, points_excluded=0)
    if camk_g in gk and camk_r in rk and 'camera|lens' in rch \
            and 'camera|sensor_width' in rch:
        _, camM_r = eff_key(R, rk, camk_r)
        _, camM_g = eff_key(G, gk, camk_g)
        lens = np.asarray(R['ch'][:F, rch['camera|lens']], dtype=np.float64)
        sens = np.asarray(R['ch'][:F, rch['camera|sensor_width']], dtype=np.float64)
        lens_g = np.asarray(G['ch'][:F, gch['camera|lens']], dtype=np.float64) \
            if 'camera|lens' in gch else lens
        res_ok = isinstance(res, (list, tuple)) and len(res) == 2 and all(
            isinstance(v, (int, float)) and np.isfinite(v) and v > 0
            for v in res)
        lens_ok = bool(np.isfinite(lens).all() and np.isfinite(sens).all()
                       and np.isfinite(lens_g).all() and (lens > 0).all()
                       and (sens > 0).all() and (lens_g > 0).all())
        if not res_ok:
            fails.append(dict(kind='camera',
                              why='res missing/malformed: %r' % (res,)))
        if not lens_ok:
            fails.append(dict(kind='camera lens',
                              why='lens/sensor non-finite or non-positive'))
        elif np.abs(lens_g - lens).max() > TOL_CH:
            fails.append(dict(kind='camera lens', why='GEN lens differs from FIX1'))
        pts = [k for k in rk if k in gk
               and type_of(types_g, k) not in ('EMPTY', 'CAMERA', 'LIGHT')
               and type_of(types_r, k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts]
        worst, worst_f, judged, excluded, nonfinite = 0.0, None, 0, 0, 0
        if res_ok and lens_ok:
            for s in range(0, F, 128):
                e = min(F, s + 128)
                Rm = np.asarray(R['mw'][s:e][:, idx], dtype=np.float64) \
                    .reshape(e - s, -1, 3, 4)[:, :, :, 3]
                Pm = np.asarray(R['pres'][s:e][:, idx]) == 1

                def proj(Mc, ln):
                    q = np.einsum('fji,fkj->fki', Mc[:, :, :3],
                                  Rm - Mc[:, None, :, 3])
                    z = -q[:, :, 2]
                    sc = (ln / sens[s:e] * res[0])[:, None]
                    px = np.stack(
                        [res[0] / 2 + q[:, :, 0] / np.where(z == 0, np.nan, z) * sc,
                         res[1] / 2 - q[:, :, 1] / np.where(z == 0, np.nan, z) * sc], 2)
                    return px, z
                with np.errstate(divide='ignore', invalid='ignore',
                                 over='ignore'):
                    px_g, _z_g = proj(camM_g[s:e], lens_g[s:e])
                    px_r, z_r = proj(camM_r[s:e], lens[s:e])
                    d = np.abs(px_g - px_r)
                ok = Pm & camera_point_filter(px_r, z_r, res)
                judged += int(ok.sum())
                excluded += int((Pm & ~ok).sum())
                nonfinite += int((ok & ~np.isfinite(d).all(2)).sum())
                fin = ok[:, :, None] & np.isfinite(d)
                if fin.any():
                    m = float(d[fin].max())
                    if m > worst:
                        worst = m
                        worst_f = int(frames[s + np.argwhere(
                            fin & (d == m))[0][0]])
        cam.update(worst_px=worst, worst_frame=worst_f,
                   points_judged=judged, points_excluded=excluded)
        if res_ok and lens_ok and judged == 0:
            fails.append(dict(kind='camera',
                              why='no FIX1 origins pass rig-proof filter '
                                  '(depth>0.1, frame+100px): camera unchecked'))
        elif nonfinite:
            fails.append(dict(kind='camera',
                              why='projected diff non-finite on %d judged '
                                  'in-frame points' % nonfinite))
        elif worst > TOL_CAM_PX:
            fails.append(dict(kind='camera', why='in-frame projected diff '
                              '%.4f px at f%s > tol %.2f px'
                              % (worst, worst_f, TOL_CAM_PX)))
        elif res_ok and lens_ok:
            note('U2-CAM-RIG', camk_g, frames[0], frames[-1],
                 'in-frame projected diff worst %.4f px at f%s (tol %.2f, '
                 'judged %d, excluded %d by rig-proof filter)'
                 % (worst, worst_f, TOL_CAM_PX, judged, excluded))
    else:
        fails.append(dict(kind='camera', why='camera key/lens channel missing'))

    verdict = 'PASS' if not fails else 'FAIL'
    return dict(job='U2-COMPARE', verdict=verdict, frames=[int(frames[0]), int(frames[-1])],
                stats=stats, camera=cam,
                mapped={k: dict(count=len(v), rows=v[:50]) for k, v in sorted(mapped.items())},
                required=req, unmapped=rows[:100], fails=fails[:1000],
                n_fails=len(fails))


def main(argv):
    if '--selftest' in argv:
        return selftest()
    dd = argv[0]
    gen = argv[argv.index('--gen') + 1] if '--gen' in argv else 'gen'
    ref = argv[argv.index('--ref') + 1] if '--ref' in argv else 'fix1'
    out = argv[argv.index('--out') + 1] if '--out' in argv else \
        P('unit2-build', 'proof', 'gen-vs-fix1.json')
    rep = compare(dd, gen, ref)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as fh:
        json.dump(rep, fh, indent=1)
    print('COMPARE %s frames %s compared %d object-frames %d camera worst %.4f px '
          'mapped %s fails %d -> %s'
          % (rep['verdict'], rep['frames'], rep['stats']['compared'],
             rep['stats']['object_frames'], rep['camera']['worst_px'],
             {k: v['count'] for k, v in rep['mapped'].items()}, rep['n_fails'], out))
    for f in rep['fails'][:20]:
        print(' FAIL', f)
    return 0 if rep['verdict'] == 'PASS' else 1


# --- self-test: reference vs itself, required-fix direction, known-bads -------------
def _write_dump(dd, label, keys, types, channels, mw, col, pres, ch, not_evaluated=()):
    F = mw.shape[0]
    h = dict(label=label, eval_mode='depsgraph', not_evaluated=list(not_evaluated),
             late_keys={}, unreadable={}, sha256_before='x', sha256_after='x',
             frames=[1, F], n_frames=F, keys=keys, types=types, channels=channels,
             camera_key='Camera | Wide → Tray',
             camera_key_exact='Camera | Wide → Tray', res=[1280.0, 720.0],
             shapes={'mw.f32': list(mw.shape), 'col.f32': list(col.shape),
                     'pres.u8': list(pres.shape), 'ch.f32': list(ch.shape)})
    json.dump(h, open(os.path.join(dd, label + '.json'), 'w'))
    mw.astype(np.float32).tofile(os.path.join(dd, label + '.mw.f32'))
    col.astype(np.float32).tofile(os.path.join(dd, label + '.col.f32'))
    pres.astype(np.uint8).tofile(os.path.join(dd, label + '.pres.u8'))
    ch.astype(np.float32).tofile(os.path.join(dd, label + '.ch.f32'))


def selftest():
    import shutil
    dd = P('unit2-build', 'scratch', 'compare-selftest')
    shutil.rmtree(dd, ignore_errors=True)
    os.makedirs(dd)
    sets = intended_sets()
    F = 2748
    # synthetic pair: camera + one kept object + one label + one Clear copy
    label_name = 'Ink | SIZE'   # a label outside every flight subtree
    factor = sets['labels'][label_name]
    kept = sorted(n for n, o in sets['layout'].items() if o['group'].startswith('u2_props')
                  and n not in sets['labels'] and n not in sets['flights']
                  and n not in sets['flight_subtree']
                  and n not in sets['p1_subtree'])[0]
    # one real flight: root + non-label descendant + label descendant
    froot, fchild, flabel = 'B013 | Card galleon', 'Clay | galleon.001', \
        'Ink | galleon.001'
    flo, fhi, _ = sets['flight_subtree'][fchild]
    assert sets['flight_subtree'][flabel] == (flo, fhi, froot)
    keys_r = ['Camera | Wide → Tray', kept, label_name, 'Clear plate | ' + kept,
              froot, fchild, flabel]
    keys_g = [k for k in keys_r if not k.startswith('Clear plate | ')]
    types = {k: 'MESH' for k in keys_r}; types[keys_r[0]] = 'CAMERA'

    def base(keys):
        mw = np.tile(np.eye(3, 4), (F, len(keys), 1, 1)).astype(np.float64)
        mw[:, :, 2, 3] = 5.0            # in front of a camera at origin looking -Z? cam below
        mw[:, 0] = np.eye(3, 4)         # camera at origin
        mw[:, 1:, 2, 3] = -5.0
        col = np.ones((F, len(keys), 4))
        pres = np.ones((F, len(keys)), np.uint8)
        return mw.reshape(F, len(keys), 12), col, pres
    chans = ['camera|lens', 'camera|sensor_width']
    ch = np.tile([35.0, 36.0], (F, 1))
    mw_r, col_r, pres_r = base(keys_r)
    mw_g, col_g, pres_g = base(keys_g)
    # GEN label basis scaled by declared factor
    mg = mw_g.reshape(F, len(keys_g), 3, 4)
    mg[:, 2, :, :3] *= factor
    # GEN flight in [launch, land): root grows/translates vs FIX1, descendant
    # and label descendant follow rigidly (root delta applied, label factor
    # first); landing frame back on the FIX1 pose
    gi = {k: i for i, k in enumerate(keys_g)}
    ri = {k: i for i, k in enumerate(keys_r)}
    mr4 = mw_r.reshape(F, len(keys_r), 3, 4)
    mg[:, gi[flabel], :, :3] *= sets['labels'][flabel]
    for f in range(flo, fhi):
        root_g = mr4[f - 1, ri[froot]].copy()
        root_g[:, :3] *= 0.5
        root_g[:, 3] += [0.1, -0.05, 0.02]
        mg[f - 1, gi[froot]] = root_g
        g4 = np.eye(4); g4[:3] = root_g
        r4 = np.eye(4); r4[:3] = mr4[f - 1, ri[froot]]
        delta = g4 @ np.linalg.inv(r4)
        for name in (fchild, flabel):
            ex = np.eye(4); ex[:3] = mr4[f - 1, ri[name]]
            if name == flabel:
                ex[:3, :3] *= sets['labels'][flabel]
            mg[f - 1, gi[name]] = (delta @ ex)[:3]
    _write_dump(dd, 'fix1', keys_r, types, chans, mw_r, col_r, pres_r, ch,
                not_evaluated=['Clear plate | Kept | box'])
    _write_dump(dd, 'gen', keys_g, types, chans, mw_g, col_g, pres_g, ch)
    ok = []

    def t(name, cond):
        ok.append((name, bool(cond)))
        print(('PASS ' if cond else 'FAIL ') + name)

    # required fixes are absent from the synthetic pair, so judge mapping only here;
    # the real FIX1-vs-FIX1 run below proves the required-fix direction.
    rep = compare(dd, require_fixes=False)
    t('synthetic GEN (label factor + Clear deleted + rigid flight subtree) '
      'maps clean',
      rep['n_fails'] == 0 and 'U2-LABEL-SIZES' in rep['mapped']
      and 'U2-DELETE-CLEAR' in rep['mapped']
      and 'U2-FLIGHT-APEX' in rep['mapped'])
    # known-bad 1: kept object shifted
    mw_bad = mw_g.copy(); mw_bad.reshape(F, len(keys_g), 3, 4)[:, 1, 0, 3] += 0.01
    _write_dump(dd, 'gen', keys_g, types, chans, mw_bad, col_g, pres_g, ch)
    rep = compare(dd, require_fixes=False)
    t('known-bad shifted kept object FAILS unmapped',
      rep['verdict'] == 'FAIL' and any(r['key'] == kept for r in rep['unmapped']))
    # known-bad 2: label at wrong factor
    mw_bad = mw_g.copy(); mw_bad.reshape(F, len(keys_g), 3, 4)[:, 2, :, :3] *= 1.1
    _write_dump(dd, 'gen', keys_g, types, chans, mw_bad, col_g, pres_g, ch)
    rep = compare(dd, require_fixes=False)
    t('known-bad label wrong factor FAILS',
      rep['verdict'] == 'FAIL' and any(r['kind'] == 'label matrix' for r in rep['unmapped']))
    # known-bad 3: Clear copy rendered in GEN
    _write_dump(dd, 'gen', keys_r, types, chans, mw_r, col_r, pres_r, ch)
    rep = compare(dd, require_fixes=True)
    t('known-bad Clear copy in GEN FAILS',
      rep['verdict'] == 'FAIL' and any('deleted' in r['kind'] for r in rep['unmapped']))
    # known-bad 4: empty intended declarations (declared-but-missing)
    empty = dict(sets, labels={}, flights={}, flight_subtree={},
                 p1_subtree=set(), fade_members=set())
    _write_dump(dd, 'gen', keys_g, types, chans, mw_g, col_g, pres_g, ch)
    rep = compare(dd, sets=empty, require_fixes=False)
    t('known-bad empty intended sets FAIL (label diff unmapped)',
      rep['verdict'] == 'FAIL')
    # flight enumeration: members x boundary frames. An extra single-frame
    # shift of one member alone is non-rigid in span and unmapped outside
    # it (incl. land and land+1); a rigid extra shift of root+descendants
    # maps only inside [launch, land)
    apex = (flo + fhi) // 2
    bad_enum = []
    for name in (fchild, flabel, kept):
        for f in (flo - 1, flo, apex, fhi - 1, fhi, fhi + 1):
            mw_bad = mw_g.copy()
            mw_bad.reshape(F, len(keys_g), 3, 4)[f - 1, gi[name], 0, 3] += 0.01
            _write_dump(dd, 'gen', keys_g, types, chans, mw_bad, col_g, pres_g, ch)
            rep = compare(dd, require_fixes=False)
            if not (rep['verdict'] == 'FAIL'
                    and any(r['key'] == name for r in rep['unmapped'])):
                bad_enum.append(('single', name, f, rep['n_fails']))
    for f in (flo - 1, flo, apex, fhi - 1, fhi, fhi + 1):
        mw_bad = mw_g.copy()
        for name in (froot, fchild, flabel):
            mw_bad.reshape(F, len(keys_g), 3, 4)[f - 1, gi[name], 0, 3] += 0.01
        _write_dump(dd, 'gen', keys_g, types, chans, mw_bad, col_g, pres_g, ch)
        rep = compare(dd, require_fixes=False)
        if (flo <= f < fhi) != (rep['n_fails'] == 0):
            bad_enum.append(('rigid', f, rep['n_fails'],
                             [r['key'] for r in rep['unmapped']]))
    t('flight enumeration members x boundary frames (misses %r)' % (bad_enum,),
      not bad_enum)
    # flight_subtree set equality both ways, independent ancestor walk over
    # every layout object
    expect_sub = {}
    for fl in sets['diffs']['U2-FLIGHT-APEX']['flights']:
        roots = [fl['owner']] + [c['owner'] for c in fl.get('companions', [])]
        for name in sets['layout']:
            n, seen = name, set()
            while n is not None and n not in seen:
                if n in roots:
                    expect_sub[name] = (fl['launch'], fl['land'], n)
                    break
                seen.add(n)
                n = sets['layout'].get(n, {}).get('parent')
    t('flight_subtree == ancestor-walk enumeration (%d members)'
      % len(expect_sub), sets['flight_subtree'] == expect_sub)
    # declared-but-missing / malformed flight declarations fail by name
    import copy as _copy
    spec_src = P('unit2-build', 'spec')
    diffs_data = json.load(open(os.path.join(spec_src,
                                             'intended-differences.json')))
    malformed = []
    def _flights(d):
        return d['differences'][[x['id'] for x in d['differences']]
                                .index('U2-FLIGHT-APEX')]['flights']
    for tag, mutate in (
            ('missing root', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0].update(owner='No such | flight root')),
            ('duplicate flight', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'].append(dict(d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0]))),
            ('empty span', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0].update(land=d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0]['launch'])),
            ('companion no owner', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0].update(companions=[{}])),
            ('flights empty', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ].update(flights=[])),
            ('launch float', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-FLIGHT-APEX')
            ]['flights'][0].update(launch=110.5)),
            # span bounds (REV-U2-COMPARE-FLIGHT-SUBTREE): negative/zero
            # launch widens the clamped exemption to frame 1; land past
            # the last frame maps after landing / crashed unnamed
            ('launch negative', lambda d: _flights(d)[0].update(launch=-5)),
            ('launch zero', lambda d: _flights(d)[0].update(launch=0)),
            ('land huge', lambda d: _flights(d)[0].update(land=99999)),
            ('land past end', lambda d: _flights(d)[0].update(
                land=sets['frame_range'][1] + 1)),
            ('launch at end', lambda d: _flights(d)[0].update(
                launch=sets['frame_range'][1],
                land=sets['frame_range'][1] + 1)),
            # disjoint roots: nested root = overlapping subtree + extra
            # free root, every nesting order/shape
            ('companion descendant of owner', lambda d: _flights(d)[1]
                .update(companions=[{'owner': 'Clay | galleon.001'}])),
            ('owner descendant of companion', lambda d: _flights(d)[1]
                .update(owner='Clay | galleon.001',
                        companions=[{'owner': 'B013 | Card galleon'}])),
            ('companion descendant of companion',
             lambda d: _flights(d)[0].update(companions=[
                 {'owner': 'B013 | Card galleon'},
                 {'owner': 'Clay | galleon.001'}])),
            ('later root inside earlier subtree',
             lambda d: _flights(d).append(
                 {'owner': 'Clay | galleon.001', 'launch': 800,
                  'land': 816, 'companions': []})),
            ('earlier root inside later subtree',
             lambda d: _flights(d).insert(0,
                 {'owner': 'Clay | galleon.001', 'launch': 800,
                  'land': 816, 'companions': []}))):
        sd = os.path.join(dd, 'spec-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        mutate(data)
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'), 'w'))
        try:
            intended_sets(sd)
            malformed.append((tag, 'accepted'))
        except ValueError as exc:
            if 'U2-FLIGHT-APEX' not in str(exc):
                malformed.append((tag, str(exc)))
        except Exception as exc:   # unnamed crash is a miss, not a refusal
            malformed.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    t('malformed flight declarations fail by name (misses %r)' % (malformed,),
      not malformed)
    # unit frame range declaration shapes + boundary spans accepted
    range_bad, range_ok = [], []
    for tag, render in (('render missing', None),
                        ('frame_end string', {'frame_start': 1,
                                              'frame_end': '2748'}),
                        ('frame_start bool', {'frame_start': True,
                                              'frame_end': 2748}),
                        ('frame_end missing', {'frame_start': 1}),
                        ('range empty', {'frame_start': 2748,
                                         'frame_end': 2748}),
                        ('range reversed', {'frame_start': 2748,
                                            'frame_end': 1}),
                        ('render list', [1, 2748])):
        sd = os.path.join(dd, 'spec-range-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json',
                   'intended-differences.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        if render is not None:
            json.dump(render, open(os.path.join(sd, 'render.json'), 'w'))
        try:
            intended_sets(sd)
            range_bad.append((tag, 'accepted'))
        except ValueError as exc:
            if 'U2-FLIGHT-APEX' not in str(exc):
                range_bad.append((tag, str(exc)))
        except Exception as exc:
            range_bad.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    for tag, mutate in (('live declarations', lambda d: None),
                        ('boundary span', lambda d: _flights(d)[0].update(
                            launch=sets['frame_range'][0],
                            land=sets['frame_range'][1]))):
        sd = os.path.join(dd, 'spec-range-ok-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        mutate(data)
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'),
                             'w'))
        try:
            got = intended_sets(sd)
            if len(got['flights']) != 8 or len(got['flight_subtree']) != 76:
                range_ok.append((tag, len(got['flights']),
                                 len(got['flight_subtree'])))
        except Exception as exc:
            range_ok.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    t('frame range shapes fail by name, boundary/live spans accepted '
      '(misses %r %r)' % (range_bad, range_ok),
      not range_bad and not range_ok)
    # U2-SET-LINK declaration shapes: entry/objects/pose absent, empty or
    # malformed fails by name (declared-but-missing, U2-COMPARE-SET-INSTANCE)
    set_malformed, set_accepted = [], []
    for tag, entry in (
            ('objects empty', {'id': 'U2-SET-LINK', 'objects': []}),
            ('objects none', {'id': 'U2-SET-LINK', 'objects': None}),
            ('objects string', {'id': 'U2-SET-LINK', 'objects': 'Sign'}),
            ('objects int', {'id': 'U2-SET-LINK', 'objects': 123}),
            ('objects empty name', {'id': 'U2-SET-LINK', 'objects': ['']}),
            ('objects int name', {'id': 'U2-SET-LINK', 'objects': [123]}),
            ('objects dict name', {'id': 'U2-SET-LINK', 'objects': [{}]}),
            ('objects duplicate', {'id': 'U2-SET-LINK',
                                   'objects': ['Sign', 'Sign']}),
            ('entry string', 'U2-SET-LINK'),
            ('entry list', ['U2-SET-LINK']),
            ('entry none', None),
            ('entry int', 123),
            ('entry absent', None),
            ('objects absent', {'id': 'U2-SET-LINK'}),
            ('pose absent', {'id': 'U2-SET-LINK', 'objects': ['Sign']}),
            ('object in layout',
             {'id': 'U2-SET-LINK',
              'objects': [sorted(sets['layout'])[0]],
              'gen_basis_norms': {sorted(sets['layout'])[0]: [1.0, 1.0, 1.0]},
              'gen_origin': {sorted(sets['layout'])[0]: [0, 0, 0]}}),
            ('gen_basis_norms absent',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_scale only (max-scale declaration refused)',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_scale': {'Sign': 1.041},
              'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_origin absent', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                   'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]}}),
            ('gen_basis_norms missing member',
             {'id': 'U2-SET-LINK', 'objects': ['Sign', 'Other'],
              'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},
              'gen_origin': {'Sign': [0, 0, 0], 'Other': [0, 0, 0]}}),
            ('gen_basis_norms extra member',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0], 'Extra': [1.0, 1.0, 1.0]},
              'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms zero axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                'gen_basis_norms': {'Sign': [1.0, 0, 1.0]},
                                'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms negative axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                    'gen_basis_norms': {'Sign': [1.0, -1.0, 1.0]},
                                    'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms bool axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                'gen_basis_norms': {'Sign': [True, 1.0, 1.0]},
                                'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms string axis', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                  'gen_basis_norms': {'Sign': ['1.041', 1.0, 1.0]},
                                  'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_origin missing member',
             {'id': 'U2-SET-LINK', 'objects': ['Sign', 'Other'],
              'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0], 'Other': [1.0, 1.0, 1.0]},
              'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_origin extra member',
             {'id': 'U2-SET-LINK', 'objects': ['Sign'],
              'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},
              'gen_origin': {'Sign': [0, 0, 0], 'Extra': [0, 0, 0]}}),
            ('gen_origin short', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                  'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},
                                  'gen_origin': {'Sign': [0, 0]}}),
            ('gen_origin string', {'id': 'U2-SET-LINK', 'objects': ['Sign'],
                                   'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0]},
                                   'gen_origin': {'Sign': 'here'}}),
            ('gen_basis_norms scalar', {'id': 'U2-SET-LINK',
                                        'objects': ['Sign'],
                                        'gen_basis_norms': {'Sign': 1.041},
                                        'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms short', {'id': 'U2-SET-LINK',
                                       'objects': ['Sign'],
                                       'gen_basis_norms': {'Sign': [1.0, 1.0]},
                                       'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms long', {'id': 'U2-SET-LINK',
                                      'objects': ['Sign'],
                                      'gen_basis_norms': {'Sign': [1.0, 1.0, 1.0, 1.0]},
                                      'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms nan axis', {'id': 'U2-SET-LINK',
                                          'objects': ['Sign'],
                                          'gen_basis_norms': {'Sign': [float('nan'), 1.0, 1.0]},
                                          'gen_origin': {'Sign': [0, 0, 0]}}),
            ('gen_basis_norms inf axis', {'id': 'U2-SET-LINK',
                                          'objects': ['Sign'],
                                          'gen_basis_norms': {'Sign': [float('inf'), 1.0, 1.0]},
                                          'gen_origin': {'Sign': [0, 0, 0]}}),
            ('entry duplicate', {'id': 'U2-SET-LINK', 'objects': ['X'],
                                 'gen_basis_norms': {'X': [1.0, 1.0, 1.0]},
                                 'gen_origin': {'X': [0, 0, 0]}})):
        sd = os.path.join(dd, 'spec-set-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        idx = [x['id'] for x in data['differences']].index('U2-SET-LINK')
        if tag == 'entry duplicate':
            data['differences'].append(entry)
        elif tag == 'entry absent':
            data['differences'].pop(idx)
        else:
            data['differences'][idx] = entry
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'), 'w'))
        try:
            intended_sets(sd)
            set_malformed.append((tag, 'accepted'))
        except ValueError as exc:
            if 'U2-SET-LINK' not in str(exc) and \
                    'intended-differences entry' not in str(exc):
                set_malformed.append((tag, str(exc)))
        except Exception as exc:   # unnamed crash is a miss, not a refusal
            set_malformed.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    for tag, mutate, want in (
            ('live declaration', lambda d: None, sets['set_members']),
            ('declared single', lambda d: d['differences'][
                [x['id'] for x in d['differences']].index('U2-SET-LINK')
            ].update(objects=['Declared | sign'],
                     gen_basis_norms={'Declared | sign': [0.7675, 1.0411, 0.7675]},
                     gen_origin={'Declared | sign': [0, 4.1, 1.1]}),
             {'Declared | sign'})):
        sd = os.path.join(dd, 'spec-set-ok-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        mutate(data)
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'), 'w'))
        try:
            got_sets = intended_sets(sd)
            got = got_sets['set_members']
            if got != want or set(got_sets['set_basis_norms']) != want \
                    or set(got_sets['set_origin']) != want:
                set_accepted.append((tag, got))
        except Exception as exc:
            set_accepted.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    t('U2-SET-LINK declaration shapes: absent/malformed fail by name, '
      'live/single accepted (misses %r %r)' % (set_malformed, set_accepted),
      not set_malformed and not set_accepted)
    # PACING-P1 declaration shapes (U2-COMPARE-PACING-ROOT): the shifted /
    # unshifted partition is declared data; every malformed shape fails by
    # name, never inferred from first-present frames
    def _p1(d):
        return d['differences'][[x['id'] for x in d['differences']]
                                .index('PACING-P1')]
    pacing_bad = []
    for tag, mutate in (
            ('entry missing', lambda d: d['differences'].pop(
                [x['id'] for x in d['differences']].index('PACING-P1'))),
            ('objects missing', lambda d: _p1(d).pop('objects')),
            ('objects empty', lambda d: _p1(d).update(objects=[])),
            ('objects duplicate', lambda d: _p1(d)['objects'].append(
                _p1(d)['objects'][0])),
            ('shifted missing', lambda d: _p1(d).pop('shifted_objects')),
            ('unshifted missing', lambda d: _p1(d).pop('unshifted_objects')),
            ('shifted empty', lambda d: _p1(d).update(shifted_objects=[])),
            ('unshifted empty', lambda d: _p1(d).update(unshifted_objects=[])),
            ('root in both', lambda d: _p1(d)['shifted_objects'].append(
                _p1(d)['unshifted_objects'][0])),
            ('object in neither', lambda d: _p1(d)['shifted_objects'].pop()),
            ('extra shifted', lambda d: _p1(d)['shifted_objects'].append(
                'No such | pacing')),
            ('shifted duplicate', lambda d: _p1(d)['shifted_objects'].append(
                _p1(d)['shifted_objects'][0])),
            ('shifted string', lambda d: _p1(d).update(
                shifted_objects='Registration | 2')),
            ('unshifted int name', lambda d: _p1(d).update(
                unshifted_objects=[123])),
            ('shift zero', lambda d: _p1(d).update(shift_frames=0)),
            ('shift bool', lambda d: _p1(d).update(shift_frames=True)),
            ('shift string', lambda d: _p1(d).update(shift_frames='-24')),
            ('shift float', lambda d: _p1(d).update(shift_frames=-24.0)),
            ('object not in layout', lambda d: (
                _p1(d)['objects'].append('No such | pacing'),
                _p1(d)['shifted_objects'].append('No such | pacing')))):
        sd = os.path.join(dd, 'spec-pacing-' + tag.replace(' ', '-'))
        os.makedirs(sd)
        for fn in ('layout.json', 'fades.json', 'look.json', 'render.json'):
            os.symlink(os.path.join(spec_src, fn), os.path.join(sd, fn))
        data = _copy.deepcopy(diffs_data)
        mutate(data)
        json.dump(data, open(os.path.join(sd, 'intended-differences.json'),
                             'w'))
        try:
            intended_sets(sd)
            pacing_bad.append((tag, 'accepted'))
        except ValueError as exc:
            if 'PACING-P1' not in str(exc):
                pacing_bad.append((tag, str(exc)))
        except Exception as exc:   # unnamed crash is a miss, not a refusal
            pacing_bad.append((tag, '%s: %s' % (type(exc).__name__, exc)))
    t('PACING-P1 declaration shapes fail by name; live partition is root + '
      '5 shifted (misses %r)' % (pacing_bad,),
      not pacing_bad
      and sets['p1_unshifted'] == ['B009 | Traced baseline']
      and sets['p1_shifted'] == ['Line | Datum', 'Line | Datum.001',
                                 'Registration | 2', 'Registration | 4',
                                 'Registration | 8']
      and sets['p1_shift'] == -24)
    # PACING-P1 required enumeration: root vs shifted x first-present
    # GEN/FIX1 (None = never present), missing keys, partition shapes
    pacing_dd = os.path.join(dd, 'pacing')
    os.makedirs(pacing_dd)
    proot, preg = 'B009 | Traced baseline', 'Registration | 2'
    pcam = 'Camera | Wide \u2192 Tray'

    def pacing_case(fg_root, fr_root, fg_reg, fr_reg, over=None, drop=()):
        first = {'gen': {proot: fg_root, preg: fg_reg},
                 'fix1': {proot: fr_root, preg: fr_reg}}
        for side in ('gen', 'fix1'):
            ks = [k for k in (pcam, proot, preg)
                  if (side, k) not in drop]
            mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            pres = np.ones((F, len(ks)), np.uint8)
            for name in (proot, preg):
                if name in ks:
                    f = first[side][name]
                    pres[:, ks.index(name)] = 0
                    if f is not None:
                        pres[f - 1:, ks.index(name)] = 1
            _write_dump(pacing_dd, side, ks,
                        {pcam: 'CAMERA', proot: 'EMPTY', preg: 'EMPTY'},
                        chans, mw.reshape(F, len(ks), 12),
                        np.ones((F, len(ks), 4)), pres, ch)
        sets_p = dict(sets, labels={}, flights={}, flight_subtree={},
                      p1_objects=[proot, preg], p1_shifted=[preg],
                      p1_unshifted=[proot], p1_shift=-24,
                      p1_subtree={proot, preg}, fade_members=set(),
                      fa_j22=set(), set_members=set())
        sets_p.update(over or {})
        rep = compare(pacing_dd, sets=sets_p, require_fixes=True)
        return [r['ok'] for r in rep['required'] if r['fix'] == 'PACING-P1']

    pacing_misses = []
    for tag, args, want in (
            ('live shape root f1 both, reg 48->24', (1, 1, 24, 48), [True, True]),
            ('reg unshifted 48->48 (known-bad)', (1, 1, 48, 48), [True, False]),
            ('reg shift -23', (1, 1, 25, 48), [True, False]),
            ('reg shift -25', (1, 1, 23, 48), [True, False]),
            ('reg boundary 25->1', (1, 1, 1, 25), [True, True]),
            ('root starts later, unchanged', (100, 100, 24, 48), [True, True]),
            ('root shifted in GEN', (25, 1, 24, 48), [False, True]),
            ('root early in GEN only', (1, 25, 24, 48), [False, True]),
            ('root absent GEN', (None, 1, 24, 48), [False, True]),
            ('root absent FIX1', (1, None, 24, 48), [False, True]),
            ('reg absent GEN', (1, 1, None, 48), [True, False]),
            ('reg absent FIX1', (1, 1, 24, None), [True, False])):
        got = pacing_case(*args)
        if got != want:
            pacing_misses.append((tag, want, got))
    for tag, over, drop in (
            ('reg key missing GEN', None, (('gen', preg),)),
            ('root key missing FIX1', None, (('fix1', proot),)),
            ('partition overlap', dict(p1_shifted=[preg, proot]), ()),
            ('partition unshifted empty', dict(p1_unshifted=[]), ()),
            ('partition shifted missing', dict(p1_shifted=None), ()),
            ('partition extra object', dict(p1_shifted=[preg, 'X | y']), ()),
            ('shift zero in sets', dict(p1_shift=0), ())):
        got = pacing_case(1, 1, 24, 48, over=over, drop=drop)
        want = [True, False] if drop == (('gen', preg),) else \
            [False, True] if drop else [False]
        if got != want:
            pacing_misses.append((tag, want, got))
    t('PACING-P1 required enumeration root vs shifted x first-present '
      '(misses %r)' % (pacing_misses,), not pacing_misses)
    _write_dump(dd, 'gen', keys_g, types, chans, mw_g, col_g, pres_g, ch)
    # duplicate-instance enumeration (U2-COMPARE-DUP-INSTANCE): '#N' keys by
    # base-in-layout x in-gen x in-fix1 x rendered, plus declared-set,
    # Clear, label, EMPTY, camera and non-digit-'#' shapes; each shape is
    # mapped or failed by name. Required-fix rows unrelated to these keys
    # (dissolve/FA-J22 on the synthetic pair) are judged per key below.
    dup_dd = os.path.join(dd, 'dup')
    os.makedirs(dup_dd)
    layout2 = dict(sets['layout'], **{'Hash # tag': {'group': 'synthetic'}})
    sets2 = dict(sets, layout=layout2, set_members={'Declared | sign'},
                 p1_objects=[], p1_subtree=set(), flights={},
                 flight_subtree={}, labels={label_name: factor},
                 fade_members=set(), fa_j22=set())
    # (key, type, in_gen, in_fix1, pres_gen, pres_fix1, gen_basis_scale)
    shapes = [
        (kept, 'MESH', True, True, 1, 1, 1.0),
        (kept + '#9', 'MESH', True, True, 1, 1, 1.0),          # dup, identical
        (kept + '#2', 'MESH', True, True, 1, 1, 1.0),          # dup, channel bad
        (kept + '#3', 'MESH', True, False, 1, 0, 1.0),         # dup gen-only drawn
        (kept + '#4', 'MESH', False, True, 0, 1, 1.0),         # dup fix1-only drawn
        (kept + '#5', 'MESH', True, False, 0, 0, 1.0),         # dup gen-only dark
        (kept + '#6', 'MESH', False, True, 0, 0, 1.0),         # dup fix1-only dark
        (kept + '#7', 'MESH', True, True, 0, 0, 1.0),          # dup both dark
        (kept + '#8', 'MESH', True, True, 1, 1, 1.0),          # dup, channel gen-only
        (label_name, 'FONT', True, True, 1, 1, factor),
        (label_name + '#2', 'FONT', True, True, 1, 1, factor),  # label dup x factor
        (label_name + '#3', 'FONT', True, True, 1, 1, factor * 1.1),
        ('Declared | sign#2', 'FONT', True, True, 1, 1, 1.0),  # declared set dup
        ('Undeclared | sign#2', 'FONT', True, True, 1, 1, 1.0),
        ('Gone | base#2', 'MESH', False, True, 0, 1, 1.0),     # deleted-base dup
        ('Gone | base#3', 'MESH', True, True, 1, 1, 1.0),
        ('Gone | base#4', 'MESH', True, False, 0, 0, 1.0),
        ('Clear plate | ' + kept + '#2', 'MESH', True, True, 1, 1, 1.0),
        ('Clear plate | gen only', 'MESH', True, False, 1, 0, 1.0),
        ('Hash # tag', 'MESH', True, True, 1, 1, 1.0),         # '#' in the name
        ('Hash # tag#2', 'MESH', True, True, 1, 1, 1.0),
        (kept + ' empty#2', 'EMPTY', True, True, 1, 1, 1.0),
        ('Camera | Wide \u2192 Tray#2', 'CAMERA', True, False, 1, 0, 1.0),
    ]
    # kept+' empty#2' base is not in layout: make it a kept EMPTY instead
    layout2[kept + ' empty'] = {'group': 'synthetic'}
    cam = 'Camera | Wide \u2192 Tray'

    def dup_dump(label, side):
        ks = [cam] + [s[0] for s in shapes if s[2 if side == 'gen' else 3]]
        mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
        mw[:, 1:, 2, 3] = -5.0
        pres = np.ones((F, len(ks)), np.uint8)
        for s in shapes:
            if s[0] in ks:
                i = ks.index(s[0])
                pres[:, i] = s[4 if side == 'gen' else 5]
                if side == 'gen':
                    mw[:, i, :, :3] *= s[6]
        col = np.ones((F, len(ks), 4))
        return ks, mw.reshape(F, len(ks), 12), col, pres

    dtypes = {s[0]: s[1] for s in shapes}
    dtypes[cam] = 'CAMERA'
    kg, mwg2, colg2, presg2 = dup_dump('gen', 'gen')
    kr, mwr2, colr2, presr2 = dup_dump('fix1', 'fix1')
    chans_g = chans + [kept + '#2|body_hash', label_name + '#2|body_hash',
                       kept + '#8|body_hash']
    chans_r = chans + [kept + '#2|body_hash', label_name + '#2|body_hash',
                       'Gone | base#2|body_hash']
    chg2 = np.tile([35.0, 36.0, 1.0, 1.0, 1.0], (F, 1))
    chr2 = np.tile([35.0, 36.0, 2.0, 2.0, 2.0], (F, 1))
    _write_dump(dup_dd, 'gen', kg, dtypes, chans_g, mwg2, colg2, presg2, chg2)
    _write_dump(dup_dd, 'fix1', kr, dtypes, chans_r, mwr2, colr2, presr2, chr2)
    rep = compare(dup_dd, sets=sets2, require_fixes=True)

    def bad_kinds(key):
        return sorted(r['kind'] for r in rep['unmapped'] if r.get('key') == key)

    def notes_of(key):
        return sorted(fix for fix, v in rep['mapped'].items()
                      for r in v['rows'] if r['key'] == key)

    expect = [
        # key, expected bad kinds, expected mapped categories (subset)
        (kept + '#9', [], []),
        (kept + '#3', ['presence'], []),
        (kept + '#4', ['presence'], []),
        (kept + '#5', [], ['NON-RENDERING']),
        (kept + '#6', [], ['NON-RENDERING']),
        (kept + '#7', [], []),
        (kept + '#8', ['channel missing'], []),
        (label_name + '#2', [], ['U2-LABEL-SIZES']),
        (label_name + '#3', ['label matrix'], []),
        ('Declared | sign#2', [], []),
        ('Undeclared | sign#2', ['deleted object rendered in GEN'], []),
        ('Gone | base#2', [], ['U2-DELETE-CLEAR']),
        ('Gone | base#3', ['deleted object rendered in GEN'], []),
        ('Gone | base#4', [], ['NON-RENDERING']),
        ('Clear plate | ' + kept + '#2',
         ['deleted object rendered in GEN'], []),
        ('Clear plate | gen only', ['deleted object rendered in GEN'], []),
        ('Hash # tag', [], []),
        ('Hash # tag#2', [], []),
        (kept + ' empty#2', [], []),
        ('Camera | Wide \u2192 Tray#2', [], ['NON-RENDERING']),
    ]
    problems = []
    for key, want_bad, want_notes in expect:
        got_bad, got_notes = bad_kinds(key), notes_of(key)
        print(' shape %-38s bad=%s notes=%s' % (key, got_bad, got_notes))
        if got_bad != want_bad or not set(want_notes) <= set(got_notes):
            problems.append((key, want_bad, got_bad, want_notes, got_notes))
    # channel shapes: kept#2 body_hash differs both sides -> channel fail by
    # name; label#2 body_hash -> LABEL-SIZES; deleted-base channel fix1-only
    # -> DELETE-CLEAR
    if bad_kinds(kept + '#2') != ['channel ' + kept + '#2|body_hash']:
        problems.append(('kept#2 channel', bad_kinds(kept + '#2')))
    if 'U2-DELETE-CLEAR' not in notes_of('Gone | base#2|body_hash'):
        problems.append(('gone#2 channel', notes_of('Gone | base#2|body_hash')))
    # required DELETE-CLEAR counts Clear + deleted-base instances only:
    # Undeclared#2, Gone#3, Gone#4, Clear#2, Clear gen-only = 5, never the
    # kept/label/declared/hash duplicate instances
    req_clear = [r for r in rep['required'] if r['fix'] == 'U2-DELETE-CLEAR'][0]
    if req_clear['ok'] or '(5 present)' not in req_clear['check']:
        problems.append(('required DELETE-CLEAR count', req_clear))
    t('duplicate-instance enumeration: %d shapes mapped/failed by name'
      % len(expect), not problems)
    for p in problems:
        print('  PROBLEM', p)
    # shifted duplicate instance fails unmapped (known-bad, by name)
    mw_bad = mwg2.copy()
    mw_bad.reshape(F, len(kg), 3, 4)[:, kg.index(kept + '#9'), 0, 3] += 0.01
    _write_dump(dup_dd, 'gen', kg, dtypes, chans_g, mw_bad, colg2, presg2, chg2)
    rep = compare(dup_dd, sets=sets2, require_fixes=True)
    t('known-bad shifted duplicate instance #9 FAILS unmapped',
      any(r['key'] == kept + '#9' and r['kind'] == 'matrix'
          for r in rep['unmapped']))
    # type-pair x side, colour non-finite, non-ASCII suffix enumeration
    # (U2-COMPARE-DUP-INSTANCE-2): per-side types, never one shared dict --
    # a shared types dict cannot express the EMPTY-in-GEN shape
    def small_case(keys_g, keys_r, types_g, types_r, shift=None,
                   col_bad=None, sets_over=None, require=False):
        def arr(keys, side):
            mw = np.tile(np.eye(3, 4), (F, len(keys), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            col = np.ones((F, len(keys), 4))
            if shift and side == 'gen' and shift in keys:
                mw[:, keys.index(shift), 0, 3] += 0.01
            if col_bad and col_bad[1] == side and col_bad[0] in keys:
                col[col_bad[2] - 1, keys.index(col_bad[0]), 0] = col_bad[3]
            return mw.reshape(F, len(keys), 12), col, \
                np.ones((F, len(keys)), np.uint8)
        mwg4, colg4, presg4 = arr(keys_g, 'gen')
        mwr4, colr4, presr4 = arr(keys_r, 'fix1')
        _write_dump(dup_dd, 'gen', keys_g, types_g, chans, mwg4, colg4,
                    presg4, ch)
        _write_dump(dup_dd, 'fix1', keys_r, types_r, chans, mwr4, colr4,
                    presr4, ch)
        return compare(dup_dd, sets=dict(sets2, labels={},
                                         **(sets_over or {})),
                       require_fixes=require)

    def kinds_for(rep, key):
        return sorted(r['kind'] for r in rep['unmapped']
                      if r.get('key') == key)

    dup2 = kept + '#2'
    type_problems = []
    # (gen type, fix1 type, shifted, expected bad kinds for dup2);
    # None = type entry absent on that side
    for tg, tr, shifted, want in (
            ('MESH', 'MESH', True, ['matrix']),
            ('MESH', 'MESH', False, []),
            ('EMPTY', 'MESH', True, ['matrix', 'type mismatch']),
            ('CAMERA', 'MESH', True, ['matrix', 'type mismatch']),
            ('MESH', 'EMPTY', True, ['matrix', 'type mismatch']),
            ('MESH', 'CAMERA', True, ['matrix', 'type mismatch']),
            ('EMPTY', 'CAMERA', True, ['matrix', 'type mismatch']),
            ('EMPTY', 'MESH', False, ['type mismatch']),
            ('EMPTY', 'EMPTY', True, []),        # agreed EMPTY: non-rendering
            ('CAMERA', 'CAMERA', True, []),      # agreed non-scene camera
            (None, 'MESH', True, ['matrix', 'type missing']),
            ('MESH', None, True, ['matrix', 'type missing']),
            (None, None, True, ['matrix', 'type missing']),
            ('', 'MESH', True, ['matrix', 'type missing']),
            (123, 'MESH', True, ['matrix', 'type missing'])):
        ks = [cam, kept, dup2]
        tg_d = {cam: 'CAMERA', kept: 'MESH'}
        tr_d = {cam: 'CAMERA', kept: 'MESH'}
        if tg is not None:
            tg_d[dup2] = tg
        if tr is not None:
            tr_d[dup2] = tr
        rep = small_case(ks, ks, tg_d, tr_d,
                         shift=dup2 if shifted else None)
        if kinds_for(rep, dup2) != want:
            type_problems.append(('pair', tg, tr, shifted, want,
                                  kinds_for(rep, dup2)))
    # base object, same gate (not only '#N')
    for tg, tr in (('EMPTY', 'MESH'), ('CAMERA', 'MESH')):
        ks = [cam, kept]
        rep = small_case(ks, ks, {cam: 'CAMERA', kept: tg},
                         {cam: 'CAMERA', kept: tr}, shift=kept)
        if kinds_for(rep, kept) != ['matrix', 'type mismatch']:
            type_problems.append(('base', tg, tr, kinds_for(rep, kept)))
    # one-sided keys: gen-only Camera#2 / EMPTY stay NON-RENDERING, a
    # one-sided key with no type fails by name
    for tag, kg4, kr4, tg_d, tr_d, key, want in (
            ('gen camera', [cam, kept, cam + '#2'], [cam, kept],
             {cam: 'CAMERA', kept: 'MESH', cam + '#2': 'CAMERA'},
             {cam: 'CAMERA', kept: 'MESH'}, cam + '#2', []),
            ('gen empty', [cam, kept, kept + '#3'], [cam, kept],
             {cam: 'CAMERA', kept: 'MESH', kept + '#3': 'EMPTY'},
             {cam: 'CAMERA', kept: 'MESH'}, kept + '#3', []),
            ('fix1 empty', [cam, kept], [cam, kept, kept + '#3'],
             {cam: 'CAMERA', kept: 'MESH'},
             {cam: 'CAMERA', kept: 'MESH', kept + '#3': 'EMPTY'},
             kept + '#3', []),
            ('gen no type', [cam, kept, kept + '#3'], [cam, kept],
             {cam: 'CAMERA', kept: 'MESH'},
             {cam: 'CAMERA', kept: 'MESH'}, kept + '#3',
             ['presence', 'type missing']),
            ('fix1 no type', [cam, kept], [cam, kept, kept + '#3'],
             {cam: 'CAMERA', kept: 'MESH'},
             {cam: 'CAMERA', kept: 'MESH'}, kept + '#3',
             ['presence', 'type missing'])):
        rep = small_case(kg4, kr4, tg_d, tr_d)
        if kinds_for(rep, key) != want:
            type_problems.append((tag, want, kinds_for(rep, key)))
    t('type-pair x side enumeration (misses %r)' % (type_problems,),
      not type_problems)
    colour_problems = []
    for tag, key, side, frame, value, over in (
            ('base NaN gen', kept, 'gen', 100, np.nan, None),
            ('dup inf gen', dup2, 'gen', 100, np.inf, None),
            ('dup NaN fix1', dup2, 'fix1', 100, np.nan, None),
            ('dup -inf gen', dup2, 'gen', 100, -np.inf, None),
            ('fade-span NaN', kept, 'gen', 1460, np.nan,
             dict(fade_members={kept})),
            ('pacing NaN', kept, 'gen', 100, np.nan,
             dict(p1_subtree={kept}))):
        ks = [cam, kept, dup2]
        td = {cam: 'CAMERA', kept: 'MESH', dup2: 'MESH'}
        rep = small_case(ks, ks, td, td,
                         col_bad=(key, side, frame, value), sets_over=over)
        if kinds_for(rep, key) != ['colour']:
            colour_problems.append((tag, kinds_for(rep, key)))
    # finite colour diff control: still an ordinary colour fail
    ks = [cam, kept, dup2]
    td = {cam: 'CAMERA', kept: 'MESH', dup2: 'MESH'}
    rep = small_case(ks, ks, td, td, col_bad=(dup2, 'gen', 100, 0.5))
    if kinds_for(rep, dup2) != ['colour']:
        colour_problems.append(('finite control', kinds_for(rep, dup2)))
    t('colour non-finite enumeration (misses %r)' % (colour_problems,),
      not colour_problems)
    suffix_problems = []
    for suf in ('#\u00b2', '#\u0662', '#2a', '#'):
        key = kept + suf
        if split_instance(key) != (key, None):
            suffix_problems.append(('split', suf, split_instance(key)))
        ks = [cam, kept, key]
        td = {cam: 'CAMERA', kept: 'MESH', key: 'MESH'}
        rep = small_case(ks, ks, td, td, require=True)
        if kinds_for(rep, key) != ['deleted object rendered in GEN']:
            suffix_problems.append((suf, kinds_for(rep, key)))
    if split_instance(dup2) != (kept, '2'):
        suffix_problems.append(('ascii split', split_instance(dup2)))
    # layout-declared non-ASCII name is its own base, compares clean
    key = kept + '#\u00b2'
    ks = [cam, kept, key]
    td = {cam: 'CAMERA', kept: 'MESH', key: 'MESH'}
    rep = small_case(ks, ks, td, td,
                     sets_over=dict(layout=dict(layout2,
                                                **{key: {'group': 'syn'}})))
    if kinds_for(rep, key) != []:
        suffix_problems.append(('declared own-base', kinds_for(rep, key)))
    t('non-ASCII instance suffix enumeration (misses %r)'
      % (suffix_problems,), not suffix_problems)
    # pacing / flight mappings apply to '#N' by base name
    for name, over, span in (
            ('pacing', dict(p1_subtree={kept}), (0, 100)),
            ('flight', dict(flight_subtree={kept: (10, 20, kept)}), (9, 19))):
        ks = [cam, kept, kept + '#2']
        mwr3 = np.tile(np.eye(3, 4), (F, 3, 1, 1)).astype(np.float64)
        mwr3[:, 1:, 2, 3] = -5.0
        mwg3 = mwr3.copy()
        mwg3[span[0]:span[1], 2, 0, 3] += 0.01        # the duplicate moves
        if name == 'flight':
            mwg3[span[0]:span[1], 1, 0, 3] += 0.01    # rigid with its root
        pres3 = np.ones((F, 3), np.uint8)
        col3 = np.ones((F, 3, 4))
        td3 = {cam: 'CAMERA', kept: 'MESH', kept + '#2': 'MESH'}
        _write_dump(dup_dd, 'gen', ks, td3, chans,
                    mwg3.reshape(F, 3, 12), col3, pres3, ch)
        _write_dump(dup_dd, 'fix1', ks, td3, chans,
                    mwr3.reshape(F, 3, 12), col3, pres3, ch)
        rep = compare(dup_dd, sets=dict(sets2, labels={}, **over),
                      require_fixes=False)
        cat = 'PACING-P1' if name == 'pacing' else 'U2-FLIGHT-APEX'
        t('duplicate instance under base %s mapping maps %s' % (name, cat),
          rep['n_fails'] == 0 and cat in rep['mapped']
          and any(r['key'] == kept + '#2'
                  for r in rep['mapped'][cat]['rows']))
    # set-instance enumeration (U2-COMPARE-SET-INSTANCE): non-layout key x
    # type x declared/undeclared x GEN/FIX1 presence+pose; each shape is
    # mapped or failed by name, declared pose judged by required check
    probe = 'Set | probe'
    def set_case(declared=True, tg='FONT', tr='FONT', in_g=True, in_r=True,
                 pres_g=1, scale_g=1.041, scale_r=1e-4, shift_g=0.0,
                 col_g=1.0, rot_g=False, move_g=False, extra_dup=False,
                 pose=True, basis_g=None, declared_norms=None,
                 dup_in_g=None, dup_in_r=None, dup_basis_g=None,
                 dup_col_g=1.0, dup_scale_r=None, shear_g=False,
                 dup_rot_g=False):
        # basis_g / dup_basis_g: per-axis GEN basis diag (squash/reflection
        # shapes); declared_norms defaults to the uniform 1.041 pose
        if dup_in_g is None:
            dup_in_g = extra_dup
        if dup_in_r is None:
            dup_in_r = extra_dup
        def arr(side):
            ks = [cam] + ([probe] if (in_g if side == 'gen' else in_r) else []) \
                + ([probe + '#2'] if (dup_in_g if side == 'gen'
                                      else dup_in_r) else [])
            mw = np.tile(np.eye(3, 4), (F, len(ks), 1, 1)).astype(np.float64)
            mw[:, 1:, 2, 3] = -5.0
            pres = np.ones((F, len(ks)), np.uint8)
            col = np.ones((F, len(ks), 4))
            for k in ks[1:]:
                i = ks.index(k)
                dup = k == probe + '#2'
                if side == 'gen' and (dup_basis_g if dup else basis_g):
                    mw[:, i, :, :3] *= np.asarray(
                        dup_basis_g if dup else basis_g, dtype=np.float64)
                elif side == 'fix1' and dup and dup_scale_r is not None:
                    mw[:, i, :, :3] *= dup_scale_r
                else:
                    mw[:, i, :, :3] *= scale_g if side == 'gen' else scale_r
                if side == 'gen':
                    mw[:, i, 0, 3] += shift_g
                    col[:, i, 0] = dup_col_g if dup else col_g
                    pres[:, i] = pres_g if isinstance(pres_g, int) else 1
                    if pres_g == 'partial':
                        pres[100:, i] = 0
                    if rot_g and not dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \
                            * np.array([1.0, -1.0, 1.0])
                    if shear_g and not dup:
                        # y column rotated toward x, norm preserved:
                        # norms + det pass, orthonormality must fail it
                        mw[:, i, 0, 1] = 1.041 * 0.5
                        mw[:, i, 1, 1] = 1.041 * 0.8660254037844386
                    if dup_rot_g and dup:
                        mw[:, i, :, :3] = mw[:, i, :, :3][:, [1, 0, 2]] \
                            * np.array([1.0, -1.0, 1.0])
                    if move_g and not dup:
                        mw[99, i, 0, 3] += 0.01
            return ks, mw.reshape(F, len(ks), 12), col, pres
        kg5, mwg5, colg5, presg5 = arr('gen')
        kr5, mwr5, colr5, presr5 = arr('fix1')
        _write_dump(dup_dd, 'gen', kg5,
                    {k: ('CAMERA' if k == cam else tg) for k in kg5},
                    chans, mwg5, colg5, presg5, ch)
        _write_dump(dup_dd, 'fix1', kr5,
                    {k: ('CAMERA' if k == cam else tr) for k in kr5},
                    chans, mwr5, colr5, presr5, ch)
        over = dict(set_members={probe} if declared else set(),
                    set_basis_norms={probe: list(declared_norms
                                                 or (1.041, 1.041, 1.041))}
                    if declared and pose else {},
                    set_origin={probe: [0.0, 0.0, -5.0]}
                    if declared and pose else {})
        return compare(dup_dd, sets=dict(sets2, labels={}, **over),
                       require_fixes=True)

    def req_ok(rep, key=probe):
        rows = [r for r in rep['required'] if r['fix'] == 'U2-SET-LINK'
                and r['check'].startswith(key + ' ')]
        return bool(rows) and all(r['ok'] for r in rows)

    def notes5(rep, key=probe):
        return sorted(fix for fix, v in rep['mapped'].items()
                      for r in v['rows'] if r['key'] == key)

    set_problems = []
    # (tag, kwargs, want bad kinds for probe, want notes subset, want req)
    for tag, kw, want_bad, want_notes, want_req in (
            ('declared correct', {}, [], ['U2-SET-LINK'], True),
            ('declared wrong scale', dict(scale_g=0.5), [],
             ['U2-SET-LINK'], False),
            ('declared shrunk', dict(scale_g=1e-4), [], [], False),
            ('declared shifted', dict(shift_g=0.01), [],
             ['U2-SET-LINK'], False),
            ('declared rotated', dict(rot_g=True), [],
             ['U2-SET-LINK'], False),
            ('declared recoloured', dict(col_g=0.5), ['colour'],
             ['U2-SET-LINK'], False),
            ('declared moves one frame', dict(move_g=True), [],
             ['U2-SET-LINK'], False),
            ('declared absent gen', dict(in_g=False), [], [], False),
            ('declared gen-only', dict(in_r=False), [],
             ['U2-SET-LINK'], True),
            ('declared fix rendered', dict(scale_r=1.041), [], [], False),
            ('declared gen hidden', dict(pres_g=0), [], [], False),
            ('declared gen partial', dict(pres_g='partial'), [],
             ['U2-SET-LINK'], False),
            ('declared pose undeclared', dict(pose=False), [],
             ['U2-SET-LINK'], False),
            ('declared empty gen-only',
             dict(tg='EMPTY', in_r=False, scale_g=1.041), [],
             ['NON-RENDERING'], True),
            ('declared empty shifted',
             dict(tg='EMPTY', in_r=False, shift_g=0.01), [],
             ['NON-RENDERING'], False),
            ('declared type mismatch', dict(tg='EMPTY'), ['type mismatch'],
             ['U2-SET-LINK'], False),
            ('undeclared mesh gen', dict(declared=False, tg='MESH',
                                         tr='MESH', in_r=False),
             ['deleted object rendered in GEN'], [], None),
            ('undeclared font gen', dict(declared=False, in_r=False),
             ['deleted object rendered in GEN'], [], None),
            ('undeclared light gen', dict(declared=False, tg='LIGHT',
                                          tr='LIGHT', in_r=False),
             ['deleted object rendered in GEN'], [], None),
            ('undeclared curve dark gen',
             dict(declared=False, tg='CURVE', tr='CURVE', in_r=False,
                  pres_g=0), [], ['NON-RENDERING'], None),
            ('undeclared empty gen', dict(declared=False, tg='EMPTY',
                                          tr='EMPTY', in_r=False),
             [], ['NON-RENDERING'], None),
            ('undeclared empty both', dict(declared=False, tg='EMPTY',
                                           tr='EMPTY'),
             [], ['NON-RENDERING'], None),
            ('undeclared empty fix-only', dict(declared=False, tg='EMPTY',
                                               tr='EMPTY', in_g=False),
             [], ['U2-DELETE-LEFTOVER'], None)):
        rep = set_case(**kw)
        got_bad, got_notes = kinds_for(rep, probe), notes5(rep)
        got_req = req_ok(rep) if want_req is not None else None
        print(' set shape %-26s bad=%s notes=%s req=%s'
              % (tag, got_bad, got_notes, got_req))
        if got_bad != want_bad or not set(want_notes) <= set(got_notes) \
                or got_req != want_req:
            set_problems.append((tag, want_bad, got_bad, want_notes,
                                 got_notes, want_req, got_req))
    rep = set_case(extra_dup=True)
    if kinds_for(rep, probe + '#2') != [] \
            or 'U2-SET-LINK' not in notes5(rep, probe + '#2') \
            or not req_ok(rep, probe + '#2'):
        set_problems.append(('declared #2 instance',
                             kinds_for(rep, probe + '#2'),
                             notes5(rep, probe + '#2'),
                             req_ok(rep, probe + '#2')))
    # gate holes (U2-COMPARE-SET-INSTANCE-2): anisotropic squash per axis
    # x member/instance/gen-only, reflection gen-only, FIX1-only rendered
    # instance, GEN-only recoloured instance -- each fails required by
    # name; live anisotropic sign basis still passes
    live_norms = (0.7675, 1.0411, 0.7675)
    gate_cases = [
        ('anisotropic declared correct (live sign basis)',
         dict(basis_g=live_norms, declared_norms=live_norms),
         probe, [], True),
        ('squash x member', dict(basis_g=(0.5, 1.041, 1.041)),
         probe, [], False),
        ('squash y member', dict(basis_g=(1.041, 0.2, 1.041)),
         probe, [], False),
        ('squash z member', dict(basis_g=(1.041, 1.041, 0.2)),
         probe, [], False),
        ('squash x gen-only member',
         dict(basis_g=(0.5, 1.041, 1.041), in_r=False), probe, [], False),
        ('squash y instance only',
         dict(extra_dup=True, dup_basis_g=(1.041, 0.2, 1.041)),
         probe + '#2', [], False),
        ('reflection gen-only member',
         dict(basis_g=(-1.041, 1.041, 1.041), in_r=False),
         probe, [], False),
        ('reflection y gen-only member',
         dict(basis_g=(1.041, -1.041, 1.041), in_r=False),
         probe, [], False),
        ('reflection gen-only instance',
         dict(dup_in_g=True, dup_in_r=False,
              dup_basis_g=(-1.041, 1.041, 1.041)),
         probe + '#2', [], False),
        ('correct gen-only instance',
         dict(dup_in_g=True, dup_in_r=False), probe + '#2', [], True),
        ('gen-only recoloured instance',
         dict(dup_in_g=True, dup_in_r=False, dup_col_g=0.5),
         probe + '#2', [], False),
        ('fix1-only rendered instance',
         dict(dup_in_g=False, dup_in_r=True, dup_scale_r=1.041),
         probe + '#2', ['presence'], False),
        ('fix1-only dark instance (shrunk sign)',
         dict(dup_in_g=False, dup_in_r=True), probe + '#2', [], True),
        ('shear gen-only member (norms preserved)',
         dict(shear_g=True, in_r=False), probe, [], False),
        ('rotated gen-only instance (direction vs member FIX1)',
         dict(dup_in_g=True, dup_in_r=False, dup_rot_g=True),
         probe + '#2', [], False),
    ]
    for tag, kw, key, want_bad, want_req in gate_cases:
        rep = set_case(**kw)
        got_bad, got_req = kinds_for(rep, key), req_ok(rep, key)
        print(' set gate %-42s bad=%s req=%s' % (tag, got_bad, got_req))
        if got_bad != want_bad or got_req != want_req:
            set_problems.append((tag, want_bad, got_bad, want_req, got_req))
    # member correct while its instance is squashed: rows are per key
    rep = set_case(extra_dup=True, dup_basis_g=(0.5, 1.041, 1.041))
    if not req_ok(rep, probe) or req_ok(rep, probe + '#2'):
        set_problems.append(('squash instance, member correct',
                             req_ok(rep, probe), req_ok(rep, probe + '#2')))
    t('set-instance enumeration: non-layout x type x declared shapes '
      '(misses %r)' % (set_problems,), not set_problems)
    # camera rig-proof filter enumeration: depth x frame-position shapes,
    # judged only in front (z>0.1) and within frame+100px, strict bounds
    cam_shapes = [
        ((640., 360.), 5., True), ((640., 360.), 0.1, False),
        ((640., 360.), 0.100001, True), ((640., 360.), 0., False),
        ((640., 360.), -5., False),
        ((-100., 360.), 5., False), ((-99.999, 360.), 5., True),
        ((1380., 360.), 5., False), ((1379.999, 360.), 5., True),
        ((640., -100.), 5., False), ((640., -99.999), 5., True),
        ((640., 820.), 5., False), ((640., 819.999), 5., True),
        ((-4175., -3327.), 5., False),   # live Hanging ivy origin, f58
        ((float('nan'), 360.), 5., False),
        ((640., float('inf')), 5., False),
        ((640., 360.), float('nan'), False),
        ((640., 360.), float('inf'), False),
    ]
    cam_bad = [(px, z, want) for px, z, want in cam_shapes
               if bool(camera_point_filter(np.array(px), z,
                                           [1280., 720.])) != want]
    t('camera filter enumeration depth x frame shapes (misses %r)'
      % (cam_bad,), not cam_bad)
    # camera integration: in-frame diff fails; off-frame and near-plane
    # diffs map only with an in-frame point judged; an empty judged set
    # and a non-finite GEN camera fail by name, never vacuous
    kept_cands = sorted(n for n, o in sets['layout'].items()
                        if o['group'].startswith('u2_props')
                        and n not in sets['labels']
                        and n not in sets['flights']
                        and n not in sets['flight_subtree']
                        and n not in sets['p1_subtree'])
    assert kept_cands[0] == kept
    kept2 = kept_cands[1]
    cam_keys = ['Camera | Wide \u2192 Tray', kept, kept2]
    cam_types = {cam_keys[0]: 'CAMERA', kept: 'MESH', kept2: 'MESH'}
    fpx = 35. / 36. * 1280.

    def cam_case(p1, p2, cam_g_mw):
        for label, cam_mw in (('fix1', np.eye(3, 4)), ('gen', cam_g_mw)):
            mw = np.tile(np.eye(3, 4), (F, len(cam_keys), 1, 1)) \
                .astype(np.float64)
            mw[:, 0] = cam_mw
            mw[:, 1, :, 3] = p1
            mw[:, 2, :, 3] = p2
            _write_dump(dd, label, cam_keys, cam_types, chans,
                        mw.reshape(F, len(cam_keys), 12),
                        np.ones((F, len(cam_keys), 4)),
                        np.ones((F, len(cam_keys)), np.uint8), ch)
        return compare(dd, sets=sets, require_fixes=False)

    def cam_shift(dx):
        m = np.eye(3, 4); m[0, 3] = dx; return m

    def cam_rot_y(theta):
        m = np.eye(3, 4)
        c, s = np.cos(theta), np.sin(theta)
        m[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        return m

    cam_cases = []
    rep = cam_case((0, 0, -5), (1, 0, -5), cam_shift(0.1 * 5 / fpx))
    cam_cases.append(('in-frame 0.1px fails',
                      rep['verdict'] == 'FAIL'
                      and any(f['kind'] == 'camera' for f in rep['fails'])
                      and abs(rep['camera']['worst_px'] - 0.1) < 0.01
                      and rep['camera']['points_judged'] == 2 * F))
    # rotation diff: 0.01 px at centre, ~0.17 px at the off-frame origin
    rep = cam_case((0, 0, -5), (-20, 0, -5), cam_rot_y(0.01 / fpx))
    cam_cases.append(('off-frame diff maps, in-frame worst reported',
                      rep['n_fails'] == 0
                      and rep['camera']['points_judged'] == F
                      and rep['camera']['points_excluded'] == F
                      and abs(rep['camera']['worst_px'] - 0.01) < 0.005))
    # translation diff: 0.01 px at depth 5, 1 px at depth 0.05 (excluded)
    rep = cam_case((0, 0, -5), (0, 0, -0.05), cam_shift(0.01 * 5 / fpx))
    cam_cases.append(('depth<=0.1 diff maps',
                      rep['n_fails'] == 0
                      and rep['camera']['points_judged'] == F
                      and rep['camera']['points_excluded'] == F
                      and abs(rep['camera']['worst_px'] - 0.01) < 0.005))
    rep = cam_case((-20, 0, -5), (20, 0, -5), cam_rot_y(0.01 / fpx))
    cam_cases.append(('empty judged set fails by name',
                      rep['verdict'] == 'FAIL'
                      and rep['camera']['points_judged'] == 0
                      and any('no FIX1 origins' in f.get('why', '')
                              for f in rep['fails'])))
    bad_cam = np.eye(3, 4); bad_cam[0, 0] = np.nan
    rep = cam_case((0, 0, -5), (1, 0, -5), bad_cam)
    cam_cases.append(('non-finite GEN camera fails by name',
                      rep['verdict'] == 'FAIL'
                      and any('non-finite' in f.get('why', '')
                              for f in rep['fails'])))
    t('camera integration enumeration (misses %r)'
      % ([n for n, c in cam_cases if not c],),
      all(c for _n, c in cam_cases))
    # real reference vs itself: mapping PASS, required-fix direction
    real = P('unit2-build', 'dump')
    if os.path.exists(os.path.join(real, 'gen.json')):
        # live shape: every GEN key whose base is not in layout is a
        # declared set member, an EMPTY (non-rendering), or never
        # rendered (camera rails) -- nothing else may ride along
        hg5, G5 = load(real, 'gen')
        live_bad = []
        for k in hg5['keys']:
            base = split_instance(k)[0]
            if base in sets['layout'] or base in sets['set_members'] \
                    or hg5['types'].get(k) == 'EMPTY':
                continue
            i = hg5['keys'].index(k)
            if (np.asarray(G5['pres'][:, i]) == 1).any():
                live_bad.append(k)
        t('live GEN non-layout keys partition declared/EMPTY/dark '
          '(bad %r)' % (live_bad,), not live_bad)
    if os.path.exists(os.path.join(real, 'fix1.json')):
        rep = compare(real, gen='fix1', ref='fix1', require_fixes=False)
        t('real FIX1 vs itself maps clean (fails=%d)' % rep['n_fails'],
          rep['n_fails'] == 0)
        rep = compare(real, gen='fix1', ref='fix1', require_fixes=True)
        t('real FIX1 as GEN FAILS required fixes (direction, fails=%d)' % rep['n_fails'],
          rep['verdict'] == 'FAIL'
          and any(f['kind'] == 'required fix missing' for f in rep['fails']))
    bad = [n for n, c in ok if not c]
    print('SELFTEST %s %d/%d' % ('PASS' if not bad else 'FAIL',
                                 len(ok) - len(bad), len(ok)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
