"""Run with python3 capture/test_composition.py from the system directory.

Compare the generic player and capture timeline on the authored film and on
small disposable edits. Node is required. No media decoding or rendering here.
"""
import copy
import json
import subprocess
import unittest
from pathlib import Path

if __package__:
    from . import scene_include
else:
    import scene_include


SYSTEM = Path(__file__).resolve().parents[1]
FILM = SYSTEM / 'scenes' / 'section-zero-b001-035.final.json'
PLAYER = """
const fs = require('node:fs'), vm = require('node:vm');
const {pathToFileURL, fileURLToPath} = require('node:url');
const base = pathToFileURL(process.argv[1]).href;
const g = {window:{}, location:{href:base}, URL};
vm.runInNewContext(fs.readFileSync('compiler/v2/player.js','utf8'), g);
const read = url => JSON.parse(fs.readFileSync(fileURLToPath(url), 'utf8'));
g.window.MuseScene.resolveIncludes(JSON.parse(fs.readFileSync(0, 'utf8')), base, read)
  .then(spec => process.stdout.write(JSON.stringify(spec)))
  .catch(e => { console.error(e); process.exitCode = 1; });
"""


def player(spec):
    result = subprocess.run(['node', '-e', PLAYER, str(FILM)], cwd=SYSTEM, text=True,
                            input=json.dumps(spec), capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr)
    return json.loads(result.stdout)


def capture(spec):
    if __package__:
        from . import scene_sequence
    else:
        import scene_sequence
    return scene_sequence.resolve(scene_include.resolve(spec, FILM))


def fixture():
    node = {'id': 'film', 'time': [0, '@unit_end']}
    clip = {'id': 'line', 'asset': 'voice', 'voices': {'en': 'voice'}, 'at': 0.25,
            'markers': [{'id': 'word', 'offset_s': 0.125}]}
    timing = {'src': [8, 10], 'follow': {'clip_id': 'line', 'tail_s': 0.25}}
    a = {'id': 'a', 'timing': timing, 'clips': [clip]}
    b = {'id': 'b', 'timing': {'hold_s': 0.25, 'pause_after_s': 0.125}}
    markers = [['@a', {'word_id': 'word'}], ['@a', {'clip_id': 'line', 'offset_s': 0.5}]]
    scene = {'id': 'cut', 'beats': [a, b], 'hold_after_s': 0.25,
             'visual': {'nodes': [{'id': 'cue', 'time': markers}]}}
    unit = {'unit': {'id': 'unit', 'visual': {'nodes': [node]}}, 'scenes': [scene],
            'assets': {'voice': {'dur_s': 2, 'speech_s': [0.25, 1.5]}}}
    return {'sequence': {'model': 'beat-compartments/1'},
            'voice_modes': {'default': 'mix', 'modes': {'mix': {'order': ['en']}}},
            'composition': {'version': 1, 'units': [{'source': unit, 'hold_after_s': 0.5}]},
            'music': {'gainKeys': [[['b', 0.25], 1]]}}


