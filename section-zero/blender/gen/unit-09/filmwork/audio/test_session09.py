"""Run with Python 3.12, NumPy and FFmpeg. No network or synthesis."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from ingest09 import CAPTIONS

import numpy as np
from split_session09 import split, PICKUP, template
from ingest09 import read, digest, take, decode, IDS, REST, SR, stage
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"kit"))
from clock09 import curve, S
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from preflight09 import check_take

class Session(unittest.TestCase):
    def test_two_units(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            lock=p/"lock.json"
            wav=p/"combined.wav"
            marks=p/"words.json"
            lines=[dict(id=k,text=None if k==REST else "Boat.") for k in IDS]
            lock.write_text(json.dumps(dict(cues=lines)))
            script=["Boat."]*(len(IDS)-1)+PICKUP.split()
            tick=SR//100
            src=np.zeros(len(script)*20*tick,dtype="<i4")
            words=[]
            for i,w in enumerate(script):
                a,b=i*20+5,i*20+15
                src[a*tick:b*tick]=100000*(1 if i%2 else -1)
                words.append(dict(word=w,start=a/100,end=b/100))
            take(wav,src)
            template(lock,wav,marks)
            draft=read(marks)
            self.assertEqual(draft["master_sha256"],digest(wav))
            self.assertEqual([w["word"] for w in draft["words"]],script)
            self.assertTrue(all(w["start"] is None and w["end"] is None for w in draft["words"]))
            with self.assertRaises(FileExistsError):
                template(lock,wav,marks)
            with self.assertRaises(ValueError):
                split(lock,wav,marks,p/"unmarked",160,167)
            draft["words"]=words
            marks.write_text(json.dumps(draft))
            out=p/"session"
            split(lock,wav,marks,out,160,167)
            info=read(out/"session.json")
            self.assertEqual(digest(wav),digest(out/"Original.wav"))
            for name,span in [("Unit09","unit09"),("Pickup07","pickup07")]:
                a,b=info[span]
                np.testing.assert_array_equal(src[a:b],decode(out/(name+".wav"),0))
            pickup=read(out/"Pickup07.json")
            self.assertEqual(len(pickup["words_10ms"]),21)
            self.assertEqual(len(read(out/"Unit09.json")["words"]),11)
            self.assertLess(pickup["words_10ms"][7][1],pickup["split_tick"])
            self.assertLess(pickup["split_tick"],pickup["words_10ms"][8][0])
            staged=p/'staged'
            with patch.dict(CAPTIONS, {key: ((1,),) for key in CAPTIONS}):
                stage(lock,out/'Unit09.wav',out/'Unit09.json',staged,S/'staging.json')
            def check():
                return check_take(staged/'filmwork',lock,out,staged/'private')
            self.assertEqual(check()['performance'],'measured')
            for name in ('Unit09.wav','Unit09.json','Pickup07.wav','Original.wav'):
                file=out/name
                saved=file.read_bytes()
                file.write_bytes(saved+b' ')
                with self.assertRaises(ValueError):
                    check()
                file.write_bytes(saved)
            self.assertEqual(check()['performance'],'measured')
            with self.assertRaises(ValueError):
                split(lock,wav,marks,out,160,167)
            words.pop()
            marks.write_text(json.dumps(dict(master_sha256=digest(wav),words=words)))
            with self.assertRaises(ValueError):
                split(lock,wav,marks,p/"short",160,167)
            self.assertFalse((p/"short").exists())

    def test_clock(self):
        pts=[(1,1),(16,16),(960,990),(1871,1900),(1879,1930),
             (1922,2034),(2026,2151),(2670,2800),(2700,2830)]
        at=curve(pts)
        for x,y in pts:self.assertAlmostEqual(at(x),y)
        self.assertTrue(all(at(f)<at(f+.25) for f in np.arange(1,2701,.25)))
        self.assertEqual([round(at(f),6) for f in range(2698,2702)],[2828,2829,2830,2831])
        for x,y in pts[1:-1]:
            self.assertAlmostEqual(at(x+1e-5)-at(x),at(x)-at(x-1e-5),places=8)

if __name__=="__main__":
    unittest.main()
