"""GATE-U2-GEN: render gate for Unit 2 GEN, plain Python on the evaluated dump.

  python3 unit2-build/gate_u2_gen.py [--selftest]

Method (Unit 1's gate, applied to Unit 2): origin-grid/stability/GATE.md -- the gate
reads EVALUATED state (depsgraph, GATE-EVAL) and fails closed on provenance
(GATE-EVAL-HOLES: eval_mode='depsgraph', not_evaluated empty, missing fields FAIL);
expectations come from the same pure functions the builder verifies with
(kit/check_expect.py + kit/spec_eval.py + kit/fades.py, CHECK-SELFTEST-REF), and
every-frame composition/presence/colour vs the reference is the compare proof
(unit2-build/compare_gen_fix1.py, required fixes present in the right direction).
No Blender: unit2-build/dump/gen.* (gen_proof_dump.py, depsgraph) is the evidence;
the dump's recorded SHA-256 must equal the GEN .blend on disk.

Checks, all frames 1-2748 unless named:
  G0 provenance/integrity  eval_mode, not_evaluated/late_keys/unreadable PRESENT
                           and empty (missing fails by name, GATE-EVAL-HOLES),
                           frame range + integral res vs spec/render.json, shapes
                           exact set with exact expected dims + file sizes, blend
                           SHA-256, unique keys/channels, type values in Blender
                           vocabulary and agreeing with FIX1 per shared key
                           (GEN-only keys exactly the declared rig/set set),
                           finite mw/col/ch, presence binary (no absent-key 255)
  presence/hide_render     dump presence == spec/u2-hide-render.json runs (plus the
                           declared fade-enter presence from spec/fades.json: members
                           shown from the fade's first frame at alpha 0), always
                           visible/hidden lists; coverage both ways: every dump
                           key is checked, an instance whose presence == its base
                           every frame, or named in PRESENCE_DECLARED with reason;
                           an undeclared uncovered key or a stale declaration
                           fails by name
  composition              spec objects' world matrices == composition_targets at
                           the builder proof frames, COMP_TOL (every frame is the
                           compare check below)
  camera                   dump camera matrix vs camera_expected every frame
                           (position + rotation, CAM_POS_TOL/CAM_ROT_TOL, reflected
                           matrix fails), intrinsics channels == spec/camera.json
  look                     48 spec/look.json params: dump channel == spec curve
                           every frame (float32 storage, tol 1e-5)
  fades                    sz_fade channels exactly control+members, == kit/fades
                           curve every frame (EVAL_TOL), eval_problems sample gate,
                           measured_alpha REQUIRED by name when a fade group is
                           declared (frames/alpha shape exact), opacity == it
  compare                  the gate RERUNS compare_gen_fix1.compare in-process
                           on the dump bytes it hashes (gen+fix1 dump files and
                           the blend, SHA-256 recorded in the gate proof) -- a
                           proof file judged by mtime binds nothing (REV-GATE-
                           U2-GEN: colour/matrix cells mutated post-compare
                           PASSed), and REHASHES after the compare, requiring
                           equality (no TOCTOU window). Contract pinned by
                           IDENTITY, not count (REV-GATE-U2-GEN-2: 42 copies
                           of required row 0, points_judged=1/True, mapped
                           deleted/zeroed, n_fails=False all PASSed): verdict
                           PASS, n_fails exact int 0, required (fix,check)
                           set exact, mapped counts + row lengths exact,
                           points_judged/excluded + worst_frame exact ints,
                           stats exact ints, camera tol exact, worst_px
                           finite and within tol. Provenance is validated
                           for BOTH dumps (the FIX1 reference the gate hashes
                           is evidence too): eval_mode, present-and-empty
                           late_keys/unreadable, shapes exact set + file
                           sizes, frames/res agree, types cover keys exactly
                           + vocabulary, sha256_before == sha256_after
                           (GEN == blend on disk, FIX1 == pinned reference).
                           not_evaluated: GEN empty; FIX1 exactly the 297
                           declared Clear plate keys (U2-DELETE-CLEAR in
                           spec/intended-differences.json -- the reference's
                           second view layer, deleted in GEN; present-and-
                           empty would false-fail the live reference, so the
                           identity set is pinned instead). Malformed
                           containers (shapes entry = int, type value = list)
                           fail by name, never crash unnamed.

--selftest: known-bad mutations must FAIL by name; live data must PASS.
Enumeration: provenance field x {missing, nonempty, wrong container} on
GEN and FIX1, shapes entry deleted per file + extra + wrong/malformed dims,
type vocab/agreement/GEN-only set, presence uncovered flip + declared flip
+ stale declaration, compare contract identity per field (duplicated /
deleted / zeroed / bool / renamed), dump mutated during compare (rehash),
colour and matrix cell mutated in a scratch dump copy (compare rerun must
FAIL), measured_alpha deleted / wrong frames / truncated / non-finite,
plus the flat-0 sz_fade defect.
"""
import fcntl, hashlib, importlib.util, json, math, os, re, sys, time
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import check_expect as X
import fades as FD
import drawn_opacity as DO  # one drawn-opacity model (KIT-DRAWN-OPACITY)
import spec_eval as E

DUMP = os.path.join(ROOT, 'unit2-build', 'dump')
SPEC = os.path.join(ROOT, 'unit2-build', 'spec')
BLEND = os.path.join(ROOT, 'unit2-build', 'Picture-02-GEN.blend')
COMPARE_OUT = os.path.join(ROOT, 'unit2-build', 'proof', 'gen-vs-fix1.json')
OUT = os.path.join(ROOT, 'unit2-build', 'proof', 'gate-u2-gen.json')
LOOK_TOL = 1e-5          # dump channels are float32; measured worst live diff 2.5e-8
# Blender bpy.types.Object.type vocabulary (Blender 4.3 RNA enum).
TYPE_VOCAB = {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT', 'ARMATURE', 'LATTICE',
              'EMPTY', 'GPENCIL', 'CAMERA', 'LIGHT', 'LIGHT_PROBE', 'SPEAKER',
              'VOLUME', 'CURVES', 'POINTCLOUD'}
# GEN-only dump keys (not in FIX1): the camera rig + dictionary controls + set
# rest empties the builder adds. Exact set, both ways; type pinned per key.
GEN_ONLY_TYPES = {'Camera rig | aim': 'EMPTY', 'Camera rig | aim rail': 'CURVE',
                  'Camera rig | camera rail': 'CURVE', 'Camera rig | controller': 'EMPTY',
                  'Camera | Wide → Tray#2': 'CAMERA', 'DICT | controls': 'EMPTY',
                  'Set rest | Back bench sign': 'EMPTY', 'Set rest | Ceramic tray': 'EMPTY'}
# Presence coverage: dump keys the hide spec does not name and that are not
# '#N' instances (instances are checked == base). Declared with the presence
# value every frame and why; the uncovered set must equal this exactly.
PRESENCE_DECLARED = {
    'Set rest | Back bench sign': (1, 'linked set rest empty, U2-SET-LINK'),
    'Set rest | Ceramic tray': (1, 'linked set rest empty, U2-SET-LINK'),
    'DICT | controls': (1, 'dictionary rig control empty, renders nothing'),
    'Camera rig | controller': (1, 'camera rig empty, renders nothing'),
    'Camera rig | camera rail': (0, 'camera rail curve, never rendered'),
    'Camera rig | aim rail': (0, 'camera rail curve, never rendered'),
    'Camera rig | aim': (1, 'camera rig empty, renders nothing'),
    'B007 | On the back bench': (1, 'linked set member, U2-SET-LINK'),
    'Models | base': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | base.001': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | panel': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'B007 | LANGUAGE MODELS': (1, 'sign stays all unit (Hadi), U2-SET-LINK'),
    'Models | body': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | brass pin': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | brass pin.001': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | fine keyline': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK'),
    'Models | inset': (1, 'LANGUAGE MODELS sign member, U2-SET-LINK')}
