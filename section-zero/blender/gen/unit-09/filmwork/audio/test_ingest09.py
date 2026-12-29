"""Offline Unit 9 checks. Run python3 test_ingest09.py beside ingest09.py and remix.py."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from ingest09 import CAPTIONS
import wave

import numpy as np

from ingest09 import IDS, REST, SR, SPF, align, digest, read, sample, script, split_points, stage


class IngestTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.take = self.base/"input.wav"
        self.lock = self.base/"approved.json"
        self.marks = self.base/"marks.json"
        self.spec = self.base/"render.json"
        self.out = self.base/"staged"

        # A measured pause within the calculator wording must survive the edit.
        rows, words, ranges = [], [], []
        t = 0.13
        for key in IDS:
            phrase = "" if key == REST else "This boat."
            rows.append({"id": key, "text": phrase})
            for i, word in enumerate(phrase.split()):
                if key == "B086.4" and i:
                    t += 1.25
                words.append(dict(word=word, start=t, end=t+.11))
                ranges.append((sample(t), sample(t+.11)))
                t += .21
        pcm = np.zeros(sample(t), dtype="<i2")
        for i, (a, b) in enumerate(ranges):
            pcm[a:b] = (3000+i) * np.sin(np.arange(b-a) * .043)
        with wave.open(str(self.take), "wb") as w:
            w.setparams((1, 2, SR, 0, "NONE", "not compressed"))
            w.writeframes(pcm.tobytes())
        self.pcm = pcm
        self.meta = dict(master_sha256=digest(self.take), words=words)
        self.marks.write_text(json.dumps(self.meta))
        self.lock.write_text(json.dumps(dict(cues=rows)))
        self.spec.write_text(json.dumps(dict(
            frame_start=1, frame_end=300,
            markers=[[key, 1+i*15] for i, key in enumerate(IDS)])))

    def run_stage(self):
        with patch.dict(CAPTIONS, {key: ((2,),) for key in CAPTIONS}):
            return stage(self.lock, self.take, self.marks, self.out, self.spec)

    def test_round_trip_and_clock(self):
        doc = self.run_stage()
        work = self.out/"filmwork"
        audio = work/"audio"
        spec = work/"unit9-build/spec"
        self.assertEqual(digest(self.take), self.meta["master_sha256"])
        self.assertEqual(digest(self.out/"private/Master.wav"), digest(self.take))
        self.assertEqual(read(audio/"timing.json"), read(spec/"timing.json"))
        self.assertEqual(read(spec/"approved.json"), read(self.lock))
        self.assertEqual(doc["frames"]*SPF, doc["samples"])
        self.assertGreater(doc["frames"], 300)
        self.assertEqual(read(spec/"render.json")["frame_end"], doc["frames"])
        self.assertEqual(read(spec/"render.json")["markers"],
                         [[c["id"], round(c["start"]*30)+1] for c in doc["cues"]])
        cues = {c["id"]: c for c in doc["cues"]}
        self.assertIsNone(cues[REST]["text"])
        self.assertAlmostEqual(cues[REST]["end"] - cues[REST]["start"], 33/30)
        first, second = cues["B086.4"]["words"]
        self.assertAlmostEqual(second["start"] - first["end"], 1.35)
        self.assertEqual((self.out/"Unit-09.srt").read_text().count("This boat."), 11)
        with wave.open(str(audio/"Dialogue.wav"), "rb") as f:
            self.assertEqual(f.getparams()[:4], (2, 3, SR, doc["samples"]))
            f.setpos(sample(cues[REST]["start"]))
            self.assertFalse(any(f.readframes(33*SPF)))
        # Compare all retained samples to the original 16-bit input after bit extension.
        rendered = bytearray()
        for cue in doc["cues"]:
            if cue["text"]:
                with wave.open(str(audio/cue["file"]), "rb") as f:
                    rendered.extend(f.readframes(f.getnframes()))
        expected = (self.pcm.astype("<i4")*256).view("u1").reshape(-1, 4)[:, :3]
        self.assertEqual(bytes(rendered), expected.tobytes())
        with self.assertRaises(FileExistsError):
            self.run_stage()

    def test_reject_unmatched_captions(self):
        with self.assertRaisesRegex(ValueError, "Update caption grouping"):
            stage(self.lock, self.take, self.marks, self.out, self.spec)

    def test_cue_groups_and_null_rest(self):
        lock = read(self.lock)
        lock["cues"][4]["text"] = None
        lines = script(lock)
        rows = [dict(id=k, words=self.meta["words"][2*i:2*i+2], at=i+.25)
                for i, k in enumerate(lines)]
        aligned = list(align(lines, dict(cues=rows), len(self.pcm)))
        self.assertEqual(aligned[-1][2], sample(10.25))
        rows.reverse()
        with self.assertRaises(ValueError):
            list(align(lines, dict(cues=rows), len(self.pcm)))

    def test_stale_take_or_different_word(self):
        self.marks.write_text(json.dumps(dict(self.meta, master_sha256="wrong")))
        with self.assertRaisesRegex(ValueError, "another performance"):
            self.run_stage()
        self.assertFalse(self.out.exists())
        self.meta["words"][0]["word"] = "Wrong"
        with self.assertRaisesRegex(ValueError, "B083"):
            list(align(script(read(self.lock)), self.meta, len(self.pcm)))

    def test_no_guessing(self):
        lines = script(read(self.lock))
        aligned = list(align(lines, self.meta, len(self.pcm)))
        blocked = self.pcm.astype("<i4")*256
        blocked[aligned[0][1][-1][2]:aligned[1][1][0][1]] = 900000
        with self.assertRaisesRegex(ValueError, "pause"):
            split_points(blocked, aligned)
        for field, value in (("start", None), ("end", 200), ("start", .1)):
            invalid = read(self.marks)
            invalid["words"][1][field] = value
            with self.assertRaises(ValueError):
                list(align(lines, invalid, len(self.pcm)))
        self.meta["words"].pop()
        with self.assertRaises(ValueError):
            list(align(lines, self.meta, len(self.pcm)))


if __name__ == "__main__":
    unittest.main()
