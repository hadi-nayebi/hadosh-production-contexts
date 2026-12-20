#!/usr/bin/env python3
"""VC-WIRE-VALIDATOR (row 51565): wire validate_visual_compartments into the scene validator.

Canonical staging tooling (tools/validate_compartments.py + tools/test_compartments.py) is not in
this sz-jobs checkout, so the wiring lives here as an importable module plus a deterministic
patcher. Staging landing (one command, idempotent, refuses if an anchor moved):

    python3 plans/context/compartment_visual_wire.py patch-staging <staging-tree>

which copies into <staging-tree>/tools/:
    validate_visual_compartments.py   (from plans/context/)
    compartment_visual_wire.py        (this file)
    standards/TIMING_STANDARDS.json   (from plans/context/standards/; named std: offsets)
    audio/onsets/<beat>.json          (from plans/context/audio/onsets/; word tables until beats
                                       carry the v2 audio subcompartment themselves)
Src resolution (row 51605) reads the plans corpus, which staging does not carry: set
VC_CONTEXT_ROOT=<plans/context checkout> wherever staging validation runs (the patched
test_compartments.py defaults it to this machine's checkout; the env var wins).
and patches tools/validate_compartments.py (call site before the info dict) and
tools/test_compartments.py (the planted visual cases + tree-level wiring cases).

Opt-in semantics (live format, L-802): today every beat carries the audio-layer placeholder
visual {"layers": [], "why": "AUDIO LAYER ..."} with no src/background, and units have no
unit.visual. A unit is visual-compartmented iff unit.visual is a non-empty dict OR any beat in
its range has visual.background. Only opted-in units are validated, so staging as it stands
passes unchanged; once a unit opts in, EVERY beat in it must carry a full compartment
(background, src, ...) or the validator ERRORs, same as audio classes 1-32. Contiguous opted-in
units validate as one doc (carry_in/carry_out chain); a gap resets the chain.

Beat audio (the time source): beat.audio subcompartment passes through; else resolved word ids
if the resolver produced them; else the onset table next to the validator; else the resolved
beat duration with no word table (word anchors then ERROR, never silently pass).
"""
import copy
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_visual_compartments as VVC  # noqa: E402

MARKER = 'VC-WIRE-VALIDATOR'


def _opted_in(unit, beats_by_id, ids):
    # W29: unit.visual == {"nodes": [...]} is the scene-container unit layer
    # (player.js/scene_sequence.py units[i].visual.nodes), NOT a
    # visual-compartments/2 opt-in. Opt-in needs a compartment key
    # (src/background/material/layers/...), not just container nodes.
    if isinstance(unit.get('visual'), dict) and \
            set(unit['visual']) - {'nodes'}:
        return True
    bb = unit.get('beats') or []
    if len(bb) == 2 and bb[0] in beats_by_id and bb[1] in beats_by_id and bb[0] in ids and bb[1] in ids:
        for bid in ids[ids.index(bb[0]):ids.index(bb[1]) + 1]:
            if isinstance((beats_by_id[bid].get('visual') or {}).get('background'), dict):
                return True
    return False


def _beat_audio(beat, resolved):
    """(in_doc_audio_block_or_None, beat_audio_entry_or_None) for one beat."""
    if isinstance(beat.get('audio'), dict):
        return beat['audio'], None
    r = (resolved or {}).get(beat['id']) or {}
    words = {w['id'] for w in (r.get('words') or []) if isinstance(w, dict) and '.w' in str(w.get('id'))}
    if words and 'start' in r and 'end' in r:
        return None, (r['end'] - r['start'], words)
    if os.path.exists(os.path.join(VVC.ONSETS, beat['id'] + '.json')):
        return None, None            # validator reads the onset table (dur + words)
    if 'start' in r and 'end' in r:
        return None, (r['end'] - r['start'], None)
    return None, None


