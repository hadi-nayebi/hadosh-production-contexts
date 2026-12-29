"""Synthetic clocks and isolated PCM test. No score or prior film required."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import wave

import numpy as np
import review_r3 as review
import sound_r3 as sound


class ScoreClock(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = SimpleNamespace(sound=self.root, prior_timing=self.root/"timing.json",
                                    prior_exit=self.root/"exit.json")
        self.clock = dict(performance="measured", frames=2764, fps=30,
                          sample_rate=48000, samples=2764*1600)
        self.exit = dict(schema="direction.language-exit.v1", from_beat="B086.6",
                         to_beat="B087", frames=2764, fps=30, audio_rate=48000,
                         score_sample_next=22107462+2764*1600)
        sound.write(self.args.prior_timing, self.clock)
        sound.write(self.args.prior_exit, self.exit)

    def test_r2_and_voice_guide(self):
        r2 = sound.score_clock()
        self.assertEqual(r2["musicStart"], 26427462)
        old = SimpleNamespace(sound=self.root)
        sound.write(self.root/"sources.json", dict(musicStart=26427462,
                                                   musicSHA256=sound.SCORE_SHA))
        review.verify_score(old, dict(mode="scored"), review.PIN, 2700)
        review.verify_score(old, dict(mode="voice guide"), "new cut", 2764)
        with self.assertRaisesRegex(ValueError, "Scored replacement"):
            review.verify_score(old, dict(mode="scored"), "new cut", 2700)

    def test_measured_and_stale_clocks(self):
        x = sound.score_clock(self.args.prior_timing, self.args.prior_exit)
        self.assertEqual(x["musicStart"] - sound.SCORE_START, 102400)
        sound.write(self.root/"sources.json", dict(takes=[], **x))
        meta = dict(mode="scored", scoreClock=x)
        review.verify_score(self.args, meta, "new cut", 2764)
        with self.assertRaisesRegex(ValueError, "Score clock"):
            review.verify_score(self.args, meta, "new cut", 2700)
        with self.assertRaisesRegex(ValueError, "Score clock"):
            review.verify_score(self.args, dict(meta, scoreClock=sound.score_clock()),
                                "new cut", 2764)
        # A different export with the same duration still needs review.
        other = self.root/"other.json"
        sound.write(other, dict(self.exit, state="different export"))
        with self.assertRaisesRegex(ValueError, "Score clock"):
            review.verify_score(SimpleNamespace(**{**vars(self.args), "prior_exit": other}),
                                meta, "new cut", 2764)
        (self.root/"sources.json").unlink()
        sound.write(self.root/"sources.json", dict(x, musicStart=sound.SCORE_START))
        with self.assertRaisesRegex(ValueError, "Score sources"):
            review.verify_score(self.args, meta, "new cut", 2764)

    def test_invalid_metadata(self):
        timing, endpoint = self.args.prior_timing, self.args.prior_exit
        for pair in ((timing, None), (None, endpoint)):
            with self.assertRaisesRegex(ValueError, "Supply both"):
                sound.score_clock(*pair)
        for i, change in enumerate((dict(performance="guide"), dict(samples=4320000),
                                    dict(sample_rate=24000), dict(fps=24))):
            bad = self.root/f"clock{i}.json"
            sound.write(bad, dict(self.clock, **change))
            with self.assertRaisesRegex(ValueError, "preceding performance clock"):
                sound.score_clock(bad, endpoint)
        for i, change in enumerate((dict(frames=2700), dict(score_sample_next=26427462),
                                    dict(audio_rate=24000), dict(fps=24),
                                    dict(schema="other"), dict(to_beat="B088"))):
            bad = self.root/f"exit{i}.json"
            sound.write(bad, dict(self.exit, **change))
            with self.assertRaisesRegex(ValueError, "preceding score exit"):
                sound.score_clock(timing, bad)

    @unittest.skipUnless(shutil.which("ffmpeg"), "requires FFmpeg")
    def test_exact_stereo_slice(self):
        # A short test ramp makes the half-open boundaries visible in both channels.
        source = self.root/"ramp.wav"
        left = np.arange(128, dtype="<i2")
        pcm = np.column_stack([left, -left])
        with wave.open(str(source), "wb") as dst:
            dst.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
            dst.writeframes(pcm.tobytes())
        with patch.object(sound, "SCORE_SHA", sound.digest(source)):
            np.testing.assert_array_equal(sound.score_excerpt(source, 37, 15),
                                          pcm[15:52].astype(float)/32768)
            with self.assertRaisesRegex(ValueError, "ends early"):
                sound.score_excerpt(source, 38, 91)


if __name__ == "__main__":
    unittest.main()
