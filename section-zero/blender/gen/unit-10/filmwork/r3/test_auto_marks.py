"""Offline timing checks. No project data is read or written.

    python3 -m unittest -v test_auto_marks
    D10_CTC_CACHE=/tmp/acoustic-model python3 -m unittest -v test_auto_marks

The second invocation also runs CPU inference over disposable espeak-ng audio.
"""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
import wave
from unittest.mock import patch

import numpy as np

import auto_marks as m
import sound_r3 as r


LABELS = tuple("-|ABC'")
ROWS = [dict(id="p1", line="Aab."), dict(id="p2", line="C’a!")]


def fixture():
    # Repeated A, a long inter-phrase near-silence, then a contraction.
    raw = "---A-A-B--|----------C-'-A----"
    logp = np.full((len(raw), len(LABELS)), -15.)
    audio = np.zeros(len(raw)*m.HOP, dtype=np.float32)
    for j, c in enumerate(raw):
        logp[j, LABELS.index(c)] = -.001
        if c not in "-|":
            audio[j*m.HOP:(j+1)*m.HOP] = .08
    return logp, audio


class TimingTests(unittest.TestCase):
    def test_blanks_and_repeated_letters(self):
        logp, audio = fixture()
        first, last, peaks = m.viterbi(logp, [LABELS.index(c) for c in "AAB|C'A"])
        self.assertEqual(first.tolist(), [3,5,7,10,21,23,25])
        self.assertEqual(last.tolist(), first.tolist())
        self.assertGreater(min(peaks), .99)
        with self.assertRaisesRegex(ValueError, "Shorter"):
            m.viterbi(logp[:2], [2,2])

    def test_windows_and_pauses(self):
        logp, audio = fixture()
        marks = m.suggest(ROWS, audio, logp, LABELS, "sample")
        self.assertEqual(marks["mode"], "unverified_ctc_review")
        self.assertEqual(marks["agreement"], 1.)
        self.assertEqual([w["word"] for w in marks["words"]], ["Aab.", "C’a!"])
        spans = r.align(ROWS, marks, "sample", audio)
        split = marks["boundaries"][0]
        self.assertTrue(split["quiet"])
        self.assertLess(spans[0][0][2], r.samples(split["time"]))
        self.assertLess(r.samples(split["time"]), spans[1][0][1])
        self.assertFalse(marks["inspect_edges"])
        self.assertFalse(any(w["flags"] for w in marks["words"]))

    def test_no_silent_words(self):
        logp, audio = fixture()
        with self.assertRaisesRegex(ValueError, "audible speech"):
            m.suggest(ROWS, audio*0, logp, LABELS, "sample")
        with self.assertRaisesRegex(ValueError, "numeric"):
            m.token("42")
        with self.assertRaisesRegex(ValueError, "clock mismatch"):
            m.suggest(ROWS, audio[:len(audio)//2], logp, LABELS, "sample")

    def test_uncertainty_and_continuous_speech(self):
        logp, audio = fixture()
        logp[7,LABELS.index("B")] = -12.
        logp[7,LABELS.index("C")] = -.001
        audio[:] = .09
        marks = m.suggest(ROWS, audio, logp, LABELS, "sample")
        self.assertIn("greedy_difference", marks["words"][0]["flags"])
        self.assertIn("weak_acoustics", marks["words"][0]["flags"])
        self.assertIsNone(marks["boundaries"][0]["time"])
        self.assertFalse(marks["boundaries"][0]["quiet"])
        self.assertLess(marks["agreement"], 1.)

    def test_local_checkpoint_validation(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp)/m.NAME).write_bytes(b"truncated")
            with self.assertRaisesRegex(ValueError, "incorrect acoustic"):
                m.acoustic(Path(tmp))

    def test_nine_disjoint_review_files(self):
        logp, audio = fixture()
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            for n in range(1,10):
                with wave.open(str(base/f"{n:02}.wav"), "wb") as f:
                    width=2+n%2
                    f.setparams((1,width,24000,0,"NONE",""))
                    f.writeframes(bytes(24000*width))
            with patch.object(r, "script", return_value=ROWS*9), \
                    patch.object(r, "ENDS", tuple(range(2,19,2))), \
                    patch.object(r, "ff", return_value=audio.tobytes()), \
                    patch.object(m, "acoustic", return_value=(LABELS, lambda _: logp)):
                m.run(base/"lock", base, base/"out", base)
                with self.assertRaisesRegex(ValueError, "fresh"):
                    m.run(base/"lock", base, base/"out", base)
            self.assertEqual(len(list((base/"out").glob("*.review.json"))), 9)
            self.assertEqual(len(r.load(base/"out"/"review.json")["takes"]), 9)
            self.assertFalse((base/"out"/"01.json").exists())

    def test_bad_last_take_stops_before_model(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            for n in range(1,10):
                path=base/f"{n:02}.wav"
                with wave.open(str(path), "wb") as f:
                    f.setparams((1,2,24000,0,"NONE",""))
                    f.writeframes(bytes(48000))
            m.preflight(base)
            for data in [path.read_bytes()[:-17], b"short", None]:
                if data is None:
                    path.unlink()
                else:
                    path.write_bytes(data)
                with patch.object(r,"script",return_value=ROWS*9), patch.object(m,"acoustic") as model:
                    with self.assertRaisesRegex(ValueError, "09.wav"):
                        m.run(base/"lock",base,base/"out",base)
                    model.assert_not_called()
                    self.assertFalse((base/"out").exists())

    @unittest.skipUnless(os.getenv("D10_CTC_CACHE"), "Set D10_CTC_CACHE for the CPU speech test")
    def test_acoustic_model(self):
        labels, infer = m.acoustic(Path(os.environ["D10_CTC_CACHE"]))
        with TemporaryDirectory() as tmp:
            wav = Path(tmp)/"synthetic.wav"
            phrase = "Red green blue."
            subprocess.run(["espeak-ng","-v","en-us","-s","125","-w",str(wav),phrase],
                           check=True)
            audio = np.frombuffer(r.ff("-i", wav, "-ar", r.SR, "-ac", 1,
                                      "-f", "f32le", "-"), "<f4")
            marks = m.suggest([dict(id="p",line=phrase)], audio, infer(wav), labels, r.digest(wav))
            self.assertEqual(len(marks["words"]), 3)
            self.assertGreater(len(marks["greedy"]), 0)
            self.assertTrue(any(w["confidence"] > .2 for w in marks["words"]))
            stop = 0
            for word in marks["words"]:
                a,b = r.samples(word["start"]), r.samples(word["end"])
                self.assertTrue(stop <= a < b <= len(audio))
                self.assertGreaterEqual(np.max(abs(audio[a:b])), m.FLOOR)
                stop = b

    @unittest.skipUnless(os.getenv("D10_CTC_CACHE"), "Set D10_CTC_CACHE for the long CPU test")
    def test_nine_wav_review(self):
        # Test the bridge between inference, a 24 kHz mono source, the
        # 48 kHz guide, and the real pose map. Use only made-up color lists.
        import json
        import wave
        import preview_sound as p
        palette="red green blue gold grey pink brown white black yellow purple".split()
        labels,infer=m.acoustic(Path(os.environ["D10_CTC_CACHE"]))
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            lines=[]
            for n in range(1,84):
                length={16:8,24:18,61:10}.get(n,9)
                terms=[palette[(3*n+2*j)%len(palette)] for j in range(length)]
                lines.append(dict(id=f"D10.{n:03}",line=" ".join(terms)+"."))
            first=0
            for take,last in enumerate(r.ENDS,1):
                rows=lines[first:last]
                src=root/"spoken.wav"
                dest=root/f"{take:02}.wav"
                subprocess.run(["espeak-ng","-v","en-us","-s","187","-w",str(src),
                                " ".join(line["line"] for line in rows)],check=True)
                pcm=r.ff("-i",src,"-ar",24000,"-ac",1,"-f","s16le","-")
                with wave.open(str(dest),"wb") as f:
                    f.setparams((1,2,24000,0,"NONE","not compressed"))
                    f.writeframes(pcm)
                audio=np.frombuffer(r.ff("-i",dest,"-ar",r.SR,"-ac",1,"-f","f32le","-"),"<f4")
                marks=m.suggest(rows,audio,infer(dest),labels,r.digest(dest))
                r.write(root/f"{take:02}.review.json",marks)
                first=last
            runs,sources=p.read_inputs(lines,root,root)
            self.assertEqual(len(sources),9)
            guide,paragraphs,clips,joins=p.arrange(lines,runs)
            self.assertEqual(len(paragraphs),83)
            self.assertEqual(sum(len(x["words"]) for x in paragraphs),756)
            self.assertEqual(sum(c["source"][1]-c["source"][0] for c in clips),
                             sum(s["sourceSamples"] for s in sources))
            self.assertEqual(len(guide)%r.SPF,0)
            speech=dict(mode="automatic timing review",fps=r.FPS,totalFrames=len(guide)//r.SPF,
                        paragraphs=paragraphs)
            r.write(root/"speech.json",speech)
            subprocess.run(["node",str(Path(__file__).with_name("clock.cjs")),str(root/"speech.json")],
                           check=True,stdout=subprocess.PIPE)
            clock=json.loads((root/"clock.json").read_text())
            self.assertEqual(len(clock["map"]),5701)
            self.assertGreater(clock["minStep"],.01)
            self.assertEqual(clock["totalFrames"],len(guide)//r.SPF)
            print("Nine synthetic WAVs • 756 color names • 83 rows •",len(guide)//r.SPF,
                  "frames •",len(joins),"continuous joins")
            # Changing a source must invalidate the corresponding marks.
            with (root/"09.wav").open("ab") as f:f.write(b"x")
            with self.assertRaisesRegex(ValueError,"Wrong source"):
                p.read_inputs(lines,root,root)


if __name__ == "__main__":
    unittest.main()