def visual_block_errors(units_raw, beats_by_id, ids, resolved_beats=None, global_assets=None,
                        stds=None, take_root=None, src_root=None):
    """validate_compartments.check() call site. Returns (errors, warnings, info).
    src_root: plans/context checkout for src resolution (env VC_CONTEXT_ROOT); staging
    carries no plans/, so without it opted-in units' srcs cannot resolve there."""
    src_root = src_root or os.environ.get('VC_CONTEXT_ROOT')
    _prev_root = VVC.CONTEXT_ROOT
    if src_root:
        VVC.CONTEXT_ROOT = src_root
    resolved = {b['id']: b for b in (resolved_beats or []) if isinstance(b, dict) and 'id' in b}
    groups, cur = [], []
    for u in units_raw:
        if _opted_in(u, beats_by_id, ids):
            cur.append(u)
        elif cur:
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    E, W, checked = [], [], []
    for group in groups:
        doc_units, beat_audio = [], {}
        for u in group:
            bb = u.get('beats') or []
            rng = ids[ids.index(bb[0]):ids.index(bb[1]) + 1] if len(bb) == 2 \
                and bb[0] in ids and bb[1] in ids else []
            beats = []
            for bid in rng:
                src_beat = beats_by_id[bid]
                audio_block, entry = _beat_audio(src_beat, resolved)
                if entry is not None:
                    beat_audio[bid] = entry
                b = {'id': bid, 'visual': copy.deepcopy(src_beat.get('visual'))}
                if audio_block is not None:
                    b['audio'] = copy.deepcopy(audio_block)
                beats.append(b)
            doc_units.append({'id': u.get('id'), 'visual': copy.deepcopy(u.get('visual') or {}),
                              'beats': beats})
            checked.append(u.get('id'))
        doc = {'schema': 'visual-compartments/2', 'units': doc_units}
        e, w = VVC.validate(doc, beat_audio or None, global_assets=global_assets,
                            stds=stds, take_root=take_root)
        E += e; W += w
    VVC.CONTEXT_ROOT = _prev_root
    return E, W, {'visual_units_checked': checked}


# ---------------------------------------------------------------- staging patcher
CALL_SITE = """    # VC-WIRE-VALIDATOR (row 51565): visual compartments refuse like audio classes 1-32
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import compartment_visual_wire as _cvw
    _ve, _vw, _vinfo = _cvw.visual_block_errors(units_raw, bid, ids, s.get('beats'), assets)
    E += _ve; W += _vw
"""
CALL_ANCHOR = "    info = {'beats':"
INFO_ANCHOR = "'legacy_clock_wrappers': clocks[0],"
INFO_PATCH = "'legacy_clock_wrappers': clocks[0], 'visual_units_checked': _vinfo['visual_units_checked'],"

TEST_BLOCK = '''
# VC-WIRE-VALIDATOR (rows 51565/53369): planted visual cases (compartments/3) + tree wiring.
# src resolution corpus: plans/context checkout on the machine running staging validation.
os.environ.setdefault('VC_CONTEXT_ROOT', '__VC_CONTEXT_ROOT__')
import validate_visual_compartments as VVC
_e, _w = VVC.validate(VVC.good_doc(), stds=VVC.TEST_STDS, take_root='/nonexistent')
results.append((not _e, 'visual good sample passes', str(_e[:2])))
for _name, _doc, _kw in VVC.PLANTS:
    _e, _w = VVC.validate(_doc, stds=VVC.TEST_STDS, take_root='/nonexistent', **_kw)
    results.append((bool(_e), 'visual plant REFUSED: ' + _name, 'validator accepted it'))


def _plant_visual_skeleton(d):
    """Live-format opt-in: unit.visual + a full beat.visual compartment on every unit-05 beat."""
    d['units'][0]['visual'] = {'src': 'plans/context/units/unit-05/CHOREOGRAPHY_v7.md',
                               'material': 'wire', 'carry': [], 'carry_in': [], 'carry_out': [],
                               'assets': {'computer-void': {'path': 'assets/computer/void.png',
                                                            'sha256': 'afc5c7a8'}}}
    for _b in d['beats']:
        _b['visual'] = {'src': 'unit-05 PDF v7 ' + _b['id'],
                        'background': {'asset': 'computer-void', 'src': 'LAYER1_BACKGROUND.md unit 5'},
                        'layers': []}


def _visual_case(name, mutate, expect):
    def fn(d):
        _plant_visual_skeleton(d)
        mutate(d)
    case(name, U5, fn, expect)


_visual_case('visual tree plant: absolute film time in a layer',
             lambda d: beat(d, 'B050')['visual'].update(layers=[
                 {'id': 'arrow-set-boats', 'role': 'element', 'asset': 'computer-void',
                  'time': [346.3, 352.0], 'src': 'x'}]),
             'outside the beat')
_visual_case('visual tree plant: missing src on a layer',
             lambda d: beat(d, 'B050')['visual'].update(layers=[
                 {'id': 'arrow-set-boats', 'role': 'element', 'asset': 'computer-void',
                  'time': [0.0, 1.0]}]),
             'no src')
_visual_case('visual tree plant: "carry" layer not declared in unit carry',
             lambda d: beat(d, 'B049')['visual'].update(layers=[
                 {'id': 'arrow-set-boats', 'role': 'element', 'asset': 'computer-void',
                  'time': [0.0, 'carry'], 'src': 'x'}]),
             'not declared in unit.visual.carry')
_t = fresh()
try:
    edit(_t, U5, _plant_visual_skeleton)
    _errs, _warns, _info = VC.check(os.path.join(_t, ROOT_REL))
    results.append((not _errs and _info.get('visual_units_checked') == ['unit-05'],
                    'visual good skeleton planted in tree passes, unit-05 checked',
                    f'errs {_errs[:2]} info {_info}'))
finally:
    shutil.rmtree(_t, ignore_errors=True)

'''
TEST_ANCHOR = 'for ok, name, note in results:'


