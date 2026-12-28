"""Disposable workstation cache tests using tiny RGB signals."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
import zlib

from render_local import FrameStore,inspect_png,landmarks


def rgb(n):
    def chunk(key,data):
        return (struct.pack('>I',len(data))+key+data+
                struct.pack('>I',zlib.crc32(key+data)))
    header=struct.pack('>IIBBBBB',16,9,8,2,0,0,0)
    rows=(b'\0'+bytes([n,0,100])*16)*9
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')


class Resume(unittest.TestCase):
    def setUp(self):
        self.tmp=Path(self.enterContext(TemporaryDirectory()))
        self.folder=self.tmp/'frame store'
        self.spec=dict(dimensions=[16,9],offset=0,count=5,step=2,scene='first',mix='a')
        self.store=lambda:FrameStore(self.folder,self.spec)
        self.draw=lambda p:p.write_bytes(rgb(170))

    def test_interruption(self):
        with self.store() as io:
            self.assertEqual(io.frame(1,self.draw).name,'00001.png')
            self.assertIsNone(io.frame(3,self.draw,1))
            def abort(path):
                path.write_bytes(rgb(1)[:-5])
                raise InterruptedError
            with self.assertRaises(InterruptedError):io.frame(3,abort)
            self.assertFalse((io.images/'00003.png').exists())
            (io.stamps/'00003.sha256').write_text('incomplete')
        with self.store() as io:
            self.assertEqual(io.frame(1,lambda _:self.fail()).read_bytes(),rgb(170))
            self.assertEqual(io.frame(3,self.draw).read_bytes(),rgb(170))
            self.assertEqual(io.frame(5,self.draw).read_bytes(),rgb(170))
            self.assertEqual((io.made,io.reused),(2,1))
            for n in (0,2,6,7):
                with self.assertRaises(ValueError):io.frame(n,self.draw)

    def test_identity_and_lock(self):
        with self.store() as io:
            io.frame(1,self.draw)
            with self.assertRaises(BlockingIOError):
                with self.store():self.fail()
        for field in ('scene','mix','step'):
            with self.assertRaisesRegex(ValueError,'Different scene'):
                with FrameStore(self.folder,dict(self.spec,**{field:'changed'})):self.fail()

    def test_landmarks_follow_audio(self):
        clock=dict(map=[1+i+(i/5700)**2*1500 for i in range(5701)],totalFrames=7200,fps=30)
        for step in (1,2,3,5):
            rows=landmarks(clock,step)
            self.assertEqual(len(rows),24)
            self.assertEqual(len(set(r['frame'] for r in rows)),24)
            for row in rows:
                self.assertEqual((row['frame']-1)%step,0)
                self.assertLessEqual(abs(clock['map'][row['surveyFrame']-1]-row['frame']),step/2)
        self.assertNotEqual(rows[-1]['frame'],rows[-1]['surveyFrame'])
        clock['map'][173]=0
        with self.assertRaisesRegex(ValueError,'Bad survey map'):landmarks(clock,2)

    def test_damage(self):
        with self.store() as io:
            target=io.frame(1,self.draw)
            target.write_bytes(rgb(5))
            with self.assertRaisesRegex(ValueError,'Damaged'):io.frame(1,self.draw)
            self.assertEqual(target.read_bytes(),rgb(5))
            for piece in (rgb(2)[:-3],rgb(2)[:23]+b'?'+rgb(2)[24:],rgb(2)+b'x'):
                with self.assertRaises(ValueError):io.frame(3,lambda p:p.write_bytes(piece))
            self.assertFalse((io.images/'00003.png').exists())
            with self.assertRaisesRegex(ValueError,'dimensions'):inspect_png(target,18,9)

    def test_unowned_directory(self):
        self.folder.mkdir()
        (self.folder/'keep.txt').write_text('preserve')
        with self.assertRaisesRegex(ValueError,'Expected a new'):
            with self.store():self.fail()
        self.assertEqual((self.folder/'keep.txt').read_text(),'preserve')

if __name__=='__main__':unittest.main()
