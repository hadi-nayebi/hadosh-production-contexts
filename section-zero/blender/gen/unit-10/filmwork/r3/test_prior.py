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
            cache=out/'cache'
            pics,stamps=cache/'pictures',cache/'verified'
            pics.mkdir(parents=True)
            stamps.mkdir()
            for p in out.glob("*.png"):
                (pics/p.name).write_bytes(p.read_bytes())
                (stamps/(p.stem+'.sha256')).write_text(r.digest(p))
            cached=SimpleNamespace(**{**vars(opts),'pngs':pics})
            r.write(out/'clock.json',dict(totalFrames=30))
            spec=dict(version=1,offset=0,count=30,dimensions=[1280,720],step=1,
                      speech=r.digest(out/'speech.json'),mix=r.digest(wav),clock=r.digest(out/'clock.json'))
            pin=cache/'recipe.json'
            r.write(pin,spec)
            self.assertEqual(review.inputs(cached)[4],record['orderedImageDigest'])
            for key,bad in [('clock','different'),('mix','other'),('speech','draft'),
                            ('count',31),('dimensions',[768,432]),('step',2),('offset',1)]:
                pin.unlink()
                r.write(pin,{**spec,key:bad})
                with self.assertRaisesRegex(ValueError,'Different render'):
                    review.cache_stamps(pics,out,guide)
            pin.unlink()
            r.write(pin,spec)
            (stamps/'00014.sha256').write_text('stale')
            with self.assertRaisesRegex(ValueError,'cached image 14'):
                review.inputs(cached)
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
