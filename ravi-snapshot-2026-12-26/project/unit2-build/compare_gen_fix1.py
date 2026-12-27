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
  PACING-P1       number-row subtree retimed -24 f, JUDGED against the
      time-shifted reference, never span-exempt (REV-U2-COMPARE): GEN
      matrix/colour/channel at f must equal FIX1 at f+24 wherever GEN is
      present and FIX1 is present at f+24; at the exit tail (FIX1 f+24
      already absent, run ends stay at FIX1 frames) GEN must equal FIX1
      at f, so no present frame is unjudged. Presence is modelled, not
      mapped: declared shifted_objects' presence runs start shift_frames
      earlier with run ends unchanged; every other subtree member (the
      unshifted EMPTY root B009 | Traced baseline, its inlaid-ink child,
      the porcelain pins under the shifted Registration empties) keeps
      FIX1 presence exactly -- root/pin boundary exceptions are that
      only declared shifted_objects shift presence, while descendants'
      matrices still follow the shifted ancestor and are judged shifted.
      EMPTY subtree members are judged the same way (presence + shifted
      matrix/colour), silently when correct (non-rendering, no mapped
      row). Required per declared shifted_objects: GEN first-present =
      FIX1 first-present - 24; per declared unshifted_objects
      first-present is unchanged and present in both. shifted +
      unshifted must partition objects exactly, both non-empty, or the
      declaration is refused.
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
  U2-DISSOLVE     29 walnut members, judged per member, never blanket-mapped
      (REV-U2-COMPARE): the GEN sz_fade channel set is exactly control +
      29 members (missing member, undeclared owner, or any sz_fade
      channel in FIX1 fails by name); every member sz_fade equals the
      control every frame and its opacity equals measured_alpha
      f1453-1468; measured_alpha itself is validated (frames ==
      fade span, one finite alpha in [0,1] per frame) and FIX1 member
      colour alpha equals it in span. Member colour is modelled: RGB ==
      FIX1 RGB and GEN alpha == 1 in span (the fade is sz_fade, object
      colour alpha stays 1), exact equality outside span; a recoloured
      or alpha-dropped member in span fails. Presence diff is exactly
      f1453 GEN-present/FIX1-absent (opacity 0 there), direction
      included. Required: control sz_fade opacity == measured_alpha.
  U2-CAM-RIG      render camera: projected difference <= 0.05 px on FIX1 origins
      passing the rig-proof point filter (fit_cam_rig.proof: FIX1 depth
      > 0.1 and projected within frame+100 px). Off-frame origins amplify
      a tiny rotation diff without bound (live f58: Hanging ivy origin at
      (-4175,-3327) px read 0.1744 px, in-frame worst 0.0076 px), so
      only in-frame points are evidence about the picture. No judged
      point, or a non-finite judged diff, fails by name (never vacuous).
      Both cameras' intrinsics are judged, never only FIX1's: lens,
      sensor_width, shift_x, shift_y, clip_start and clip_end channels
      are required by name on BOTH sides (no FIX1 fallback for a missing
      GEN channel), finite (lens/sensor/clip positive, clip_end >
      clip_start) and equal GEN vs FIX1; GEN points project with GEN
      lens/sensor/res, FIX1 points with FIX1's; res is required on both
      sides, integral-valued (1280.0 passes, 1280.5 fails), bool
      refused, and must agree; a duplicate channel name in either dump
      fails by name (the name-map keeps only the last copy, so a wrong
      first copy would be checked nowhere); any other camera| channel
      fails by name as unjudged (camera| channels are skipped in the
      channel loop, so this section is their only judge).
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
Provenance fail-closed, present-and-valid on BOTH sides (REV-U2-COMPARE):
eval_mode='depsgraph'; not_evaluated a list of names, only Clear plate
copies (second layer; GEN rendering one fails the required check), no
duplicates; late_keys/unreadable dicts of the dumper's shapes, empty in
effect (any entry fails); sha256_before/sha256_after present, 64-hex and
equal. Deleting or malforming any of these fields fails by name, never
defaults to empty/equal. Identity likewise: a duplicate or non-string
object key in either dump fails by name (the name-map would silently
drop a copy, wrong-first included), types name exactly the keys, and
keys/channels counts match the data columns. Channel identity is the
dumper's vocabulary (unit1-build/gen_proof_dump.py): camera intrinsics;
look spec-prop names and look|mat refs (+ alpha index 3) exactly as
declared in spec/look.json; look|obj-prop sz_fade; look|ng/world and
look|scene/world-prop auto shapes; object channels bevel_start/end
(CURVE, as a pair), body_hash (FONT), energy+color0/1/2 (LIGHT, all
four), sk|<name> (MESH/CURVE), geo|n/cx/cy/cz/ex/ey/ez (MESH, all
seven) -- the channel's key must exist in that dump with a type the
dumper emits it for. Any other channel name, one-sided or both-sided,
fails by name as unknown; a known channel one-sided is judged by the
mappings below (deleted / never-rendered / label body_hash / look
alpha) or fails as missing. Boundary: dump file/shapes integrity is
the gate's scope; compare guards the header fields it dereferences so
malformed JSON shapes fail by name instead of crashing unnamed.
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # from this file (SYS-CI-SNAPSHOT-2)
P = lambda *a: os.path.join(ROOT, *a)
TOL_U, TOL_COL, TOL_CH, TOL_GEO = 2e-5, 1e-5, 1e-5, 1e-4
TOL_CAM_PX, ABSENT_SCALE = 0.05, 1e-3
CAM_MIN_DEPTH, CAM_FRAME_MARGIN_PX = 0.1, 100.0
# every camera| channel the dumper emits; the camera section judges
# exactly this set on both sides and refuses any other camera| channel
# by name, so no intrinsic is checked nowhere
CAMERA_INTRINSICS = ('camera|lens', 'camera|sensor_width',
                     'camera|shift_x', 'camera|shift_y',
                     'camera|clip_start', 'camera|clip_end')
CAMERA_POSITIVE_INTRINSICS = frozenset(
    ('camera|lens', 'camera|sensor_width',
     'camera|clip_start', 'camera|clip_end'))
# channel vocabulary from the dumper (gen_proof_dump.py scalar channels):
# suffix -> object types it is emitted for; geo expands to 7 components
GEO_SUFFIXES = ('n', 'cx', 'cy', 'cz', 'ex', 'ey', 'ez')
OBJECT_CHANNEL_TYPES = {
    'bevel_start': frozenset(('CURVE',)),
    'bevel_end': frozenset(('CURVE',)),
    'body_hash': frozenset(('FONT',)),
    'energy': frozenset(('LIGHT',)),
    'color0': frozenset(('LIGHT',)),
    'color1': frozenset(('LIGHT',)),
    'color2': frozenset(('LIGHT',)),
}
# complete channel groups the dumper emits together, per key per side
CHANNEL_GROUPS = (('bevel_start', 'bevel_end'),
                  ('energy', 'color0', 'color1', 'color2'),
                  tuple('geo|' + s for s in GEO_SUFFIXES))


def _is_sha256(v):
    return isinstance(v, str) and len(v) == 64 and \
        all(c in '0123456789abcdefABCDEF' for c in v)


def provenance_problems(h, side):
    """Dump provenance, present-and-valid (REV-U2-COMPARE): deleting
    late_keys/unreadable/sha256_before/sha256_after passed because the
    old code read them with .get(...) or {} / equality of two Nones.
    Every field the dumper writes is required in its written shape;
    entries that mean the dump is not evaluated render state fail.
    Returns fail dicts (kind/why/key/frame/channel), [] when clean."""
    out = []

    def bad(why, kind='provenance', **kw):
        out.append(dict(kind=kind, dump=side, why=why, **kw))

    if not isinstance(h, dict):
        return [dict(kind='provenance', dump=side,
                     why='dump header %r is not a dict' % (h,))]
    if h.get('eval_mode') != 'depsgraph':
        bad('eval_mode %r != depsgraph (missing or not evaluated state)'
            % (h.get('eval_mode'),))
    ne = h.get('not_evaluated')
    if not isinstance(ne, list) or \
            not all(isinstance(n, str) and n for n in ne):
        bad('not_evaluated %r is not a list of names' % (ne,))
    else:
        seen = set()
        for n in ne:
            if n in seen:
                bad('not_evaluated duplicate name %r' % n)
            seen.add(n)
            if not n.startswith('Clear plate | '):
                bad('not evaluated: ' + n)
    late = h.get('late_keys')
    if not isinstance(late, dict):
        bad('late_keys %r is not a dict of name -> first frame' % (late,))
    else:
        for n, f in sorted(late.items(), key=lambda kv: str(kv[0])):
            if not isinstance(n, str) or not n or \
                    not isinstance(f, int) or isinstance(f, bool):
                bad('late_keys entry %r: %r is not name -> integer frame'
                    % (n, f))
            else:
                out.append(dict(kind='late key', dump=side, key=n,
                                frame=f,
                                why='key first appears at f%d, after the '
                                    'dump key order was fixed' % f))
    unr = h.get('unreadable')
    if not isinstance(unr, dict):
        bad('unreadable %r is not a dict of channel -> reason' % (unr,))
    else:
        for n, why in sorted(unr.items(), key=lambda kv: str(kv[0])):
            if not isinstance(n, str) or not n or \
                    not isinstance(why, str):
                bad('unreadable entry %r: %r is not channel -> reason'
                    % (n, why))
            else:
                out.append(dict(kind='unreadable channel', dump=side,
                                channel=n, why=why))
    before, after = h.get('sha256_before'), h.get('sha256_after')
    for field, v in (('sha256_before', before), ('sha256_after', after)):
        if not _is_sha256(v):
            bad('%s %r is not a sha256 hex digest' % (field, v))
    if _is_sha256(before) and _is_sha256(after) and before != after:
        out.append(dict(kind='source changed', dump=side,
                        why='sha256_before != sha256_after: source '
                            'changed across the dump session'))
    return out


OBJECT_TYPES = frozenset((
    'MESH', 'CURVE', 'SURFACE', 'META', 'FONT', 'ARMATURE', 'LATTICE',
    'EMPTY', 'GPENCIL', 'CAMERA', 'LIGHT', 'LIGHT_PROBE', 'SPEAKER',
    'VOLUME', 'POINTCLOUD', 'CURVES'))


def key_identity_problems(h, side, n_cols):
    """Object-key identity: duplicate/non-string keys fail by name
    (REV-U2-COMPARE: a duplicate key wrong-first passed, the name-map
    kept the correct last copy), types name exactly the keys with a
    Blender object type each, and the key count matches the data
    columns."""
    out = []
    keys = h.get('keys') if isinstance(h, dict) else None
    if not isinstance(keys, list):
        return [dict(kind='key identity', dump=side,
                     why='keys %r is not a list of names' % (keys,))]
    seen = {}
    for k in keys:
        if not isinstance(k, str) or not k:
            out.append(dict(kind='key identity', dump=side,
                            why='object key %r is not a name' % (k,)))
            continue
        seen[k] = seen.get(k, 0) + 1
    for k in sorted(seen):
        if seen[k] > 1:
            out.append(dict(kind='key identity', dump=side, key=k,
                            why='%s duplicate object key %r x%d: '
                                'name-map would silently drop a copy'
                                % (side, k, seen[k])))
    if not isinstance(n_cols, int) or isinstance(n_cols, bool) \
            or len(keys) != n_cols:
        out.append(dict(kind='key identity', dump=side,
                        why='%s keys count %d != data columns %r'
                            % (side, len(keys), n_cols)))
    types = h.get('types') if isinstance(h, dict) else None
    if not isinstance(types, dict):
        out.append(dict(kind='key identity', dump=side,
                        why='types %r is not a dict of key -> type'
                            % (types,)))
    else:
        for k in sorted(set(types) - set(seen), key=str):
            out.append(dict(kind='key identity', dump=side, key=k,
                            why='%s types names %r, not an object key '
                                'in the dump' % (side, k)))
        for k in sorted(seen):
            v = types.get(k)
            if not isinstance(v, str) or v not in OBJECT_TYPES:
                out.append(dict(kind='key identity', dump=side, key=k,
                                why='%s type of %r is %r, not a Blender '
                                    'object type' % (side, k, v)))
    return out


