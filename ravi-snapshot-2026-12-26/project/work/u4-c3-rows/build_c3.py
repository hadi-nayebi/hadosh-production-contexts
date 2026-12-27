"""Build U4-C3-ROWS fills from live spec (read-only) + word frames. Writes only the two fill files."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3lib as L

wf = L.word_frames()
fourth = L.word(wf, 'B046', 'fourth')
assert fourth == 1599, fourth
specs = {n: L.spec(n) for n in ('anim.json', 'look.json', 'u4-hide-render.json', 'intended-differences.json')}
hide = specs['u4-hide-render.json']['objects']
entries = []

# --- SO-3 register delay: grow 1304-1323 -> 1324-1343 (B045 take/Move), labels with it
REGISTER = ['Coordinate register', 'Coordinate ink', 'B046 | Make room', 'Ink | ,.003', 'Ink | ,.004',
            'Ink | SIZE.001', 'Ink | HISTORY', 'Ink | SPEED.001', 'Register jaw', 'Bracket',
            'Register jaw.001', 'Bracket.001']
for name in REGISTER:
    runs = hide[name]['runs']
    assert runs and runs[0][0] == 1305, (name, runs)
    entries.append(dict(row='SO-3', op='replace_runs', target='u4-hide-render.json',
                        select=dict(object=name),
                        value=[[1325, runs[0][1]]] + [list(r) for r in runs[1:]],
                        reason='register builds on B045 (take f1324, Move f1326), not in the B044 pause f1305 (SO-3)'))
for idx in range(3):
    c = L.channel(specs, 'anim.json', 'Coordinate register', 'scale', idx)
    assert [k['co'][0] for k in c['keys']] == [1304.0, 1323.0, 1902.0, 1903.0], c['keys']
    v = copy.deepcopy(c); v['keys'] = [L.shift_key(c['keys'][0], 20), L.shift_key(c['keys'][1], 20)] + copy.deepcopy(c['keys'][2:])
    v['source'] = 'U4-C3-ROWS'; v['fix'] = 'U4-C3-ROWS SO-3'
    entries.append(dict(row='SO-3', op='replace_channel', target='anim.json',
                        select=dict(owner='Coordinate register', path='scale', index=idx), value=v,
                        reason='register grow 1324-1343, full on "way" f1342, before size pill f1346'))

# --- BT-2/TW-3 FOURTH indicator: grow 1530-1538 -> 1591-1599 full on "fourth"; hold, shrink 1615-1622
for idx in range(3):
    c = L.channel(specs, 'anim.json', 'B046 | FOURTH underline', 'scale', idx)
    assert [k['co'][0] for k in c['keys']] == [1530.0, 1538.0, 1596.0, 1603.0, 1791.0, 1799.0]
    ks = c['keys']
    v = copy.deepcopy(c)
    v['keys'] = [L.shift_key(ks[0], 61), L.shift_key(ks[1], 61), L.key_at(ks[1], 1615, 1.0),
                 L.shift_key(ks[3], 19), copy.deepcopy(ks[4]), copy.deepcopy(ks[5])]
    v['source'] = 'U4-C3-ROWS'; v['fix'] = 'U4-C3-ROWS BT-2'
    entries.append(dict(row='BT-2', op='replace_channel', target='anim.json',
                        select=dict(owner='B046 | FOURTH underline', path='scale', index=idx), value=v,
                        reason='FOURTH grow 1591-1599 full on B046 "fourth" f1599 (was full f1538, 61f early); '
                               'sibling pattern 8f grow full on word; hold to 1615, shrink to 1622 before B047 f1639; '
                               'second bracket episode 1791-1799 unchanged'))
c = L.channel(specs, 'anim.json', 'B046 | FOURTH underline', 'location', 0)
assert [k['co'][0] for k in c['keys']] == [1530.0, 1538.0, 1554.0, 1799.0]
assert abs(c['keys'][-1]['co'][1] - 0.933) < 1e-6
v = copy.deepcopy(c); v['keys'] = [L.key_at(c['keys'][-1], 1591, c['keys'][-1]['co'][1]), copy.deepcopy(c['keys'][-1])]
v['source'] = 'U4-C3-ROWS'; v['fix'] = 'U4-C3-ROWS BT-2'
entries.append(dict(row='BT-2', op='replace_channel', target='anim.json',
                    select=dict(owner='B046 | FOURTH underline', path='location', index=0), value=v,
                    reason='underline enters at its final slot x=0.933 (make-room widening 1586-1602 opens it); '
                           'no slide while hidden'))
for name in ('B046 | FOURTH underline', 'Indicator | FOURTH'):
    assert hide[name]['runs'] == [[1531, 1602], [1792, 1902]], (name, hide[name]['runs'])
    entries.append(dict(row='BT-2', op='replace_runs', target='u4-hide-render.json',
                        select=dict(object=name), value=[[1592, 1621], [1792, 1902]],
                        reason='presence matches the retimed grow (sibling hide start = word-7)'))

# --- cutter colour: both variants declared; dim (option A, recommended) in main fill
cutter = [p for p in specs['look.json']['params']
          if p['owner'].startswith('Map | cutter | ') and not p['owner'].endswith('| ink')]
assert len(cutter) == 24, len(cutter)
def cutter_entries(variant):
    out = []
    for p in cutter:
        ctx = L.eval_keys(p['keys'], 1298); foc = L.eval_keys(p['keys'], 1299)
        assert abs(ctx - foc) > 0.01, (p['owner'], ctx, foc)
        val = ctx if variant == 'dim' else foc
        tmpl = [k for k in p['keys'] if k['co'][0] == 1299.0][0]
        out.append(dict(row='CUTTER-' + variant.upper(), op='splice_keys', target='look.json',
                        select=dict(owner=p['owner'], path=p['path'], index=p['index']),
                        window=[1299, 1962],
                        value=[L.key_at(tmpl, 1299, val), L.key_at(tmpl, 1962, val)],
                        reason=('option A RECOMMENDED, Hadi decides: cutter stays context through C3 '
                                '(houseboat is the discussed boat B044-B047; no colour pop at the C2/C3 join)'
                                if variant == 'dim' else
                                'option B, Hadi decides: cutter focus as v3 through C3 (pop at join f1299)')))
    return out
entries += cutter_entries('dim')

entries.append(dict(row='BT-2', op='add_difference', target='intended-differences.json', select={},
    value=dict(id='fourth-indicator-on-word', pattern='emphasis lands on its spoken word',
               status='declared U4-C3-ROWS Dec 26 2026 from BT-2/TW-3',
               what='Indicator | FOURTH + underline grow 1591-1599, full on B046 "fourth" f1599 '
                    '(v3 drawn 1531-1602, full f1538); shrink 1615-1622; bracket episode 1792-1902 unchanged',
               span='1531-1622', objects=['Indicator | FOURTH', 'B046 | FOURTH underline'],
               proof='check_c3.py BT-2 per-frame scale/presence on spec copy',
               known_bad='v3 indicator full 61f before its word', compare='judged, never exempted'),
    reason='declared intended difference vs v3'))
entries.append(dict(row='SO-3', op='add_difference', target='intended-differences.json', select={},
    value=dict(id='register-builds-on-b045', pattern='nothing before the story introduces it',
               status='declared U4-C3-ROWS Dec 26 2026 from SO-3',
               what='coordinate register + labels build 1324-1343 on B045 (v3 drawn from f1305 in the B044 pause)',
               span='1305-1343', objects=REGISTER,
               proof='check_c3.py SO-3 per-frame presence/scale on spec copy',
               known_bad='v3 register labels drawn f1305 before B045', compare='judged, never exempted'),
    reason='declared intended difference vs v3'))
entries.append(dict(row='CUTTER-DIM', op='add_difference', target='intended-differences.json', select={},
    value=dict(id='cutter-context-in-c3-option-a', pattern='focus colour = discussed boat',
               status='declared U4-C3-ROWS Dec 26 2026, OPTION A pending Hadi (option B = spec-rows-C3-cutter-focus-fill.json)',
               what='cutter line/edge/tablet/glow stay context colour 1299-1962 (v3 focus; C2 fill steps back '
                    'to focus at f1299). Recommended: houseboat alone is discussed in C3 and dim removes the '
                    'unexplained pop at the chunk join. Hadi decides in CHUNK-NOTES; not decided silently.',
               span='1299-1962', objects=sorted({p['owner'] for p in cutter}),
               proof='check_c3.py CUTTER per-frame both variants on spec copies',
               known_bad='cutter silently focus or dim with no Hadi flag', compare='judged, never exempted'),
    reason='declared option, pending Hadi'))
entries.append(dict(row='F1865', op='requirement', target=None, select={},
    value=dict(owner='U4-GEN-C3',
               requirement='10 v3 dump channels unreadable from f1865 (B001 | LLM#2|body_hash, '
                           'B007 | Google#2|body_hash, Echo | opening#2/fork#2/fork.001#2/junction#2 '
                           'bevel_start+bevel_end) belong to #2 duplicate objects absent from the spec '
                           '(0 hits in anim/look/layout/hide) and are constant before f1865; C3 build needs '
                           'no values for them and must never read the NaN tail as data. Compare treats those '
                           'channels/owners late-unknown from f1865; built-scene values come from the GEN '
                           'evaluated dump only.'),
    reason='evaluated data only; nothing guessed'))
entries.append(dict(row='RIGHT-ANGLE-C3', op='requirement', target=None, select={},
    value=dict(owner='U4-GEN-C3',
               requirement='CHUNK-NOTES flag: right-angle family f1748-1815 (B047 | Right angle.001, '
                           'Right angle.002/.003 + corner extension f1745) sits inside the B047 answer '
                           '("left in this room that\'s perpendicular to all three", words f1750-1802), '
                           'after the trial direction f1643-1779 and the 1.60s pause; census PASS, no timing '
                           'change in this fill. Hadi judges the mark on the watchable chunk.'),
    reason='flag, not a silent change'))

fill = dict(job='U4-C3-ROWS', basis='1962 frames (unit4-build/dump v3), chunk C3 1299-1962; live spec read-only',
            status='fill only; spec/ untouched (C2 building); apply with U4-GEN-C3 after C2 promote, '
                   'refusing on was-value drift (check_c3.py asserts every was value)',
            ops=L.c2lib.OPS, cutter_option='A dim (recommended, pending Hadi); option B in '
            'unit4-build/spec-rows-C3-cutter-focus-fill.json (apply INSTEAD of the CUTTER-DIM entries)',
            entries=entries)
with open(os.path.join(L.U4, 'spec-rows-C3-fill.json'), 'w') as f: json.dump(fill, f, indent=1)
focus = dict(job='U4-C3-ROWS', basis=fill['basis'],
             status='OPTION B only: apply instead of CUTTER-DIM entries in spec-rows-C3-fill.json, '
                    'only if Hadi chooses cutter focus as v3', ops=L.c2lib.OPS,
             entries=cutter_entries('focus'))
with open(os.path.join(L.U4, 'spec-rows-C3-cutter-focus-fill.json'), 'w') as f: json.dump(focus, f, indent=1)
print('entries', len(entries), 'focus entries', len(focus['entries']), 'fourth word', fourth)
print('B047 words', wf['B047']['words'])
print('pause frames', wf['B047']['onset_b'] - wf['B047']['speech_end_a'] - 1)