# FIX1 reference blend identity (Picture-02-FIX1.blend, untouched reference).
FIX1_SHA256 = 'c4b010e9f017fc9079c18d8abdc0609f1ec9ce26eaf5ba61e5057a8ea78500ce'
# Compare contract pins (live 2026-12-25 rerun). A deliberate compare change
# updates the pin in the same job; a silent drift fails the gate by name.
# Identity, not count: the required (fix,check) set and the mapped counts
# are pinned exactly (REV-GATE-U2-GEN-2).
COMPARE_PIN = dict(required=42, compared=1161, object_frames=2195391, tol_px=0.05,
                   points_judged=1060434, points_excluded=1654614, worst_frame=37,
                   filter='FIX1 depth>0.1 and within frame+100px (fit_cam_rig.proof)',
                   intrinsics=['camera|lens', 'camera|sensor_width', 'camera|shift_x',
                               'camera|shift_y', 'camera|clip_start', 'camera|clip_end'],
                   mapped_counts={'NON-RENDERING': 14, 'PACING-P1': 11, 'U2-CAM-RIG': 1,
                                  'U2-DELETE-CLEAR': 424, 'U2-DELETE-LEFTOVER': 125,
                                  'U2-DISSOLVE': 88, 'U2-FLIGHT-APEX': 52,
                                  'U2-LABEL-SIZES': 44, 'U2-SET-LINK': 9},
                   mapped_rows={'NON-RENDERING': 14, 'PACING-P1': 11, 'U2-CAM-RIG': 1,
                                'U2-DELETE-CLEAR': 50, 'U2-DELETE-LEFTOVER': 50,
                                'U2-DISSOLVE': 50, 'U2-FLIGHT-APEX': 50,
                                'U2-LABEL-SIZES': 44, 'U2-SET-LINK': 9})
REQUIRED_PAIRS = frozenset({
    ('FA-J22', 'gold arrow subtree rendered f1697 (7 objects), absent f1712 (0)'),
    ('PACING-P1', 'B009 | Traced baseline (unshifted root) first present GEN f1 = FIX1 f1 +0'),
    ('PACING-P1', 'Line | Datum (shifted) first present GEN f17 = FIX1 f41 -24'),
    ('PACING-P1', 'Line | Datum.001 (shifted) first present GEN f38 = FIX1 f62 -24'),
    ('PACING-P1', 'Registration | 2 (shifted) first present GEN f24 = FIX1 f48 -24'),
    ('PACING-P1', 'Registration | 4 (shifted) first present GEN f28 = FIX1 f52 -24'),
    ('PACING-P1', 'Registration | 8 (shifted) first present GEN f35 = FIX1 f59 -24'),
    ('U2-DELETE-CLEAR', 'no Clear plate keys or duplicate instances of deleted bases in GEN (0 present)'),
    ('U2-DISSOLVE', 'control sz_fade opacity == measured_alpha f1453-1468 (max err 4.48e-07)'),
    ('U2-FLIGHT-APEX', 'B013 | Card canoe differs in flight f806-822 (max 0.23 u) and lands on FIX1 pose f822 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'B013 | Card galleon differs in flight f721-737 (max 0.387 u) and lands on FIX1 pose f737 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'B013 | Card yacht differs in flight f751-767 (max 0.23 u) and lands on FIX1 pose f767 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'ID | galleon plaque differs in flight f110-126 (max 0.23 u) and lands on FIX1 pose f126 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'ID | print galleon differs in flight f110-126 (max 0.23 u) and lands on FIX1 pose f126 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'Rank | canoe differs in flight f1517-1533 (max 0.23 u) and lands on FIX1 pose f1533 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'Rank | galleon differs in flight f1561-1577 (max 0.387 u) and lands on FIX1 pose f1577 (err 0 u)'),
    ('U2-FLIGHT-APEX', 'Rank | yacht differs in flight f1539-1555 (max 0.23 u) and lands on FIX1 pose f1555 (err 0 u)'),
    ('U2-LABEL-SIZES', 'Ink | SIZE in GEN with declared factor 0.643176 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | canoe in GEN with declared factor 0.797294 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | canoe.001 in GEN with declared factor 0.764449 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | canoe.002 in GEN with declared factor 0.773729 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | galleon in GEN with declared factor 0.780090 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | galleon.001 in GEN with declared factor 0.795464 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | galleon.002 in GEN with declared factor 0.796899 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | larger in GEN with declared factor 0.639843 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | smaller in GEN with declared factor 0.639843 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | yacht in GEN with declared factor 0.770939 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | yacht.001 in GEN with declared factor 0.763418 (matrix checked above)'),
    ('U2-LABEL-SIZES', 'Ink | yacht.002 in GEN with declared factor 0.773404 (matrix checked above)'),
    ('U2-SET-LINK', 'B007 | LANGUAGE MODELS restored in GEN at declared basis norms [0.767533004283905, 1.041096810273379, 0.7675329920253503] origin [-0.0075610000640153885, 4.105682849884033, 1.0870260000228882], constant, FIX1 absent'),
    ('U2-SET-LINK', 'B007 | LANGUAGE MODELS#2 restored in GEN at declared basis norms [0.767533004283905, 1.041096810273379, 0.7675329920253503] origin [-0.0075610000640153885, 4.105682849884033, 1.0870260000228882], constant, FIX1 absent'),
    ('U2-SET-LINK', 'B007 | On the back bench restored in GEN at declared basis norms [1.0, 1.0, 1.0] origin [0.0, 4.21999979019165, 0.5519999861717224], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | base restored in GEN at declared basis norms [1.0, 1.0, 1.0] origin [-1.909999966621399, 4.21999979019165, 0.6039999723434448], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | base.001 restored in GEN at declared basis norms [1.0, 1.0, 1.0] origin [1.909999966621399, 4.21999979019165, 0.6039999723434448], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | body restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [0.0, 4.21999979019165, 1.0139999389648438], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | brass pin restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [-2.2119998931884766, 4.118513107299805, 1.0509381294250488], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | brass pin.001 restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [2.2119998931884766, 4.118513107299805, 1.0509381294250488], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | fine keyline restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [0.0, 4.170196056365967, 1.032127022743225], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | inset restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [0.0, 4.14952278137207, 1.0396513938903809], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Models | panel restored in GEN at declared basis norms [1.0, 0.9999999995881268, 0.9999999995881268] origin [0.0, 4.21999979019165, 1.0139999389648438], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Set rest | Back bench sign restored in GEN at declared basis norms [1.0, 1.0, 1.0] origin [0.0, 4.21999979019165, 0.5519999861717224], constant, FIX1 absent'),
    ('U2-SET-LINK', 'Set rest | Ceramic tray restored in GEN at declared basis norms [1.0, 1.0, 1.0] origin [0.10000000149011612, -0.5799999833106995, 0.0010000000474974513], constant, FIX1 absent')})
DUMP_FILES = ['gen.json', 'gen.mw.f32', 'gen.col.f32', 'gen.pres.u8', 'gen.ch.f32',
              'fix1.json', 'fix1.mw.f32', 'fix1.col.f32', 'fix1.pres.u8', 'fix1.ch.f32']


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load():
    meta = json.load(open(os.path.join(DUMP, 'gen.json')))
    fix1 = json.load(open(os.path.join(DUMP, 'fix1.json')))
    F, N, C = meta['n_frames'], len(meta['keys']), len(meta['channels'])
    d = dict(meta=meta, fix1=fix1, F=F, N=N, C=C,
             ki={k: i for i, k in enumerate(meta['keys'])},
             ci={c: i for i, c in enumerate(meta['channels'])},
             mw=np.memmap(os.path.join(DUMP, 'gen.mw.f32'), dtype='<f4', mode='r', shape=(F, N, 12)),
             col=np.memmap(os.path.join(DUMP, 'gen.col.f32'), dtype='<f4', mode='r', shape=(F, N, 4)),
             pres=np.array(np.memmap(os.path.join(DUMP, 'gen.pres.u8'), dtype=np.uint8, mode='r', shape=(F, N))),
             ch=np.array(np.memmap(os.path.join(DUMP, 'gen.ch.f32'), dtype='<f4', mode='r', shape=(F, C)),
                         dtype=np.float64),
             spec={n: json.load(open(os.path.join(SPEC, n + '.json')))
                   for n in ('render', 'camera', 'layout', 'anim', 'assets', 'sets', 'look', 'fades',
                             'u2-hide-render', 'intended-differences')},
             blend_sha=_sha(BLEND))
    return d


# Dump meta field set exactly as gen_proof_dump.py emits it (both sides);
# an invented/missing field is drift, named (catalogue set_equality probe).
META_FIELDS = frozenset({'camera_key', 'camera_key_exact', 'channels', 'eval_mode',
                         'frames', 'job', 'keys', 'label', 'late_keys', 'libraries',
                         'look_mode', 'method', 'n_frames', 'not_evaluated', 'res',
                         'seconds', 'sha256_after', 'sha256_before', 'shapes',
                         'source', 'types', 'unreadable'})


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _integral(x):
    return _is_int(x) or (isinstance(x, float) and math.isfinite(x) and x == int(x))


