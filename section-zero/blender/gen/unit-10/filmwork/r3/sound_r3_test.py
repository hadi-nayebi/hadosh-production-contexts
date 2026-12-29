"""Offline tests. Run python3 -m unittest -v sound_r3_test from this directory.

An optional full integration test runs when D10_TEST_PRIOR points to the
verified 90-second Unit 9 R2 movie. No personal recordings are needed.
"""
import math
import os
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import wave
import zlib

import numpy as np

import review_r3 as review
import sound_r3 as r


def tone(length):
    return (.12 * np.sin(np.arange(length) * 2 * math.pi * 390 / r.SR)).astype("<f4")


def rows():
    return [dict(id=f"D10.{i:03}", line=f"Sample {i}.") for i in range(1, 84)]


def demo():
    lines, runs, k = rows(), [], 0
    for i, end in enumerate(r.ENDS):
        data = np.zeros((end-k) * r.SR, dtype="<f4")
        marks = []
        for j, line in enumerate(lines[k:end]):
            for q, term in enumerate(line["line"].split()):
                lo = j + .11 + .33*q
                hi = lo + .24
                a, b = r.samples(lo), r.samples(hi)
                data[a:b] = tone(b-a)
                marks.append(dict(word=term, start=lo, end=hi))
        meta = dict(master_sha256=str(i), words=marks)
        runs.append((data, r.align(lines[k:end], meta, str(i), data)))
        k = end
    return lines, runs


def png(path):
    def chunk(tag, b):
        return struct.pack(">I", len(b)) + tag + b + struct.pack(">I", zlib.crc32(tag+b))
    header = struct.pack(">IIBBBBB", 1280, 720, 8, 2, 0, 0, 0)
    scanlines = (b"\0" + b"\x08\x38\x49"*1280)*720
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
                     chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b""))


class Timing(unittest.TestCase):
    def test_measured_schedule(self):
        lines, runs = demo()
        x, cues, edits = r.place(lines, runs)
        self.assertEqual(len(x) % r.SPF, 0)
        self.assertEqual(cues[0]["start"], 3.7)
        self.assertGreaterEqual(cues[1]["start"], 8.6)
        self.assertGreaterEqual(cues[1]["end"], 9)
        self.assertGreaterEqual(len(x)-r.samples(cues[-1]["end"]), r.samples(1.6))
        self.assertEqual(len(cues), 83)
        for i in (1, 2):
            self.assertGreaterEqual(cues[i]["pauseBefore"], 1.)
        for i in (9, 20, 26, 33, 48, 50, 57, 60):
            self.assertGreaterEqual(cues[i]["pauseBefore"], 1.3)
        for c in cues:
            self.assertEqual(c["start"], c["words"][0]["start"])
            self.assertEqual(c["end"], c["words"][-1]["end"])
        for number, (source, _) in enumerate(runs, 1):
            intervals = [c for c in edits if c["take"] == number]
            joined = np.concatenate([x[e["at"]:e["at"] + e["source"][1] - e["source"][0]]
                                     for e in intervals])
            np.testing.assert_array_equal(source, joined)
        self.assertIn("Sample 83.", r.subtitle(cues))

    def test_mismatch_or_missing_tail(self):
        x = tone(r.SR)
        correct = [dict(word="Sample", start=.1, end=.28), dict(word="1", start=.36, end=.9)]
        start, last = correct
        wrong = [(correct, "old"), ([start], "cur"), ([start, last, last], "cur"),
                 ([start, dict(last, word="other")], "cur"),
                 ([start, dict(last, start=.2)], "cur"), ([start, dict(last, end=1.25)], "cur"),
                 ([start, dict(last, end=float("nan"))], "cur"),
                 ([start, dict(last, end=.49)], "cur")]
        for words, stamp in wrong:
            with self.subTest(words=words, stamp=stamp), self.assertRaises(ValueError):
                r.align(rows()[:1], dict(master_sha256=stamp, words=words), "cur", x)
        with self.assertRaisesRegex(ValueError, "Silent"):
            r.align(rows()[:1], dict(master_sha256="cur", words=correct), "cur", np.zeros_like(x))

    def test_no_hot_split(self):
        with self.assertRaisesRegex(ValueError, "No clean pause"):
            r.split_at(tone(r.SR), r.samples(.2), r.samples(.8))

    def test_stale_lock(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "approved.json"
            r.write(f, dict(blocks=rows()))
            with self.assertRaisesRegex(ValueError, "approved R3"):
                r.script(f)

    def test_stereo_and_overload(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "stereo.wav"
            src = tone(r.SR)
            r.save24(f, np.repeat(src[:, None], 2, axis=1))
            with wave.open(str(f)) as wav:
                self.assertEqual(wav.getparams()[:4], (2, 3, r.SR, r.SR))
            with self.assertRaisesRegex(ValueError, "overload"):
                r.save24(f, np.ones((5, 2)))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg needed")
    def test_local_decode_and_meter(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            f = out / "mono.wav"
            x = tone(r.SR*2)
            x[:960] = 0
            x[-960:] = 0
            with wave.open(str(f), "wb") as wav:
                wav.setparams((1, 2, r.SR, 0, "NONE", "not compressed"))
                wav.writeframes(np.rint(x * 32768).astype("<i2").tobytes())
            mono = r.read_mono(f)
            self.assertEqual(len(mono), 2*r.SR)
            m = r.mix(out, mono, [])
            self.assertLessEqual(m["peakDBTP"], -1.)
            self.assertTrue(m["withinReviewLevel"])
            self.assertEqual(r.digest(out/"mix.wav"), r.digest(out/"voice.wav"))

    @unittest.skipUnless(os.environ.get("D10_TEST_PRIOR"), "Optional actual preceding cut")
    def test_encoded_join_and_missing_frame(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            src = Path(os.environ["D10_TEST_PRIOR"])
            for i in range(1, 31):
                png(out / f"{i:05}.png")
            wav = out / "mix.wav"
            r.save24(wav, np.repeat(tone(r.SR)[:, None], 2, axis=1))
            r.write(out / "speech.json", dict(fps=r.FPS, sampleRate=r.SR, totalFrames=30,
                    paragraphs=rows(), mode="synthetic", mixSHA256=r.digest(wav), rawLockBlob=r.BLOB))
            opts = SimpleNamespace(output=out/"ready", sound=out, prior=src, pngs=out,
                                   first_frames=None, prior_sha256=None, prior_camera=None)
            review.make(opts)
            record = r.load(out/"ready"/"review.json")
            self.assertEqual(record["prefixFrames"], 150)
            self.assertEqual(record["pictureCount"], 30)
            (out / "00010.png").unlink()
            with self.assertRaisesRegex(ValueError, "Missing"):
                review.inputs(opts)


if __name__ == "__main__":
    unittest.main()
