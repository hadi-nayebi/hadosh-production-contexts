#!/usr/bin/env python3
"""Planted bad cases for beat compartments (red-team classes 1-32, JSON_COMPARTMENTS_REDTEAM.md).
Each case copies the migrated tree (hardlinks; edited files are replaced, never written through),
plants one mistake, and asserts the validator ERRORs. Positive cases assert the structure absorbs
the change (insert moves voice+picture together; longer take grows its beat; music re-anchors).
usage: test_compartments.py <tree>   (tree = migrated live or staging tree copy; the B049 fragment
is located among root-reachable fragments, so staging's b046-050 and live's unit-05 both work)"""
import json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import validate_compartments as VC

TREE = os.path.abspath(sys.argv[1])
ROOT_REL = 'system/scenes/section-zero-b001-035.final.json'
class _Results(list):
    """Per-case progress line as each case finishes (the suite copies the tree per case and
    used to print only at the end: >110 s with no output, row 26497)."""
    def append(self, item):
        super().append(item)
        print(f'[{len(self)}] {"PASS" if item[0] else "FAIL"} {item[1]}', flush=True)


results = _Results()


def fresh():
    d = tempfile.mkdtemp(prefix='.comp-test-', dir=os.path.dirname(TREE))
    subprocess.run(['cp', '-rl', '--no-preserve=all', TREE + '/.', d], check=True)
    return d


def edit(tree, rel, fn):
    p = os.path.join(tree, rel)
    txt = open(p).read(); d = json.loads(txt)
    fn(d)
    tmp = p + '.tmp'
    open(tmp, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    os.replace(tmp, p)
    return d


def beat(d, bid):
    return next(b for b in d['beats'] if b['id'] == bid)


def clip(d, cid):
    for run in (d.get('audio_runs') or {}).values():
        for c in run:
            if c['id'] == cid:
                return c
    raise KeyError(cid)


def case(name, rel, fn, expect):
    t = fresh()
    try:
        if rel:
            edit(t, rel, fn)
        errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
        ok = any(expect in e for e in errs)
        results.append((ok, name, '' if ok else f'expected error containing {expect!r}, got {errs[:3]}'))
    finally:
        shutil.rmtree(t, ignore_errors=True)


def _frag_with(bid):
    sys.path.insert(0, os.path.join(TREE, 'system/capture'))
    import scene_include
    for f in scene_include.fragment_files(os.path.join(TREE, ROOT_REL)):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if any(isinstance(b, dict) and b.get('id') == bid for b in d.get('beats', [])):
            return os.path.relpath(f, TREE)
    raise SystemExit(f'no root-reachable fragment contains {bid}')

BASE_ERRS, BASE_WARNS, _ = VC.check(os.path.join(TREE, ROOT_REL))
print(f'baseline tree: {len(BASE_ERRS)} validator errors (known list, e.g. row 33258 early-start/speech-cut), '
      f'{len(BASE_WARNS)} warnings; positive cases assert no NEW errors')
U5 = _frag_with('B049')
B16 = 'system/scenes/section-zero/b016-020.json'
ROOT = ROOT_REL

case('1 tail_s negative', U5, lambda d: beat(d, 'B049')['timing'].update(tail_s=-0.5), 'tail_s negative')
case('2 stored beat start', B16, lambda d: beat(d, 'B016').update(start=89.4), 'stores "start"')
case('3 voices.ravi.time', B16, lambda d: clip(d, 'voice-16')['voices']['ravi'].update(time=[83.6, 90.7]), 'one onset')
case('4 dur_s wrong', U5, lambda d: d['assets']['ravi-b049'].update(dur_s=1.0), 'dur_s')
case('5 music at_s', ROOT, lambda d: d['music']['plan']['anchors'][0].update(at_s=208.2846), 'at_s is film seconds')
case('5 music anchor missing beat', ROOT, lambda d: d['music']['edits'][1].update(at=['B999', 0]), 'does not exist')
case('6 caption outside beat', U5, lambda d: beat(d, 'B049').update(captions=[{'at': 99.0, 'text': 'x'}]), 'caption')
case('7 layer key outside beat', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'cam', 'time': [0, 12.0]}]), 'outside its compartment')
case('7 anchor B999', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'x', 'time': [['@B999', 0], ['@B050', 0]]}]), 'does not exist')
case('8/31 variant no end_state, rejoin<fork', ROOT, lambda d: d.update(variants=[
    {'id': 'v1', 'fork': 'B050', 'rejoin': 'B049', 'default': 'a',
     'options': {'a': {'beats': [{'id': 'B049x', 'timing': {'hold_s': 1}}]}}}]), 'variant')
