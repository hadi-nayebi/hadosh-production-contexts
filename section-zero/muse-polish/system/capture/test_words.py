"""Run from system/ with python3 capture/test_words.py. No media or network needed."""
import json
import math
import unittest

if __package__:
    from . import scene_include
    from .test_composition import FILM, SYSTEM, player
else:
    import scene_include
    from test_composition import FILM, SYSTEM, player


class WordTimingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.film = scene_include.load(FILM)
        entry = json.loads(FILM.read_text())
        cls.js = player(entry)
        cls.beats = {b['id']: b for b in cls.film['beats'] if b.get('unit') in ('U01', 'U02', 'U03', 'U04')}
        cls.files = {}
        cls.units = [scene_include.resolve(mount['source'], FILM)
                     for mount in entry['composition']['units']]
        for source in cls.units:
            for scene in source['scenes']:
                for b in scene['beats']:
                    if b['id'] in cls.files:
                        raise ValueError('Duplicate beat ' + b['id'])
                    cls.files[b['id']] = b

    def test_mounted_scene_order(self):
        self.assertEqual([s['unit']['id'] for s in self.units], ['U01', 'U02', 'U03', 'U04'])
        scenes = [scene for unit in self.units for scene in unit['scenes']]
        self.assertEqual(len(scenes), 20)
        self.assertTrue(all('$include' not in scene and scene['beats'] for scene in scenes))
        self.assertEqual([s['id'] for s in scenes], [s['id'] for s in self.film['scenes'][:20]])
        self.assertEqual(list(self.files), list(self.beats))

    def test_independent_scene_files(self):
        """In this cut each scene has one file and one mounting unit."""
        paths = set()
        mounts = json.loads(FILM.read_text())['composition']['units']
        for mount, source in zip(mounts, self.units):
            unit = json.loads((FILM.parent / mount['source']['$include']).read_text())
            for entry, scene in zip(unit['scenes'], source['scenes'], strict=True):
                path = (FILM.parent / entry['$include']).resolve()
                self.assertNotIn(path, paths)
                paths.add(path)
                record, = json.loads(path.read_text())
                self.assertEqual(record['id'], scene['id'])
        self.assertEqual(len(paths), 20)

    def test_default_take_coverage(self):
        """The reference cut has 55 narrated clips and 951 words in 49 beats."""
        modes = self.film['voice_modes']
        order = modes['modes'][modes['default']]['order']
        js = {b['id']: b for b in self.js['beats']}
        seen = set()
        count = 0
        for bid, beat in self.beats.items():
            words = beat['words']
            self.assertEqual(words, js[bid]['words'], bid)
            self.assertEqual([w['word'] for w in words], beat['written']['narration'].split(), bid)
            resolved = []
            for clip in self.files[bid]['clips']:
                if 'voices' not in clip:
                    self.assertNotIn('markers', clip)
                    continue
                count += 1
                take = next(clip['voices'][k] for k in order if clip['voices'].get(k))
                asset = self.film['assets'][take if isinstance(take, str) else take['asset']]
                self.assertTrue(clip['markers'], clip['id'])
                for m in clip['markers']:
                    self.assertNotIn(m['id'], seen)
                    seen.add(m['id'])
                    onset = clip['at'] + m['offset_s']
                    self.assertTrue(math.isfinite(onset) and 0 <= onset < beat['end']-beat['start'], m)
                    # Some reference onsets were rounded to the nearest millisecond.
                    self.assertTrue(-0.0005 <= m['offset_s'] < asset['dur_s']-asset['speech_s'][0], m)
                    # These four word pairs share a cue in the reference edit.
                    if resolved:
                        previous = resolved[-1]['onset_s']
                        if m['id'] in {'B013.w07', 'B017.w12', 'B029.w08', 'B029.w21'}:
                            self.assertGreaterEqual(round(onset, 9), previous, m)
                        else:
                            self.assertGreater(round(onset, 9), previous, m)
                    resolved.append({'id': m['id'], 'word': m['word'], 'onset_s': round(onset, 9)})
            self.assertEqual(resolved, words, bid)
        self.assertEqual((len(self.beats), count, len(seen)), (49, 55, 951))

    def test_alternate_onsets(self):
        """Check every authored alternative against both compiled timelines."""
        expected = {}
        takes = set()
        for bid, b in self.files.items():
            for clip in b['clips']:
                for marker in clip.get('markers', []):
                    for name, dt in marker.get('take_offsets_s', {}).items():
                        takes.add(name)
                        source = self.film['assets'][name]
                        self.assertTrue(0 <= dt < source['speech_s'][1] - source['speech_s'][0])
                        expected.setdefault(bid, {})[marker['id']] = round(clip['at'] + dt, 9)
        self.assertEqual((len(takes), sum(map(len, expected.values()))), (15, 183))
        for spec in (self.film, self.js):
            self.assertEqual(spec['_voice_onsets'], {'ravi': expected})

    def test_new_markers_against_recordings(self):
        """Use the WAV clock of each selected take, including four alternate readings."""
        evidence = json.loads((SYSTEM / 'tests/word-takes.json').read_text())
        voice = self.film['voice_modes']
        authored = {c['id']: c for b in self.files.values() for c in b['clips']}
        capture = {c['id']: c for c in self.film['audio']}
        player_audio = {c['id']: c for c in self.js['audio']}
        before_trim = []
        total = 0
        for cid, expected in evidence.items():
            clip = capture[cid]
            self.assertEqual(clip, player_audio[cid])
            markers = authored[cid]['markers']
            bid, first = expected['first_word'].rsplit('.w', 1)
            self.assertEqual(clip['beat'], bid)
            self.assertEqual([m['word'] for m in markers], expected['transcript'].split(), cid)
            self.assertEqual([m['id'] for m in markers],
                             [f'{bid}.w{int(first)+i:02}' for i in range(len(markers))], cid)
            selected = {mode: next(k for k in cfg['order'] if clip['voices'].get(k))
                        for mode, cfg in voice['modes'].items()}
            takes = {k: clip['voices'][k] for k in selected.values()}
            self.assertEqual({t['asset'] for t in takes.values()}, expected['takes'].keys(), cid)
            for key, take in takes.items():
                name = take['asset']
                record = expected['takes'][name]
                asset = self.film['assets'][name]
                self.assertEqual(asset['sha256'], record['sha256'], name)
                on, off = asset['speech_s']
                trim = take.get('sourceStart', clip.get('sourceStart', 0))
                stop = trim + take.get('len', asset['dur_s'] - trim)
                beat = self.beats[bid]
                self.assertEqual(len(markers), len(record['wav_s']), name)
                total += len(markers)
                for m, wav in zip(markers, record['wav_s']):
                    tag = name + '/' + m['id']
                    dt = m['offset_s'] if key == selected[voice['default']] else m['take_offsets_s'][name]
                    self.assertAlmostEqual(wav, on + dt, places=6, msg=tag)
                    if wav < trim:
                        before_trim.append((tag, trim, wav))
                    self.assertTrue(on <= wav < min(stop, off), tag)
                    film_s = take['time'][0] + wav - trim
                    self.assertTrue(beat['start'] <= film_s < min(beat['end'], take['time'][1]), tag)
                    self.assertAlmostEqual(film_s, beat['start'] + clip['at'] + wav - on,
                                           delta=1.1e-6, msg=tag)
        self.assertEqual((len(evidence), total), (23, 440))
        # Preserve the known inherited cut into “Move” pending a separate audio decision.
        self.assertEqual(before_trim, [('ravi-b018/B018.w01', 0.175, 0.05)])

    def test_visual_word_references_and_multiclip_ids(self):
        for bid, beat in self.beats.items():
            ids = {w['id'] for w in beat['words']}
            visual = beat.get('visual', {})
            for item in visual.get('landings', []):
                if 'word' in item:
                    self.assertIn(item['word'], ids)
            pulses = visual.get('pulses', [])
            for item in pulses if isinstance(pulses, list) else pulses.get('mentions', []):
                if 'word_id' in item:
                    self.assertIn(item['word_id'], ids)
        for bid, starts in [('B032', (1, 10, 19, 27, 33)), ('B033', (1, 7, 12))]:
            clip_ids = [c['markers'][0]['id'] for c in self.files[bid]['clips'] if 'voices' in c]
            self.assertEqual(clip_ids, [f'{bid}.w{n:02}' for n in starts])

    def test_current_pulses_have_one_active_take(self):
        """A new alternate read on a pulsed word needs its own sync review."""
        modes = self.film['voice_modes']['modes'].values()
        checked = 0
        for name, pulse in self.js['signals'].items():
            if pulse.get('type') != 'pulse' or '_at_anchor' not in pulse:
                continue
            refs = pulse['_at_anchor']
            for ref in refs if isinstance(refs, list) else [refs]:
                if ref['beat'] not in self.beats:
                    continue
                checked += 1
                clips = self.files[ref['beat']]['clips']
                clip = next(c for c in clips if any(w['id'] == ref['word_id'] for w in c.get('markers', [])))
                takes = [next(clip['voices'][k] for k in mode['order'] if clip['voices'].get(k)) for mode in modes]
                assets = {v if isinstance(v, str) else v['asset'] for v in takes}
                self.assertEqual(len(assets), 1, f'Check per-take sync for {name} on {clip["id"]}')
        self.assertEqual(checked, 18)


if __name__ == '__main__':
    unittest.main()
