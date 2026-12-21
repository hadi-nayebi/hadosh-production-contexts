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
        # Browser-only metadata is derived from these same scene ranges.
        for key, extra in [('beats', ('_scene',)), ('scenes', ('start', 'end'))]:
            rows = [{k: v for k, v in row.items() if k not in extra} for row in js[key]]
            self.assertEqual(rows, py[key], key)

    def test_film(self):
        py = scene_include.load(FILM)
        self.check_timeline(player(json.loads(FILM.read_text())), py)
        self.assertEqual(py['duration'], py['beats'][-1]['end'])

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