# row 26497: the 5 classes the Learning probe (plans/context/tests/jsonc/probe_missing_classes.py)
# found the validator silent on
case('15 pulse word_index out of range', U5, lambda d: beat(d, 'B049').update(
    pulses=[{'word_index': 40, 'object': 'map'}]), 'pulse word_index 40 out of range')
case('23 line_id wrong locked line', U5, lambda d: beat(d, 'B049').update(line_id='B999'),
     'line_id')
case('24 stored runtime_s', ROOT, lambda d: d.update(runtime_s=999.0), 'stores "runtime_s"')
case('31 variant end_state != rejoin_state', ROOT, lambda d: d.update(variants=[
    {'id': 'v1', 'fork': 'B049', 'rejoin': 'B050', 'default': 'a',
     'rejoin_state': {'camera': 'wide', 'layers': []},
     'options': {'a': {'end_state': {'camera': 'zoomed', 'layers': ['map']},
                       'beats': [{'id': 'B049x', 'timing': {'hold_s': 1}}]}}}]), 'end_state')
case('8 variant option beat hold_s=0', ROOT, lambda d: d.update(variants=[
    {'id': 'v1', 'fork': 'B049', 'rejoin': 'B050', 'default': 'a',
     'options': {'a': {'end_state': {'camera': 'wide'},
                       'beats': [{'id': 'B049x', 'timing': {'hold_s': 0}}]}}}]), 'hold_s must be > 0')
case('9 duplicate beat id', U5, lambda d: beat(d, 'B050').update(id='B049'), 'defined 2 times')
case('9 anchor to retired B069', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'x', 'time': [['@B069', 0], ['@B050', 0]]}]), 'does not exist')
case('10 unit order swapped', ROOT, lambda d: d['units'].__setitem__(slice(5, 7), [d['units'][6], d['units'][5]]),
     'do not tile')
case('11 fragment included twice', ROOT, lambda d: d['beats'].append({'$include': 'section-zero/b016-020.json#/beats'}),
     'included 2 times')
case('12 asset ref missing', U5, lambda d: clip(d, 'voice-b049').update(asset='ravi-b200'), 'missing')
case('13 hold_s zero', U5, lambda d: beat(d, 'B049.1')['timing'].update(hold_s=0), 'hold_s must be > 0')
case('14 sfx not approved', U5, lambda d: list(d['audio_runs'].values())[0].append(
    {'id': 'sfx-x', 'asset': 'ravi-b049', 'beat': 'B050', 'at': 0.0}), 'not in sequence.sfx_approved')
case('20 layer no end', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'map', 'time': [0, 1000000000]}]), 'no end')
case('21 offset wrapper', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'wrap', 'offset': 16.0, 'time': [0, 1.0]}]), 'wrapper offset')
case('22 rate stretch', U5, lambda d: clip(d, 'voice-b049').update(rate=1.05), 'rate != 1')
case('25 stored duration_s', U5, lambda d: beat(d, 'B049').update(duration_s=6.0), 'stores "duration_s"')
case('26 word_id missing', U5, lambda d: beat(d, 'B049').update(
    words=[{'id': 'w1', 'word': 'Remember'}], events=[{'word_id': 'w-deleted', 'do': 'pulse'}]), 'word_id')
