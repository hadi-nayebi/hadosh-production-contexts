"""Test the exact five-second handoff with an independently timed synthetic source."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import numpy as np
import review_r3 as review
import sound_r3 as r
from sound_r3_test import png, rows, tone


class PriorCut(unittest.TestCase):
    def test_tail(self):
        with TemporaryDirectory() as folder:
            out=Path(folder)
            src=out/'prior.mp4'
            # The duration is deliberately different from the R2 preview.
            review.ff('-f','lavfi','-i','testsrc2=size=1280x720:rate=30:duration=6',
                      '-f','lavfi','-i','sine=frequency=211:sample_rate=48000:duration=6',
                      '-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p',
                      '-c:a','aac','-ac',2,'-ar',48000,src)
            for i in range(1,31):
                png(out/f"{i:05}.png")
            wav=out/"mix.wav"
            r.save24(wav,np.repeat(tone(r.SR)[:,None],2,axis=1))
            r.write(out/"speech.json",dict(fps=r.FPS,sampleRate=r.SR,totalFrames=30,
                    paragraphs=rows(),mode="synthetic",mixSHA256=r.digest(wav),rawLockBlob=r.BLOB))
            opts=SimpleNamespace(output=out/"ready",sound=out,prior=src,pngs=out,
                    first_frames=None,prior_sha256=r.digest(src),prior_camera=out/'camera.json',
                    prior_timing=out/'timing.json')
            mark=dict(performance='measured',fps=30,frames=180,sample_rate=48000,samples=288000)
            r.write(opts.prior_timing,mark)
            r.write(opts.prior_camera,dict(rail=review.EXIT))
            review.make(opts)
            record=r.load(opts.output/"review.json")
            self.assertEqual(record['prefixFrames'],150)
            self.assertEqual(record['prefixStartFrameZeroBased'],30)
            self.assertEqual(record['priorFrames'],180)
            self.assertEqual(record['pictureCount'],30)
            for changed,expected in ((dict(prior_timing=None),'Wrong image count'),
                                     (dict(prior_sha256='stale'),'Unverified')):
                with self.assertRaisesRegex(ValueError,expected):
                    review.inputs(SimpleNamespace(**{**vars(opts),**changed}))
            guide=r.load(out/'speech.json')
            draft=out/'automatic'
            draft.mkdir()
            r.write(draft/'speech.json',dict(guide,mode="automatic timing review"))
            with self.assertRaisesRegex(ValueError,'Inspect and verify'):
                review.inputs(SimpleNamespace(**{**vars(opts),'sound':draft}))
            opts.prior_timing=out/'stale-timing.json'
            r.write(opts.prior_timing,dict(mark,samples=230400))
            with self.assertRaisesRegex(ValueError,'preceding performance clock'):
                review.inputs(opts)
            opts.prior_camera=out/'wrong-rail.json'
            r.write(opts.prior_camera,dict(rail=review.EXIT[:-1]))
            with self.assertRaisesRegex(ValueError,'shot changed'):
                review.inputs(opts)