def _side_provenance(d, side, m):
    """Provenance for one dump side ('gen'/'fix1'): every field the gate or
    the compare relies on, present and well-formed, malformed containers
    named never crashed on. Returns (problems, keys, types)."""
    r, p = d['spec']['render'], []
    if not isinstance(m, dict):
        return ['%s provenance %r is not a dict' % (side, type(m).__name__)], [], {}
    if set(m) != META_FIELDS:
        p.append('%s provenance fields != exact dump meta set (missing %r, extra %r)'
                 % (side, sorted(META_FIELDS - set(m)), sorted(set(m) - META_FIELDS)))
    if m.get('eval_mode') != 'depsgraph':
        p.append('%s eval_mode %r != depsgraph (stored keys prove nothing)'
                 % (side, m.get('eval_mode')))
    for k in ('late_keys', 'unreadable'):
        if k in m and (not isinstance(m[k], dict) or m[k]):
            p.append('%s %s must be present-and-empty dict, got %r'
                     % (side, k, str(m[k])[:200]))
    frames, n_frames = m.get('frames'), m.get('n_frames')
    if (not isinstance(frames, list) or len(frames) != 2
            or not all(_is_int(x) for x in frames)
            or frames != [r['frame_start'], r['frame_end']]
            or not _is_int(n_frames) or n_frames != d['F']):
        p.append('%s frames %r n_frames %r != render spec %s-%s (%d frames)'
                 % (side, frames, n_frames, r['frame_start'], r['frame_end'], d['F']))
    res = m.get('res')
    if (not isinstance(res, list) or len(res) != 2
            or any(not _integral(x) or x <= 0 for x in res)
            or [float(x) for x in res] != [float(x) for x in r['resolution']]):
        p.append('%s res %r != integral render spec %r' % (side, res, r['resolution']))
    keys = m.get('keys')
    if (not isinstance(keys, list) or not keys
            or any(not isinstance(k, str) or not k for k in keys)
            or len(set(keys)) != len(keys)):
        p.append('%s keys %r != non-empty list of unique strings'
                 % (side, str(keys)[:200]))
        keys = [k for k in keys if isinstance(k, str)] if isinstance(keys, list) else []
    channels = m.get('channels')
    if (not isinstance(channels, list) or not channels
            or any(not isinstance(c, str) or not c for c in channels)
            or len(set(channels)) != len(channels)):
        p.append('%s channels %r != non-empty list of unique strings'
                 % (side, str(channels)[:200]))
        channels = [c for c in channels if isinstance(c, str)] \
            if isinstance(channels, list) else []
    types = m.get('types')
    if not isinstance(types, dict):
        p.append('%s types %r is not a dict covering keys exactly'
                 % (side, type(types).__name__))
        types = {}
    elif set(types) != set(keys):
        p.append('%s types do not cover keys exactly (extra %r, missing %r)'
                 % (side, sorted(set(types) - set(keys))[:5],
                    sorted(set(keys) - set(types))[:5]))
    bad_vocab = sorted((k, v) for k, v in types.items()
                       if not isinstance(v, str) or v not in TYPE_VOCAB)[:5]
    if bad_vocab:
        p.append('%s type values outside Blender vocabulary: %r' % (side, bad_vocab))
    want_shapes = {'mw.f32': [d['F'], len(keys), 12], 'col.f32': [d['F'], len(keys), 4],
                   'pres.u8': [d['F'], len(keys)], 'ch.f32': [d['F'], len(channels)]}
    shapes = m.get('shapes')
    if not isinstance(shapes, dict) or set(shapes) != set(want_shapes):
        p.append('%s shapes %r != exact set %r'
                 % (side, sorted(shapes) if isinstance(shapes, dict) else shapes,
                    sorted(want_shapes)))
    else:
        for fn, want in want_shapes.items():
            got = shapes[fn]
            if (not isinstance(got, list) or len(got) != len(want)
                    or any(not _integral(x) or x <= 0 for x in got)
                    or [int(x) for x in got] != want):
                p.append('%s shapes[%r] %r != expected integral dims %r'
                         % (side, fn, got, want))
            path = os.path.join(DUMP, side + '.' + fn)
            nbytes = int(np.prod(want)) * (1 if fn.endswith('.u8') else 4)
            if not os.path.exists(path) or os.path.getsize(path) != nbytes:
                p.append('%s %s size != shape %r' % (side, fn, want))
    sha_b, sha_a = m.get('sha256_before'), m.get('sha256_after')
    hex64 = lambda s: isinstance(s, str) and re.fullmatch(r'[0-9a-f]{64}', s) is not None
    if not hex64(sha_b) or sha_b != sha_a:
        p.append('%s sha256_before/after %r/%r != one 64-hex digest (dump read a '
                 'changing file?)' % (side, str(sha_b)[:16], str(sha_a)[:16]))
    cam_key = m.get('camera_key_exact')
    if not isinstance(cam_key, str) or types.get(cam_key) != 'CAMERA':
        p.append('%s camera_key_exact %r not a CAMERA key in dump' % (side, cam_key))
    # not_evaluated identity: GEN none; FIX1 exactly the declared Clear
    # plate keys (U2-DELETE-CLEAR), nothing else silently unevaluated.
    ne = m.get('not_evaluated')
    if side == 'gen':
        if ne != []:
            p.append('gen not_evaluated must be present-and-empty list, got %r'
                     % str(ne)[:200])
    else:
        clear = {k for k in keys if k.startswith('Clear plate | ')}
        declared = None
        for diff in d['spec'].get('intended-differences', {}).get('differences', []):
            if isinstance(diff, dict) and diff.get('id') == 'U2-DELETE-CLEAR':
                declared = diff.get('objects')
        if not _is_int(declared):
            p.append('intended-differences U2-DELETE-CLEAR objects %r missing/not int '
                     '(declared evidence required by name)' % declared)
        if (not isinstance(ne, list)
                or any(not isinstance(k, str) for k in ne)
                or len(set(ne)) != len(ne) or set(ne) != clear
                or (_is_int(declared) and len(ne) != declared)):
            p.append('fix1 not_evaluated (%s) != exactly the %s declared Clear plate '
                     'keys in the dump (extra %r, missing %r)'
                     % (len(ne) if isinstance(ne, list) else repr(ne)[:80], declared,
                        sorted(set(ne) - clear)[:5] if isinstance(ne, list) else None,
                        sorted(clear - set(ne))[:5] if isinstance(ne, list) else None))
    return p, keys, types


def check_provenance(d):
    m, p = d['meta'], []
    gp, gkeys, types = _side_provenance(d, 'gen', m)
    fp, fkeys, fix1_types = _side_provenance(d, 'fix1', d['fix1'])
    p += gp + fp
    if m.get('sha256_before') != d['blend_sha'] or m.get('sha256_after') != d['blend_sha']:
        p.append('gen dump SHA-256 %s/%s != GEN blend on disk %s'
                 % (str(m.get('sha256_before'))[:12], str(m.get('sha256_after'))[:12],
                    d['blend_sha'][:12]))
    if d['fix1'].get('sha256_before') != FIX1_SHA256 \
            or d['fix1'].get('sha256_after') != FIX1_SHA256:
        p.append('fix1 dump SHA-256 %s/%s != pinned FIX1 reference %s'
                 % (str(d['fix1'].get('sha256_before'))[:12],
                    str(d['fix1'].get('sha256_after'))[:12], FIX1_SHA256[:12]))
    if len(gkeys) != d['N'] or len(m.get('channels') or []) != d['C']:
        p.append('gen keys/channels count != loaded dump arrays (%d/%d)'
                 % (d['N'], d['C']))
    disagree = sorted(k for k in types if k in fix1_types and types[k] != fix1_types[k])[:5]
    if disagree:
        p.append('type disagrees with FIX1 (GEN vs FIX1): %r'
                 % [(k, types[k], fix1_types[k]) for k in disagree])
    gen_only = {k: types.get(k) for k in gkeys if k not in fix1_types}
    if gen_only != GEN_ONLY_TYPES:
        p.append('GEN-only keys/types %r != declared %r'
                 % (sorted(gen_only.items()), sorted(GEN_ONLY_TYPES.items())))
    if not np.isfinite(d['ch']).all():
        p.append('non-finite channel values: %d' % int((~np.isfinite(d['ch'])).sum()))
    for name, arr in (('mw', d['mw']), ('col', d['col'])):
        bad = 0
        for a in range(0, d['F'], 256):
            bad += int((~np.isfinite(np.asarray(arr[a:a + 256]))).sum())
        if bad:
            p.append('non-finite %s values: %d' % (name, bad))
    vals = set(np.unique(d['pres']).tolist())
    if not vals <= {0, 1}:
        p.append('presence values %r not binary (255 = absent key)' % sorted(vals))
    return p, ('gen+fix1 provenance: frames %s, gen %d keys/%d channels sha %s, '
               'fix1 %d keys sha %s' % (m.get('frames'), d['N'], d['C'],
                                        d['blend_sha'][:12], len(fkeys), FIX1_SHA256[:12]))