case('29 speech-coupled bare seconds', U5, lambda d: beat(d, 'B049').update(
    events=[{'at': 1.2, 'speech_coupled': True, 'do': 'reveal'}]), 'bare local seconds')
# word-anchored pulses (row 33211): planted typo + say-* revert on a beat with a word table
try:
    _B38 = _frag_with('B038')
    _d38 = json.load(open(os.path.join(TREE, _B38)))
    if isinstance((_d38.get('signals') or {}).get('pulse-speed-b038', {}).get('at'), dict):
        case('pulse word_id typo', _B38, lambda d: d['signals']['pulse-speed-b038']['at'].update(
            word_id='B038.w99'), 'word_id B038.w99 not in beat B038 word table')
        case('pulse say-cue on word-table beat', _B38, lambda d: d['signals']['pulse-speed-b038'].update(
            at=['say-speed-b038', -0.15]), 'anchor to word_id')
except SystemExit:
    pass
case('16 playUntil missing beat', ROOT, lambda d: d['integration'].update(playUntil='B999'), 'playUntil')
# 27 needs two files: pause_bounds lives on the root unit, pauses in the beat fragment
def _case27():
    t = fresh()
    try:
        def bounds(d):
            for u in d['units']:
                if isinstance(u, dict) and u.get('beats') and u['beats'][0] <= 'B049' <= u['beats'][1]:
                    u['pause_bounds'] = {'max_density': 0.01}
        edit(t, ROOT, bounds)
        edit(t, U5, lambda d: [beat(d, x)['timing'].update(pause_after_s=2.0) for x in ('B049', 'B050')])
        errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
        ok = any('pause density' in e for e in errs)
        results.append((ok, '27 pause density breach', '' if ok else f'got {errs[:3]}'))
    finally:
        shutil.rmtree(t, ignore_errors=True)
_case27()
case('28 music anchor no beat', ROOT, lambda d: d['music']['plan']['anchors'][1].pop('beat'), 'no beat/phase anchor')
case('30 stored take_s in timing', U5, lambda d: beat(d, 'B049')['timing'].update(take_s=8.44), 'not in the schema')
case('2 root duration cache stale', ROOT, lambda d: d.update(duration=999.0), 'duration cache')
case('NS beat src removed (src_complete unit)', U5, lambda d: beat(d, 'B049').pop('src'), 'no src')
case('NS layer src missing', U5, lambda d: beat(d, 'B049').setdefault('visual', {}).update(
    nodes=[{'id': 'x', 'time': [0, 1.0]}]), 'layer has no src')
def _lead_at(d):
    beat(d, 'B049')['timing'] = {'lead_s': 0.25, 'tail_s': 0.2}   # src beat in staging, lead beat in live
    clip(d, 'voice-b049').update(at=0.25)
case('clip at stored in lead beat', U5, _lead_at, 'derives it from lead_s')
case('unit stored start', ROOT, lambda d: d['units'][0].update(start=334.0), 'stores "start"')

# 12b/30: asset file deleted / changed (break hardlink in the copy only)
for name, mutate, expect in [
        ('12 asset file deleted', lambda p: os.unlink(p), 'file missing'),
        ('30 asset sha mismatch', lambda p: (os.unlink(p), open(p, 'wb').write(b'x')), 'sha256 mismatch')]:
    t = fresh()
    try:
        rel = json.load(open(os.path.join(t, U5)))['assets']['ravi-b049']['src']
        mutate(os.path.join(t, 'system/scenes', rel))
        errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
        ok = any(expect in e for e in errs)
        results.append((ok, name, '' if ok else str(errs[:3])))
    finally:
        shutil.rmtree(t, ignore_errors=True)


def resolved(tree):
    sys.path.insert(0, os.path.join(tree, 'system/capture'))
    for m in ('scene_include', 'scene_sequence'):
        sys.modules.pop(m, None)
    import scene_include
    s = scene_include.load(os.path.join(tree, ROOT_REL))
    sys.path.pop(0)
    return s


