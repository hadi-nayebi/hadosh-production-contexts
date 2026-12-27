"""Write unit4-build/spec-rows-NE4-pulse-fill.json (U4-NE4-AXIS-PULSES). Never writes spec/.
  render-slot/cpulock --job U4-NE4-AXIS-PULSES -- nice -n 15 python3 work/u4-ne4-pulses/build_fill.py
Base = work/u4-c2-merge-prep/spec-c2 (NE-1 already applied there); word frames read from
spec-rows-NE1-fill.json values.ne4_frames_data_only (measured alignment, U4-KIT-GRID-AXES).
Pulse shape = NE-1/Unit 3: 1 -> 1.12 -> 1, 14 f up + 14 f down, peak word+4 (ne1_lib constants).
Speed: no pulse declared -- see values.speed in the fill (Tag | SPEED not drawn at B043).
"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-kit-grid-axes'))
import ne1_lib as L

BASE = os.path.join(PROJ, 'work', 'u4-c2-merge-prep', 'spec-c2')
OUT = os.path.join(PROJ, 'unit4-build', 'spec-rows-NE4-pulse-fill.json')
TAGS = {'Tag | SIZE': 'size', 'Tag | EARLIER': 'history', 'Tag | RECENT': 'history'}

def main():
    ne1 = json.load(open(os.path.join(PROJ, 'unit4-build', 'spec-rows-NE1-fill.json')))
    words = ne1['values']['ne4_frames_data_only']
    assert words == {'size': 1100, 'history': 1114, 'speed': 1139}, words
    spec = L.load_spec(BASE)
    hide = spec['u4-hide-render.json']['objects']
    layout = json.load(open(os.path.join(BASE, 'layout.json')))['objects']
    # speed evidence, read from the base copy (never assumed)
    speed_runs = hide['Tag | SPEED']['runs']
    speed_chans = [c for c in spec['anim.json']['channels'] + spec['anim.json'].get('static', [])
                   if c['owner'] == 'Tag | SPEED']
    heading = L.channel(spec, 'B036 | Speed heading', 'scale', 0)
    assert speed_runs == [[84, 514]] and not speed_chans, (speed_runs, speed_chans)
    assert layout['Tag | SPEED']['parent'] == 'B036 | Speed heading'
    entries, pulses = [], {}
    for tag, word in TAGS.items():
        wf = words[word]; peak = wf + L.PEAK_AFTER_WORD
        win = [peak - L.PULSE_UP, peak + L.PULSE_DOWN]
        pulses[tag] = dict(word=['B043', word], word_frame=wf, peak=peak, window=win)
        for i in range(3):
            old = L.channel(spec, tag, 'scale', i)
            assert old is not None, (tag, i)
            pts = [(k['co'][0], k['co'][1]) for k in old['keys']]
            assert all(not (win[0] <= f <= win[1]) for f, _ in pts), (tag, pts)  # window empty in base
            new_pts = sorted(pts + [(win[0], 1.0), (peak, L.PULSE_PEAK), (win[1], 1.0)])
            v = {k: old[k] for k in ('action', 'owner_kind', 'owner', 'data', 'path', 'index', 'extend')}
            v.update(source='U4-NE4-AXIS-PULSES', fix='NE-4', keys=L.flat_keys(new_pts))
            entries.append(dict(row='NE-4', target='spec/anim.json', op='replace_channel',
                                select={'owner': tag, 'path': 'scale', 'index': i}, value=v,
                                was_keys=[k['co'] for k in old['keys']],
                                why='%s pulse 1 -> %.2f -> 1 peaking f%d on B043 %r (word f%d, peak word+%d, '
                                    '%d+%d f like NE-1/Unit 3); NE-1 pulse and shrink keys carried unchanged'
                                    % (tag, L.PULSE_PEAK, peak, word, wf, L.PEAK_AFTER_WORD,
                                       L.PULSE_UP, L.PULSE_DOWN)))
        pulses[tag]['keys'] = [[float(f), float(v)] for f, v in
                               sorted([(k['co'][0], k['co'][1]) for k in
                                       L.channel(spec, tag, 'scale', 0)['keys']] +
                                      [(win[0], 1.0), (peak, L.PULSE_PEAK), (win[1], 1.0)])]
    out = dict(
        job='U4-NE4-AXIS-PULSES',
        basis='1962-frame build basis; base work/u4-c2-merge-prep/spec-c2 (NE-1 applied); apply AFTER NE-1 fill',
        status='code-done candidate; values for the C2 merge; never written to spec/ or spec-c2 by this job',
        rows=['NE-4'],
        apply={'schema': 'entries[] same shape as spec-rows-NE1-fill.json',
               'replace_channel': 'drop the (owner,path,index) entry from anim channels/static, append value',
               'reference_applier': 'work/u4-kit-grid-axes/ne1_lib.py apply_fill(spec, fill)',
               'order': 'NE-1 fill first (was_keys carry its B038 pulse + shrink), then this fill'},
        values=dict(
            pulses=pulses,
            word_source='spec-rows-NE1-fill.json values.ne4_frames_data_only (rows_a_lib word alignment)',
            speed=dict(word=['B043', 'speed'], word_frame=words['speed'], pulse=None,
                       declaration='NO PULSE: Tag | SPEED exists in spec but is not drawn at B043, so pulsing '
                                   'it would change nothing the viewer sees; no other speed tag/object pulses '
                                   'in v3/Unit 3, and scaling the story prop B036 | Speed axis is not invented',
                       evidence=dict(tag_runs=speed_runs, tag_anim_channels=len(speed_chans),
                                     tag_parent=layout['Tag | SPEED']['parent'],
                                     parent_scale_keys=[k['co'] for k in heading['keys']],
                                     speed_axis_runs=hide['B036 | Speed axis']['runs']))),
        entries=entries)
    json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False)
    print('wrote', OUT, 'entries', len(entries))
    for t, p in pulses.items():
        print(t, 'word', p['word_frame'], 'peak', p['peak'], 'window', p['window'], 'keys', p['keys'])
    print('speed NO PULSE tag_runs', speed_runs, 'tag_anim_channels', len(speed_chans),
          'parent', layout['Tag | SPEED']['parent'],
          'parent_scale_keys', [k['co'] for k in heading['keys']])

if __name__ == '__main__':
    main()
