"""Tests for kit/drawn_opacity.py (KIT-DRAWN-OPACITY, Dec 26 2026).

Property test over the dimensions manifest
(kit/drawn_opacity_dimensions.json): fade mechanism {sz_fade, presence
only, scale only, none} x element kind {text, card, label, arrow,
leader} x control channel {present, missing} x scale state {settled,
pulse peak, growing x, growing y}, each cell asserted against opacity
computed independently here from the factors. Known-bads from the job:
text dissolving via sz_fade read as drawn; faded card under visible
text read open; fade member with missing control channel accepted.
Live reference: Unit 2 GEN dump + spec/fades.json (walnut cover enter
f1453-1468, member opacity == 1 - control sz_fade read independently
from the channel), Unit 3 GEN C1 dump (sticker canoe exit f126-146),
Unit 3 v6 dump (no sz_fade channels: presence x scale only).
Run from the project root: python3 kit/test_drawn_opacity.py
(heavy: reads dump columns in chunks; run under cpulock).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import drawn_opacity as DO  # noqa: E402

fails = []


def _try_opacity(el):
    try:
        DO.drawn_opacity(el, 10)
        return True
    except Exception:
        return False


def expect(name, good, detail=''):
    print(('PASS ' if good else 'FAIL ') + name +
          ('' if good else '  ' + str(detail)))
    if not good:
        fails.append(name)


def expect_refusal(name, fn, needle):
    try:
        fn()
    except DO.DrawnOpacityError as exc:
        expect(name, needle in str(exc), exc)
        return
    expect(name, False, 'no refusal')


# ---- property test over the dimensions ---------------------------------
KINDS = ('text', 'card', 'label', 'arrow', 'leader')
# scale state -> (scales, full_scale, independent fraction)
SCALE_STATES = {
    'settled': ((2.0, 1.0), (2.0, 1.0), 1.0),
    'pulse peak': ((2.084, 1.042), (2.0, 1.0), 1.042),
    'growing x': ((1.0, 1.0), (2.0, 1.0), 0.5),
    'growing y': ((2.0, 0.25), (2.0, 1.0), 0.25),
}
cells = 0
for kind in KINDS:
    for state, (scales, full, frac) in SCALE_STATES.items():
        base = {'name': '%s | el' % kind, 'pres': 1, 'scales': scales,
                'full_scale': full}
        # none: no fade group, shown, at scale fraction
        got = DO.drawn_opacity(dict(base, sz_fade=None), 10)
        cells += 1
        if abs(got - frac) > 1e-12:
            expect('cell none/%s/%s' % (kind, state), False, got)
        # scale only is the same cell (fraction < 1 states); presence
        # only: hidden is 0 whatever the other factors say
        got = DO.drawn_opacity(dict(base, pres=0, sz_fade=0.0), 10)
        cells += 1
        if got != 0.0:
            expect('cell presence/%s/%s' % (kind, state), False, got)
        # sz_fade mechanism at three points of the dissolve
        for sz in (0.0, 0.5, 1.0):
            got = DO.drawn_opacity(dict(base, sz_fade=sz), 10)
            cells += 1
            if abs(got - frac * (1.0 - sz)) > 1e-12:
                expect('cell sz_fade/%s/%s/%s' % (kind, state, sz),
                       False, got)
expect('property cells: mechanism x kind x scale state (%d cells)'
       % cells, not fails)

# Known-bads (job claim_proof), scalar form.
expect('known-bad: text dissolving via sz_fade is not drawn',
       DO.drawn_opacity({'name': 'Ink | x', 'pres': 1,
                         'scale_fraction': 1.0, 'sz_fade': 1.0}, 5) == 0.0)
expect('known-bad: card dissolved out reads closed under visible text',
       DO.drawn_opacity({'name': 'Card | x', 'pres': 1,
                         'scale_fraction': 1.0, 'sz_fade': 0.97}, 5) < 0.05
       and DO.drawn_opacity({'name': 'Ink | x', 'pres': 1,
                             'scale_fraction': 1.0,
                             'sz_fade': None}, 5) == 1.0)
expect('y-only card grow reads (both axes)',
       DO.drawn_opacity({'name': 'Card | x', 'pres': 1,
                         'scales': (1.0, 0.4), 'full_scale': 1.0,
                         'sz_fade': None}, 5) == 0.4)
expect_refusal('colour alpha is not an input',
               lambda: DO.drawn_opacity(
                   {'name': 'Ink | x', 'pres': 1, 'scale_fraction': 1.0,
                    'col_alpha': 0.0}, 5), 'col_alpha')
expect_refusal('NaN sz_fade refuses',
               lambda: DO.drawn_opacity(
                   {'name': 'Ink | x', 'pres': 1, 'scale_fraction': 1.0,
                    'sz_fade': float('nan')}, 5), 'sz_fade')
expect_refusal('bool pres refuses',
               lambda: DO.drawn_opacity(
                   {'name': 'Ink | x', 'pres': True,
                    'scale_fraction': 1.0}, 5), 'pres')
expect_refusal('pres 255 refuses',
               lambda: DO.drawn_opacity(
                   {'name': 'Ink | x', 'pres': 255,
                    'scale_fraction': 1.0}, 5), '255')
expect_refusal('no scale declared refuses (never assume full size)',
               lambda: DO.drawn_opacity({'name': 'Ink | x', 'pres': 1}, 5),
               'scale')

# Settled scale: modal, never pulse peak, never grow-dragged mean.
expect('settled_scale ignores pulse peak',
       DO.settled_scale([1.0] * 100 + [1.042] * 6
                        + [i / 16 for i in range(1, 16)]) == 1.0)
expect('settled_scale tie takes full size reached',
       DO.settled_scale([0.6, 1.0]) == 1.0)
expect('settled_scale empty is 0', DO.settled_scale([]) == 0.0)

# Fade control map.
spec = {'groups': [
    {'id': 'F1', 'control': 'Ctl', 'members': ['Ctl', 'Mem'],
     'kind': 'exit', 'first': 1, 'last': 9},
    {'id': 'F2', 'control': 'Ctl', 'members': ['Mem'],
     'kind': 'enter', 'first': 20, 'last': 29}]}
expect('control map: member and control -> control',
       DO.fade_control_map(spec) == {'Ctl': 'Ctl', 'Mem': 'Ctl'})
expect_refusal('children_recursive without parents refuses',
               lambda: DO.fade_control_map({'groups': [
                   {'id': 'F', 'control': 'Ctl',
                    'members': 'children_recursive'}]}), 'parents')
expect('children_recursive expands through parents',
       DO.fade_control_map({'groups': [{'id': 'F', 'control': 'Ctl',
                                        'members': 'children_recursive'}]},
                           parents={'Ctl': None, 'Kid': 'Ctl',
                                    'Grand': 'Kid', 'Other': None})
       == {'Ctl': 'Ctl', 'Kid': 'Ctl', 'Grand': 'Ctl'})
expect_refusal('two controls claiming one element refuses',
               lambda: DO.fade_control_map({'groups': [
                   {'id': 'A', 'control': 'C1', 'members': ['Mem']},
                   {'id': 'B', 'control': 'C2', 'members': ['Mem']}]}),
               'two controls')

# ---- DumpOpacity on a synthetic dump -----------------------------------
def synth_dump(channels, ch_values, pres=None, scales=None):
    """2 frames, keys Cam/Card/Ink; Card+Ink scale (1,1) unless scales
    {name: [(sx,sy), (sx,sy)]} given."""
    keys = ['Cam', 'Card', 'Ink']
    mw = np.zeros((2, 3, 12))
    for i, name in enumerate(keys):
        for j in range(2):
            sx, sy = (scales or {}).get(name, [(1, 1), (1, 1)])[j]
            mw[j, i] = [sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, 1, 5]
    header = {'keys': keys, 'frames': [1, 2], 'channels': channels}
    arrays = {'pres': np.array(pres if pres is not None
                               else [[1, 1, 1], [1, 1, 1]], np.uint8),
              'mw': mw,
              'ch': np.array(ch_values, float).reshape(2, len(channels))}
    return header, arrays


fade_spec = {'groups': [{'id': 'F', 'control': 'Card',
                         'members': ['Card'], 'kind': 'exit',
                         'first': 1, 'last': 2}]}
# Card dissolves f1->f2 (sz_fade 0 -> 1) while Ink stays solid: the
# screenshot-11 shape must read card closed, text drawn.
hdr, arr = synth_dump([DO.channel_name('Card')], [[0.0], [1.0]])
d = DO.DumpOpacity(hdr, arr, fades_spec=fade_spec)
op, full, pres = d.series('Card')
expect('synthetic: dissolving card opacity 1 -> 0',
       op == [1.0, 0.0] and full == [1.0, 1.0], (op, full))
op, _, _ = d.series('Ink')
expect('synthetic: unfaded text stays drawn', op == [1.0, 1.0], op)
# Missing control channel: refused by name, never read solid.
hdr, arr = synth_dump([], np.zeros((2, 0)))
expect_refusal('known-bad: fade member, control channel missing',
               lambda: DO.DumpOpacity(hdr, arr,
                                      fades_spec=fade_spec).series('Card'),
               'no channel')
# Own channel but no declared group: refused by name.
hdr, arr = synth_dump([DO.channel_name('Ink')], [[0.0], [0.5]])
expect_refusal('undeclared sz_fade channel refuses',
               lambda: DO.DumpOpacity(hdr, arr).series('Ink'),
               'no fade group')
# Member reads the CONTROL channel, not its own driven copy.
member_spec = {'groups': [{'id': 'F', 'control': 'Card',
                           'members': ['Ink'], 'kind': 'exit',
                           'first': 1, 'last': 2}]}
hdr, arr = synth_dump([DO.channel_name('Card'), DO.channel_name('Ink')],
                      [[0.25, 0.9], [0.75, 0.9]])
op, _, _ = DO.DumpOpacity(hdr, arr, fades_spec=member_spec).series('Ink')
expect('member opacity from control channel, not own copy',
       op == [0.75, 0.25], op)
# pres 255 and NaN sz_fade refuse by name.
hdr, arr = synth_dump([], np.zeros((2, 0)),
                      pres=[[1, 1, 255], [1, 1, 1]])
expect_refusal('dump pres 255 refuses',
               lambda: DO.DumpOpacity(hdr, arr).series('Ink'), '255')
hdr, arr = synth_dump([DO.channel_name('Card')],
                      [[0.0], [float('nan')]])
expect_refusal('dump NaN sz_fade refuses',
               lambda: DO.DumpOpacity(hdr, arr,
                                      fades_spec=fade_spec).series('Card'),
               'not finite')
# Pulse peak in the dump does not become full_scale.
hdr, arr = synth_dump([], np.zeros((2, 0)),
                      scales={'Ink': [(1.042, 1.042), (1.0, 1.0)]})
# (2 frames tie at modal: larger wins by design; use declared settled)
op, full, _ = DO.DumpOpacity(hdr, arr).series('Ink', full_scale=1.0)
expect('declared settled full_scale: pulse reads 1.042, settled 1.0',
       op == [1.042, 1.0] and full == [1.0, 1.0], (op, full))

# ---- live reference: Unit 2 GEN + Unit 3 GEN C1 + v6 --------------------
def load(dirpath, label):
    header = json.load(open(os.path.join(dirpath, label + '.json')))
    shapes = header['shapes']
    arrays = {}
    for field, suffix, dtype in (('pres', 'pres.u8', np.uint8),
                                 ('mw', 'mw.f32', np.float32),
                                 ('ch', 'ch.f32', np.float32)):
        arrays[field] = np.memmap(os.path.join(dirpath,
                                               '%s.%s' % (label, suffix)),
                                  dtype=dtype, mode='r',
                                  shape=tuple(shapes[suffix]))
    return header, arrays


u2_spec = json.load(open(os.path.join(ROOT, 'unit2-build/spec/fades.json')))
header, arrays = load(os.path.join(ROOT, 'unit2-build/dump'), 'gen')
d = DO.DumpOpacity(header, arrays, fades_spec=u2_spec)
group = u2_spec['groups'][0]
member = group['members'][0]
op, full, pres = d.series(member)
# Independent read of the control channel straight from the dump.
ci = header['channels'].index(DO.channel_name(group['control']))
ch = np.asarray(arrays['ch'][:, ci], float)
a, b = group['first'], group['last']          # enter f1453-1468
want = [1.0 - min(1.0, max(0.0, ch[f - 1])) for f in range(a, b + 1)]
got = op[a - 1:b]
# scale fraction of the member is 1 at settled size during the enter;
# allow the scale factor by comparing shape: opacity rises 0 -> ~1.
expect('U2 GEN reference: walnut member opacity follows control enter',
       pres[a - 1] == 1 and got[0] < 0.05 and got[-1] > 0.9
       and all(abs(g - w) < 0.05 for g, w in zip(got, want)),
       (got[:3], got[-3:], want[:3], want[-3:]))
print('U2 member %r full_scale %s opacity f%d %.3f -> f%d %.3f'
      % (member, full, a, got[0], b, got[-1]))
# A Unit 2 text (no fade group, no channel): presence x scale only,
# settled full_scale is the modal scale, pulse peak does not set it.
op, full, pres = d.series('Ink | twice')
expect('U2 GEN text: settled full_scale, drawn at settle',
       max(op) > 0.99 and full[0] > 0, (max(op), full))
print('U2 Ink | twice settled full_scale %s max opacity %.4f'
      % (full, max(op)))

u3_spec = json.load(open(os.path.join(ROOT, 'unit3-build/spec/fades.json')))
header, arrays = load(os.path.join(ROOT, 'unit3-build/dump-gen'), 'gen')
d = DO.DumpOpacity(header, arrays, fades_spec=u3_spec)
op, full, pres = d.series('Canoe | Cut board')   # paper canoe exit 126-146
# sz_fade is 0 at f126 and 1 at f146 (read independently above the
# series in development); opacity at f126 is scale-limited (0.614),
# so assert the product falls to ~0, not the fade alone.
expect('U3 GEN C1: paper canoe member dissolves f126-146',
       op[125] > 0.5 and op[135] < op[125] * 0.6 and op[145] < 0.1,
       (op[125], op[135], op[145]))
print('U3 Canoe | Cut board opacity f126 %.3f -> f146 %.3f'
      % (op[125], op[145]))
# Leader | galleon carries a channel but no fade group declares it.
expect_refusal('U3 GEN: undeclared Leader sz_fade channel refuses',
               lambda: d.series('Leader | galleon'), 'no fade group')

header, arrays = load(os.path.join(ROOT, 'unit3-build/dump'), 'v6')
expect('v6 dump carries no sz_fade channels',
       not any('sz_fade' in c for c in header['channels']))
d = DO.DumpOpacity(header, arrays)
font = next(k for k in header['keys']
            if header['types'].get(k) == 'FONT')
op, full, pres = d.series(font)
expect('v6 element: presence x scale only, drawn somewhere',
       max(op) > 0.9 and all(o == 0.0 for o, p in zip(op, pres)
                             if p == 0), (font, max(op), full))

# Known-bad catalogue over drawn_opacity itself (builder self-probe).
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
from known_bad_shapes import assert_all_fail  # noqa: E402
_base = {'name': 'Ink | x', 'pres': 1, 'scales': [2.0, 1.0],
         'full_scale': [2.0, 1.0], 'sz_fade': 0.0}
_allow = [('missing_vs_empty', 'sz_fade deleted',
           'sz_fade absent/None means no fade group by design; '
           'DumpOpacity refuses a fade-group element whose control '
           'channel is missing (tested above)'),
          ('missing_vs_empty', 'sz_fade set None',
           'same: None is the declared no-fade value'),
          ('set_equality_both_ways', 'sz_fade container/entry deleted',
           'same no-fade declaration')]
for _lab in ('name', 'scales.0', 'scales.1', 'full_scale.0',
             'full_scale.1', 'sz_fade'):
    _allow.append(('proof_not_content_bound',
                   '%s data mutated, proof untouched' % _lab,
                   'mutated element is still drawn; the factors are '
                   'the claim, there is no proof field'))
for _v in ("'FOO'", "'INK | X'", "' Ink | x '", "'Ink | x+x'"):
    _allow.append(('enum_and_spelling', 'name string -> %s' % _v,
                   'name is a label for refusals, no vocabulary'))
for _lab in ('scales.0', 'scales.1', 'full_scale.0', 'full_scale.1'):
    for _x in ('x(1+0.0005)', 'x(1+0.004)'):
        _allow.append(('tolerance_perturbation',
                       '%s value %s' % (_lab, _x),
                       'perturbation inside the drawn threshold'))
try:
    _rep = assert_all_fail(
        lambda el: DO.drawn_opacity(el, 10) > 0.05
        if _try_opacity(el) else False, _base, allow_surviving=_allow,
        allow_not_applicable=['declared_evidence_skipped',
                              'duplicate_keep_last',
                              'identity_swap_count_preserving',
                              'boundary_and_span', 'timestamp_value',
                              'matrix_improper', 'extent_vs_origin'])
    print('PASS known-bad catalogue')
except AssertionError as exc:
    print('FAIL known-bad catalogue: %s' % exc)
    fails.append('known-bad catalogue')

print('\n%s' % ('ALL PASS' if not fails else 'FAILURES: %s' % fails))
sys.exit(1 if fails else 0)