# POSITIVE 2: +2.0 s pause after B016 moves every later voice AND picture together; validator passes
t = fresh()
try:
    before = resolved(t)
    b17 = next(b for b in before['beats'] if b['id'] == 'B017')
    v17 = next(c for c in before['audio'] if c['id'] == 'voice-17')
    edit(t, ROOT, lambda d: None)
    edit(t, B16, lambda d: beat(d, 'B016')['timing'].update(pause_after_s=2.0))
    subprocess.run([sys.executable, os.path.join(t, 'tools/sequence_cache.py'), os.path.join(t, ROOT_REL)],
                   check=True, capture_output=True)
    subprocess.run([sys.executable, os.path.join(t, 'tools/music_fill.py'), os.path.join(t, ROOT_REL), '--write'],
                   check=True, capture_output=True)
    after = resolved(t)
    b17a = next(b for b in after['beats'] if b['id'] == 'B017')
    v17a = next(c for c in after['audio'] if c['id'] == 'voice-17')
    sys.path.insert(0, os.path.join(t, 'system/capture')); import scene_sequence as sq; sys.path.pop(0)
    pic = sq.content_time(after['sequence']['_beats'], b17a['start'] + 1.0)
    errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
    ok = (abs(b17a['start'] - b17['start'] - 2.0) < 1e-6 and abs(v17a['time'][0] - v17['time'][0] - 2.0) < 1e-6
          and abs(pic - (b17['start'] + 1.0)) < 1e-6 and not [e for e in errs if e not in BASE_ERRS])
    results.append((ok, 'POS insert +2.0 pause: voice+picture move together, validator passes',
                    f'beat +{b17a["start"]-b17["start"]:.3f} voice +{v17a["time"][0]-v17["time"][0]:.3f} '
                    f'picture src {pic:.3f} errs {errs[:2]}'))
    # 32 manifest changes with the pause
    results.append((VC.manifest_hash(os.path.join(t, ROOT_REL)) != VC.manifest_hash(os.path.join(TREE, ROOT_REL)),
                    '32 manifest hash changes when a pause changes', ''))
finally:
    shutil.rmtree(t, ignore_errors=True)

# POSITIVE 1/4/25: longer take swapped in -> beat grows, no overlap (only the duration cache is stale)
t = fresh()
try:
    before = resolved(t)
    b49 = next(b for b in before['beats'] if b['id'] == 'B049')
    if 'lead_s' in b49['timing']:
        def swap(d):
            c = clip(d, 'voice-b049')
            c['asset'] = 'ravi-b052.1'                  # longer take, same compartment, nothing else edited
            c['voices'] = {'hadi': None, 'ravi': 'ravi-b052.1', 'previous': None}
        edit(t, U5, swap)
        after = resolved(t)
        b49a = next(b for b in after['beats'] if b['id'] == 'B049')
        errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
        ok = b49a['end'] > b49['end'] and not any('overlap' in e or 'outside beat' in e for e in errs)
    else:
        # staging root beats are src compartments; the lead/tail compartments live in the
        # standalone unit-05 fragment -- resolve that compartment set directly.
        import copy as _copy
        sys.path.insert(0, os.path.join(t, 'system/capture'))
        for m in ('scene_sequence',):
            sys.modules.pop(m, None)
        import scene_sequence as _sq
        frag = json.load(open(os.path.join(t, 'system/scenes/section-zero/unit-05.json')))
        def _spec(f):
            clips = [c for run in (f.get('audio_runs') or {}).values() for c in run]
            return {'sequence': {'sfx_approved': []}, 'beats': _copy.deepcopy(f['beats']), 'audio': _copy.deepcopy(clips),
                    'assets': _copy.deepcopy(f['assets']), 'units': _copy.deepcopy(f.get('units') or [])}
        b49 = next(b for b in _sq.resolve(_spec(frag))['beats'] if b['id'] == 'B049')
        c = clip(frag, 'voice-b049')
        c['asset'] = 'ravi-b052.1'
        c['voices'] = {'hadi': None, 'ravi': 'ravi-b052.1', 'previous': None}
        b49a = next(b for b in _sq.resolve(_spec(frag))['beats'] if b['id'] == 'B049')
        errs = []
        ok = b49a['end'] > b49['end']
    results.append((ok, 'POS longer take grows its beat, no overlap',
                    f'B049 end {b49["end"]:.3f} -> {b49a["end"]:.3f}, errs {errs[:2]}'))
