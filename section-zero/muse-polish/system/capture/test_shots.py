"""Clock, join and shot checks. Run python3 capture/test_shots.py from system/."""
import copy
import json
import subprocess
import unittest

if __package__:
    from . import scene_include, scene_sequence
    from .test_composition import FILM, SYSTEM, capture, player
else:
    import scene_include, scene_sequence
    from test_composition import FILM, SYSTEM, capture, player


def player_times(seq, times):
    """Use the actual browser clock implementation with no graphics or media."""
    program = """
const fs = require('node:fs'), vm = require('node:vm');
const g = {window:{}, URL};
vm.runInNewContext(fs.readFileSync('compiler/v2/player.js','utf8'),g);
const [seq,times] = JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(times.map(t => g.window.MuseScene.contentTime(seq,t))));
"""
    out = subprocess.run(['node', '-e', program], cwd=SYSTEM, text=True, check=True,
                         input=json.dumps([seq, times]), capture_output=True)
    return json.loads(out.stdout)


def staged():
    rigs = {
        'open': {'origin_s': 10, 'duration_s': 1, 'from': 'A', 'to': 'A'},
        'move': {'origin_s': 11, 'duration_s': 4, 'from': 'A', 'to': 'B',
                 'route': {'at_s': 1, 'duration_s': 2, 'reversible': True}},
        'close': {'origin_s': 20, 'duration_s': 1, 'from': 'B', 'to': 'B'}}
    resource = {'id': 'rig', 'nodes': {'back': [{'id': 'lamp'}]},
                'assets': {'texture': {'dur_s': 3}}, 'tracks': {'shared': [[0, 1]]}}
    curve = {'path': ['tracks', 'camera'], 'segments': [
        {'origin_s': 0.1, 'keys': [[0.2, 0], [1, 4]]}, {'origin_s': 5, 'keys': [[0, 7]]}]}
    plan = {'rigs': rigs, 'resources': [resource], 'curves': [curve], 'blend_s': 0.25,
            'pulses': {'emphasis': {'type': 'pulse'}}, 'exit': 'B'}
    unit = {'id': 'unit', 'visual': {'nodes': [
        {'id': 'wash', 'time': [['@motion/move', 0], '@unit_end']}]}}
    beats = []
    for bid, name in [('a', 'open'), ('b', 'close'), ('c', 'open')]:
        shot = {'rig': name, 'at_s': 0, 'duration_s': 1,
                'from': rigs[name]['from'], 'to': rigs[name]['to']}
        beats.append({'id': bid, 'timing': {}, 'visual': {'shot': shot}})
    source = {'unit': unit, 'scenes': [{'id': 'cut', 'beats': beats}]}
    return {'sequence': {'model': 'beat-compartments/1'}, 'stage_plan': plan,
            'root': {'children': [{'$slot': ['rig', 'back']}]}, 'tracks': {},
            'composition': {'version': 1, 'units': [{'source': source, 'hold_after_s': 0.5}]}}


