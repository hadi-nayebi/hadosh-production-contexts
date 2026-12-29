"""Test listening safeguards using neutral text only. Keep private takes off CI."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from ingest09 import IDS, REST, align, decode, digest, read, write
from listen09 import expand, helpers, regroup, review, tail_matches


class Listen(unittest.TestCase):
    def test_number_and_guard(self):
        lines = {"a":"In 2017."}
        for year in ("twenty seventeen","two thousand seventeen","two thousand and seventeen"):
            rows, groups = expand(lines,year)
            words = [dict(word=w, start=i, end=i+.5, confidence=.82, flags=[])
                     for i,w in enumerate(rows[0]["line"].split())]
            proposed = regroup(words,groups)
            self.assertEqual([w["word"] for w in proposed], ["In","2017."])
            self.assertEqual(proposed[1]["end"],words[-1]["end"])
            self.assertIn("listen_to_year",proposed[1]["flags"])
            for report in ({"mode":"unverified_review","candidate_spans":proposed},
                           {"mode":"unverified_ctc_review","words":proposed},
                           {"words":proposed}):
                with self.assertRaises(ValueError):
                    list(align(lines,report,480000))
        with self.assertRaises(ValueError):
            expand(lines,"not known")

    def test_suffix(self):
        body = ["sample"]*201 + ["last","three","terms"]
        end = ["test"+str(i) for i in range(21)]
        target = body[-3:]+end
        self.assertTrue(tail_matches(body+end,target))
        for actual in (body, body+end[:-1],body+end+end,body+end[:10]+["other"]+end[11:]):
            self.assertFalse(tail_matches(actual,target))

    @unittest.skipUnless(os.getenv("D09_MODEL"),"Offline acoustic fixture is optional")
    def test_local_inference(self):
        h = helpers(Path(os.environ["D09_HELPERS"]))
        labels, infer = h.acoustic(Path(os.environ["D09_MODEL"]))
        with tempfile.TemporaryDirectory() as tmp:
            master = Path(tmp)/"test.wav"
            line = "Please open the window and close the door."
            subprocess.run(["espeak-ng","-v","en-us","-s","140","-a","60","-w",master,line],
                           check=True)
            x = decode(master, 0)
            scores = infer(master)
            rows, groups = expand({"test":line},None)
            result = h.suggest(rows,x.astype(float)/8388608,scores,labels,digest(master))
            self.assertEqual(result["greedy"],h.decoded(scores,labels))
            self.assertEqual(len(regroup(result["words"],groups)),8)
            self.assertFalse(tail_matches(result["greedy"],["MISSING","ENDING"]))
            # The script requests 225 words. The audio has only eight. A private
            # review must flag the absent ending and never produce usable marks.
            lock, out = Path(tmp)/"test.json",Path(tmp)/"observations.json"
            cues = [dict(id=k,text=None if k==REST else " ".join(["blue"]*(
                24 if k==IDS[0] else 18))) for k in IDS]
            write(lock,dict(cues=cues))
            review(h,lock,master,out,Path(os.environ["D09_MODEL"]),"twenty seventeen")
            report = read(out)
            self.assertFalse(report["independent_tail_exact"])
            self.assertIn("review_error",report)
            self.assertNotIn("words",report)
            self.assertNotIn("cues",report)


if __name__=="__main__":
    unittest.main()