finally:
    shutil.rmtree(t, ignore_errors=True)

# POSITIVE 28: pause before a music anchor -> after music_fill, bar still anchors to the beat
t = fresh()
try:
    edit(t, ROOT, lambda d: None)
    edit(t, U5, lambda d: beat(d, 'B049')['timing'].update(pause_after_s=1.0))
    subprocess.run([sys.executable, os.path.join(t, 'tools/sequence_cache.py'), os.path.join(t, ROOT_REL)],
                   check=True, capture_output=True)
    subprocess.run([sys.executable, os.path.join(t, 'tools/music_fill.py'), os.path.join(t, ROOT_REL), '--write'],
                   check=True, capture_output=True)
    root = json.load(open(os.path.join(t, ROOT_REL)))
    anch = [a for a in root['music']['plan']['anchors'] if a.get('beat') == 'B049']
    errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
    results.append((bool(anch) and not [e for e in errs if e not in BASE_ERRS], 'POS music anchor stays on its beat after a pause change',
                    f'errs {errs[:2]}'))
finally:
    shutil.rmtree(t, ignore_errors=True)

# ---- scope "unit" variants (UALT-ABUNIT-1): a whole unit as the A/B stretch -------------------
def _unit_case():
    """First unit [first,last] + its beat ids in film order + one measured narration asset."""
    sys.path.insert(0, os.path.join(TREE, 'system/capture'))
    import scene_include
    root = json.load(open(os.path.join(TREE, ROOT_REL)))
    frags = {}
    for f in scene_include.fragment_files(os.path.join(TREE, ROOT_REL)):
        try:
            frags[os.path.abspath(str(f))] = json.load(open(f))
        except Exception:
            pass
    units = []
    for u in root.get('units', []):
        if '$include' in u:
            f = os.path.abspath(os.path.join(TREE, 'system/scenes', u['$include'].split('#')[0]))
            units += frags.get(f, {}).get('units', [])
        else:
            units.append(u)
    ids = []
    for e in root.get('beats', []):
        if isinstance(e, dict) and '$include' in e:
            f = os.path.abspath(os.path.join(TREE, 'system/scenes', e['$include'].split('#')[0]))
            ids += [b['id'] for b in frags.get(f, {}).get('beats', []) if isinstance(b, dict) and 'id' in b]
    unit = next(u for u in units if len(u.get('beats') or []) == 2)
    first, last = unit['beats']
    unit_ids = ids[ids.index(first):ids.index(last) + 1]
    after = ids[ids.index(last) + 1]
    asset = next(aid for d in frags.values() for aid, a in (d.get('assets') or {}).items()
                 if isinstance(a, dict) and a.get('dur_s') and a.get('speech_s'))
    return unit['id'], first, last, unit_ids, after, asset


def _unit_group(**over):
    uid, first, last, unit_ids, after, asset = _unit_case()
    g = {'id': 'alt-unit-test', 'scope': 'unit', 'unit': uid,
         'fork_beat': first, 'rejoin_beat': last, 'default': 'a', 'decided': None,
         'options': [
             {'id': 'a', 'label': 'A now', 'inline': True, 'beats': unit_ids},
             {'id': 'b', 'label': 'B other unit', 'picture': 'own', 'src': 'test: planted unit variant',
              'beats': [{'id': first, 'unit': uid, 'written': {'narration': 'planted'},
                         'timing': {'lead_s': 0.25, 'tail_s': 0.2}, 'src': 'test: planted beat',
                         'captions': [{'at': 0.3, 'text': 'planted'}],
                         'visual': {'nodes': [{'id': 'planted-cap', 'type': 'image', 'asset': 'skel-black',
                                               'box': [0, 0, 1280, 720], 'time': [0, 1.0],
                                               'src': 'test: planted layer'}]}}],
              'nodes': [{'id': 'planted-black', 'type': 'image', 'asset': 'skel-black',
                         'box': [0, 0, 1280, 720], 'time': [0, 1.0], 'src': 'test: planted layer'}],
              'audio': [{'id': 'voice-planted', 'beat': first, 'asset': asset,
                         'voices': {'ravi': asset}}]}]}
    g.update(over)
    return g


