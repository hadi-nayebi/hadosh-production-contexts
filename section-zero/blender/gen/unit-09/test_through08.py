"""Exercise the assembly without any project media, accounts or network access."""
import io
from pathlib import Path
import subprocess as sp
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from assemble09 import exact_picture
from cumulative_audio import FF, PACK, PREROLL, check_clock, packet_rows, skip_packet, wrap_adts
import prepare_through08 as edit
import review09
import render_stamp09 as stamp

def packet(payload):
    size = (len(payload)+7)<<5
    return b'\xff\xf1\x4c'+size.to_bytes(3,'big')+b'\xfc'+payload

class Preparation(unittest.TestCase):
    def test_rounding(self):
        for i in range(PACK):
            start = 70*48000+i
            end = start+263339
            lo,hi = edit.bounds(start,end)
            self.assertEqual((lo%PACK,hi%PACK),(0,0))
            for gap in (edit.OFFSET+start-lo,hi-edit.OFFSET-end):
                self.assertTrue(2*PACK <= gap < 3*PACK)
        for a,b in ((0,1),(edit.N7-1,edit.N7)):
            with self.assertRaises(ValueError):
                edit.bounds(a,b)

    def test_budget(self):
        for size in (19_000_000,27_000_000,35_000_000):
            rate = review09.bitrate(24806,size)
            self.assertTrue(0 < rate*24806/240+size < review09.LIMIT)
        with self.assertRaises(ValueError):
            review09.bitrate(24806,review09.LIMIT)

    def test_splice(self):
        with tempfile.TemporaryDirectory() as folder:
            src,patchfile,dst = [Path(folder)/n for n in ('src','patch','dst')]
            old = [packet(bytes([i])*i) for i in range(21)]
            new = [packet(b'x'+bytes([i])) for i in range(18)]
            src.write_bytes(b''.join(old))
            patchfile.write_bytes(b''.join(new))
            edit.splice(src,patchfile,dst,6*PACK,11*PACK)
            expected = old[:7]+new[1+PREROLL:6+PREROLL]+old[12:]
            self.assertEqual(dst.read_bytes(),b''.join(expected))
            with self.assertRaises(ValueError):
                skip_packet(io.BytesIO(old[-1][:-1]))
            with self.assertRaises(ValueError):
                edit.splice(src,patchfile,dst,6*PACK+1,11*PACK)

    def test_matched_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            a,b,dst = [Path(folder)/n for n in ('first','second','patch')]
            p = [packet(b'a'+bytes([i])*i) for i in range(12)]
            q = [packet(b'b'+bytes([i])*(i+1)) for i in range(12)]
            a.write_bytes(b''.join(p))
            b.write_bytes(b''.join(q))
            edit.combine_passes(a,b,dst,7)
            self.assertEqual(dst.read_bytes(),b''.join(p[:7]+q[7:]))
            self.assertEqual(edit.R8_SPLIT%PACK,0)
            with self.assertRaises(ValueError):
                edit.combine_passes(a,b,dst.with_suffix('.zero'),0)
            with self.assertRaises(ValueError):
                edit.combine_passes(a,b,dst.with_suffix('.short'),12)

    def test_primer(self):
        lines = [b'packet|pts=-1024|side_data|skip_samples=1024\n',
                 b'|data_hash=SHA256:00\n',b'packet|pts=0|data_hash=SHA256:01\n']
        self.assertEqual(list(packet_rows(lines)),[lines[0].strip()+lines[1].strip(),lines[2].strip()])

    def test_reject_stale_and_shifted_frames(self):
        original = ['original']*edit.END
        a = ['a']*(edit.SEVEN-edit.SIX)
        b = ['b']*(edit.EIGHT-edit.SEVEN)
        candidate = original[:edit.SIX]+a+b+original[edit.EIGHT:]
        files = {'original':original,'six':a,'seven':b,'output':candidate}
        def check():
            with patch.object(edit,'digest',return_value=edit.REFERENCE), \
                 patch.object(edit,'movie'),patch.object(edit,'frames',side_effect=files.get):
                edit.verify_picture('original','six','seven','output')
        check()
        for index in (0,edit.SIX-1,edit.SIX,edit.SEVEN-1,edit.SEVEN,edit.EIGHT-1,edit.EIGHT,edit.END-1):
            before = candidate[index]
            candidate[index]='changed'
            with self.assertRaises(ValueError):
                check()
            candidate[index]=before
        files['seven']=original[edit.SEVEN:edit.EIGHT]
        candidate[edit.SEVEN:edit.EIGHT]=files['seven']
        with self.assertRaises(ValueError):
            check()

    @patch.dict('os.environ',{'SAMPLES':'4'})
    def test_frame_cache(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            with patch.object(stamp,'sources',return_value={'read':'A'}):
                stamp.verify(path,create=True)
                stamp.verify(path)
                with patch.dict('os.environ',{'SAMPLES':'37'}):
                    with self.assertRaises(ValueError):
                        stamp.verify(path,create=True)
                    with self.assertRaises(ValueError):
                        stamp.verify(path)
            with patch.object(stamp,'sources',return_value={'read':'B'}):
                with self.assertRaises(ValueError):
                    stamp.verify(path)
            segment=path/'00001.mp4'
            segment.write_bytes(b'picture')
            stamp.interval(segment,1,135,record=True)
            stamp.interval(segment,1,135)
            with self.assertRaises(ValueError):
                stamp.interval(segment,1,120)
            inputs=path/'render-inputs.json'
            original=inputs.read_bytes()
            inputs.write_bytes(b'{}')
            with self.assertRaises(ValueError):
                stamp.interval(segment,1,135)
            inputs.write_bytes(original)
            segment.write_bytes(b'replaced')
            with self.assertRaises(ValueError):
                stamp.interval(segment,1,135)

    def test_real_codecs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            video = root/'source.mp4'
            out = root/'picture.mp4'
            sp.run([*FF,'-f','lavfi','-i','testsrc2=size=1280x720:rate=30','-frames:v','24',
                    '-c:v','libx264','-threads','2','-colorspace','bt709','-pix_fmt','yuv420p',video],check=True)
            exact_picture([(video,0,5),(video,9,15),(video,6,9),(video,17,24)],out)
            f = edit.frames(video)
            self.assertEqual(edit.frames(out), f[:5]+f[9:15]+f[6:9]+f[17:])
            self.assertAlmostEqual(review09.compare(out,out,21)['mean_luma_ssim'],1.)
            # Through-8 and through-9 both end on a fractional millisecond.
            # A concat can keep all frames but drop the last frame's duration.
            partial = root/'fractional-end.mp4'
            exact_picture([(video,0,6),(video,7,24)],partial)
            self.assertEqual(edit.frames(partial),f[:6]+f[7:])
            v = review09.probe(partial,'v:0')
            self.assertEqual((v['avg_frame_rate'],v['time_base'],int(v['duration_ts'])),
                             ('30/1','1/90000',23*3000))
            n = PACK*80+128
            pcm = np.random.default_rng(42).integers(-1200,1200,(n,2),dtype=np.int16)
            def encode(name,data):
                path = root/name
                sp.run([*FF,'-f','s16le','-ar','48000','-ac','2','-i','pipe:0',
                        '-c:a','aac','-threads','1','-b:a','320k','-f','adts',path],
                       input=data.tobytes(),check=True)
                return path
            src = encode('source.aac',pcm)
            lo,hi = PACK*12,PACK*62
            pcm[lo+PACK:hi-PACK] *= -1
            replacement = encode('test.aac',pcm[lo-PREROLL*PACK:hi+PREROLL*PACK])
            raw,movie = root/'joined.aac',root/'joined.m4a'
            edit.splice(src,replacement,raw,lo,hi)
            wrap_adts(raw,movie,n)
            check_clock(movie,n)
            data = sp.check_output([*FF,'-i',movie,'-f','f32le','-'])
            decoded = np.frombuffer(data,'<f4')[:2*n]
            self.assertGreater(np.corrcoef(decoded,pcm.ravel())[0,1],.85)

if __name__ == '__main__':
    unittest.main()