def channel_identity(name, side_keys, side_types, look_names):
    """Classify one channel name against the dumper's vocabulary.
    Returns (kind, key) with kind in camera/sz_fade/look/object, or
    (None, why) for a name the dumper never emits -- an unknown
    channel is judged nowhere else, so it fails by name one-sided
    and both-sided alike (REV-U2-COMPARE: probe|extra PASSed)."""
    if name.startswith('camera|'):
        if name in CAMERA_INTRINSICS:
            return 'camera', None   # values judged in the camera section
        return None, 'unknown camera channel %r: not a dumped intrinsic' \
            % name
    if name.startswith('look|obj-prop|') and \
            name.endswith('|["sz_fade"]|0'):
        owner = name[len('look|obj-prop|'):-len('|["sz_fade"]|0')]
        if owner:
            return 'sz_fade', owner
        return None, 'sz_fade channel %r has no owner' % name
    if name.startswith('look|'):
        if name in look_names:
            return 'look', None
        # auto-mode shapes with no declared set to pin identity to:
        # look|ng|owner|path|index, look|world|owner|path|index,
        # look|scene-prop|owner|["prop"]|index, world-prop likewise.
        # look|mat is pinned exactly by spec/look.json (look_names).
        for prefix in ('look|ng|', 'look|world|',
                       'look|scene-prop|', 'look|world-prop|'):
            if name.startswith(prefix):
                rest = name[len(prefix):]
                owner, sep, tail = rest.partition('|')
                path, sep2, index = tail.rpartition('|')
                if owner and sep and path and sep2 and index and \
                        all('0' <= c <= '9' for c in index):
                    return 'look', None
                return None, 'look channel %r is not ' \
                    'look|<kind>|<owner>|<path>|<index>' % name
        return None, 'unknown look channel %r: not a declared spec ' \
            'prop, look|mat ref or sz_fade channel' % name
    # object channels: fixed suffix, key must exist in this dump with
    # a type the dumper emits the channel for
    for suffix, types in OBJECT_CHANNEL_TYPES.items():
        if name.endswith('|' + suffix):
            key = name[:-(len(suffix) + 1)]
            if key not in side_keys:
                return None, 'channel %r: key %r not in this dump' \
                    % (name, key)
            if side_types.get(key) not in types:
                return None, 'channel %r: %s channel on %s key %r' \
                    % (name, suffix, side_types.get(key), key)
            return 'object', key
    if '|geo|' in name:
        key, _, comp = name.rpartition('|geo|')
        if comp not in GEO_SUFFIXES:
            return None, 'channel %r: geo component %r not in %r' \
                % (name, comp, GEO_SUFFIXES)
        if key not in side_keys:
            return None, 'channel %r: key %r not in this dump' \
                % (name, key)
        if side_types.get(key) != 'MESH':
            return None, 'channel %r: geo channel on %s key %r' \
                % (name, side_types.get(key), key)
        return 'object', key
    if '|sk|' in name:
        # shape-key name may itself contain '|': the key is the
        # longest dump key that prefixes the channel name
        cands = [k for k in side_keys
                 if name.startswith(k + '|sk|')
                 and len(name) > len(k) + 4]
        if not cands:
            return None, 'channel %r: no dump key + |sk| + shape-key ' \
                'name matches' % name
        key = max(cands, key=len)
        if side_types.get(key) not in ('MESH', 'CURVE'):
            return None, 'channel %r: sk channel on %s key %r' \
                % (name, side_types.get(key), key)
        return 'object', key
    return None, 'unknown channel %r: not in the dumper vocabulary ' \
        '(camera/look/object suffix)' % name


def channel_group_problems(channels, side):
    """Complete groups: bevel pair, light energy+colour, geo seven.
    A partial group leaves the missing components judged nowhere."""
    per_key = {}
    for n in channels:
        if not isinstance(n, str):
            continue
        for suffix in OBJECT_CHANNEL_TYPES:
            if n.endswith('|' + suffix):
                per_key.setdefault(n[:-(len(suffix) + 1)],
                                   set()).add(suffix)
        if '|geo|' in n:
            key, _, comp = n.rpartition('|geo|')
            if comp in GEO_SUFFIXES:
                per_key.setdefault(key, set()).add('geo|' + comp)
    out = []
    for key in sorted(per_key):
        have = per_key[key]
        for group in CHANNEL_GROUPS:
            present = [s for s in group if s in have]
            if present and len(present) != len(group):
                out.append(dict(
                    kind='channel', dump=side, key=key,
                    why='%s key %r has partial channel group %r, '
                        'missing %r: dumper emits the group together'
                        % (side, key, present,
                           [s for s in group if s not in have])))
    return out


def _valid_res(res):
    """A dump res is [width, height] of integral-valued positive
    numbers (1280.0 from the dumper passes, 1280.5 fails by name:
    pixel dimensions are integral); bool is refused (bool is an int
    subclass, [True, 720] passed)."""
    if not isinstance(res, (list, tuple)) or len(res) != 2:
        return False
    for v in res:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        try:
            fv = float(v)
        except OverflowError:
            return False
        if not np.isfinite(fv) or fv <= 0 or not fv.is_integer():
            return False
    return True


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


FADE_KINDS = ('enter', 'exit')


def fade_holds(kind):
    """(before-span, after-span) sz_fade hold values of a fade control, the
    same rule kit/fades.py fade_value/key_fade write: enter = 1 before the
    span (hidden), 0 after; exit = 0 before, 1 after. None if kind is not
    a declared kind (U2-COMPARE-3: the control was anchored only in span,
    so control+members 0.5 in either hold PASSed)."""
    if kind == 'enter':
        return 1.0, 0.0
    if kind == 'exit':
        return 0.0, 1.0
    return None


def fade_group(fades, frame_start, frame_end):
    """The one Unit 2 fade group from spec/fades.json, validated by name:
    groups a list of exactly one dict, control a name, members a non-empty
    list of distinct names, kind in FADE_KINDS, first/last ints with
    frame_start <= first < last <= frame_end. Never a fallback span or
    kind (declared-but-missing/malformed fails, U2-COMPARE-3)."""
    if not isinstance(fades, dict):
        raise ValueError('U2-DISSOLVE fades.json %r is not an object' % (fades,))
    groups = fades.get('groups')
    if not isinstance(groups, list) or len(groups) != 1 \
            or not isinstance(groups[0], dict):
        raise ValueError('U2-DISSOLVE fades.json groups %r is not a list of '
                         'exactly one group dict' % (groups,))
    g = groups[0]
    if not isinstance(g.get('control'), str) or not g['control']:
        raise ValueError('U2-DISSOLVE fade control %r is not a name'
                         % (g.get('control'),))
    mem = g.get('members')
    if not isinstance(mem, list) or not mem \
            or not all(isinstance(m, str) and m for m in mem) \
            or len(set(mem)) != len(mem):
        raise ValueError('U2-DISSOLVE fade members %r is not a non-empty '
                         'list of distinct names' % (mem,))
    if 'kind' not in g:
        raise ValueError('U2-DISSOLVE fade kind undeclared in fades.json')
    if not isinstance(g['kind'], str) or g['kind'] not in FADE_KINDS:
        raise ValueError('U2-DISSOLVE fade kind %r not one of %r'
                         % (g['kind'], FADE_KINDS))
    a, b = g.get('first'), g.get('last')
    if not all(isinstance(x, int) and not isinstance(x, bool) for x in (a, b)) \
            or not frame_start <= a < b <= frame_end:
        raise ValueError('U2-DISSOLVE fade span first=%r last=%r not ints with '
                         '%d <= first < last <= %d'
                         % (a, b, frame_start, frame_end))
    return g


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
    grp = fade_group(fades, frame_start, frame_end)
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
                fade_frames=(grp['first'], grp['last']),
                fade_kind=grp['kind'],
                measured_alpha=fades['measured_alpha'],
                look=look,
                fa_j22=subtree(layout, ['B016 | Right means larger']))


