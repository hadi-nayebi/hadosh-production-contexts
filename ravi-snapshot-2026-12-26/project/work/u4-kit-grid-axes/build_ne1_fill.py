"""Write unit4-build/spec-rows-NE1-fill.json (U4-KIT-GRID-AXES). Never writes spec/.
  render-slot/cpulock --job U4-KIT-GRID-AXES -- nice -n 15 python3 work/u4-kit-grid-axes/build_ne1_fill.py
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne1_lib as L


def main():
    wf, R = L.word_frames()
    spec = L.load_spec()
    W = lambda b, w: L.word(wf, R, b, w)
    ins = spec['sets.json']['grid']['instance']
    assert ins['name'] == L.GRID_NAME and ins.get('axes') is None and ins['z_axis'] is False, ins
    entries = []
    reason = ('NE-1: size and history axis lines stay while B038-B043 speak about them; leave by shrink (their '
              'lines retract into the hub, the mirror of their centre-out build) f%d-%d in the B044->B045 pause, '
              'before the B045 register builds (f%d), clear of the PA-3 retime stillness %d..%d'
              % (L.EXIT_START, L.EXIT_END, L.REGISTER_WORD, L.RETIME_STILL[0], L.RETIME_STILL[1]))
    entries.append(dict(row='NE-1', target='spec/sets.json', op='set_grid_axes', select={'grid': L.GRID_NAME},
                        was=None, value={'leave': L.EXIT_END, 'exit': 'shrink', 'exit_len': L.SHRINK, 'reason': reason},
                        why='kit grid AXES window (kit/grid_asset.py AXES, arrow_layer GRID_KEYS_SINGLE axes): the two '
                            'principal lines drawn by a second object from the same linked master, own lifetime'))
    for t, kids in L.TAGS.items():
        beat, w = L.PULSE_WORD[t]; wfr = W(beat, w)
        pts = L.tag_points(wfr)
        for i in range(3):
            old = L.channel(spec, t, 'scale', i)
            assert old is not None, (t, i)
            v = {k: old[k] for k in ('action', 'owner_kind', 'owner', 'data', 'path', 'index', 'extend')}
            v.update(source='U4-KIT-GRID-AXES', fix='NE-1', keys=L.flat_keys(pts))
            entries.append(dict(row='NE-1', target='spec/anim.json', op='replace_channel',
                                select={'owner': t, 'path': 'scale', 'index': i}, value=v,
                                was_keys=[k['co'] for k in old['keys']],
                                why='%s held at full size past f93; pulse 1 -> %.2f -> 1 peaking f%d on %s %r (word f%d); '
                                    'shrink f%d-%d with the axis lines' % (t, L.PULSE_PEAK, wfr + L.PEAK_AFTER_WORD,
                                                                           beat, w, wfr, L.EXIT_START, L.EXIT_END)))
    for n in list(L.TAGS) + [k for ks in L.TAGS.values() for k in ks] + list(L.AXIS_EMPTIES):
        was = L.runs(spec, n)
        assert was and was[0][0] == 1 and len(was) == 1, (n, was)
        entries.append(dict(row='NE-1', target='spec/u4-hide-render.json', op='replace_runs', match={'object': n},
                            was=was, value=[[1, L.EXIT_END - 1]],
                            why='drawn until the shrink ends; hidden (keyed Constant hide_render) from f%d' % L.EXIT_END))
    rb = spec['intended-differences.json']['replaced_by']
    for v3 in ('Major axis', 'Major axis.001'):
        entries.append(dict(row='NE-1', target='spec/intended-differences.json', op='set_replaced_by',
                            match={'v3': v3}, was=rb.get(v3), value=[L.AXES_OBJ],
                            why='the v3 flat axis lines are now drawn by the kit AXES object, not the grid object'))
    d = [x for x in spec['intended-differences.json']['differences'] if x['id'] == 'axes-kept-past-f93'][0]
    newobjs = sorted(set(d['objects']) | set(L.TAGS) | {k for ks in L.TAGS.values() for k in ks})
    entries.append(dict(row='NE-1', target='spec/intended-differences.json', op='set_difference_objects',
                        match={'id': 'axes-kept-past-f93'}, was=d['objects'], value=newobjs,
                        why='the tags and their inks/enamels differ from v3 after f23 (held, pulsed, later shrink)'))
    data = {k: wf[k]['words'] for k in ('B038', 'B043')}
    out = dict(
        job='U4-KIT-GRID-AXES', basis='1962-frame build basis (unit4-build/dump), before the GEN retime',
        status='code-done candidate; values for the merge (U4-SPEC-MERGE); never written to spec/ by this job',
        rows=['NE-1'],
        apply={
            'schema': 'entries[] like spec-rows-B-fill.json; every op names its target and is checked against `was`',
            'set_grid_axes': 'sets.json grid.instance["axes"] = value (was = current value, null = absent)',
            'replace_channel': 'same as ROWS-B: drop the (owner,path,index) entry from anim channels/static, append value',
            'replace_runs': 'same as ROWS-A: u4-hide-render.json objects[match.object].runs: assert == was, set value',
            'set_replaced_by': 'intended-differences.json replaced_by[match.v3]: assert == was, set value',
            'set_difference_objects': 'intended-differences.json differences[id==match.id].objects: assert == was, set value',
            'reference_applier': 'work/u4-kit-grid-axes/ne1_lib.py apply_fill(spec, fill) (pure; the proof uses it)',
            'merge_note': 'merge_spec_u4.py lists NE-1 under U4-C1-ROWS-B; it does not read this file yet: add it '
                          '(job U4-KIT-GRID-AXES) with these five ops',
        },
        values=dict(
            exit=dict(start=L.EXIT_START, end=L.EXIT_END, kind='shrink', frames=L.SHRINK,
                      why='first frame of C3 (C2 1-1298 ends with the axes steady); after B044 last word f%d; '
                          'clear of PA-3 1290..1294; gone before SO-3 register f%d; drawn f94-%d matches the declared '
                          'proof of axes-kept-past-f93' % (wf['B044']['words'][-1][0], L.REGISTER_WORD, L.EXIT_END - 1)),
            pulses={t: dict(word=PW, word_frame=W(*PW), peak=W(*PW) + L.PEAK_AFTER_WORD,
                            keys=[list(p) for p in L.tag_points(W(*PW))]) for t, PW in L.PULSE_WORD.items()},
            word_source='work/u4-c1-rows-a/rows_a_lib.word_frames (locked word list %s re-anchored to take onsets, '
                        'residual <= 1 f) -- the Words alignment the decisions cite' % R.WORDS,
            word_frames_data_only=data,
            ne4_frames_data_only={w: W('B043', w) for w in ('size', 'history', 'speed')},
            speed_pulse_note='B038 "Speed changes" (Speed f%d): the speed axis is the story asset B036 | Speed axis, '
                             'not a grid axis; not in this fill' % W('B038', 'Speed'),
        ),
        entries=entries)
    json.dump(out, open(L.FILL, 'w'), indent=1, ensure_ascii=False)
    print('wrote', L.FILL, 'entries', len(entries), {op: sum(1 for e in entries if e['op'] == op) for op in
                                                     sorted({e['op'] for e in entries})})


if __name__ == '__main__':
    main()
