"""Long-insert checks for Python capture and the real player. Run in system/."""
import json
import subprocess
import unittest

if __package__:
    from .scene_sequence import SequenceError
    from .test_composition import FILM, SYSTEM, capture, player
else:
    from scene_sequence import SequenceError
    from test_composition import FILM, SYSTEM, capture, player


def spec(extra, repeat=True):
    film = json.loads(FILM.read_text())
    film['composition']['units'][0]['hold_after_s'] = extra
    if repeat is not True:
        file = 'section-zero/soundtrack.json'
        film['$include'].remove(file)
        film.update(json.loads((FILM.parent / file).read_text()))
        fill = film['music']['edits'][1]['fill']
        if repeat is False:
            del fill['repeat']
        elif isinstance(repeat, dict):
            fill['repeat'].update(repeat)
        else:
            fill['repeat'] = repeat
    return film


def segments(film):
    script = """
global.window={};
require('./compiler/v2/audio.js');
const [m,d] = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(window.MuseAudio.musicSegments(m,d)));
"""
    result = subprocess.run(['node', '-e', script], cwd=SYSTEM, text=True, check=True,
                            input=json.dumps([film['music'], film['duration']]), capture_output=True)
    return json.loads(result.stdout)


class ScoreTest(unittest.TestCase):
    def test_grid_repeats(self):
        base = player(spec(0))
        self.assertEqual(base['music'], player(spec(0, False))['music'])
        for extra, count in ((0.5, 0), (80.751297, 0), (80.751298, 1), (100, 1),
                             (546.676845, 3), (546.676846, 4), (600, 4)):
            with self.subTest(extra=extra):
                js, py = player(spec(extra)), capture(spec(extra))
                self.assertEqual(js['music'], py['music'])
                self.assertAlmostEqual(js['duration'], base['duration']+extra)
                mix = js['music']
                self.assertEqual(len(mix['edits']), len(base['music']['edits'])+count)
                self.assertEqual(len(mix['gainKeys']), len(base['music']['gainKeys'])+3*count)
                cue = mix['edits'][2+count]
                self.assertAlmostEqual(cue['at'], base['music']['edits'][2]['at']+extra)
                self.assertAlmostEqual(cue['cue']['out_from'], base['music']['edits'][2]['cue']['out_from']+extra)
                seg = segments(js)
                self.assertEqual(len(seg),len(mix['edits']))
                for i in range(1,len(seg)):
                    self.assertLessEqual(seg[i]['t0'],seg[i-1]['t1'])
                    self.assertLessEqual(seg[i]['f0'] + seg[i]['t1'] - seg[i]['t0'],262.000001)
                for i in range(2,2+count):
                    self.assertGreater(seg[i]['f0'],0)
                    for start,end in zip(seg[i-1]['fout'],seg[i]['fin']):
                        self.assertAlmostEqual(start,end,6)
                    join = mix['edits'][i]['at']
                    self.assertAlmostEqual(join,mix['edits'][1]['at']+(i-1)*44*mix['grid']['bar_s'])
                    self.assertIn([join,0.3548],mix['gainKeys'])

    def test_unsafe_or_missing_repeat(self):
        for repeat in (False, [], {'levels': None}, {'through_bar': 20}, {'through_bar': 75}, {'xfade_beats': 0},
                       {'levels': [[0, 1], [-0.1, 0]]}):
            for run in (player,capture):
                with self.subTest(repeat=repeat,run=run.__name__), self.assertRaisesRegex(
                        (ValueError,SequenceError),'unsafe score repeat|score source exhausted'):
                    run(spec(100, repeat))


if __name__ == '__main__':
    unittest.main()