def render_camera_key(h):
    if not isinstance(h, dict):
        return None
    if isinstance(h.get('camera_key_exact'), str) and h['camera_key_exact']:
        return h['camera_key_exact']
    types = h.get('types') if isinstance(h.get('types'), dict) else {}
    keys = h.get('keys') if isinstance(h.get('keys'), list) else []
    if not isinstance(h.get('camera_key'), str):
        return None
    cands = [k for k in keys if isinstance(k, str)
             and split_instance(k)[0] == h['camera_key']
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

    # provenance + identity (fail closed, present-and-valid both sides)
    for side, h in (('GEN', hg), ('FIX1', hr)):
        fails.extend(provenance_problems(h, side))

    def _frame_range(h):
        fr = h.get('frames') if isinstance(h, dict) else None
        n = h.get('n_frames') if isinstance(h, dict) else None
        if isinstance(fr, list) and len(fr) == 2 and \
                all(isinstance(v, int) and not isinstance(v, bool)
                    for v in fr) and fr[0] <= fr[1] and \
                isinstance(n, int) and not isinstance(n, bool) and \
                n == fr[1] - fr[0] + 1:
            return fr, n
        return None, None

    ranges = {}
    for side, h, A in (('GEN', hg, G), ('FIX1', hr, R)):
        fr, n = _frame_range(h)
        ranges[side] = (fr, n)
        if fr is None:
            fails.append(dict(kind='frame range', dump=side,
                              why='%s frames %r / n_frames %r is not '
                                  '[start, end] with n_frames == span'
                                  % (side, h.get('frames')
                                     if isinstance(h, dict) else h,
                                     h.get('n_frames')
                                     if isinstance(h, dict) else None)))
        elif A['mw'].shape[0] != n:
            fails.append(dict(kind='frame range', dump=side,
                              why='%s data rows %d != n_frames %d'
                                  % (side, A['mw'].shape[0], n)))
    if ranges['GEN'][0] is not None and ranges['FIX1'][0] is not None \
            and ranges['GEN'][0] != ranges['FIX1'][0]:
        fails.append(dict(kind='frame range', gen=ranges['GEN'][0],
                          ref=ranges['FIX1'][0]))
    F = min(G['mw'].shape[0], R['mw'].shape[0])
    f0 = ranges['GEN'][0][0] if ranges['GEN'][0] else 1
    frames = np.arange(f0, f0 + F)

    def _first_map(names, n_cols):
        # first copy wins: a duplicate fails by name below, and the
        # wrong-first copy is the one judged, never silently dropped
        out = {}
        if isinstance(names, list):
            for i, k in enumerate(names):
                if isinstance(k, str) and k and i < n_cols \
                        and k not in out:
                    out[k] = i
        return out

    gk = _first_map(hg.get('keys'), G['mw'].shape[1])
    rk = _first_map(hr.get('keys'), R['mw'].shape[1])
    for side, h, A in (('GEN', hg, G), ('FIX1', hr, R)):
        fails.extend(key_identity_problems(h, side, A['mw'].shape[1]))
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
    gch = _first_map(hg.get('channels'), G['ch'].shape[1])
    rch = _first_map(hr.get('channels'), R['ch'].shape[1])
    # declared look channel names, exactly: GEN spec props and FIX1
    # look|mat refs (+ the alpha index-3 sibling of each param)
    look_names = set()
    for p in sets.get('look') or []:
        if isinstance(p, dict) and isinstance(p.get('owner'), str) \
                and isinstance(p.get('path'), str) \
                and isinstance(p.get('index'), int) \
                and not isinstance(p.get('index'), bool) \
                and isinstance(p.get('prop'), str) and p['prop']:
            look_names.add(p['prop'])
            look_names.add('look|mat|%s|%s|%d'
                           % (p['owner'], p['path'], p['index']))
            look_names.add('look|mat|%s|%s|3' % (p['owner'], p['path']))
        else:
            fails.append(dict(kind='look declaration',
                              why='look param %r is not '
                                  '{owner, path, index, prop}' % (p,)))
    # Channel identity: a duplicate channel name fails by name,
    # whatever the copies' values (REV-U2-COMPARE-CAMERA-FILTER-2);
    # a non-string name likewise; and every name must be in the
    # dumper's vocabulary for a key/type in that dump, or it is
    # judged nowhere and fails by name (REV-U2-COMPARE).
    cam_channel_dup = False
    for side, h, A, kk, types in (('GEN', hg, G, gk, types_g),
                                  ('FIX1', hr, R, rk, types_r)):
        chans = h.get('channels') if isinstance(h, dict) else None
        if not isinstance(chans, list):
            fails.append(dict(kind='channel', dump=side,
                              why='%s channels %r is not a list of names'
                                  % (side, chans)))
            continue
        if len(chans) != A['ch'].shape[1]:
            fails.append(dict(kind='channel', dump=side,
                              why='%s channels count %d != data '
                                  'columns %d'
                                  % (side, len(chans), A['ch'].shape[1])))
        seen = {}
        for n in chans:
            if not isinstance(n, str) or not n:
                fails.append(dict(kind='channel',
                                  why='%s channel name not a name: %r'
                                      % (side, n)))
                continue
            seen[n] = seen.get(n, 0) + 1
        for n in sorted(seen):
            if seen[n] > 1:
                fails.append(dict(
                    kind='channel',
                    why='%s duplicate channel name %r x%d: name-map '
                        'would silently drop a copy'
                        % (side, n, seen[n])))
                if n.startswith('camera|'):
                    cam_channel_dup = True
            kind, why = channel_identity(n, set(kk), types, look_names)
            if kind is None:
                fails.append(dict(kind='channel', dump=side,
                                  why='%s %s' % (side, why)))
        fails.extend(channel_group_problems(chans, side))
    res_g, res_r = hg.get('res'), hr.get('res')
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
    # PACING-P1 judging (REV-U2-COMPARE): time-shifted reference, never
    # a span exemption. Only when required fixes are judged -- the
    # reference-vs-itself mode has no retime to judge.
    p1_subtree = sets.get('p1_subtree') or set()
    p1_shift = sets.get('p1_shift')
    p1_shift_ok = isinstance(p1_shift, int) \
        and not isinstance(p1_shift, bool) and p1_shift != 0
    p1_shifted = set(sets.get('p1_shifted') or []) \
        if isinstance(sets.get('p1_shifted'), (list, tuple, set)) else set()
    pacing_on = bool(require_fixes and p1_subtree)
    if pacing_on and not p1_shift_ok:
        fails.append(dict(kind='pacing declaration',
                          why='PACING-P1 shift_frames %r is not a '
                              'non-zero integer; subtree diffs are '
                              'unjudged' % (p1_shift,)))
        pacing_on = False
    fade_members = sets.get('fade_members') or set()
    fade_on = bool(require_fixes and fade_members)

    def pacing_presence_expected(base, er):
        """GEN presence model: declared shifted_objects' runs start
        shift_frames earlier, run ends unchanged; every other subtree
        member (root, inlaid ink, pins) keeps FIX1 presence exactly."""
        if base not in p1_shifted:
            return er.copy()
        exp = np.zeros(F, bool)
        idx = np.flatnonzero(er)
        if len(idx):
            cut = np.flatnonzero(np.diff(idx) > 1)
            for s, e in zip(np.r_[idx[0], idx[cut + 1]],
                            np.r_[idx[cut], idx[-1]]):
                lo, hi = int(s) + p1_shift, int(e)
                if lo <= hi:
                    exp[max(lo, 0):hi + 1] = True
        return exp

    def shifted_expected(values_r, er):
        """FIX1 values time-shifted to GEN frames: GEN f expects FIX1
        f-shift (f+24 live) where FIX1 is present there; where the
        shifted frame is absent/out of range (exit tail, run ends
        stay), GEN expects FIX1 at f. Every GEN-present frame has an
        expectation, so no present frame is unjudged."""
        exp = values_r.copy()
        offset = -p1_shift
        src = np.arange(F) + offset
        ok = (src >= 0) & (src < F)
        ok[ok] &= er[src[ok]]
        exp[ok] = values_r[src[ok]]
        return exp

    def classify(key, a, b, kind, detail):
        base = base_of(key)
        if base in set_members and kind == 'presence':
            return note('U2-SET-LINK', key, a, b, kind + ' ' + detail)
        # pacing / dissolve / flight diffs are NOT classified here:
        # those branches map a diff only where their judged model
        # holds (time-shifted reference / fade model / rigid flight),
        # so an err run reaching classify is unmapped by construction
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
        pacing = pacing_on and base in p1_subtree
        fading = fade_on and base in fade_members
        if pacing:
            # presence modelled (run starts shift for declared
            # shifted_objects, ends stay; root/pins keep FIX1
            # presence), never span-mapped
            exp_pres = pacing_presence_expected(base, er)
            for a, b in runs(eg != exp_pres):
                fail('presence', key, a, b,
                     'pacing presence model gen=%s expected=%s '
                     '(shift %+d, run starts shift, ends stay; '
                     'only declared shifted_objects shift presence)'
                     % (bool(eg[a - f0]), bool(exp_pres[a - f0]),
                        p1_shift))
            for a, b in runs((eg != er) & (eg == exp_pres)):
                note('PACING-P1', key, a, b,
                     'presence gen=%s fix1=%s'
                     % (bool(eg[a - f0]), bool(er[a - f0])))
        elif fading:
            # presence modelled: GEN shown from ff at opacity 0,
            # FIX1 presence otherwise (live FIX1 from ff+1); GEN
            # starting at ff+1 matches FIX1 presence yet misses the
            # intended first frame, so judge against the model
            exp_pres = er.copy()
            if 0 <= ff - f0 < F:
                exp_pres[ff - f0] = True
            for a, b in runs(eg != exp_pres):
                fail('presence', key, a, b,
                     'dissolve presence gen=%s expected=%s: GEN '
                     'present from f%d, FIX1 presence otherwise'
                     % (bool(eg[a - f0]), bool(exp_pres[a - f0]), ff))
            for a, b in runs((eg != er) & (eg == exp_pres)):
                note('U2-DISSOLVE', key, a, b,
                     'presence gen=%s fix1=%s'
                     % (bool(eg[a - f0]), bool(er[a - f0])))
        else:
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
                                   and key in gk and key in rk) \
                and not ((pacing or fading) and eg.any()
                         and key in gk and key in rk):
            continue
        # expected GEN matrix: FIX1 matrix (time-shifted for pacing
        # subtree, label basis x declared factor), with the flight
        # root's GEN-vs-FIX1 delta applied inside [launch, land) for
        # subtree members -- rigid following proven against the root,
        # never a blanket span exemption
        factor = sets['labels'].get(base)
        base_expect = shifted_expected(mr, er) if pacing else mr
        expect = base_expect.copy()
        if factor is not None:
            expect[:, :, :3] *= factor
        flight = sets.get('flight_subtree', {}).get(base)
        if pacing and flight is not None:
            fail('pacing+flight overlap', key, frames[0], frames[-1],
                 'key in both PACING-P1 subtree and a flight subtree: '
                 'no declared combined model, judged by neither '
                 'exemption')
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
        # pacing/fade members are judged on every GEN-present frame
        # (entrance frames where FIX1 is still absent have a shifted /
        # absent-pose expectation); others where both render
        judge = eg if (pacing or fading) else both
        err[~judge] = 0
        di = np.abs(mg - base_expect).max(axis=(1, 2))
        di[~np.isfinite(di)] = np.inf
        di[~both] = 0
        if pacing and factor is None:
            raw = np.abs(mg - mr).max(axis=(1, 2))
            raw[~np.isfinite(raw)] = np.inf
            raw[~both] = 0
            for a, b in runs((raw > TOL_U) & (err <= TOL_U)):
                note('PACING-P1', key, a, b,
                     'matrix max %.3g u' % raw[a - f0:b - f0 + 1].max())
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
                                           if flight else
                                           ' vs time-shifted FIX1 '
                                           '(GEN f vs FIX1 f%+d)'
                                           % (-p1_shift,) if pacing
                                           else ''))
        if key not in gk or key not in rk:
            continue   # one-sided declared member: pose judged by required
        cg = np.asarray(G['col'][:F, gk[key]], dtype=np.float64)
        cr = np.asarray(R['col'][:F, rk[key]], dtype=np.float64)
        if pacing or fading:
            # judged colour model, never span-mapped: pacing colour
            # equals time-shifted FIX1 colour; fade member RGB equals
            # FIX1 RGB with GEN alpha 1 in span (fade is sz_fade,
            # object colour alpha stays 1), exact outside span
            if pacing:
                cexp = shifted_expected(cr, er)
            else:
                cexp = cr.copy()
                lo, hi = max(ff - f0, 0), min(fl_ - f0 + 1, F)
                if hi > lo:
                    cexp[lo:hi, 3] = 1.0
            dc = np.abs(cg - cexp).max(1)
            dc[~np.isfinite(dc)] = np.inf
            dc[~eg] = 0
            raw = np.abs(cg - cr).max(1)
            raw[~np.isfinite(raw)] = np.inf
            raw[~both] = 0
            fix = 'PACING-P1' if pacing else 'U2-DISSOLVE'
            for a, b in runs((raw > TOL_COL) & (dc <= TOL_COL)):
                note(fix, key, a, b,
                     'colour max %.3g' % raw[a - f0:b - f0 + 1].max())
            for a, b in runs(np.isinf(dc)):
                fail('colour', key, a, b,
                     'non-finite colour diff (NaN/inf)')
            for a, b in runs((dc > TOL_COL) & np.isfinite(dc)):
                fail('colour', key, a, b,
                     'max %.3g vs %s colour model'
                     % (dc[a - f0:b - f0 + 1].max(),
                        'time-shifted FIX1' if pacing else
                        'dissolve (RGB = FIX1, GEN alpha 1 in span)'))
            continue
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

    # EMPTY pacing members (root, Registration empties) render
    # nothing, so the object loop skips them; their presence model
    # and time-shifted matrix/colour are still judged, silently when
    # correct (non-rendering: no mapped row)
    if pacing_on:
        for key in sorted(set(gk) | set(rk)):
            if base_of(key) not in p1_subtree \
                    or agreed_type(key) != 'EMPTY':
                continue
            eg, mg = eff_key(G, gk, key)
            er, mr = eff_key(R, rk, key)
            exp_pres = pacing_presence_expected(base_of(key), er)
            for a, b in runs(eg != exp_pres):
                fail('presence', key, a, b,
                     'pacing presence model gen=%s expected=%s '
                     '(EMPTY member, shift %+d)'
                     % (bool(eg[a - f0]), bool(exp_pres[a - f0]),
                        p1_shift))
            if key in gk and key in rk:
                err = np.abs(mg - shifted_expected(mr, er)).max(axis=(1, 2))
                err[~np.isfinite(err)] = np.inf
                err[~eg] = 0
                for a, b in runs(err > TOL_U):
                    fail('matrix', key, a, b,
                         'max %.3g u vs time-shifted FIX1 '
                         '(EMPTY pacing member)'
                         % err[a - f0:b - f0 + 1].max())
                cg = np.asarray(G['col'][:F, gk[key]], dtype=np.float64)
                cr = np.asarray(R['col'][:F, rk[key]], dtype=np.float64)
                dc = np.abs(cg - shifted_expected(cr, er)).max(1)
                dc[~np.isfinite(dc)] = np.inf
                dc[~eg] = 0
                for a, b in runs(dc > TOL_COL):
                    fail('colour', key, a, b,
                         'max %.3g vs time-shifted FIX1 colour '
                         '(EMPTY pacing member)'
                         % dc[a - f0:b - f0 + 1].max())

    # channels
    look_map = {}   # ref channel name -> gen channel name (spec prop)
    for p in sets.get('look') or []:
        if isinstance(p, dict) and isinstance(p.get('owner'), str) \
                and isinstance(p.get('path'), str) \
                and isinstance(p.get('index'), int) \
                and not isinstance(p.get('index'), bool) \
                and isinstance(p.get('prop'), str) and p['prop']:
            ref_name = 'look|mat|%s|%s|%d' % (p['owner'], p['path'],
                                              p['index'])
            look_map[ref_name] = p['prop']
    sz_declared = set(fade_members)
    if isinstance(sets.get('fade_control'), str):
        sz_declared.add(sets['fade_control'])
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
            owner = n[len('look|obj-prop|'):-len('|["sz_fade"]|0')]
            if n in gch and n not in rch and owner in sz_declared:
                # values judged per member in the dissolve section;
                # the note records the intended GEN-only channel
                note('U2-DISSOLVE', n, frames[0], frames[-1],
                     'GEN-only sz_fade channel (kit/fades)')
            # FIX1 sz_fade / undeclared owner: failed by name in the
            # dissolve section, never noted as intended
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
        key = None
        if not n.startswith('look|'):
            for suffix in ('bevel_start', 'bevel_end', 'body_hash',
                           'energy', 'color0', 'color1', 'color2'):
                if n.endswith('|' + suffix):
                    key = n[:-(len(suffix) + 1)]
                    break
            if key is None and '|geo|' in n:
                key = n.rpartition('|geo|')[0]
            if key is None and '|sk|' in n:
                cands = [k for k in set(gk) | set(rk)
                         if n.startswith(k + '|sk|')]
                key = max(cands, key=len) if cands else \
                    n.split('|sk|')[0]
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
        if pacing_on and key is not None \
                and base_of(key) in p1_subtree:
            # pacing channel judged against the time-shifted FIX1
            # channel, never span-mapped
            er = eff_key(R, rk, key)[0] if key in rk \
                else np.zeros(F, bool)
            eg = eff_key(G, gk, key)[0] if key in gk \
                else np.zeros(F, bool)
            d = np.abs(vg - shifted_expected(vr, er))
            d[~np.isfinite(d)] = np.inf
            d[~eg] = 0
            raw = np.abs(vg - vr)
            raw[~np.isfinite(raw)] = np.inf
            raw[~(eg & er)] = 0
            for a, b in runs((raw > tol) & (d <= tol)):
                note('PACING-P1', n, a, b, 'channel ' + n)
            for a, b in runs(d > tol):
                fail('channel ' + n, key, a, b,
                     'max %.3g vs time-shifted FIX1 channel'
                     % d[a - f0:b - f0 + 1].max())
            continue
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
    # U2-DISSOLVE: every member's sz_fade judged (== control every
    # frame, opacity == measured_alpha in span), the GEN sz_fade
    # owner set exactly {control} + members, no sz_fade in FIX1, and
    # FIX1 member colour alpha == measured_alpha in span
    # (REV-U2-COMPARE: member sz_fade=1 at f1460 PASSed unjudged).
    ma = sets.get('measured_alpha')
    ma_alpha = None
    if isinstance(ma, dict) and ma.get('frames') == [ff, fl_] \
            and isinstance(ma.get('alpha'), list) \
            and len(ma['alpha']) == fl_ - ff + 1 \
            and all(isinstance(x, (int, float))
                    and not isinstance(x, bool)
                    and math.isfinite(x) and 0.0 <= x <= 1.0
                    for x in ma['alpha']):
        ma_alpha = np.asarray(ma['alpha'], dtype=np.float64)
    elif fade_members:
        fails.append(dict(kind='dissolve declaration',
                          why='measured_alpha %r is not {frames: '
                              '[%d, %d], alpha: %d values in [0,1]}'
                              % (ma, ff, fl_, fl_ - ff + 1)))

    def sz_name(owner):
        return 'look|obj-prop|%s|["sz_fade"]|0' % owner

    def sz_owners(chmap):
        return {n[len('look|obj-prop|'):-len('|["sz_fade"]|0')]
                for n in chmap
                if n.startswith('look|obj-prop|')
                and n.endswith('|["sz_fade"]|0')}

    if require_fixes and fade_members:
        for owner in sorted(sz_owners(rch)):
            fails.append(dict(kind='sz_fade in FIX1', key=owner,
                              why='FIX1 dump carries sz_fade channel '
                                  '%r; the fade exists only in GEN'
                                  % sz_name(owner)))
        gen_owners = sz_owners(gch)
        for owner in sorted(gen_owners - sz_declared):
            fails.append(dict(kind='sz_fade undeclared', key=owner,
                              why='GEN sz_fade channel %r: owner not '
                                  'the fade control or a member'
                                  % sz_name(owner)))
        for owner in sorted(sz_declared - gen_owners):
            fails.append(dict(kind='sz_fade missing', key=owner,
                              why='GEN dump has no sz_fade channel %r '
                                  'for declared %s'
                                  % (sz_name(owner),
                                     'control' if owner ==
                                     sets.get('fade_control')
                                     else 'fade member')))
        ctrl = sets.get('fade_control')
        v_ctrl = np.asarray(G['ch'][:F, gch[sz_name(ctrl)]],
                            dtype=np.float64) \
            if isinstance(ctrl, str) and sz_name(ctrl) in gch else None
        if v_ctrl is not None:
            if not np.isfinite(v_ctrl).all():
                fails.append(dict(kind='sz_fade', key=ctrl,
                                  why='control sz_fade non-finite'))
            # anchor the control's holds (REV-U2-COMPARE-2: control +
            # members 0.5 at f1000/f2000 PASSed -- members == control
            # inherits a judged value only if the control is judged
            # every frame): before the span == hold value of the declared
            # kind, after it == the other (kit/fades.py fade_value).
            holds = fade_holds(sets.get('fade_kind'))
            if holds is None:
                fails.append(dict(kind='dissolve declaration', key=ctrl,
                                  why='fade kind %r not one of %r; control '
                                      'holds unjudged'
                                      % (sets.get('fade_kind'), FADE_KINDS)))
            else:
                want = np.full(F, np.nan)
                fr = np.asarray(frames)
                want[fr < ff] = holds[0]
                want[fr > fl_] = holds[1]
                hold = ~np.isnan(want)
                dh = np.zeros(F)
                dh[hold] = np.abs(v_ctrl[hold] - want[hold])
                dh[~np.isfinite(dh)] = np.inf
                for a, b in runs(dh > TOL_CH):
                    fail('sz_fade', ctrl, a, b,
                         'control sz_fade != %s hold %.1f %s span f%d-%d '
                         '(max err %.3g)'
                         % (sets.get('fade_kind'),
                            holds[0] if a < ff else holds[1],
                            'before' if a < ff else 'after', ff, fl_,
                            dh[a - f0:b - f0 + 1].max()))
            for owner in sorted(fade_members):
                name = sz_name(owner)
                if name not in gch:
                    continue   # failed by name above
                v = np.asarray(G['ch'][:F, gch[name]], dtype=np.float64)
                if not np.isfinite(v).all():
                    fails.append(dict(kind='sz_fade', key=owner,
                                      why='member sz_fade non-finite'))
                    continue
                d = np.abs(v - v_ctrl)
                for a, b in runs(d > TOL_CH):
                    fail('sz_fade', owner, a, b,
                         'member sz_fade != control sz_fade '
                         '(max %.3g)' % d[a - f0:b - f0 + 1].max())
                if ma_alpha is not None:
                    got = 1.0 - v[ff - f0:fl_ - f0 + 1]
                    e = np.abs(got - ma_alpha)
                    for a, b in runs(e > 1e-5):
                        fail('sz_fade', owner, a + ff - f0, b + ff - f0,
                             'member opacity != measured_alpha '
                             '(max err %.3g)'
                             % e[a - f0:b - f0 + 1].max())
        if ma_alpha is not None:
            for owner in sorted(fade_members):
                if owner not in rk:
                    continue
                cr = np.asarray(R['col'][:F, rk[owner]],
                                dtype=np.float64)
                e = np.abs(cr[ff - f0:fl_ - f0 + 1, 3] - ma_alpha)
                e[~np.isfinite(e)] = np.inf
                for a, b in runs(e > 1e-5):
                    fail('dissolve alpha', owner, a + ff - f0,
                         b + ff - f0,
                         'FIX1 member colour alpha != measured_alpha '
                         '(max err %.3g)' % e[a - f0:b - f0 + 1].max())
    sz = sz_name(sets['fade_control'])
    if sz in gch and ma_alpha is not None:
        v = np.asarray(G['ch'][:F, gch[sz]], dtype=np.float64)
        got = 1.0 - v[ff - f0:fl_ - f0 + 1]
        err = float(np.abs(got - ma_alpha).max()) if got.size \
            else float('inf')
        require('U2-DISSOLVE', err <= 1e-5,
                'control sz_fade opacity == measured_alpha f%d-%d (max err %.3g)'
                % (ff, fl_, err))
    elif sz in gch:
        require('U2-DISSOLVE', False,
                'measured_alpha malformed; control sz_fade opacity '
                'unjudged f%d-%d' % (ff, fl_))
    else:
        require('U2-DISSOLVE', False, 'GEN dump has no sz_fade channel %r' % sz)
    # FA-J22: gold arrow holds full size to f1697, hidden f1712
    fa = [n for n in sets['fa_j22'] if n in gk
          and type_of(types_g, n) != 'EMPTY']
    if fa and 0 <= 1697 - f0 < F and 0 <= 1712 - f0 < F:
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

    # camera: intrinsics judged on BOTH sides, then projected
    # difference on FIX1 origins through the rig-proof filter. GEN
    # points project with GEN lens/sensor/res, FIX1 points with
    # FIX1's; a missing GEN channel never falls back to FIX1's value.
    cam = dict(tol_px=TOL_CAM_PX, worst_px=0.0, worst_frame=None,
               filter='FIX1 depth>0.1 and within frame+100px '
                      '(fit_cam_rig.proof)',
               intrinsics=list(CAMERA_INTRINSICS),
               points_judged=0, points_excluded=0)
    # a duplicate camera| channel (named above) never maps U2-CAM-RIG
    cam_ok = not cam_channel_dup

    def cam_fail(kind, why):
        nonlocal cam_ok
        cam_ok = False
        fails.append(dict(kind=kind, why=why))

    res_valid = {}
    for side, res_side in (('GEN', res_g), ('FIX1', res_r)):
        res_valid[side] = _valid_res(res_side)
        if not res_valid[side]:
            cam_fail('camera res', '%s res missing/malformed: %r'
                     % (side, res_side))
    if res_valid['GEN'] and res_valid['FIX1'] \
            and [float(v) for v in res_g] != [float(v) for v in res_r]:
        cam_fail('camera res', 'GEN res %r differs from FIX1 res %r'
                 % (res_g, res_r))
    for n in sorted(set(gch) | set(rch)):
        if n.startswith('camera|') and n not in CAMERA_INTRINSICS:
            cam_fail('camera channel',
                     'unjudged camera channel %r present in %s'
                     % (n, '+'.join(s for s, m in (('GEN', gch),
                                                    ('FIX1', rch))
                                     if n in m)))
    intr = {}
    for name in CAMERA_INTRINSICS:
        intr[name] = {}
        for side, chmap, A in (('GEN', gch, G), ('FIX1', rch, R)):
            if name not in chmap:
                cam_fail('camera intrinsic',
                         '%s %s channel missing' % (side, name))
                intr[name][side] = None
                continue
            v = np.asarray(A['ch'][:F, chmap[name]], dtype=np.float64)
            intr[name][side] = v
            if not np.isfinite(v).all():
                cam_fail('camera intrinsic',
                         '%s %s non-finite' % (side, name))
            elif name in CAMERA_POSITIVE_INTRINSICS and not (v > 0).all():
                cam_fail('camera intrinsic',
                         '%s %s non-positive' % (side, name))
        vg, vf = intr[name]['GEN'], intr[name]['FIX1']
        if vg is not None and vf is not None \
                and np.isfinite(vg).all() and np.isfinite(vf).all():
            dmax = float(np.abs(vg - vf).max()) if F else float('inf')
            if dmax > TOL_CH:
                cam_fail('camera intrinsic',
                         'GEN %s differs from FIX1 (max diff %.3g)'
                         % (name, dmax))
    for side in ('GEN', 'FIX1'):
        cs = intr['camera|clip_start'][side]
        ce = intr['camera|clip_end'][side]
        if cs is not None and ce is not None \
                and np.isfinite(cs).all() and np.isfinite(ce).all() \
                and not (ce > cs).all():
            cam_fail('camera intrinsic',
                     '%s camera|clip_end not greater than '
                     'camera|clip_start' % side)
    if camk_g not in gk:
        cam_fail('camera', 'GEN render camera key %r missing from dump'
                 % (camk_g,))
    if camk_r not in rk:
        cam_fail('camera', 'FIX1 render camera key %r missing from dump'
                 % (camk_r,))

    def _proj_intrinsics_ok(name):
        return all(intr[name][s] is not None
                   and np.isfinite(intr[name][s]).all()
                   and (intr[name][s] > 0).all()
                   for s in ('GEN', 'FIX1'))

    proj_ok = camk_g in gk and camk_r in rk \
        and res_valid['GEN'] and res_valid['FIX1'] \
        and _proj_intrinsics_ok('camera|lens') \
        and _proj_intrinsics_ok('camera|sensor_width')
    worst, worst_f, judged, excluded, nonfinite = 0.0, None, 0, 0, 0
    if proj_ok:
        _, camM_r = eff_key(R, rk, camk_r)
        _, camM_g = eff_key(G, gk, camk_g)
        lens_g, lens_r = intr['camera|lens']['GEN'], \
            intr['camera|lens']['FIX1']
        sens_g, sens_r = intr['camera|sensor_width']['GEN'], \
            intr['camera|sensor_width']['FIX1']
        pts = [k for k in rk if k in gk
               and type_of(types_g, k) not in ('EMPTY', 'CAMERA', 'LIGHT')
               and type_of(types_r, k) not in ('EMPTY', 'CAMERA', 'LIGHT')]
        idx = [rk[k] for k in pts]
        for s in range(0, F, 128):
            e = min(F, s + 128)
            Rm = np.asarray(R['mw'][s:e][:, idx], dtype=np.float64) \
                .reshape(e - s, -1, 3, 4)[:, :, :, 3]
            Pm = np.asarray(R['pres'][s:e][:, idx]) == 1

            def proj(Mc, ln, sens, res_side):
                q = np.einsum('fji,fkj->fki', Mc[:, :, :3],
                              Rm - Mc[:, None, :, 3])
                z = -q[:, :, 2]
                sc = (ln / sens * res_side[0])[:, None]
                px = np.stack(
                    [res_side[0] / 2
                     + q[:, :, 0] / np.where(z == 0, np.nan, z) * sc,
                     res_side[1] / 2
                     - q[:, :, 1] / np.where(z == 0, np.nan, z) * sc], 2)
                return px, z
            with np.errstate(divide='ignore', invalid='ignore',
                             over='ignore'):
                px_g, _z_g = proj(camM_g[s:e], lens_g[s:e], sens_g[s:e],
                                  res_g)
                px_r, z_r = proj(camM_r[s:e], lens_r[s:e], sens_r[s:e],
                                 res_r)
                d = np.abs(px_g - px_r)
            ok = Pm & camera_point_filter(px_r, z_r, res_r)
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
    if proj_ok and judged == 0:
        cam_fail('camera', 'no FIX1 origins pass rig-proof filter '
                           '(depth>0.1, frame+100px): camera unchecked')
    elif proj_ok and nonfinite:
        cam_fail('camera', 'projected diff non-finite on %d judged '
                           'in-frame points' % nonfinite)
    elif proj_ok and worst > TOL_CAM_PX:
        cam_fail('camera', 'in-frame projected diff %.4f px at f%s '
                           '> tol %.2f px' % (worst, worst_f, TOL_CAM_PX))
    elif proj_ok and cam_ok:
        note('U2-CAM-RIG', camk_g, frames[0], frames[-1],
             'in-frame projected diff worst %.4f px at f%s (tol %.2f, '
             'judged %d, excluded %d by rig-proof filter)'
             % (worst, worst_f, TOL_CAM_PX, judged, excluded))
    # not proj_ok: the named missing/malformed fails above are the
    # verdict; the camera is never silently unchecked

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
def _write_dump(dd, label, keys, types, channels, mw, col, pres, ch,
                not_evaluated=(), res=(1280.0, 720.0)):
    F = mw.shape[0]
    h = dict(label=label, eval_mode='depsgraph', not_evaluated=list(not_evaluated),
             late_keys={}, unreadable={}, sha256_before='0' * 64,
             sha256_after='0' * 64,
             frames=[1, F], n_frames=F, keys=keys, types=types, channels=channels,
             camera_key='Camera | Wide → Tray',
             camera_key_exact='Camera | Wide → Tray',
             shapes={'mw.f32': list(mw.shape), 'col.f32': list(col.shape),
                     'pres.u8': list(pres.shape), 'ch.f32': list(ch.shape)})
    if res is not None:
        h['res'] = res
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
    types_g = {k: types[k] for k in keys_g}   # types name exactly the keys

    def base(keys):
        mw = np.tile(np.eye(3, 4), (F, len(keys), 1, 1)).astype(np.float64)
        mw[:, :, 2, 3] = 5.0            # in front of a camera at origin looking -Z? cam below
        mw[:, 0] = np.eye(3, 4)         # camera at origin
        mw[:, 1:, 2, 3] = -5.0
        col = np.ones((F, len(keys), 4))
        pres = np.ones((F, len(keys)), np.uint8)
        return mw.reshape(F, len(keys), 12), col, pres
    chans = list(CAMERA_INTRINSICS)
    ch = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0], (F, 1))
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
    _write_dump(dd, 'gen', keys_g, types_g, chans, mw_g, col_g, pres_g, ch)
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
    _write_dump(dd, 'gen', keys_g, types_g, chans, mw_bad, col_g, pres_g, ch)
    rep = compare(dd, require_fixes=False)
    t('known-bad shifted kept object FAILS unmapped',
      rep['verdict'] == 'FAIL' and any(r['key'] == kept for r in rep['unmapped']))
    # known-bad 2: label at wrong factor
    mw_bad = mw_g.copy(); mw_bad.reshape(F, len(keys_g), 3, 4)[:, 2, :, :3] *= 1.1
    _write_dump(dd, 'gen', keys_g, types_g, chans, mw_bad, col_g, pres_g, ch)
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
    _write_dump(dd, 'gen', keys_g, types_g, chans, mw_g, col_g, pres_g, ch)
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
            _write_dump(dd, 'gen', keys_g, types_g, chans, mw_bad, col_g, pres_g, ch)
            rep = compare(dd, require_fixes=False)
            if not (rep['verdict'] == 'FAIL'
                    and any(r['key'] == name for r in rep['unmapped'])):
                bad_enum.append(('single', name, f, rep['n_fails']))
    for f in (flo - 1, flo, apex, fhi - 1, fhi, fhi + 1):
        mw_bad = mw_g.copy()
        for name in (froot, fchild, flabel):
            mw_bad.reshape(F, len(keys_g), 3, 4)[f - 1, gi[name], 0, 3] += 0.01
        _write_dump(dd, 'gen', keys_g, types_g, chans, mw_bad, col_g, pres_g, ch)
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
                        {k: ('CAMERA' if k == pcam else 'EMPTY')
                         for k in ks},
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
    _write_dump(dd, 'gen', keys_g, types_g, chans, mw_g, col_g, pres_g, ch)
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
        (kept + '#2', 'FONT', True, True, 1, 1, 1.0),          # dup, channel bad
        (kept + '#3', 'MESH', True, False, 1, 0, 1.0),         # dup gen-only drawn
        (kept + '#4', 'MESH', False, True, 0, 1, 1.0),         # dup fix1-only drawn
        (kept + '#5', 'MESH', True, False, 0, 0, 1.0),         # dup gen-only dark
        (kept + '#6', 'MESH', False, True, 0, 0, 1.0),         # dup fix1-only dark
        (kept + '#7', 'MESH', True, True, 0, 0, 1.0),          # dup both dark
        (kept + '#8', 'FONT', True, True, 1, 1, 1.0),          # dup, channel gen-only
        (label_name, 'FONT', True, True, 1, 1, factor),
        (label_name + '#2', 'FONT', True, True, 1, 1, factor),  # label dup x factor
        (label_name + '#3', 'FONT', True, True, 1, 1, factor * 1.1),
        ('Declared | sign#2', 'FONT', True, True, 1, 1, 1.0),  # declared set dup
        ('Undeclared | sign#2', 'FONT', True, True, 1, 1, 1.0),
        ('Gone | base#2', 'FONT', False, True, 0, 1, 1.0),     # deleted-base dup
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
    chg2 = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0, 1.0, 1.0, 1.0], (F, 1))
    chr2 = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0, 2.0, 2.0, 2.0], (F, 1))
    _write_dump(dup_dd, 'gen', kg, {k: dtypes[k] for k in kg},
                chans_g, mwg2, colg2, presg2, chg2)
    _write_dump(dup_dd, 'fix1', kr, {k: dtypes[k] for k in kr},
                chans_r, mwr2, colr2, presr2, chr2)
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
    # pacing judging applies to '#N' by base name: a true time-shifted
    # shape (FIX1 entrance ramp f41-45, GEN the same ramp f17-21,
    # presence run starts -24, ends stay) maps PACING-P1 with no
    # pacing fail; the old blanket span exemption shape (duplicate
    # moved f1-100, unshifted) is the REV-U2-COMPARE hole and fails
    ks = [cam, 'Root | base', kept, kept + '#2']
    td3 = {cam: 'CAMERA', 'Root | base': 'EMPTY', kept: 'MESH',
           kept + '#2': 'MESH'}
    col3 = np.ones((F, 4, 4))
    for side, start in (('gen', 17), ('fix1', 41)):
        mw3 = np.tile(np.eye(3, 4), (F, 4, 1, 1)).astype(np.float64)
        mw3[:, 1:, 2, 3] = -5.0
        pres3 = np.zeros((F, 4), np.uint8)
        pres3[:, 0] = 1
        pres3[:1511, 1] = 1
        pres3[start - 1:1511, 2:] = 1
        for f in range(start, 1512):
            mw3[f - 1, 2:, 0, 3] = 0.01 * min(f - start + 1, 5)
        _write_dump(dup_dd, side, ks, td3, chans,
                    mw3.reshape(F, 4, 12), col3, pres3, ch)
    rep = compare(dup_dd, sets=dict(
        sets2, labels={}, p1_subtree={kept, 'Root | base'},
        p1_objects=[kept, 'Root | base'], p1_shifted=[kept],
        p1_unshifted=['Root | base'], p1_shift=-24),
        require_fixes=True)
    pacing_bad = [r for r in rep['unmapped']
                  if r.get('key') in (kept, kept + '#2')]
    t('duplicate instance under base pacing mapping maps PACING-P1',
      not pacing_bad and 'PACING-P1' in rep['mapped']
      and any(r['key'] == kept + '#2'
              for r in rep['mapped']['PACING-P1']['rows']))
    # flight mapping applies to '#N' by base name
    for name, over, span in (
            ('flight', dict(flight_subtree={kept: (10, 20, kept)}), (9, 19)),):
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

    def cam_case(p1, p2, cam_g_mw, chans_g=None, chans_r=None,
                 ch_g=None, ch_r=None, res_g=(1280.0, 720.0),
                 res_r=(1280.0, 720.0)):
        sides = (('fix1', np.eye(3, 4), chans_r, ch_r, res_r),
                 ('gen', cam_g_mw, chans_g, ch_g, res_g))
        for label, cam_mw, chans_side, ch_side, res_side in sides:
            mw = np.tile(np.eye(3, 4), (F, len(cam_keys), 1, 1)) \
                .astype(np.float64)
            mw[:, 0] = cam_mw
            mw[:, 1, :, 3] = p1
            mw[:, 2, :, 3] = p2
            _write_dump(dd, label, cam_keys, cam_types,
                        chans if chans_side is None else chans_side,
                        mw.reshape(F, len(cam_keys), 12),
                        np.ones((F, len(cam_keys), 4)),
                        np.ones((F, len(cam_keys)), np.uint8),
                        ch if ch_side is None else ch_side,
                        res=res_side)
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
    # camera intrinsics enumeration: intrinsic x side x shape. GEN
    # sensor 18 / GEN lens missing / GEN res 640x360 all PASSed worst
    # 0.0 before this redo (GEN projected with FIX1 intrinsics, GEN
    # lens fell back to FIX1's); every shape must now FAIL by name.
    intr_good = [35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
    intr_bad = {'camera|lens': 50.0, 'camera|sensor_width': 18.0,
                'camera|shift_x': 0.1, 'camera|shift_y': -0.1,
                'camera|clip_start': 0.5, 'camera|clip_end': 500.0}
    intr_problems = []

    def intr_case(side, name, shape):
        chans_g, chans_r = list(chans), list(chans)
        vals_g, vals_r = list(intr_good), list(intr_good)
        chans_side = chans_g if side == 'GEN' else chans_r
        vals_side = vals_g if side == 'GEN' else vals_r
        i = chans_side.index(name)
        if shape == 'differs':
            vals_side[i] = intr_bad[name]
        elif shape == 'non-finite':
            vals_side[i] = float('nan')
        elif shape == 'non-positive':
            vals_side[i] = 0.0
        elif shape == 'missing':
            del chans_side[i]
            del vals_side[i]
        return cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                        chans_g=chans_g, chans_r=chans_r,
                        ch_g=np.tile(vals_g, (F, 1)),
                        ch_r=np.tile(vals_r, (F, 1)))

    for name in chans:
        for side in ('GEN', 'FIX1'):
            shapes = ['differs', 'missing', 'non-finite']
            if name in CAMERA_POSITIVE_INTRINSICS:
                shapes.append('non-positive')
            for shape in shapes:
                rep = intr_case(side, name, shape)
                named = any(name in f.get('why', '')
                            and (side in f.get('why', '')
                                 or shape == 'differs')
                            for f in rep['fails'])
                if rep['verdict'] != 'FAIL' or not named:
                    intr_problems.append((name, side, shape,
                                          rep['n_fails'],
                                          [f.get('why')
                                           for f in rep['fails'][:3]]))
    for side, res_bad, shape in (
            ('GEN', [640.0, 360.0], 'differs'),
            ('FIX1', [640.0, 360.0], 'differs'),
            ('GEN', [True, 720.0], 'bool'),
            ('FIX1', [1280.0, True], 'bool'),
            ('GEN', None, 'missing'),
            ('FIX1', None, 'missing'),
            ('GEN', [1280.0], 'malformed'),
            ('FIX1', '1280x720', 'malformed')):
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                       res_g=res_bad if side == 'GEN' else (1280.0, 720.0),
                       res_r=res_bad if side == 'FIX1' else (1280.0, 720.0))
        named = any((side + ' res') in f.get('why', '')
                    for f in rep['fails'])
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('res', side, shape, rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    for side in ('GEN', 'FIX1'):
        extra = dict(chans_g=chans + ['camera|sensor_height'],
                     ch_g=np.tile(intr_good + [24.0], (F, 1))) \
            if side == 'GEN' else \
            dict(chans_r=chans + ['camera|sensor_height'],
                 ch_r=np.tile(intr_good + [24.0], (F, 1)))
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4), **extra)
        named = any('camera|sensor_height' in f.get('why', '')
                    for f in rep['fails'])
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('camera|sensor_height', side, 'extra',
                                  rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4))
    if rep['n_fails'] != 0:
        intr_problems.append(('identical intrinsics', 'both', 'pass',
                              rep['n_fails'],
                              [f.get('why') for f in rep['fails'][:3]]))
    # duplicate channel identity: the name-map keeps only the last
    # copy, so duplicate camera|lens wrong-first PASSed worst 0.0 on
    # both sides before this redo; every duplicate fails by name,
    # wrong-first, wrong-last and identical copies alike, and never
    # maps U2-CAM-RIG
    for name in chans:
        for side in ('GEN', 'FIX1'):
            for shape in ('dup-wrong-first', 'dup-wrong-last',
                          'dup-identical'):
                chans_g, chans_r = list(chans), list(chans)
                vals_g, vals_r = list(intr_good), list(intr_good)
                chans_side = chans_g if side == 'GEN' else chans_r
                vals_side = vals_g if side == 'GEN' else vals_r
                if shape == 'dup-wrong-last':
                    chans_side.append(name)
                    vals_side.append(intr_bad[name])
                else:
                    chans_side.insert(0, name)
                    vals_side.insert(
                        0, intr_good[chans.index(name)]
                        if shape == 'dup-identical' else intr_bad[name])
                rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                               chans_g=chans_g, chans_r=chans_r,
                               ch_g=np.tile(vals_g, (F, 1)),
                               ch_r=np.tile(vals_r, (F, 1)))
                named = any(name in f.get('why', '')
                            and 'duplicate' in f.get('why', '')
                            and side in f.get('why', '')
                            for f in rep['fails'])
                if rep['verdict'] != 'FAIL' or not named \
                        or 'U2-CAM-RIG' in rep['mapped']:
                    intr_problems.append((name, side, shape,
                                          rep['n_fails'],
                                          [f.get('why')
                                           for f in rep['fails'][:3]]))
    # duplicate non-camera channel: same dropped-copy hole in the
    # channel loop, fails by name on either side
    for side in ('GEN', 'FIX1'):
        dup = dict(chans_g=chans + ['probe|dup', 'probe|dup'],
                   ch_g=np.tile(intr_good + [1.0, 1.0], (F, 1)),
                   chans_r=chans + ['probe|dup'],
                   ch_r=np.tile(intr_good + [1.0], (F, 1))) \
            if side == 'GEN' else \
            dict(chans_g=chans + ['probe|dup'],
                 ch_g=np.tile(intr_good + [1.0], (F, 1)),
                 chans_r=chans + ['probe|dup', 'probe|dup'],
                 ch_r=np.tile(intr_good + [1.0, 1.0], (F, 1)))
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4), **dup)
        named = any('probe|dup' in f.get('why', '')
                    and 'duplicate' in f.get('why', '')
                    and side in f.get('why', '')
                    for f in rep['fails'])
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('probe|dup', side, 'duplicate',
                                  rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    # fractional res: pixel dimensions are integral, so [1280.5,
    # 720.5] on both sides PASSed before this redo; each fractional
    # side fails by name, integral int/float res still passes
    for side, res_g_case, res_r_case in (
            ('GEN', [1280.5, 720.0], (1280.0, 720.0)),
            ('GEN', [1280.0, 720.5], (1280.0, 720.0)),
            ('FIX1', (1280.0, 720.0), [1280.5, 720.0]),
            ('FIX1', (1280.0, 720.0), [1280.0, 720.5]),
            ('both', [1280.5, 720.5], [1280.5, 720.5])):
        rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                       res_g=res_g_case, res_r=res_r_case)
        sides_named = ('GEN', 'FIX1') if side == 'both' else (side,)
        named = all(any((s + ' res') in f.get('why', '')
                        for f in rep['fails']) for s in sides_named)
        if rep['verdict'] != 'FAIL' or not named:
            intr_problems.append(('res', side, 'fractional',
                                  rep['n_fails'],
                                  [f.get('why')
                                   for f in rep['fails'][:3]]))
    rep = cam_case((0, 0, -5), (1, 0, -5), np.eye(3, 4),
                   res_g=[1280, 720], res_r=(1280.0, 720.0))
    if rep['n_fails'] != 0:
        intr_problems.append(('res', 'both', 'integral int/float pass',
                              rep['n_fails'],
                              [f.get('why') for f in rep['fails'][:3]]))
    t('camera intrinsics enumeration intrinsic x side x shape + res '
      '+ duplicate channel + fractional res (misses %r)'
      % (intr_problems,), not intr_problems)
    # identity + provenance (REV-U2-COMPARE): unknown channels,
    # duplicate keys, deleted provenance fields fail by name
    id_dd = os.path.join(dd, 'identity')
    os.makedirs(id_dd)
    ikept, ilabel, ilight = 'Kept | box', 'Ink | label', 'Window wash'
    icurve, igeo = 'Rail | curve', 'Geo | mesh'
    ikeys = [cam, ikept, ilabel, ilight, icurve, igeo]
    itypes = {cam: 'CAMERA', ikept: 'MESH', ilabel: 'FONT',
              ilight: 'LIGHT', icurve: 'CURVE', igeo: 'MESH'}
    ichans = chans + [ilabel + '|body_hash', ilight + '|energy',
                      ilight + '|color0', ilight + '|color1',
                      ilight + '|color2', icurve + '|bevel_start',
                      icurve + '|bevel_end'] \
        + [igeo + '|geo|' + s for s in GEO_SUFFIXES]
    sets_i = dict(sets, layout=dict(
        sets['layout'], **{k: {'group': 'synthetic'}
                           for k in ikeys[1:]}),
        labels={}, flights={}, flight_subtree={}, look=[],
        set_members=set(), fa_j22=set(), fade_members=set(),
        p1_objects=[], p1_subtree=set())
    imw = np.tile(np.eye(3, 4), (F, len(ikeys), 1, 1)).astype(np.float64)
    imw[:, 1:, 2, 3] = -5.0
    icol = np.ones((F, len(ikeys), 4))
    ipres = np.ones((F, len(ikeys)), np.uint8)
    ichv = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
                   + [1.0] * (len(ichans) - len(chans)), (F, 1))

    def id_rep(gen_header=None, fix1_header=None, gen_chans=None,
               fix1_chans=None, gen_chv=None, fix1_chv=None,
               gen_keys=None, fix1_keys=None, gen_mw=None, fix1_mw=None,
               gen_col=None, fix1_col=None, gen_pres=None, fix1_pres=None):
        for side, hdr, ks, cs, mw, col, pres, chv in (
                ('gen', gen_header, gen_keys or ikeys,
                 gen_chans or ichans, gen_mw, gen_col, gen_pres, gen_chv),
                ('fix1', fix1_header, fix1_keys or ikeys,
                 fix1_chans or ichans, fix1_mw, fix1_col, fix1_pres, fix1_chv)):
            _write_dump(id_dd, side, ks,
                        {k: itypes.get(k, 'MESH') for k in ks
                         if isinstance(k, str)},
                        cs, mw if mw is not None
                        else imw.reshape(F, len(ikeys), 12),
                        col if col is not None else icol,
                        pres if pres is not None else ipres,
                        chv if chv is not None else ichv)
            if hdr:
                hp = os.path.join(id_dd, side + '.json')
                h = json.load(open(hp))
                hdr(h)
                json.dump(h, open(hp, 'w'))
        return compare(id_dd, sets=sets_i, require_fixes=True)

    def id_kinds(rep):
        return sorted(r['kind'] for r in rep['fails']
                      if r['kind'] in ('provenance', 'key identity',
                                       'channel', 'late key',
                                       'unreadable channel',
                                       'source changed', 'frame range'))

    id_problems = []
    if id_kinds(id_rep()):
        id_problems.append(('clean identity shape', id_kinds(id_rep())))
    extra = lambda name, val=1.0: dict(
        gen_chans=ichans + [name],
        gen_chv=np.column_stack([ichv, np.full(F, val)]))
    for tag, kw in (
            ('unknown one-sided channel probe|extra (reviewer probe)',
             extra('probe|extra', float('nan'))),
            ('unknown channel on kept key', extra(ikept + '|probe')),
            ('light color3', extra(ilight + '|color3')),
            ('geo bad component', extra(igeo + '|geo|xx')),
            ('body_hash on MESH', extra(ikept + '|body_hash')),
            ('bevel on MESH', extra(ikept + '|bevel_start')),
            ('channel key not in dump', extra('Ghost | x|body_hash')),
            ('fake look|mat channel',
             extra('look|mat|Fake|nodes["Body"].inputs[0].default_value|0')),
            ('look|foo channel', extra('look|foo')),
            ('case-variant camera channel', extra('Camera|lens')),
            ('incomplete geo group',
             dict(gen_chans=[c for c in ichans
                             if c != igeo + '|geo|ez'],
                  gen_chv=np.delete(ichv, len(ichans) - 1, axis=1))),
            ('incomplete bevel pair',
             dict(gen_chans=[c for c in ichans
                             if c != icurve + '|bevel_end'],
                  gen_chv=np.delete(
                      ichv, ichans.index(icurve + '|bevel_end'), axis=1))),
            ('one-sided light energy',
             dict(gen_chans=[c for c in ichans
                             if c != ilight + '|energy'],
                  gen_chv=np.delete(
                      ichv, ichans.index(ilight + '|energy'), axis=1))),
            ('unknown channel both sides identical',
             dict(gen_chans=ichans + ['probe|extra'],
                  fix1_chans=ichans + ['probe|extra'],
                  gen_chv=np.column_stack([ichv, np.ones(F)]),
                  fix1_chv=np.column_stack([ichv, np.ones(F)]))),
            ('unknown channel both sides differing',
             dict(gen_chans=ichans + ['probe|extra'],
                  fix1_chans=ichans + ['probe|extra'],
                  gen_chv=np.column_stack([ichv, np.ones(F)]),
                  fix1_chv=np.column_stack([ichv, np.full(F, 2.0)])))):
        got = id_kinds(id_rep(**kw))
        if 'channel' not in got:
            id_problems.append((tag, got))
    # duplicate object key: wrong-first / wrong-last / identical, each side
    for side in ('gen', 'fix1'):
        for tag, x_first, x_last in (('wrong-first', 0.5, 0.0),
                                     ('wrong-last', 0.0, 0.5),
                                     ('identical', 0.0, 0.0)):
            ks = ikeys + [ikept]
            mw = np.concatenate([imw, imw[:, 1:2]], axis=1)
            mw[:, 1, 0, 3] = x_first
            mw[:, -1, 0, 3] = x_last
            col = np.concatenate([icol, icol[:, 1:2]], axis=1)
            pres = np.concatenate([ipres, ipres[:, 1:2]], axis=1)
            kw = {side + '_keys': ks,
                  side + '_mw': mw.reshape(F, len(ks), 12),
                  side + '_col': col, side + '_pres': pres}
            got = id_kinds(id_rep(**kw))
            if 'key identity' not in got:
                id_problems.append(('duplicate key %s %s' % (side, tag),
                                    got))
    for tag, hdr in (
            ('non-string key', lambda h: h['keys'].__setitem__(1, 7)),
            ('extra type entry',
             lambda h: h['types'].__setitem__('Ghost | x', 'MESH')),
            ('keys count vs columns', lambda h: h['keys'].append('X | y')),
            ('channels count vs columns',
             lambda h: h['channels'].append(ilabel + '|body_hash'))):
        for side in ('gen', 'fix1'):
            got = id_kinds(id_rep(**{side + '_header': hdr}))
            if not got:
                id_problems.append(('%s %s' % (tag, side), got))
    # provenance fields deleted / malformed, each side
    for field in ('late_keys', 'unreadable', 'sha256_before',
                  'sha256_after', 'not_evaluated', 'eval_mode'):
        for side in ('gen', 'fix1'):
            got = id_kinds(id_rep(**{side + '_header':
                                     lambda h, f=field: h.pop(f)}))
            if not got:
                id_problems.append(('provenance %s deleted %s'
                                    % (field, side), got))
    for tag, hdr in (
            ('sha garbage', lambda h: h.__setitem__('sha256_before', 'x')),
            ('sha short', lambda h: h.__setitem__('sha256_after', '0' * 63)),
            ('sha unequal', lambda h: h.__setitem__('sha256_after',
                                                    '1' * 64)),
            ('late_keys entry', lambda h: h.__setitem__(
                'late_keys', {'Kept | box': 100})),
            ('late_keys bool frame', lambda h: h.__setitem__(
                'late_keys', {'Kept | box': True})),
            ('unreadable entry', lambda h: h.__setitem__(
                'unreadable', {'x|y': 'boom'})),
            ('not_evaluated string', lambda h: h.__setitem__(
                'not_evaluated', 'Clear plate | x')),
            ('not_evaluated non-Clear', lambda h: h.__setitem__(
                'not_evaluated', ['Kept | box'])),
            ('not_evaluated duplicate', lambda h: h.__setitem__(
                'not_evaluated', ['Clear plate | x', 'Clear plate | x'])),
            ('eval_mode wrong', lambda h: h.__setitem__('eval_mode',
                                                        'raw'))):
        for side in ('gen', 'fix1'):
            got = id_kinds(id_rep(**{side + '_header': hdr}))
            if not got:
                id_problems.append(('provenance %s %s' % (tag, side), got))
    t('channel/key identity + provenance known-bads (misses %r)'
      % (id_problems,), not id_problems)
    # U2-DISSOLVE per-member judging (REV-U2-COMPARE): every member
    # sz_fade == control + opacity == measured_alpha, owner set exact,
    # no FIX1 sz_fade, member colour/presence modelled
    fade_dd = os.path.join(dd, 'dissolve-judged')
    os.makedirs(fade_dd)
    fctrl, fmember = sets['fade_control'], 'Walnut | roll'
    fkeys = [cam, fctrl, fmember]
    ftypes = {cam: 'CAMERA', fctrl: 'EMPTY', fmember: 'MESH'}
    sets_f = dict(sets, layout=dict(
        sets['layout'], **{fmember: {'group': 'synthetic'}}),
        labels={}, flights={}, flight_subtree={}, look=[],
        set_members=set(), fa_j22=set(), p1_objects=[],
        p1_subtree=set(), fade_members={fmember})
    ma_alpha = sets['measured_alpha']['alpha']

    def fade_arrays(side):
        mw = np.tile(np.eye(3, 4), (F, 3, 1, 1)).astype(np.float64)
        mw[:, 1:, 2, 3] = -5.0
        pres = np.ones((F, 3), np.uint8)
        col = np.ones((F, 3, 4))
        if side == 'gen':
            pres[:1452, 2] = 0
            sz = np.ones(F)
            sz[1452:1468] = 1.0 - np.asarray(ma_alpha)
            sz[1468:] = 0.0
            fchans = chans + ['look|obj-prop|%s|["sz_fade"]|0' % fctrl,
                              'look|obj-prop|%s|["sz_fade"]|0' % fmember]
            chv = np.column_stack(
                [np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0], (F, 1)),
                 sz, sz])
        else:
            pres[:1453, 2] = 0
            col[:1452, 2, 3] = 0.0
            col[1452:1468, 2, 3] = ma_alpha
            fchans = list(chans)
            chv = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0], (F, 1))
        return fchans, mw.reshape(F, 3, 12), col, pres, chv

    def fade_rep(gen_mut=None, fix_mut=None, sets_over=None):
        for side, mut in (('gen', gen_mut), ('fix1', fix_mut)):
            fchans, mw, col, pres, chv = fade_arrays(side)
            if mut:
                fchans, mw, col, pres, chv = mut(fchans, mw, col, pres, chv)
            _write_dump(fade_dd, side, fkeys, ftypes, fchans,
                        mw, col, pres, chv)
        return compare(fade_dd, sets=dict(sets_f, **(sets_over or {})),
                       require_fixes=True)

    def fade_kinds(rep):
        return sorted(r['kind'] for r in rep['fails']
                      if 'sz_fade' in r['kind'] or 'dissolve' in r['kind']
                      or r.get('key') == fmember)

    fade_problems = []
    rep = fade_rep()
    if fade_kinds(rep) or rep['mapped'].get('U2-DISSOLVE', {}) \
            .get('count') != 4:
        fade_problems.append(('clean dissolve shape', fade_kinds(rep),
                              rep['mapped'].get('U2-DISSOLVE')))
    for tag, kw, want in (
            ('member sz_fade=1 f1460 (reviewer probe)',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (v.__setitem__((1459, len(chans) + 1), 1.0),
                   (fc, mw, c, p, v))[1]),
             ['sz_fade', 'sz_fade']),
            ('member sz_fade channel missing',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (fc[:-1], mw, c, p, v[:, :-1])),
             ['sz_fade missing']),
            ('extra sz_fade owner',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (fc + ['look|obj-prop|Extra | x|["sz_fade"]|0'], mw,
                   c, p, np.column_stack([v, v[:, -1]]))),
             ['sz_fade undeclared']),
            ('sz_fade channel in FIX1',
             dict(fix_mut=lambda fc, mw, c, p, v:
                  (fc + ['look|obj-prop|%s|["sz_fade"]|0' % fmember],
                   mw, c, p, np.column_stack([v, np.zeros(F)]))),
             ['sz_fade in FIX1']),
            ('member colour alpha 0 f1460',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (c.__setitem__((1459, 2, 3), 0.0),
                   (fc, mw, c, p, v))[1]),
             ['colour']),
            ('member RGB magenta f1460',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (c.__setitem__((1459, 2), [1, 0, 1, 1]),
                   (fc, mw, c, p, v))[1]),
             ['colour']),
            ('GEN presence starts f1454',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (p.__setitem__((1452, 2), 0), (fc, mw, c, p, v))[1]),
             ['presence']),
            ('FIX1 present f1453, GEN absent',
             dict(gen_mut=lambda fc, mw, c, p, v:
                  (p.__setitem__((1452, 2), 0), (fc, mw, c, p, v))[1],
                  fix_mut=lambda fc, mw, c, p, v:
                  (p.__setitem__((1452, 2), 1), (fc, mw, c, p, v))[1]),
             ['presence']),
            ('measured_alpha truncated',
             dict(sets_over=dict(measured_alpha=dict(
                 frames=[1453, 1468], alpha=ma_alpha[:-1]))),
             ['dissolve declaration'])):
        got = fade_kinds(fade_rep(**kw))
        if got != want:
            fade_problems.append((tag, want, got))
    t('U2-DISSOLVE per-member judging known-bads (misses %r)'
      % (fade_problems,), not fade_problems)
    # U2-COMPARE-3: control holds anchored (REV-U2-COMPARE-2: control +
    # members 0.5 at f1000/f2000 PASSed). Enumeration: hold side x
    # {control-only, control+members} x wrong value, plus kind shapes.
    nch = len(chans)
    hold_problems = []
    for side, rows in (('before', (999, 0, 1451)), ('after', (1999, 1468, F - 1))):
        right = 1.0 if side == 'before' else 0.0
        for who, cols in (('control-only', (nch,)),
                          ('control+members', (nch, nch + 1))):
            for val in (0.5, 1.0 - right, float('nan')):
                for r in rows:
                    def mut(fc, mw, c, p, v, r=r, cols=cols, val=val):
                        for k in cols:
                            v[r, k] = val
                        return fc, mw, c, p, v
                    rep_h = fade_rep(gen_mut=mut)
                    ctrl_fail = any(x['kind'] == 'sz_fade'
                                    and x.get('key') == fctrl
                                    for x in rep_h['fails'])
                    if rep_h['verdict'] != 'FAIL' or not ctrl_fail:
                        hold_problems.append((side, who, val, r + 1,
                                              rep_h['n_fails']))
    for kind in (None, 'exit', 'fade', 1, True, ['enter']):
        rep_k = fade_rep(sets_over=dict(fade_kind=kind))
        if rep_k['verdict'] != 'FAIL':
            hold_problems.append(('kind', kind, rep_k['n_fails']))
    t('U2-DISSOLVE control holds anchored: side x who x value + kind '
      '(misses %r)' % (hold_problems,), not hold_problems)
    # fades.json declaration refused by name through intended_sets (the
    # consumption path): every malformation shape
    import shutil as _sh
    fsd = os.path.join(dd, 'fades-spec')
    _sh.copytree(P('unit2-build', 'spec'), fsd)
    fades_src = json.load(open(os.path.join(fsd, 'fades.json')))
    fr0, fr1 = sets['frame_range']
    def _g(d):
        return d['groups'][0]
    fade_bad = []
    for tag, mut in (
            ('groups missing', lambda d: d.pop('groups')),
            ('groups empty', lambda d: d.update(groups=[])),
            ('two groups', lambda d: d['groups'].append(dict(_g(d)))),
            ('group not dict', lambda d: d.update(groups=['x'])),
            ('kind missing', lambda d: _g(d).pop('kind')),
            ('kind unknown', lambda d: _g(d).update(kind='fade')),
            ('kind None', lambda d: _g(d).update(kind=None)),
            ('kind int', lambda d: _g(d).update(kind=1)),
            ('kind list', lambda d: _g(d).update(kind=['enter'])),
            ('kind upper', lambda d: _g(d).update(kind='Enter')),
            ('first missing', lambda d: _g(d).pop('first')),
            ('last missing', lambda d: _g(d).pop('last')),
            ('first float', lambda d: _g(d).update(first=1453.0)),
            ('first bool', lambda d: _g(d).update(first=True)),
            ('first >= last', lambda d: _g(d).update(first=1468)),
            ('first before range', lambda d: _g(d).update(first=fr0 - 1)),
            ('last past range', lambda d: _g(d).update(last=fr1 + 1)),
            ('control missing', lambda d: _g(d).pop('control')),
            ('members empty', lambda d: _g(d).update(members=[])),
            ('members duplicate', lambda d: _g(d)['members'].append(
                _g(d)['members'][0])),
            ('fades not object', lambda d: (d.clear(), d.update(x=1)))):
        d = _copy.deepcopy(fades_src)
        mut(d)
        json.dump(d, open(os.path.join(fsd, 'fades.json'), 'w'))
        try:
            intended_sets(fsd)
            fade_bad.append((tag, 'accepted'))
        except ValueError as exc:
            if 'U2-DISSOLVE' not in str(exc):
                fade_bad.append((tag, 'unnamed', str(exc)[:80]))
        except Exception as exc:
            fade_bad.append((tag, 'crash', type(exc).__name__))
    json.dump(fades_src, open(os.path.join(fsd, 'fades.json'), 'w'))
    got_live = intended_sets(fsd)
    t('fades.json malformations refused by name (misses %r); live kind '
      '%r span %r' % (fade_bad, got_live['fade_kind'],
                      got_live['fade_frames']),
      not fade_bad and got_live['fade_kind'] == 'enter'
      and got_live['fade_frames'] == (1453, 1468))
    # PACING-P1 judged, never span-exempt (REV-U2-COMPARE): time-shifted
    # reference GEN f vs FIX1 f+24, presence modelled per declared
    # shifted/unshifted, EMPTY root judged, exit tail judged
    pace_dd = os.path.join(dd, 'pacing-judged')
    os.makedirs(pace_dd)
    proot2, pdatum, ppin = 'Root | base', 'Line | Datum', 'Pin | a'
    pkeys = [cam, proot2, pdatum, ppin]
    ptypes = {cam: 'CAMERA', proot2: 'EMPTY', pdatum: 'MESH', ppin: 'MESH'}
    pgeo = [ppin + '|geo|' + s for s in GEO_SUFFIXES]
    pchans = chans + pgeo
    sets_p2 = dict(sets, layout=dict(
        sets['layout'], **{k: {'group': 'synthetic'}
                           for k in (proot2, pdatum, ppin)}),
        labels={}, flights={}, flight_subtree={}, look=[],
        set_members=set(), fa_j22=set(), fade_members=set(),
        p1_objects=[proot2, pdatum], p1_shifted=[pdatum],
        p1_unshifted=[proot2], p1_shift=-24,
        p1_subtree={proot2, pdatum, ppin})

    def pacing_arrays(side):
        mw = np.tile(np.eye(3, 4), (F, 4, 1, 1)).astype(np.float64)
        mw[:, 1:, 2, 3] = -5.0
        pres = np.zeros((F, 4), np.uint8)
        pres[:, 0] = 1
        pres[:1511, 1] = 1
        start = 17 if side == 'gen' else 41
        pres[start - 1:1511, 2] = 1
        for f in range(start, 1512):
            mw[f - 1, 2, 0, 3] = 0.01 * min(f - start + 1, 5)
        pres[47:1511, 3] = 1
        # pin presence unshifted, pose follows the shifted parent:
        # GEN pin x == FIX1 pin x 24 frames later
        for f in range(48, 1512):
            src = f + 24 if side == 'gen' else f
            mw[f - 1, 3, 0, 3] = 0.01 * min(src - 47, 5)
        col = np.ones((F, 4, 4))
        chv = np.tile([35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
                      + [0.0] * len(pgeo), (F, 1))
        chv[:, len(chans) + 1] = mw[:, 3, 0, 3]   # geo cx tracks pin x
        return mw.reshape(F, 4, 12), col, pres, chv

    def pacing_rep(mutate=None):
        for side in ('gen', 'fix1'):
            mw, col, pres, chv = pacing_arrays(side)
            if side == 'gen' and mutate:
                mw, col, pres, chv = mutate(mw, col, pres, chv)
            _write_dump(pace_dd, side, pkeys, ptypes, pchans,
                        mw, col, pres, chv)
        return compare(pace_dd, sets=sets_p2, require_fixes=True)

    def key_kinds(rep, keys):
        return sorted(r['kind'] for r in rep['fails']
                      if r.get('key') in keys)

    pace_problems = []
    rep = pacing_rep()
    if key_kinds(rep, (proot2, pdatum, ppin)) or \
            'PACING-P1' not in rep['mapped']:
        pace_problems.append(('clean shifted shape',
                              key_kinds(rep, (proot2, pdatum, ppin))))
    for tag, mutate, want in (
            ('datum +0.5u f100 (reviewer probe)',
             lambda mw, c, p, v: (mw.__setitem__((99, 2, 3),
                                  mw[99, 2, 3] + 0.5), (mw, c, p, v))[1],
             ['matrix']),
            ('datum magenta f100 (reviewer probe)',
             lambda mw, c, p, v: (c.__setitem__((99, 2),
                                  [1, 0, 1, 1]), (mw, c, p, v))[1],
             ['colour']),
            ('datum +0.5u f1500 exit tail',
             lambda mw, c, p, v: (mw.__setitem__((1499, 2, 3),
                                  mw[1499, 2, 3] + 0.5), (mw, c, p, v))[1],
             ['matrix']),
            ('pin +0.5u f100',
             lambda mw, c, p, v: (mw.__setitem__((99, 3, 3),
                                  mw[99, 3, 3] + 0.5), (mw, c, p, v))[1],
             ['matrix']),
            ('pin presence hole f100',
             lambda mw, c, p, v: (p.__setitem__((99, 3), 0),
                                  (mw, c, p, v))[1],
             ['presence']),
            ('datum presence hole f100',
             lambda mw, c, p, v: (p.__setitem__((99, 2), 0),
                                  (mw, c, p, v))[1],
             ['presence']),
            ('root presence hole f100 (EMPTY judged)',
             lambda mw, c, p, v: (p.__setitem__((99, 1), 0),
                                  (mw, c, p, v))[1],
             ['presence']),
            ('pin geo cx wrong f100',
             lambda mw, c, p, v: (v.__setitem__((99, len(chans) + 1),
                                  v[99, len(chans) + 1] + 0.5),
                                  (mw, c, p, v))[1],
             ['channel ' + ppin + '|geo|cx'])):
        got = key_kinds(pacing_rep(mutate), (proot2, pdatum, ppin))
        if got != want:
            pace_problems.append((tag, want, got))

    def unshifted_datum(mw, c, p, v):
        mw = mw.reshape(F, 4, 3, 4)
        p[16:40, 2] = 0
        for f in range(41, 1512):
            mw[f - 1, 2, 0, 3] = 0.01 * min(f - 40, 5)
        return mw.reshape(F, 4, 12), c, p, v
    got = key_kinds(pacing_rep(unshifted_datum), (pdatum,))
    if 'presence' not in got:
        pace_problems.append(('datum entrance unshifted', got))
    t('PACING-P1 time-shifted judging known-bads (misses %r)'
      % (pace_problems,), not pace_problems)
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