def _patch_file(path, pairs):
    txt = open(path).read()
    if MARKER in txt:
        return 'already patched'
    for anchor, _ in pairs:
        if txt.count(anchor) != 1:
            raise SystemExit(f'{path}: anchor {anchor!r} found {txt.count(anchor)} times; '
                             'staging file moved, refusing to guess')
    for anchor, repl in pairs:
        txt = txt.replace(anchor, repl, 1)
    tmp = path + '.tmp'
    open(tmp, 'w').write(txt)
    os.replace(tmp, path)
    return 'patched'


def patch_staging(tree, src_dir=HERE):
    """Land the wiring in a staging tree copy. Idempotent; exact file list returned."""
    tools = os.path.join(tree, 'tools')
    if not os.path.isdir(tools):
        raise SystemExit(f'{tools}: no tools/ dir; not a staging tree')
    done = []
    for name in ('validate_visual_compartments.py', 'compartment_visual_wire.py'):
        shutil.copyfile(os.path.join(src_dir, name), os.path.join(tools, name))
        done.append('tools/' + name)
    os.makedirs(os.path.join(tools, 'standards'), exist_ok=True)
    shutil.copyfile(os.path.join(src_dir, 'standards', 'TIMING_STANDARDS.json'),
                    os.path.join(tools, 'standards', 'TIMING_STANDARDS.json'))
    done.append('tools/standards/TIMING_STANDARDS.json')
    onsets_src = os.path.join(src_dir, 'audio', 'onsets')
    onsets_dst = os.path.join(tools, 'audio', 'onsets')
    os.makedirs(onsets_dst, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(onsets_src)):
        if f.endswith('.json'):
            shutil.copyfile(os.path.join(onsets_src, f), os.path.join(onsets_dst, f)); n += 1
    done.append(f'tools/audio/onsets/ ({n} word tables)')
    done.append('tools/validate_compartments.py: ' + _patch_file(
        os.path.join(tools, 'validate_compartments.py'),
        [(CALL_ANCHOR, CALL_SITE + CALL_ANCHOR), (INFO_ANCHOR, INFO_PATCH)]))
    done.append('tools/test_compartments.py: ' + _patch_file(
        os.path.join(tools, 'test_compartments.py'),
        [(TEST_ANCHOR, TEST_BLOCK.replace('__VC_CONTEXT_ROOT__', src_dir) + TEST_ANCHOR)]))
    return done


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'patch-staging':
        for line in patch_staging(sys.argv[2]):
            print(line)
    else:
        print(__doc__)
        sys.exit(2)