def hide_covered(d):
    hide = d['spec']['u2-hide-render']
    return set(hide['objects']) | set(hide.get('always_visible', [])) \
        | set(hide.get('always_hidden', []))


def check_presence(d):
    hide, fades, p = d['spec']['u2-hide-render'], d['spec']['fades'], []
    if not hide.get('objects'):
        return ['hide spec has no objects (empty evidence)'], ''
    # declared fade-enter presence: members shown from the fade's first frame (alpha 0 there;
    # hide runs start the next frame -- spec/fades.json 'what')
    fade_from = {}
    for g in fades.get('groups', []):
        if g.get('kind') == 'enter':
            for n in g['members']:
                fade_from[n] = min(fade_from.get(n, g['first']), g['first'])
    checked = bad = 0
    for name, info in hide['objects'].items():
        if name not in d['ki']:
            p.append('hide object %r not in dump' % name); continue
        exp = np.zeros(d['F'], dtype=np.uint8)
        for a, b in info['runs']:
            exp[a - 1:b] = 1
        if name in fade_from:
            exp[fade_from[name] - 1:] = 1
        got = d['pres'][:, d['ki'][name]]
        diff = np.nonzero(got != exp)[0]
        checked += d['F']; bad += len(diff)
        if len(diff):
            p.append('%r presence differs on %d frames, first f%d (got %d want %d)'
                     % (name, len(diff), diff[0] + 1, got[diff[0]], exp[diff[0]]))
    for label, want in (('always_visible', 1), ('always_hidden', 0)):
        for name in hide.get(label, []):
            if name not in d['ki']:
                p.append('%s object %r not in dump' % (label, name)); continue
            got = d['pres'][:, d['ki'][name]]
            diff = np.nonzero(got != want)[0]
            checked += d['F']; bad += len(diff)
            if len(diff):
                p.append('%r (%s) presence %d on %d frames, first f%d'
                         % (name, label, 1 - want, len(diff), diff[0] + 1))
    # coverage both ways: every dump key checked above, an instance == base,
    # or declared in PRESENCE_DECLARED; nothing silently uncovered, no stale
    # declaration for a key the hide spec now covers.
    covered = set(hide['objects']) | set(hide.get('always_visible', [])) \
        | set(hide.get('always_hidden', []))
    uncovered = [k for k in d['meta']['keys'] if k not in covered]
    instances = [k for k in uncovered if re.search(r'#[0-9]+$', k)]
    declared = [k for k in uncovered if k not in instances]
    if set(declared) != set(PRESENCE_DECLARED):
        p.append('presence uncovered-undeclared %r / declared-but-covered-or-absent %r'
                 % (sorted(set(declared) - set(PRESENCE_DECLARED)),
                    sorted(set(PRESENCE_DECLARED) - set(declared))))
    for name in instances:
        base = re.sub(r'#[0-9]+$', '', name)
        if base not in d['ki']:
            p.append('instance %r has no base key %r in dump' % (name, base)); continue
        diff = np.nonzero(d['pres'][:, d['ki'][name]] != d['pres'][:, d['ki'][base]])[0]
        checked += d['F']; bad += len(diff)
        if len(diff):
            p.append('instance %r presence != base %r on %d frames, first f%d'
                     % (name, base, len(diff), diff[0] + 1))
    for name in declared:
        if name not in PRESENCE_DECLARED:
            continue
        want, _why = PRESENCE_DECLARED[name]
        diff = np.nonzero(d['pres'][:, d['ki'][name]] != want)[0]
        checked += d['F']; bad += len(diff)
        if len(diff):
            p.append('declared %r presence != %d on %d frames, first f%d'
                     % (name, want, len(diff), diff[0] + 1))
    return p, ('%d object-frames checked, %d bad; coverage %d hide-spec + %d instances '
               '== base + %d declared = %d/%d keys'
               % (checked, bad, len(covered & set(d['meta']['keys'])), len(instances),
                  len(declared), len(covered & set(d['meta']['keys'])) + len(uncovered), d['N']))


def check_composition(d):
    lay, anim, p = d['spec']['layout'], d['spec']['anim'], []
    names = X.composition_names(lay)
    if not names:
        return ['no composition names (empty evidence)'], ''
    frames = X.proof_frames(d['spec']['render'], anim)
    worst, wf, missing = 0.0, None, []
    for f in frames:
        W = X.composition_targets(lay, anim, f, names)
        for n in names:
            if n not in d['ki']:
                missing.append(n); continue
            got = np.eye(4); got[:3] = np.asarray(d['mw'][f - 1, d['ki'][n]], dtype=np.float64).reshape(3, 4)
            e = float(np.abs(got - W[n]).max())
            if e > worst:
                worst, wf = e, (f, n)
            if e > X.COMP_TOL:
                p.append('f%d %r matrix err %.3g > COMP_TOL %.3g' % (f, n, e, X.COMP_TOL))
    if missing:
        p.append('composition objects missing from dump: %r' % sorted(set(missing))[:10])
    return p[:10], '%d objects x proof frames %r, worst err %.3g at %r' % (len(names), frames, worst, wf)


def check_camera(d):
    cam, p = d['spec']['camera'], []
    key = d['meta'].get('camera_key_exact')
    if key not in d['ki']:
        return ['camera key %r not in dump' % key], ''
    worst_pos = worst_rot = 0.0
    for f in range(1, d['F'] + 1):
        A = np.eye(4); A[:3] = np.asarray(d['mw'][f - 1, d['ki'][key]], dtype=np.float64).reshape(3, 4)
        B = X.camera_expected(cam, d['spec']['layout'], d['spec']['anim'], f)
        try:
            pos, rot = X.assert_camera_matrix(A, B, f)
        except AssertionError as e:
            p.append(str(e)); break
        worst_pos, worst_rot = max(worst_pos, pos), max(worst_rot, rot)
    data = cam['data']
    for chan, want in (('camera|lens', data['lens']), ('camera|sensor_width', data['sensor']),
                       ('camera|shift_x', data['shift'][0]), ('camera|shift_y', data['shift'][1]),
                       ('camera|clip_start', data['clip'][0]), ('camera|clip_end', data['clip'][1])):
        if chan not in d['ci']:
            p.append('intrinsics channel %r missing' % chan); continue
        col = d['ch'][:, d['ci'][chan]]
        if not np.allclose(col, want, rtol=0, atol=1e-6):
            p.append('%s range %.6g..%.6g != spec %.6g' % (chan, col.min(), col.max(), want))
    return p, 'every frame pos err %.3g (<%.3g) rot err %.3g rad (<%.3g), intrinsics = spec' % (
        worst_pos, X.CAM_POS_TOL, worst_rot, X.CAM_ROT_TOL)


def check_look(d):
    params, p = d['spec']['look'].get('params', []), []
    if not params:
        return ['look spec has no params (empty evidence)'], ''
    worst, wf = 0.0, None
    for par in params:
        if par['prop'] not in d['ci']:
            p.append('look channel %r missing from dump' % par['prop']); continue
        col = d['ch'][:, d['ci'][par['prop']]]
        exp = np.array([E.ch_value(par, f) for f in range(1, d['F'] + 1)])
        e = np.abs(col - exp); i = int(e.argmax())
        if e[i] > worst:
            worst, wf = float(e[i]), (par['prop'], i + 1)
        if e[i] > LOOK_TOL:
            p.append('%r err %.3g at f%d > tol %.3g' % (par['prop'], e[i], i + 1, LOOK_TOL))
    return p, '%d params x %d frames, worst err %.3g at %r' % (len(params), d['F'], worst, wf)