class CompositionTest(unittest.TestCase):
    def check_timeline(self, js, py):
        for k in ('duration', 'sequence', 'units', 'audio', 'music', 'integration'):
            self.assertEqual(js.get(k), py.get(k), k)
        for key in ('beats', 'scenes', '_layers', 'signals'):
            self.assertEqual(js.get(key), py.get(key), key)

    def test_word_pulse_clocks(self):
        spec = fixture()
        scene = spec['composition']['units'][0]['source']['scenes'][0]
        scene['beats'][1]['words'] = [{'id': 'second', 'onset_s': 0.125}]
        a = {'beat': 'a', 'word_id': 'word'}
        b = {'beat': 'b', 'word_id': 'second', 'offset_s': 0.125}
        spec['signals'] = {'one': {'type': 'pulse', 'at': a},
                           'two': {'type': 'pulse', 'at': [a, b], 'attack': 0.1},
                           'plain': {'type': 'pulse', 'at': [0.5, 1.25]}}
        js, py = player(spec), capture(spec)
        self.check_timeline(js, py)
        self.assertEqual(py['signals']['one']['at'], 8.295)
        self.assertEqual(py['signals']['two']['at'], [8.275, 1.9])
        self.assertEqual(py['signals']['plain']['at'], [0.5, 1.25])

    def test_scene_layers(self):
        spec = fixture()
        scenes = spec['composition']['units'][0]['source']['scenes']
        scenes.insert(0, {'id': 'lead', 'beats': [{'id': 'opening', 'timing': {'hold_s': 3}}]})
        scenes[1]['beats'][0]['visual'] = {'nodes': [{'id': 'local', 'type': 'space3d'}], 'layers': []}
        js, py = player(spec), capture(spec)
        self.check_timeline(js, py)
        unit, cut, beat = py['_layers']
        self.assertEqual((unit['unit'], cut['scene'], beat['beat']), ('unit', 'cut', 'a'))
        self.assertEqual((cut['S'], cut['dur']), (3, 2.875))
        self.assertEqual(cut['nodes'][0]['time'], [0.375, 0.75])
        self.assertEqual(beat['nodes'][0]['_visual']['words'], {'word': 0.375})

    def test_scene_membership(self):
        if __package__:
            from .scene_sequence import SequenceError
        else:
            from scene_sequence import SequenceError
        for span, message in ((['b', 'a'], 'comes after'), (['b', 'c'], 'already belongs'),
                              (['c', 'far'], 'of this film')):
            spec = {'sequence': {'model': 'beat-compartments/1'},
                    'beats': [{'id': i, 'timing': {'hold_s': 1}} for i in 'abc'],
                    'scenes': [{'id': 'first', 'beats': ['a', 'b']}, {'id': 'next', 'beats': span}]}
            for run in (player, capture):
                with self.subTest(span=span, run=run.__name__), self.assertRaisesRegex(
                        (ValueError, SequenceError), message):
                    run(copy.deepcopy(spec))

    def test_outside_scene_anchor(self):
        if __package__:
            from .scene_sequence import SequenceError
        else:
            from scene_sequence import SequenceError
        for anchor in ('@far', ['@far', 0], ['@far', 'beat_end', -0.1]):
            spec = fixture()
            scenes = spec['composition']['units'][0]['source']['scenes']
            scenes.append({'id': 'next', 'beats': [{'id': 'far', 'timing': {'hold_s': 1}}]})
            scenes[0]['visual']['nodes'][0]['time'][1] = anchor
            for run in (player, capture):
                with self.subTest(anchor=anchor, run=run.__name__), self.assertRaisesRegex(
                        (ValueError, SequenceError), 'beat is outside the scene'):
                    run(copy.deepcopy(spec))

    def test_film(self):
        py = scene_include.load(FILM)
        self.check_timeline(player(json.loads(FILM.read_text())), py)
        self.assertEqual(py['duration'], py['beats'][-1]['end'])

    def test_stage_insert_and_local_glow(self):
        spec = json.loads(FILM.read_text())
        for i in (1, 3):
            mount = spec['composition']['units'][i]
            unit = scene_include.resolve(mount['source'], FILM)
            mount['source'] = unit
            for sc in unit['scenes']:
                for j, b in enumerate(sc['beats']):
                    if b['id'] == 'B043':
                        sc['beats'].insert(j+1, {'id':'B043.1', 'timing':{'hold_s':1}})
                    if b['id'] == 'B014':
                        token = next(n for n in b['visual']['nodes'] if n['id']=='u2-twice-token-b014')
                        token['box'][0] += 40
                        b['visual']['adjust'] = {
                            'comparison-galleon-print': {'x': [[0, 0], [1, 50]], 'opacity': .8},
                            'u2-twice-token-b014': {'x': 40}}
        js, py = player(spec), capture(copy.deepcopy(spec))
        self.check_timeline(js, py)
        by_id = {b['id']: b for b in py['beats']}
        hold = by_id['B043.1']
        self.assertAlmostEqual(hold['end']-hold['start'], 1)
        self.assertAlmostEqual(hold['timing']['src'][0], by_id['B043']['timing']['src'][1]-1e-6)
        self.assertEqual(hold['timing']['src'][0], hold['timing']['src'][1])
        self.assertEqual(by_id['B049']['start'], 337.307255)
        glow = next(n for n in by_id['B014']['visual']['nodes'] if n['id']=='u2-twice-pulse-b014')
        self.assertEqual(glow['box'][0], 40)
        linked = by_id['B014']['visual']['adjust']
        self.assertEqual(linked['comparison-galleon-print-contact-shadow'],linked['comparison-galleon-print'])
        self.assertEqual(linked['u2-twice-pulse-b014'],linked['u2-twice-token-b014'])

    def test_holds_and_unit_end(self):
        for extra in (False, True):
            spec = fixture()
            if extra:
                scene = spec['composition']['units'][0]['source']['scenes'][0]
                scene['beats'].append({'id': 'c', 'timing': {'dur_s': 0.0000005}})
            js, py = player(spec), capture(spec)
            self.check_timeline(js, py)
            self.assertEqual(py['duration'], 2.875001 if extra else 2.875)
            self.assertEqual(py['scenes'][0]['visual']['nodes'][0]['time'], [['@a', 0.375], ['@a', 0.75]])
            self.assertEqual(py['music']['gainKeys'], [[2, 1]])
            layer = next(x for x in js['_layers'] if 'unit' in x)
            self.assertEqual(layer, next(x for x in py['_layers'] if 'unit' in x))
            self.assertEqual(layer['nodes'][0]['time'], [0, py['duration']])

    def test_scene_edits(self):
        spec = fixture()
        src = spec['composition']['units'][0]['source']
        scene = src['scenes'][0]
        scene['beats'][0]['signals'] = {'peak': {'type': 'pulse', 'at': {'beat': 'a', 'word_id': 'word'}}}
        keys = {'$joins': [[-0.35, 0], [0, 0.18], [0.35, 0]], 'initial': [[0, 0]]}
        scene['visual']['nodes'].append({'id': 'edge', 'time': ['@scene_start', '@scene_end'],
                                         'tracks': {'opacity': keys, 'x': [[['@scene_first', 0], 0],
                                                                          [['@scene_last', 0.1], 20]]}})
        src['nodes'] = {'stage': [{'id': 'lamp', 'add': [{'requires_beat': 'a', 'signal': 'peak'},
                                                         {'requires_scene': 'absent', 'signal': 'gone'}]}]}
        spec['root'] = {'children': [{'$slot': ['unit', 'stage']}, {'$slot': ['gone', 'slot'], 'optional': True}]}
        js, py = player(spec), capture(spec)
        self.check_timeline(js, py)
        self.assertEqual(py['root'], js['root'])
        self.assertEqual(py['root']['children'], [{'id': 'lamp', 'add': [{'signal': 'peak'}]}])
        self.assertIn('peak', py['signals'])
        node = py['scenes'][0]['visual']['nodes'][1]
        self.assertEqual(node['time'], [['@a', 0], ['@b', 'beat_end']])
        self.assertEqual(node['tracks']['x'], [[['@a', 0], 0], [['@b', 0.1], 20]])
        self.assertEqual(node['tracks']['opacity'][2], [['@b', 0], 0.18])

    def test_invalid_edits(self):
        for name in ('hold', 'duplicate', 'cue', 'follow', 'pause', 'duration', 'conflict',
                     'reverse', 'empty', 'slot', 'repeated', 'moved-pulse'):
            spec = fixture()
            scene = spec['composition']['units'][0]['source']['scenes'][0]
            if name == 'hold':
                scene['hold_after_s'] = -0.5
            elif name == 'duplicate':
                scene['beats'][1]['id'] = 'a'
            elif name == 'cue':
                scene['visual']['nodes'][0]['time'][0][0] = '@b'
            elif name == 'follow':
                scene['beats'][0]['timing']['follow']['clip_id'] = 'absent'
            elif name == 'pause':
                scene['beats'][1]['timing']['pause_after_s'] = -0.01
            elif name == 'duration':
                scene['beats'][1]['timing']['hold_s'] = 0
            elif name == 'conflict':
                scene['beats'][1]['timing']['dur_s'] = 1
            elif name in ('reverse', 'empty'):
                scene['beats'][1]['timing'] = {'src': [2, 1 if name == 'reverse' else 2]}
            elif name == 'slot':
                spec['root'] = {'children': [{'$slot': ['unit', 'missing'], 'optional': True}]}
            elif name == 'repeated':
                spec['composition']['units'][0]['source']['nodes'] = {'stage': []}
                spec['root'] = {'children': [{'$slot': ['unit', 'stage']}] * 2}
            elif name == 'moved-pulse':
                scene['beats'][1]['signals'] = {'peak': {'type': 'pulse', 'at': {'beat': 'a', 'word_id': 'word'}}}
            for run in (player, capture):
                with self.subTest(name=name, run=run.__name__), self.assertRaises(ValueError):
                    run(copy.deepcopy(spec))


if __name__ == '__main__':
    unittest.main()