def case_ok(name, fn):
    t = fresh()
    try:
        edit(t, ROOT, fn)
        errs, _, _ = VC.check(os.path.join(t, ROOT_REL))
        results.append((not [e for e in errs if e not in BASE_ERRS], name, f'new errs {[e for e in errs if e not in BASE_ERRS][:3]}'))
    finally:
        shutil.rmtree(t, ignore_errors=True)


case_ok('POS scope unit variant accepted (fork=first, rejoin=last, inline=whole unit)',
        lambda d: d.update(variants=[_unit_group()]))
_uid, _first, _last, _uids, _after, _asset = _unit_case()
case('scope unit rejoin outside unit refused', ROOT,
     lambda d: d.update(variants=[_unit_group(rejoin_beat=_after)]), 'outside unit')
case('scope unit fork not unit first beat refused', ROOT,
     lambda d: d.update(variants=[_unit_group(fork_beat=_uids[1])]), 'first beat')
case('scope unit inline beats != unit range refused', ROOT,
     lambda d: d.update(variants=[_unit_group(options=[
         {'id': 'a', 'inline': True, 'beats': _uids[:-1]},
         _unit_group()['options'][1]])]), 'inline beats')
case('scope unit option beat without src refused', ROOT,
     lambda d: d.update(variants=[_unit_group(options=[
         _unit_group()['options'][0],
         dict(_unit_group()['options'][1],
              beats=[{k: v for k, v in _unit_group()['options'][1]['beats'][0].items() if k != 'src'}])])]),
     'no src')

# ---- row 33258: clip before its named beat / speech past window / silent tail -------------------
case('33258 clip starts before its named beat', U5,
     lambda d: clip(d, 'voice-b049').update(at=-0.3), 'before its named beat B049')
def _speech_cut(d):
    c = clip(d, 'voice-b049'); c['len'] = 8.0
    c['voices']['ravi'] = {'asset': 'ravi-b049', 'len': 8.0}   # speech ends 8.44: 0.44s cut
case('33258 speech past window (cut)', U5, _speech_cut, 'of speech past window (cut) in beat B049')
def _silent_tail():
    t = fresh()
    try:
        # voice-b032-01 hadi: speech ends 2.52, file 2.96; len 2.60 cuts only silence
        edit(t, _frag_with('B032'), lambda d: clip(d, 'voice-b032-01').update(len=2.60))
        errs, warns, _ = VC.check(os.path.join(t, ROOT_REL))
        ok = (any('voice-b032-01' in w and 'silent tail past window' in w for w in warns)
              and not any('voice-b032-01 [hadi]' in e and 'speech past window' in e for e in errs))
        results.append((ok, '33258 silent tail past window WARN only',
                        '' if ok else f'warns {[w for w in warns if "b032-01" in w]} errs {[e for e in errs if "b032-01" in e]}'))
    finally:
        shutil.rmtree(t, ignore_errors=True)
_silent_tail()


# VC-WIRE-VALIDATOR (rows 51565/53369): planted visual cases (compartments/3) + tree wiring.
# src resolution corpus: plans/context checkout on the machine running staging validation.
os.environ.setdefault('VC_CONTEXT_ROOT', '/home/hatch/workspace/section-zero/polish/plans/context')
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

for ok, name, note in results:
    print(('PASS' if ok else 'FAIL'), name, note if not ok else '')
print(f'{sum(1 for r in results if r[0])}/{len(results)} planted/positive cases pass')
sys.exit(0 if all(r[0] for r in results) else 1)