def check_fades(d):
    fs, p = d['spec']['fades'], []
    groups = fs.get('groups', [])
    if not groups:
        return ['fades spec has no groups (empty evidence)'], ''
    worst = 0.0
    for g in groups:
        names = [g['control']] + list(g['members'])
        chans = {DO.channel_name(n): n for n in names}
        have = {c for c in d['meta']['channels'] if 'sz_fade' in c}
        if have != set(chans):
            p.append('sz_fade channels %r != control+members %r'
                     % (sorted(have - set(chans)), sorted(set(chans) - have)))
        events = [(g['first'], g['last'], g['kind'], FD.curve_handle(g))]
        exp = np.array([FD.fade_value(events, f) for f in range(1, d['F'] + 1)])
        values = {}
        for chan, n in chans.items():
            if chan not in d['ci']:
                continue
            col = d['ch'][:, d['ci'][chan]]
            e = np.abs(col - exp); i = int(e.argmax())
            worst = max(worst, float(e[i]))
            if e[i] > FD.EVAL_TOL:
                p.append('%r sz_fade err %.3g at f%d (got %.6g want %.6g)'
                         % (n, e[i], i + 1, col[i], exp[i]))
            values[n] = {f: float(col[f - 1]) for f in FD.sample_frames([g], 1, d['F'])}
        gg = dict(g, path=FD.group_path(g), member_names=list(g['members']))
        p += FD.eval_problems([gg], values, 1, d['F'])
        # declared fade evidence is REQUIRED by name, never silently skipped:
        # measured_alpha must exist, span exactly this group, and carry one
        # finite alpha in [0,1] per frame.
        ma = fs.get('measured_alpha')
        if not isinstance(ma, dict):
            p.append('measured_alpha missing for declared fade group f%d-%d '
                     '(declared evidence required by name)' % (g['first'], g['last']))
            continue
        alpha = ma.get('alpha')
        if ma.get('frames') != [g['first'], g['last']]:
            p.append('measured_alpha frames %r != fade group [%d, %d]'
                     % (ma.get('frames'), g['first'], g['last']))
        elif (not isinstance(alpha, list) or len(alpha) != g['last'] - g['first'] + 1
              or any(isinstance(a, bool) or not isinstance(a, (int, float))
                     or not math.isfinite(a) or not 0.0 <= a <= 1.0 for a in alpha)):
            p.append('measured_alpha alpha %r != %d finite values in [0,1]'
                     % (str(alpha)[:120], g['last'] - g['first'] + 1))
        elif g['control'] not in values:
            p.append('fade control %r has no sz_fade channel to judge opacity' % g['control'])
        else:
            col = d['ch'][:, d['ci'][DO.channel_name(g['control'])]]
            op = np.array([DO.fade_opacity(v, g['control'], f)
                           for f, v in zip(range(g['first'], g['last'] + 1),
                                           col[g['first'] - 1:g['last']])])
            e = float(np.abs(op - np.array(alpha, dtype=np.float64)).max())
            if e > 1e-3:
                p.append('opacity vs measured FIX1 alpha err %.3g on f%d-%d' % (e, g['first'], g['last']))
    return p, '%d group(s), control+members every frame, worst sz_fade err %.3g (tol %.3g)' % (
        len(groups), worst, FD.EVAL_TOL)


