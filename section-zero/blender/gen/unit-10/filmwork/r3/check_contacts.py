"""Measure native survey frames in place. No uploads or derived images."""
from pathlib import Path
import sys
import bpy
import numpy as np


def review(folder, expected):
    paths=sorted(folder.glob('*.png'))
    assert len(paths)==len(expected) and {int(p.stem) for p in paths}==set(expected)
    samples=[]
    for path in paths:
        image=bpy.data.images.load(str(path),check_existing=False)
        try:
            assert tuple(image.size)==(1280,720)
            rgb=np.empty(1280*720*4,dtype=np.float32)
            image.pixels.foreach_get(rgb)
            assert np.isfinite(rgb).all()
            peak=rgb.reshape(720,1280,4)[:,:,:3].max(axis=2)
            low,high=np.percentile(peak,[3,99.99])
            light=float(np.mean(peak>.2))
            print('Survey image',path.stem,'low, high, lit',round(low,4),round(high,4),round(light,5),flush=True)
            assert high-low>.07 and .00005<light<.998,('Check exposure',path.stem)
            # Keep a small numerical sample in memory to detect duplicate frames.
            block=peak.reshape(36,20,64,20).mean(axis=(1,3))
            for prev,other in samples:
                assert np.max(np.abs(other-block))>1.e-5,('Frozen',prev,path.stem)
            samples.append((path.stem,block))
        finally:
            bpy.data.images.remove(image)
    print('Verified distinct 1280 by 720 images',len(samples),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review(Path(args[0]),list(map(int,args[1:])))
