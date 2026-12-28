"""Measure native survey frames in place. No uploads or derived images."""
from pathlib import Path
import sys
import bpy
import numpy as np


def review(folder, expected):
    paths=sorted(folder.glob('*.png'))
    assert len(paths)==len(expected) and {int(p.stem) for p in paths}==set(expected)
    samples=[]
    issues=[]
    for path in paths:
        image=bpy.data.images.load(str(path),check_existing=False)
        try:
            assert tuple(image.size)==(1280,720)
            rgb=np.empty(1280*720*4,dtype=np.float32)
            image.pixels.foreach_get(rgb)
            assert np.isfinite(rgb).all()
            color=rgb.reshape(720,1280,4)[:,:,:3]
            # A blue sphere can exceed 51/255 in the blue channel everywhere.
            # Isolate diffuse color from clipped whites and actual loss of contrast.
            luma=color@np.array([.2126,.7152,.0722],dtype=np.float32)
            low,median,high=np.percentile(luma,[3,50,99.99])
            clipped=float(np.mean(color.min(axis=2)>.985))
            print('Survey image',path.stem,'luma 3/50/99.99, white',
                  round(low,4),round(median,4),round(high,4),round(clipped,5),flush=True)
            if high-low<=.07 or high<.2 or median>.83 or clipped>=.25:
                issues.append((path.stem,'exposure',low,median,high,clipped))
            # Keep a small numerical sample in memory to detect duplicate frames.
            block=luma.reshape(36,20,64,20).mean(axis=(1,3))
            for prev,other in samples:
                if np.max(np.abs(other-block))<=1.e-5:
                    issues.append(('Frozen',prev,path.stem))
            samples.append((path.stem,block))
        finally:
            bpy.data.images.remove(image)
    assert not issues,issues
    print('Verified distinct 1280 by 720 images',len(samples),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review(Path(args[0]),list(map(int,args[1:])))