def run_compare(dumpdir):
    """Rerun compare_gen_fix1.compare on dumpdir, in-process. The module is
    imported under its file lock so a sibling edit cannot be read half-written;
    the loaded module then judges the dump bytes the gate hashes."""
    path = os.path.join(ROOT, 'unit2-build', 'compare_gen_fix1.py')
    with open(path + '.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            spec = importlib.util.spec_from_file_location('compare_gen_fix1_gate', path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    return mod.compare(dumpdir, 'gen', 'fix1')


def compare_contract_problems(c, d):
    """Pin the compare result contract by IDENTITY: a truncated, duplicated
    or drifted result fails by name even when its verdict says PASS."""
    p = []
    if not isinstance(c, dict):
        return ['compare result %r is not a dict' % type(c).__name__]
    if set(c) != {'job', 'verdict', 'frames', 'stats', 'camera', 'mapped',
                  'required', 'unmapped', 'fails', 'n_fails'}:
        p.append('compare result keys %r != exact pinned set' % sorted(c))
    if c.get('job') != 'U2-COMPARE':
        p.append('compare job %r != U2-COMPARE' % c.get('job'))
    if c.get('verdict') != 'PASS':
        p.append('compare verdict %r != PASS' % c.get('verdict'))
    if not _is_int(c.get('n_fails')) or c['n_fails'] != 0:
        p.append('compare n_fails %r != exact int 0 (bool/float refused)'
                 % c.get('n_fails'))
    for k in ('fails', 'unmapped'):
        if not isinstance(c.get(k), list) or c[k]:
            p.append('compare %s %r != present-and-empty list'
                     % (k, str(c.get(k))[:200]))
    frames = c.get('frames')
    if (not isinstance(frames, list) or len(frames) != 2
            or not all(_is_int(x) for x in frames) or frames != [1, d['F']]):
        p.append('compare frames %r != [1, %d] exact ints' % (frames, d['F']))
    req = c.get('required')
    if not isinstance(req, list) or len(req) != COMPARE_PIN['required']:
        p.append('compare required count %r != pinned %d (truncated proof?)'
                 % (len(req) if isinstance(req, list) else req, COMPARE_PIN['required']))
        req = req if isinstance(req, list) else []
    pairs, bad_rows = [], []
    for r in req:
        if (not isinstance(r, dict) or set(r) != {'fix', 'ok', 'check'}
                or r.get('ok') is not True
                or not isinstance(r.get('fix'), str) or not r['fix']
                or not isinstance(r.get('check'), str) or not r['check']):
            bad_rows.append(r)
        else:
            pairs.append((r['fix'], r['check']))
    if bad_rows:
        p.append('compare required rows not all exact {fix,ok,check}/ok/named: %r'
                 % bad_rows[:5])
    if set(pairs) != REQUIRED_PAIRS or len(pairs) != len(set(pairs)):
        p.append('compare required (fix,check) identity != pinned set '
                 '(missing %r, extra/duplicated %r)'
                 % (sorted(REQUIRED_PAIRS - set(pairs))[:5],
                    sorted(set(pairs) - REQUIRED_PAIRS)[:5]
                    or [x for x in pairs if pairs.count(x) > 1][:5]))
    mapped = c.get('mapped')
    if not isinstance(mapped, dict) or set(mapped) != set(COMPARE_PIN['mapped_counts']):
        p.append('compare mapped categories %r != pinned %r (deleted/extra category?)'
                 % (sorted(mapped) if isinstance(mapped, dict) else mapped,
                    sorted(COMPARE_PIN['mapped_counts'])))
        mapped = mapped if isinstance(mapped, dict) else {}
    for cat, want in COMPARE_PIN['mapped_counts'].items():
        entry = mapped.get(cat)
        if not isinstance(entry, dict) or set(entry) != {'count', 'rows'}:
            p.append('compare mapped[%r] %r != exact {count,rows}'
                     % (cat, str(entry)[:120])); continue
        if not _is_int(entry['count']) or entry['count'] != want:
            p.append('compare mapped[%r] count %r != pinned %d'
                     % (cat, entry['count'], want))
        rows = entry['rows']
        if not isinstance(rows, list) or len(rows) != COMPARE_PIN['mapped_rows'][cat]:
            p.append('compare mapped[%r] rows %r != pinned %d rows'
                     % (cat, len(rows) if isinstance(rows, list) else rows,
                        COMPARE_PIN['mapped_rows'][cat])); continue
        seen = set()
        for row in rows:
            fr = row.get('frames') if isinstance(row, dict) else None
            if (not isinstance(row, dict) or set(row) != {'key', 'frames', 'detail'}
                    or not isinstance(row.get('key'), str) or not row['key']
                    or not isinstance(row.get('detail'), str)
                    or not isinstance(fr, list) or len(fr) != 2
                    or not all(_is_int(x) for x in fr)
                    or not 1 <= fr[0] <= fr[1] <= d['F']
                    or (row['key'], tuple(fr), row['detail']) in seen):
                p.append('compare mapped[%r] row malformed/duplicated: %r'
                         % (cat, str(row)[:160])); break
            seen.add((row['key'], tuple(fr), row['detail']))
    stats = c.get('stats') if isinstance(c.get('stats'), dict) else {}
    if set(stats) != {'keys_gen', 'keys_ref', 'compared', 'object_frames'}:
        p.append('compare stats keys %r != exact pinned set' % sorted(stats))
    for k, want in (('keys_gen', d['N']), ('keys_ref', len(d['fix1']['keys'])),
                    ('compared', COMPARE_PIN['compared']),
                    ('object_frames', COMPARE_PIN['object_frames'])):
        if not _is_int(stats.get(k)) or stats[k] != want:
            p.append('compare stats %s %r != pinned/derived exact int %r'
                     % (k, stats.get(k), want))
    cam = c.get('camera') if isinstance(c.get('camera'), dict) else {}
    if set(cam) != {'tol_px', 'worst_px', 'worst_frame', 'filter',
                    'intrinsics', 'points_judged', 'points_excluded'}:
        p.append('compare camera keys %r != exact pinned set' % sorted(cam))
    if isinstance(cam.get('tol_px'), bool) or cam.get('tol_px') != COMPARE_PIN['tol_px']:
        p.append('compare camera tol_px %r != pinned %r'
                 % (cam.get('tol_px'), COMPARE_PIN['tol_px']))
    worst = cam.get('worst_px')
    if (isinstance(worst, bool) or not isinstance(worst, (int, float))
            or not math.isfinite(worst) or not 0.0 <= worst <= COMPARE_PIN['tol_px']):
        p.append('compare camera worst_px %r not finite within tol %.3g'
                 % (worst, COMPARE_PIN['tol_px']))
    for k in ('points_judged', 'points_excluded', 'worst_frame'):
        if not _is_int(cam.get(k)) or cam[k] != COMPARE_PIN[k]:
            p.append('compare camera %s %r != pinned exact int %d (vacuous/drifted '
                     'camera check)' % (k, cam.get(k), COMPARE_PIN[k]))
    if cam.get('intrinsics') != COMPARE_PIN['intrinsics']:
        p.append('compare camera intrinsics %r != pinned %r'
                 % (cam.get('intrinsics'), COMPARE_PIN['intrinsics']))
    if cam.get('filter') != COMPARE_PIN['filter']:
        p.append('compare camera filter %r != pinned %r'
                 % (cam.get('filter'), COMPARE_PIN['filter']))
    return p


def check_compare(d, dumpdir=None, compare_fn=None, write=True):
    dumpdir = dumpdir or DUMP
    compare_fn = compare_fn or run_compare
    hashes = {fn: _sha(os.path.join(dumpdir, fn)) for fn in DUMP_FILES}
    c = compare_fn(dumpdir)
    # Rehash after the compare: the result must describe the same bytes the
    # gate hashed, with no window for a concurrent writer to swap them.
    after = {fn: _sha(os.path.join(dumpdir, fn)) for fn in DUMP_FILES}
    p = compare_contract_problems(c, d)
    changed = sorted(fn for fn in DUMP_FILES if hashes[fn] != after[fn])
    if changed:
        p.append('dump files changed during compare (rehash != pre-compare hash): %r'
                 % changed)
    if write:
        d['compare_rep'] = c
        d['dump_sha256'] = hashes
        rep = dict(c, gate_binding=dict(dump_sha256=hashes, blend_sha256=d['blend_sha'],
                                        bound_by='gate rerun in-process on the hashed '
                                                 'dump, rehashed after compare'))
        with open(COMPARE_OUT, 'w') as fh:
            json.dump(rep, fh, indent=1)
    stats = c.get('stats', {}) if isinstance(c, dict) else {}
    cam = c.get('camera', {}) if isinstance(c, dict) else {}
    return p, ('rerun on hashed dump (rehashed equal): PASS, %d object-frames, '
               '%d required ok, camera worst %.4f px (tol %.3g), proof %s'
               % (stats.get('object_frames', 0) if _is_int(stats.get('object_frames')) else 0,
                  len(c.get('required') or []) if isinstance(c, dict) else 0,
                  cam.get('worst_px', -1) if isinstance(cam.get('worst_px'), (int, float))
                  and not isinstance(cam.get('worst_px'), bool) else -1,
                  COMPARE_PIN['tol_px'], os.path.relpath(COMPARE_OUT, ROOT)))


CHECKS = [('G0 provenance/integrity', check_provenance),
          ('presence/hide_render', check_presence),
          ('composition (proof frames)', check_composition),
          ('camera', check_camera),
          ('look', check_look),
          ('fades', check_fades),
          ('compare (rerun on hashed dump, every frame vs FIX1)', check_compare)]


def run(d):
    rows = []
    for name, fn in CHECKS:
        probs, detail = fn(d)
        rows.append(dict(check=name, ok=not probs, detail=detail, problems=probs[:10]))
        print(('PASS ' if not probs else 'FAIL ') + name + ' -- ' + detail)
        for x in probs[:10]:
            print('     ' + str(x))
    return rows


def selftest(d):
    """Known-bads: each mutation must FAIL its check by name; restored after."""
    import copy
    probes = []

    def probe(name, fn, mutate, restore):
        mutate()
        try:
            probs, _ = fn(d)
        finally:
            restore()
        probes.append((name, bool(probs), probs[:1]))
        print(('OK   ' if probs else 'BAD  ') + name + (' -> ' + str(probs[0]) if probs else ' PASSED (hole)'))

    m = d['meta']
    probe('KB provenance eval_mode=fcurve', check_provenance,
          lambda: m.__setitem__('eval_mode', 'fcurve'), lambda: m.__setitem__('eval_mode', 'depsgraph'))
    probe('KB provenance not_evaluated nonempty', check_provenance,
          lambda: m.__setitem__('not_evaluated', ['X']), lambda: m.__setitem__('not_evaluated', []))
    sha = d['blend_sha']
    probe('KB provenance blend sha mismatch', check_provenance,
          lambda: d.__setitem__('blend_sha', '0' * 64), lambda: d.__setitem__('blend_sha', sha))
    name0 = next(iter(d['spec']['u2-hide-render']['objects']))
    i0 = d['ki'][name0]; old = d['pres'][0, i0]
    probe('KB presence one frame flipped (%s f1)' % name0, check_presence,
          lambda: d['pres'].__setitem__((0, i0), 1 - old), lambda: d['pres'].__setitem__((0, i0), old))
    # composition/camera share mw (memmap read-only): swap in a writable copy of the two rows used
    mw0 = d['mw']
    comp_name = X.composition_names(d['spec']['layout'])[0]
    pf = X.proof_frames(d['spec']['render'], d['spec']['anim'])[0]
    rows = {pf - 1: np.array(mw0[pf - 1]), 0: np.array(mw0[0])}
    class MW:  # minimal stand-in: only rows the checks read
        def __getitem__(self, k):
            if isinstance(k, tuple):
                return rows[k[0]][k[1]] if k[0] in rows else mw0[k]
            return rows[k] if k in rows else mw0[k]
    d['mw'] = MW()
    ci_ = d['ki'][comp_name]; oldv = rows[pf - 1][ci_, 3]
    probe('KB composition matrix shifted (%s f%d)' % (comp_name, pf), check_composition,
          lambda: rows[pf - 1].__setitem__((ci_, 3), oldv + 0.01),
          lambda: rows[pf - 1].__setitem__((ci_, 3), oldv))
    cam_i = d['ki'][d['meta']['camera_key_exact']]; oldc = rows[0][cam_i, 3]
    probe('KB camera matrix shifted (f1)', check_camera,
          lambda: rows[0].__setitem__((cam_i, 3), oldc + 0.01),
          lambda: rows[0].__setitem__((cam_i, 3), oldc))
    d['mw'] = mw0
    lens_i = d['ci']['camera|lens']; oldl = d['ch'][0, lens_i]
    probe('KB camera lens channel wrong', check_camera,
          lambda: d['ch'].__setitem__((0, lens_i), oldl + 1), lambda: d['ch'].__setitem__((0, lens_i), oldl))
    prop0 = d['spec']['look']['params'][0]['prop']; li = d['ci'][prop0]; oldk = d['ch'][0, li]
    probe('KB look value wrong (%s f1)' % prop0, check_look,
          lambda: d['ch'].__setitem__((0, li), oldk + 0.1), lambda: d['ch'].__setitem__((0, li), oldk))
    g = d['spec']['fades']['groups'][0]
    mem = g['members'][0]; fi = d['ci'][DO.channel_name(mem)]
    mid = (g['first'] + g['last']) // 2; oldf = d['ch'][mid - 1, fi]
    probe('KB fades sz_fade flat 0 mid-fade (%s f%d, the invalid-driver defect)' % (mem, mid), check_fades,
          lambda: d['ch'].__setitem__((mid - 1, fi), 0.0), lambda: d['ch'].__setitem__((mid - 1, fi), oldf))
    look0 = d['spec']['look']
    probe('KB look empty evidence', check_look,
          lambda: d['spec'].__setitem__('look', {'params': []}), lambda: d['spec'].__setitem__('look', look0))
    # --- REV-GATE-U2-GEN enumeration -------------------------------------
    def del_probe(name, fn, container, key):
        saved = container.pop(key)
        probe(name, fn, lambda: None, lambda: container.__setitem__(key, saved))
    for k in ('not_evaluated', 'late_keys', 'unreadable', 'shapes', 'eval_mode',
              'frames', 'res', 'types', 'sha256_before', 'camera_key_exact'):
        del_probe('KB provenance field %s deleted' % k, check_provenance, m, k)
    for k, badval in (('not_evaluated', ['X']), ('late_keys', {'a': 1}),
                      ('unreadable', {'a': 1}), ('not_evaluated', {}),
                      ('late_keys', []), ('res', [1280.5, 720]), ('res', [True, 720])):
        saved = m[k]
        probe('KB provenance %s = %r' % (k, badval), check_provenance,
              lambda k=k, v=badval: m.__setitem__(k, v),
              lambda k=k, v=saved: m.__setitem__(k, v))
    for fn in ('mw.f32', 'col.f32', 'pres.u8', 'ch.f32'):
        del_probe('KB shapes entry %s deleted' % fn, check_provenance, m['shapes'], fn)
    probe('KB shapes extra entry', check_provenance,
          lambda: m['shapes'].__setitem__('extra.f32', [1]),
          lambda: m['shapes'].pop('extra.f32'))
    saved = m['shapes']['mw.f32']
    probe('KB shapes mw.f32 wrong dims', check_provenance,
          lambda: m['shapes'].__setitem__('mw.f32', [d['F'], d['N'], 11]),
          lambda: m['shapes'].__setitem__('mw.f32', saved))
    mesh_key = next(k for k in m['keys'] if m['types'][k] == 'MESH' and k in d['fix1']['types'])
    probe('KB type MESH->EMPTY (%s, disagrees FIX1)' % mesh_key, check_provenance,
          lambda: m['types'].__setitem__(mesh_key, 'EMPTY'),
          lambda: m['types'].__setitem__(mesh_key, 'MESH'))
    probe('KB type outside vocabulary (%s=FOO)' % mesh_key, check_provenance,
          lambda: m['types'].__setitem__(mesh_key, 'FOO'),
          lambda: m['types'].__setitem__(mesh_key, 'MESH'))
    rig_key = 'Camera rig | aim'
    probe('KB GEN-only declared type wrong (%s)' % rig_key, check_provenance,
          lambda: m['types'].__setitem__(rig_key, 'MESH'),
          lambda: m['types'].__setitem__(rig_key, 'EMPTY'))
    # --- REV-GATE-U2-GEN-2: malformed containers + FIX1 provenance -------
    for badshape in (123, {'a': 1}, 'mw', [d['F'], d['N'], True],
                     [d['F'], d['N'], 12.5], [d['F'], d['N']]):
        saved = m['shapes']['mw.f32']
        probe('KB shapes mw.f32 malformed %r' % (badshape,), check_provenance,
              lambda v=badshape: m['shapes'].__setitem__('mw.f32', v),
              lambda v=saved: m['shapes'].__setitem__('mw.f32', v))
    probe('KB type value list (unhashable) (%s)' % mesh_key, check_provenance,
          lambda: m['types'].__setitem__(mesh_key, ['MESH']),
          lambda: m['types'].__setitem__(mesh_key, 'MESH'))
    saved_keys = m['keys']
    probe('KB gen keys not a list', check_provenance,
          lambda: m.__setitem__('keys', 123), lambda: m.__setitem__('keys', saved_keys))
    probe('KB gen keys duplicated entry', check_provenance,
          lambda: m.__setitem__('keys', saved_keys + [saved_keys[0]]),
          lambda: m.__setitem__('keys', saved_keys))
    fx = d['fix1']
    for k in ('eval_mode', 'not_evaluated', 'late_keys', 'unreadable', 'shapes',
              'frames', 'res', 'types', 'sha256_before', 'camera_key_exact'):
        del_probe('KB FIX1 provenance field %s deleted' % k, check_provenance, fx, k)
    for k, badval in (('eval_mode', 'fcurve'), ('not_evaluated', ['X']),
                      ('not_evaluated', []), ('late_keys', {'a': 1}),
                      ('unreadable', {'a': 1}), ('res', [640, 360]),
                      ('frames', [1, 100]), ('n_frames', 100),
                      ('sha256_before', '0' * 64), ('camera_key_exact', 'No such key')):
        saved = fx[k]
        probe('KB FIX1 provenance %s = %r' % (k, str(badval)[:40]), check_provenance,
              lambda k=k, v=badval: fx.__setitem__(k, v),
              lambda k=k, v=saved: fx.__setitem__(k, v))
    saved_ne = fx['not_evaluated']
    probe('KB FIX1 not_evaluated one Clear key dropped', check_provenance,
          lambda: fx.__setitem__('not_evaluated', saved_ne[1:]),
          lambda: fx.__setitem__('not_evaluated', saved_ne))
    probe('KB FIX1 not_evaluated duplicated Clear key', check_provenance,
          lambda: fx.__setitem__('not_evaluated', saved_ne + [saved_ne[0]]),
          lambda: fx.__setitem__('not_evaluated', saved_ne))
    for fn in ('mw.f32', 'col.f32', 'pres.u8', 'ch.f32'):
        del_probe('KB FIX1 shapes entry %s deleted' % fn, check_provenance,
                  fx['shapes'], fn)
    saved = fx['shapes']['mw.f32']
    probe('KB FIX1 shapes mw.f32 = 123 (non-container)', check_provenance,
          lambda: fx['shapes'].__setitem__('mw.f32', 123),
          lambda: fx['shapes'].__setitem__('mw.f32', saved))
    probe('KB FIX1 types extra fake key', check_provenance,
          lambda: fx['types'].__setitem__('No such key', 'FOO'),
          lambda: fx['types'].pop('No such key'))
    fx_mesh = next(k for k in fx['keys'] if fx['types'][k] == 'MESH')
    probe('KB FIX1 type value list (%s)' % fx_mesh, check_provenance,
          lambda: fx['types'].__setitem__(fx_mesh, ['MESH']),
          lambda: fx['types'].__setitem__(fx_mesh, 'MESH'))
    probe('KB FIX1 type outside vocabulary (%s=FOO)' % fx_mesh, check_provenance,
          lambda: fx['types'].__setitem__(fx_mesh, 'FOO'),
          lambda: fx['types'].__setitem__(fx_mesh, 'MESH'))
    probe('KB gen provenance extra entry invented', check_provenance,
          lambda: m.__setitem__('invented', 1), lambda: m.pop('invented'))
    probe('KB FIX1 provenance extra entry invented', check_provenance,
          lambda: fx.__setitem__('invented', 1), lambda: fx.pop('invented'))
    saved_ck = m['camera_key_exact']
    probe('KB camera_key_exact list (unhashable)', check_provenance,
          lambda: m.__setitem__('camera_key_exact', []),
          lambda: m.__setitem__('camera_key_exact', saved_ck))
    # presence coverage: instance flip, declared flip, stale declaration
    inst = next(k for k in m['keys'] if re.search(r'#[0-9]+$', k)
                and k not in hide_covered(d))
    ii = d['ki'][inst]; oldi = d['pres'][0, ii]
    probe('KB presence instance flipped (%s f1, uncovered before)' % inst, check_presence,
          lambda: d['pres'].__setitem__((0, ii), 1 - oldi),
          lambda: d['pres'].__setitem__((0, ii), oldi))
    decl = 'B007 | LANGUAGE MODELS'; di = d['ki'][decl]; oldd = d['pres'][100, di]
    probe('KB presence declared sign flipped (f101)', check_presence,
          lambda: d['pres'].__setitem__((100, di), 1 - oldd),
          lambda: d['pres'].__setitem__((100, di), oldd))
    PRESENCE_DECLARED['No such key'] = (1, 'stale declaration probe')
    probe('KB presence stale declaration', check_presence,
          lambda: None, lambda: PRESENCE_DECLARED.pop('No such key'))
    # measured_alpha required by name
    fades0 = d['spec']['fades']
    del_probe('KB measured_alpha deleted', check_fades, fades0, 'measured_alpha')
    ma0 = fades0['measured_alpha']
    for name, mut in (('wrong frames', dict(ma0, frames=[1, 16])),
                      ('alpha truncated', dict(ma0, alpha=ma0['alpha'][:1])),
                      ('alpha NaN', dict(ma0, alpha=[float('nan')] * len(ma0['alpha']))),
                      ('alpha out of range', dict(ma0, alpha=[2.0] * len(ma0['alpha'])))):
        probe('KB measured_alpha %s' % name, check_fades,
              lambda v=mut: fades0.__setitem__('measured_alpha', v),
              lambda: fades0.__setitem__('measured_alpha', ma0))
    # compare contract: truncated/wrong per field (rep from the live rerun)
    rep0 = run_compare(DUMP)
    def contract_probe(name, mutate):
        bad = copy.deepcopy(rep0); mutate(bad)
        probs = compare_contract_problems(bad, d)
        probes.append((name, bool(probs), probs[:1]))
        print(('OK   ' if probs else 'BAD  ') + name
              + (' -> ' + str(probs[0]) if probs else ' PASSED (hole)'))
    contract_probe('KB compare verdict FAIL', lambda b: b.update(verdict='FAIL', n_fails=1))
    contract_probe('KB compare required truncated to 1', lambda b: b.update(required=b['required'][:1]))
    contract_probe('KB compare required row not ok',
                   lambda b: b['required'][0].update(ok=False))
    contract_probe('KB compare worst_px=99', lambda b: b['camera'].update(worst_px=99))
    contract_probe('KB compare worst_px NaN', lambda b: b['camera'].update(worst_px=float('nan')))
    contract_probe('KB compare tol_px drifted', lambda b: b['camera'].update(tol_px=0.5))
    contract_probe('KB compare points_judged=0', lambda b: b['camera'].update(points_judged=0))
    contract_probe('KB compare object_frames=0', lambda b: b['stats'].update(object_frames=0))
    contract_probe('KB compare compared drifted', lambda b: b['stats'].update(compared=1))
    contract_probe('KB compare keys_gen drifted', lambda b: b['stats'].update(keys_gen=1))
    contract_probe('KB compare frames truncated', lambda b: b.update(frames=[1, 100]))
    # --- REV-GATE-U2-GEN-2: contract identity, not count ------------------
    contract_probe('KB compare required 42 copies of row0',
                   lambda b: b.update(required=[copy.deepcopy(b['required'][0])] * 42))
    contract_probe('KB compare required pair renamed',
                   lambda b: b['required'][0].update(check='renamed check'))
    contract_probe('KB compare required row extra key',
                   lambda b: b['required'][0].update(extra=1))
    contract_probe('KB compare required row ok=1 (int)',
                   lambda b: b['required'][0].update(ok=1))
    contract_probe('KB compare points_judged=1',
                   lambda b: b['camera'].update(points_judged=1))
    contract_probe('KB compare points_judged=True',
                   lambda b: b['camera'].update(points_judged=True))
    contract_probe('KB compare points_excluded drifted',
                   lambda b: b['camera'].update(points_excluded=0))
    contract_probe('KB compare worst_frame deleted',
                   lambda b: b['camera'].pop('worst_frame'))
    contract_probe('KB compare intrinsics truncated',
                   lambda b: b['camera'].update(intrinsics=b['camera']['intrinsics'][:1]))
    contract_probe('KB compare mapped deleted', lambda b: b.pop('mapped'))
    contract_probe('KB compare mapped counts zeroed',
                   lambda b: b.update(mapped={k: {'count': 0, 'rows': []}
                                              for k in b['mapped']}))
    contract_probe('KB compare mapped count drifted by 1',
                   lambda b: b['mapped']['PACING-P1'].update(count=12))
    contract_probe('KB compare mapped count bool',
                   lambda b: b['mapped']['U2-CAM-RIG'].update(count=True))
    contract_probe('KB compare mapped rows truncated',
                   lambda b: b['mapped']['PACING-P1'].update(
                       rows=b['mapped']['PACING-P1']['rows'][:1]))
    contract_probe('KB compare mapped extra category',
                   lambda b: b['mapped'].update(EXTRA={'count': 0, 'rows': []}))
    contract_probe('KB compare mapped row duplicated',
                   lambda b: b['mapped']['PACING-P1']['rows'].__setitem__(
                       1, copy.deepcopy(b['mapped']['PACING-P1']['rows'][0])))
    contract_probe('KB compare n_fails=False', lambda b: b.update(n_fails=False))
    contract_probe('KB compare n_fails=0.0', lambda b: b.update(n_fails=0.0))
    contract_probe('KB compare fails non-empty', lambda b: b.update(fails=['x']))
    contract_probe('KB compare unmapped non-empty', lambda b: b.update(unmapped=['x']))
    contract_probe('KB compare stats compared bool',
                   lambda b: b['stats'].update(compared=True))
    contract_probe('KB compare extra top-level entry',
                   lambda b: b.update(invented=1))
    contract_probe('KB compare job renamed', lambda b: b.update(job='OTHER'))
    contract_probe('KB compare camera filter renamed',
                   lambda b: b['camera'].update(filter='FOO'))
    # rehash-after-compare: a dump file swapped while compare runs must fail
    import shutil as _sh
    rscratch = os.path.join(ROOT, 'unit2-build', 'scratch', 'gate-u2-gen-3-rehash')
    _sh.rmtree(rscratch, ignore_errors=True); os.makedirs(rscratch)
    for fn in DUMP_FILES:
        os.symlink(os.path.join(DUMP, fn), os.path.join(rscratch, fn))
    def mutating_compare(dumpdir):
        target = os.path.join(dumpdir, 'gen.json')
        data = open(target, 'rb').read()
        os.unlink(target)
        with open(target, 'wb') as fh:
            fh.write(data + b' ')
        return copy.deepcopy(rep0)
    probs, _ = check_compare(d, dumpdir=rscratch, compare_fn=mutating_compare,
                             write=False)
    caught = any('changed during compare' in x for x in probs)
    probes.append(('KB dump mutated during compare (rehash)', caught, probs[:1]))
    print(('OK   ' if caught else 'BAD  ') + probes[-1][0]
          + (' -> ' + probs[0] if probs else ' PASSED (hole)'))
    _sh.rmtree(rscratch, ignore_errors=True)
    # colour/matrix cell mutated post-compare: scratch dump of symlinks with
    # one mutated copy; the gate's compare rerun must FAIL on it.
    import shutil
    scratch = os.path.join(ROOT, 'unit2-build', 'scratch', 'gate-u2-gen-3')
    shutil.rmtree(scratch, ignore_errors=True); os.makedirs(scratch)
    for fn in DUMP_FILES:
        os.symlink(os.path.join(DUMP, fn), os.path.join(scratch, fn))
    for label, fn, shape, cell in (
            ('colour', 'gen.col.f32', (d['F'], d['N'], 4), (999, d['ki'][mesh_key], 0)),
            ('matrix', 'gen.mw.f32', (d['F'], d['N'], 12), (999, d['ki'][mesh_key], 3))):
        os.unlink(os.path.join(scratch, fn))
        arr = np.array(np.memmap(os.path.join(DUMP, fn), dtype='<f4', mode='r', shape=shape))
        arr[cell] += 1.0
        arr.astype('<f4').tofile(os.path.join(scratch, fn))
        del arr
        bad_rep = run_compare(scratch)
        caught = bad_rep['verdict'] != 'PASS' or bool(compare_contract_problems(bad_rep, d))
        probes.append(('KB %s cell mutated post-compare (rerun FAILs)' % label, caught,
                       ['compare verdict %s n_fails %s' % (bad_rep['verdict'], bad_rep['n_fails'])]))
        print(('OK   ' if caught else 'BAD  ') + probes[-1][0] + ' -> ' + probes[-1][2][0])
        os.unlink(os.path.join(scratch, fn))
        os.symlink(os.path.join(DUMP, fn), os.path.join(scratch, fn))
    shutil.rmtree(scratch, ignore_errors=True)
    ok = all(x[1] for x in probes)
    print('SELFTEST', 'PASS' if ok else 'FAIL', '%d/%d known-bads caught' % (sum(x[1] for x in probes), len(probes)))
    return ok, [dict(probe=n, caught=c, first_problem=(p[0] if p else None)) for n, c, p in probes]


def main(argv):
    t0 = time.time()
    d = load()
    if '--selftest' in argv:
        ok, probes = selftest(d)
        rows = run(d)
        ok = ok and all(r['ok'] for r in rows)
        print('GATE RESULT', 'PASS' if ok else 'FAIL', '(selftest + live, %.1f s)' % (time.time() - t0))
        return 0 if ok else 1
    rows = run(d)
    ok = all(r['ok'] for r in rows)
    rep = dict(job='GATE-U2-GEN-3', result='PASS' if ok else 'FAIL', frames=[1, d['F']],
               blend='unit2-build/Picture-02-GEN.blend', blend_sha256=d['blend_sha'],
               dump='unit2-build/dump/gen.*', dump_sha256=d.get('dump_sha256'),
               compare_proof=os.path.relpath(COMPARE_OUT, ROOT),
               method='GATE.md evaluated gate (depsgraph provenance, fail closed) + builder '
                      'expectations (kit/check_expect, spec_eval, fades) on the dump + every-frame '
                      'compare vs FIX1',
               checks=rows, seconds=round(time.time() - t0, 1))
    json.dump(rep, open(OUT, 'w'), indent=1)
    print('GATE RESULT', rep['result'], 'all %d frames -> %s (%.1f s)' % (d['F'], os.path.relpath(OUT, ROOT),
                                                                         time.time() - t0))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
