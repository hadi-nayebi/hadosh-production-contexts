"""Check packet preservation and continuity of the restored full Direction cut."""
from pathlib import Path
from itertools import pairwise
import sys

import av
import cv2 as cv
import numpy as np
from clean_direction_audio import river_reference, RIVER_CLOCK
from focused_review import frames, TICKS
from repair_848 import RATE, pcm

def video_and_audio(base,final):
    removed=384
    shift=removed*1600
    clock_change=13578
    for kind,unit,offset in (('video',TICKS,removed*TICKS),('audio',1024,shift)):
        with av.open(base) as a,av.open(final) as b:
            old=getattr(a.streams,kind)[0]
            new=getattr(b.streams,kind)[0]
            if kind=='audio':
                assert new.duration==old.duration-shift
            original={p.pts:p for p in a.demux(old) if p.pts is not None}
            pts=[]
            kept=0
            for packet in b.demux(new):
                q=packet.pts
                if q is None:continue
                pts.append(q)
                cut=clock_change*(TICKS if kind=='video' else 1600)
                # The materials chart and local score join are the only changes
                # after the prepared house/language/audio master.
                tolerance=24*15360 if kind=='video' else 10240
                if abs(q-cut)>tolerance:
                    p=original[q+offset*(q>=cut)]
                    # A resumed video GOP may receive its existing decoder headers.
                    if kind=='audio' or not p.is_keyframe:
                        assert bytes(p)==bytes(packet),(kind,q)
                        kept+=1
            expected=len(original)-(removed if kind=='video' else shift//unit)
            assert len(pts)==expected
            assert all(y-x==unit for x,y in pairwise(sorted(pts)))
            print(kind,'packets',len(pts),'unaffected packets verified',kept)

def continuity(final):
    # Compare two neighboring source exposures at the edit and both of its
    # shoulders. All should share the full-cost projection and camera pose.
    blur=lambda x:cv.GaussianBlur(cv.cvtColor(x,cv.COLOR_BGR2GRAY),(5,5),0)
    join=frames(final,13575,8)
    steps=[np.abs(blur(a).astype('f4')-blur(b)).mean() for a,b in pairwise(join)]
    assert max(steps)<.5,steps
    print('Material picture join max mean luma step',round(float(max(steps)),3))

def no_river(final,previous):
    # Verify against the exact source effect in rendered audio after AAC muxing.
    delta=384*1600
    lo,hi=[round(t*RATE) for t in (747.49,748.79)]
    a=pcm(previous,lo,hi)
    b=pcm(final,lo-delta,hi-delta)
    effect=river_reference()[lo-RIVER_CLOCK:hi-RIVER_CLOCK]
    s=lambda x:(x[:,0]-x[:,1])*.5
    ref=np.dot(s(a),s(effect))
    residual=np.dot(s(b),s(effect))/ref
    assert abs(residual)<.11,residual
    print('River residual fraction after encoding',round(float(abs(residual)),3))

if __name__=='__main__':
    pretrim,original,final=map(Path,sys.argv[1:])
    video_and_audio(pretrim,final)
    continuity(final)
    no_river(final,original)
