"""Run from system/ with python3 capture/test_speech.py. Uses in-memory copies only."""
import copy
import json
import unittest

if __package__:
    from . import scene_include, scene_sequence
    from .test_composition import FILM, capture, player
else:
    import scene_include, scene_sequence
    from test_composition import FILM, capture, player


def fixtures():
    """Two cue-aligned versions and a separate sound effect covering the join."""
    return {
        'sequence': {'speech_policy': 'sequential'},
        'voice_modes': {'default': 'main', 'modes': {'main': {'order': ['a']},
                                                      'alt': {'order': ['missing', 'b', 'a']}}},
        'beats': [{'id': key, 'timing': {'dur_s': 1}} for key in ('first', 'second')],
        'assets': {'short': {'dur_s': 2, 'speech_s': [0.1, 0.95]},
                   'long': {'dur_s': 2, 'speech_s': [0.1, 1.1]},
                   'fx': {'dur_s': 1}},
        'audio': [{'id': 'one', 'beat': 'first', 'at': 0, 'asset': 'short',
                   'voices': {'a': 'short', 'b': {'asset': 'long'}}},
                  {'id': 'chime', 'beat': 'first', 'at': 0.5, 'asset': 'fx'},
                  {'id': 'two', 'beat': 'second', 'at': 0, 'asset': 'short',
                   'voices': {'a': 'short'}}]
    }


class SpeechTest(unittest.TestCase):
    def rejected(self, spec, detail):
        for run in (player, capture):
            with self.subTest(run=run.__name__):
                with self.assertRaises((ValueError, scene_sequence.SequenceError)) as caught:
                    run(copy.deepcopy(spec))
                self.assertIn(detail, str(caught.exception))

    def test_touching_speech_with_overlapping_padding_and_effect(self):
        for run in (player, capture):
            spec = run(fixtures())
            self.assertEqual(len(spec['audio']), 3)
            self.assertEqual(scene_sequence.audit_speech(spec), [])

    def test_only_fallback_take_collides_across_beats(self):
        spec = fixtures()
        spec['audio'][1]['at'] = 0
        spec['audio'][0]['at'] = 0.05
        self.rejected(spec, 'alt: first/one and second/two overlap by 0.050000 s')
        spec['audio'][0]['voices']['b']['len'] = 1.05
        for run in (player, capture):
            run(copy.deepcopy(spec))

    def test_invalid_alternate_take(self):
        for field, value, message in (
            ('sourceStart', -0.1, 'invalid trim'),
            ('len', 3, 'invalid trim'),
            ('sourceStart', 1.2, 'no speech remains')
        ):
            spec = fixtures()
            spec['audio'][0]['voices']['b'][field] = value
            self.rejected(spec, message)
        spec = fixtures()
        spec['assets']['long']['speech_s'] = [0.1, 2.5]
        self.rejected(spec, 'invalid speech_s')
        spec = fixtures()
        spec['audio'][0]['len'] = 1
        self.rejected(spec, 'invalid trim')

    def test_film_edges(self):
        # The first take's 100 ms lead may precede film zero when speech starts at zero.
        spec = fixtures()
        spec['audio'][0]['at'] = -0.01
        self.rejected(spec, 'first/one: speech outside film')
        spec = fixtures()
        spec['audio'][-1]['at'] = 0.2
        self.rejected(spec, 'second/two: speech outside film')

    def test_held_picture_cannot_reach_late_word_pulse(self):
        spec = json.loads(FILM.read_text())
        mount = spec['composition']['units'][3]
        source = mount['source'] = json.loads((FILM.parent / mount['source']['$include']).read_text())
        source['scenes'] = [s for entry in source['scenes']
                            for s in json.loads((FILM.parent / entry['$include']).read_text())]
        beat = next(b for s in source['scenes'] for b in s['beats'] if b['id'] == 'B042')
        clip = next(c for c in beat['clips'] if c['id'] == 'voice-b042')
        # A short move follows speech and shifts the next beat once. A long move
        # used to push the second pulse beyond the picture and into another shot.
        clip['at'] += 0.2
        for run in (player, capture):
            film = run(copy.deepcopy(spec))
            self.assertEqual(film['signals']['pulse-cutter-b042']['at'], 294.588184)
        clip['at'] += 1.8
        self.rejected(spec, 'B042/B042.w07 peak outside shot')

    def test_declared_effect_assets(self):
        spec = fixtures()
        spec['sequence']['sfx_approved'] = ['fx']
        for run in (player, capture):
            run(copy.deepcopy(spec))
        del spec['audio'][0]['voices']
        self.rejected(spec, 'one: unlisted sound effect short')
        spec['sequence']['sfx_approved'] = 'fx'
        self.rejected(spec, 'sfx_approved must list asset IDs')

    def test_effect_alias_requires_same_source_and_digest(self):
        spec = fixtures()
        spec['sequence']['sfx_approved'] = ['fx']
        spec['assets']['fx'].update(src='clip.wav', sha256='a' * 64)
        spec['assets']['alias'] = dict(spec['assets']['fx'])
        spec['audio'][1]['asset'] = 'alias'
        for run in (player, capture):
            run(copy.deepcopy(spec))
        for key in ('src', 'sha256'):
            changed = copy.deepcopy(spec)
            changed['assets']['alias'][key] = 'different'
            self.rejected(changed, 'chime: unlisted sound effect alias')

    def test_trimmed_marker(self):
        if __package__:
            from .test_composition import fixture
        else:
            from test_composition import fixture
        spec = fixture()
        spec['sequence']['speech_policy'] = 'sequential'
        beat = spec['composition']['units'][0]['source']['scenes'][0]['beats'][0]
        clip = beat['clips'][0]
        beat['signals'] = {'hit': {'type': 'pulse', 'at': {'beat': 'a', 'word_id': 'word'}}}
        clip['voices']['en'] = {'asset': 'voice', 'sourceStart': 0.3}
        for run in (player, capture):
            run(copy.deepcopy(spec))
        clip['voices']['en']['sourceStart'] = 0.5
        scene = spec['composition']['units'][0]['source']['scenes'][0]
        visual = scene.pop('visual')
        self.rejected(spec, 'pulse hit: word outside narration trim')
        del beat['signals']
        scene['visual'] = visual
        self.rejected(spec, '@a: word outside narration trim')
        del scene['visual']
        for run in (player, capture):
            run(copy.deepcopy(spec))
        clip['markers'][0]['offset_s'] = 10
        self.rejected(spec, 'invalid marker position in recording')

    def test_real_multiclip_edit(self):
        spec = scene_include.resolve(json.loads(FILM.read_text()), FILM)
        self.assertEqual(spec['sequence'].get('speech_policy'), 'sequential')
        clip = next(c for c in spec['audio'] if c['id'] == 'voice-b032-01')
        clip['at'] += 0.5
        detail = 'ravi: B032/voice-b032-01 and B032/voice-b032-02 overlap by 0.450000 s'
        self.rejected(spec, detail)
        # Reports are available for a dry-run timeline without enabling enforcement.
        del spec['sequence']['speech_policy']
        result = capture(spec)
        errors = scene_sequence.audit_speech(result)
        self.assertEqual(len(errors), 1)
        self.assertIn(detail, errors[0])


if __name__ == '__main__':
    unittest.main()