class ShotTest(unittest.TestCase):
    def check_clock(self, seq, times, expected=None):
        values = [scene_sequence.content_time(seq, t) for t in times]
        self.assertEqual(values, player_times(seq, times))
        if expected is not None:
            self.assertEqual(values, expected)

    def test_half_open_join_and_reverse(self):
        # IEEE 754 gives 0.1 + 0.2 > 0.3. At 0.3 the next frame must win.
        seq = [{'S': 0, 'dur': 0.1, 'src': None},
               {'S': 0.1, 'dur': 0.2, 'src': [3, 3.2]},
               {'S': 0.3, 'dur': 1.5, 'src': [9, 10], 'reverse': True},
               {'S': 1.8, 'dur': 1, 'src': [30, 31]}]
        self.check_clock(seq, [0, 0.1, 0.3, 0.8, 1.3, 1.7, 1.8, 2.3],
                         [None, 3, 10, 9.5, 9, 9, 30, 30.5])

    def test_real_seeks(self):
        film = scene_include.load(FILM)
        seq = film['sequence']['_beats']
        times = [x['S'] for x in seq]
        expected = [x['src'][1 if x.get('reverse') else 0] if x.get('src') else None for x in seq]
        self.check_clock(seq, times, expected)
        self.check_clock(seq, [t + delta for t in reversed(times) for delta in (-1e-6, 0, 1e-6)])

    def test_prepared_capture_matches_direct_load(self):
        # The review server sends a prepared JSON stream to the browser, which
        # resolves it again. Shot transitions must be materialized only once.
        direct = player(json.loads(FILM.read_text()))
        review = player(scene_include.load(FILM))
        for k in ('sequence', 'audio', 'music', 'duration', '_layers', 'signals',
                  'scenes', 'beats', 'root', 'assets', 'spaces'):
            self.assertEqual(review.get(k), direct.get(k), k)

    def check_preparation(self, spec):
        js, py = player(spec), capture(copy.deepcopy(spec))
        for k in ('units', 'scenes', 'beats', 'sequence', 'audio', 'music', 'duration',
                  '_layers', 'signals', 'tracks', 'assets', 'spaces'):
            self.assertEqual(js.get(k), py.get(k), k)
        self.assertNotIn('stage_plan', py)
        return py

    def test_camera_motion_and_resources(self):
        py = self.check_preparation(staged())
        self.assertEqual(py['tracks'], {'camera': [[0.3, 0], [1.1, 4], [5, 7]], 'shared': [[0, 1]]})
        self.assertEqual(py['root']['children'], [{'id': 'lamp'}])
        self.assertEqual(py['assets']['texture']['dur_s'], 3)
        self.assertEqual(py['signals']['emphasis']['at'], [])
        self.assertEqual(py['duration'], 9.5)
        self.assertEqual(py['_layers'][0]['nodes'][0]['time'], [1, 9.5])
        seq = py['sequence']['_beats']
        self.assertEqual([x['S'] for x in seq], [0, 1, 3, 4, 6, 7.5])
        self.assertEqual(seq[3]['src'], [12, 14])
        self.assertTrue(seq[3]['reverse'])
        self.assertTrue(all(x['blend_s'] == 0.25 for x in seq[1:]))
        self.check_clock(seq, [0, 1, 2, 3, 4, 5, 6, 7.25, 7.5, 9.5],
                         [10, 12, 13, 20, 14, 13, 10, 11, 12, 14])
        self.assertFalse(any('shot' in b.get('visual', {}) for b in py['beats']))

    def test_edit_real_units(self):
        # The opening can follow the tray, requiring both directions of the push.
        film = json.loads(FILM.read_text())
        units = film['composition']['units']
        units[0], units[1] = units[1], units[0]
        swapped = self.check_preparation(film)
        bridges = [b for b in swapped['beats'] if 'bridge' in b]
        self.assertEqual([b['timing'].get('reverse', False) for b in bridges], [True, False])
        seq = swapped['sequence']['_beats']
        self.check_clock(seq, [b['start'] + dt for b in bridges for dt in (0, 1)],
                         [41.25, 40.25, 38.6, 39.6])
        # Removing unit four must not consume unit three's authored pause.
        units[0], units[1] = units[1], units[0]
        units.pop()
        cut = self.check_preparation(film)
        self.assertEqual(next(b for b in cut['beats'] if b['id'] == 'B033')['timing']['pause_after_s'], 0.4)
        tail = [b for b in cut['beats'] if 'bridge' in b]
        self.assertEqual([b['bridge']['to'] for b in tail], ['table', 'screen'])
        self.assertTrue(all('pause_after_s' not in b['timing'] for b in tail))

    def test_bad_shots(self):
        for case in ('unknown', 'duplicate', 'negative', 'duration', 'endpoints', 'missing-edge',
                     'illegal-reverse', 'override', 'descending', 'missing-path', 'unsafe-path',
                     'duplicate-curve', 'missing-pulse', 'duplicate-slot', 'duplicate-resource'):
            spec = staged()
            plan = spec['stage_plan']
            source = spec['composition']['units'][0]['source']
            beat = source['scenes'][0]['beats'][0]
            shot = beat['visual']['shot']
            curve = plan['curves'][0]
            if case == 'unknown':
                shot['rig'] = 'missing'
            elif case == 'duplicate':
                beat['timing']['src'] = [1, 2]
            elif case == 'negative':
                shot['at_s'] = -1
            elif case == 'duration':
                shot['duration_s'] = 2
            elif case == 'endpoints':
                shot['to'] = 'B'
            elif case == 'missing-edge':
                plan['rigs']['move']['route']['reversible'] = False
            elif case == 'illegal-reverse':
                shot['reverse'] = True
            elif case == 'override':
                beat['timing']['reverse'] = True
            elif case == 'descending':
                curve['segments'][1]['origin_s'] = 0
            elif case == 'missing-path':
                curve['path'][0] = 'absent'
            elif case == 'unsafe-path':
                curve['path'][-1] = 'constructor'
            elif case == 'duplicate-curve':
                spec['tracks']['camera'] = []
            elif case == 'missing-pulse':
                beat['hits'] = {'unknown': {'word_id': 'word'}}
            elif case == 'duplicate-slot':
                source['unit']['id'] = 'rig'
                source['nodes'] = {'back': []}
            elif case == 'duplicate-resource':
                plan['resources'].append({'id': 'rig'})
            for run in (player, capture):
                with self.subTest(case=case, run=run.__name__), self.assertRaises(ValueError):
                    run(copy.deepcopy(spec))


    def test_adjust_shared_prop(self):
        spec = staged()
        target = spec['stage_plan']['resources'][0]['nodes']['back'][0]
        target.update(type='image', asset='texture')
        props = {'x': [[0, -5], [0.5, 20]], 'y': -8, 'scale': 1.5, 'angle': -30,
                 'opacity': [[0, 0], [1, 1]], 'asset': 'other'}
        spec['assets'] = {'other': {}}
        beat = spec['composition']['units'][0]['source']['scenes'][0]['beats'][0]
        beat['visual']['adjust'] = {'lamp': props}
        py = self.check_preparation(spec)
        self.assertEqual(py['beats'][0]['visual']['adjust'], {'lamp': props})
        self.assertEqual(py['root']['children'][0]['asset'], 'texture')
        self.assertFalse(any('adjust' in b.get('visual', {}) for b in py['beats'][1:]))

    def test_invalid_props_and_tracks(self):
        for case in ('unknown', 'ambiguous', 'scale', 'opacity', 'missing-asset', 'replacement',
                     'wrong-target', 'frames', 'time', 'unknown-prop', 'stage-order', 'signal'):
            spec = staged()
            nodes = spec['stage_plan']['resources'][0]['nodes']['back']
            nodes[0].update(type='image', asset='texture')
            beat = spec['composition']['units'][0]['source']['scenes'][0]['beats'][0]
            props = {'x': 1}
            beat['visual']['adjust'] = {'lamp': props}
            if case == 'unknown':
                nodes[0]['id'] = 'other'
            elif case == 'ambiguous':
                nodes.append({'id': 'lamp'})
            elif case == 'scale':
                props['scale'] = 0
            elif case == 'opacity':
                props['opacity'] = [[0, 1], [1, -0.1]]
            elif case == 'missing-asset':
                nodes[0]['asset'] = 'missing'
            elif case == 'replacement':
                props['asset'] = 'missing'
            elif case == 'wrong-target':
                nodes[0]['type'] = 'group'
                props['asset'] = 'texture'
            elif case == 'frames':
                nodes[0]['frames'] = ['texture']
                props['asset'] = 'texture'
            elif case == 'time':
                props['angle'] = [[1, 0], [1, 2]]
            elif case == 'unknown-prop':
                props['wrong'] = 2
            elif case == 'stage-order':
                nodes[0]['tracks'] = {'x': [[1, 5], [0, 8]]}
            elif case == 'signal':
                nodes[0]['signal'] = 'missing'
            for run in (player, capture):
                with self.subTest(case=case, run=run.__name__), self.assertRaises(ValueError):
                    run(copy.deepcopy(spec))

    def test_route_coverage(self):
        # This rig spans 0–4, with required motion at 1–3. Both ends must survive.
        for start, length, valid in ((1, 2, True), (0, 4, True), (1.1, 2, False), (0, 2.9, False)):
            spec = staged()
            beat = spec['composition']['units'][0]['source']['scenes'][0]['beats'][0]
            beat['visual']['shot'] = {'rig': 'move', 'from': 'A', 'to': 'B',
                                      'at_s': start, 'duration_s': length}
            if valid:
                self.assertEqual(self.check_preparation(spec)['beats'][0]['end'], length)
            else:
                for run in (player, capture):
                    with self.subTest(start=start, run=run.__name__), self.assertRaisesRegex(ValueError, 'motion cut short'):
                        run(copy.deepcopy(spec))
        for start, length in ((-1, 2), (1, 0), (1, 4)):
            spec = staged()
            spec['stage_plan']['rigs']['move']['route'].update(at_s=start, duration_s=length)
            for run in (player, capture):
                with self.subTest(start=start, run=run.__name__), self.assertRaises(ValueError):
                    run(copy.deepcopy(spec))

    def test_motion_duration(self):
        for rule in ('duration', 'follow'):
            spec = staged()
            beat = spec['composition']['units'][0]['source']['scenes'][0]['beats'][0]
            beat['visual']['shot'] = {'rig': 'move', 'from': 'A', 'to': 'B', 'at_s': 1, 'duration_s': 2}
            if rule == 'duration':
                beat['timing'] = {'dur_s': 1.5, 'pause_after_s': 1}
            else:
                spec['assets'] = {'take': {'dur_s': 2, 'speech_s': [0, 1.5]}}
                beat['clips'] = [{'id': 'clip', 'asset': 'take', 'at': 0}]
                beat['timing'] = {'follow': {'clip_id': 'clip', 'tail_s': 0}, 'pause_after_s': 1}
            for run in (player, capture):
                with self.subTest(rule=rule, run=run.__name__), self.assertRaisesRegex(ValueError, 'motion cut short'):
                    run(copy.deepcopy(spec))
            if rule == 'duration':
                beat['timing']['dur_s'] = 2
            else:
                beat['timing']['follow']['tail_s'] = 0.5
            self.assertEqual(self.check_preparation(spec)['beats'][0]['end'], 3)


if __name__ == '__main__':
    unittest.main()
