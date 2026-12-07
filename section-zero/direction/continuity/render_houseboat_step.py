"""Regenerate the houseboat displacement on the corrected Direction review.

From the unpacked Continuity project, apply houseboat-step.patch with patch -p1.
Put this file alongside render_approved_beats_051_067.py. Then run:
    PYTHONPATH=source python render_houseboat_step.py BASELINE REVIEW OUTPUT

BASELINE is Five Direction Revisions (Drive 1L3GV76O_VNaxpEMQ1nAPazjkUN1zBP-6).
REVIEW is Corrected Boat Comparison (Drive 1OrKnu1xBiUGJdA1iT6zAqUAwwAyt5gGX).
The output copies REVIEW's original audio and reconstructs its visual clock.
"""
import argparse
from pathlib import Path
import subprocess as sp

import cv2 as cv
from scipy.interpolate import PchipInterpolator

import purpose_return as revision
import render as source
try:
    from render_approved_beats_051_067 import END, HOUSE_CLOCK, REMOVE, edit
except ModuleNotFoundError:
    from render_approved import END, HOUSE_CLOCK, REMOVE, edit
from shot_clock import ids, pose_time, starts

FIRST, LAST = 2931, 3612  # review clock, including handles
SHIFT = 12               # inherited 0.400-second pause trim from Beat 059
FPS = 30
# Keep the houseboat in frame for its spoken callback, then rejoin the original
# flight toward the house cluster before the next line begins.
VISIT = PchipInterpolator([115.4,116.1,118.35,119.4,120.45],
                         [115.4,116.0,116.88,118.48,120.45])
API = (source.C,source.local_offsets(1),source.names,source.void,source.arrow,source.circle,
       source.labels,source.ease,source.blend,source.glow,source.line,None,source.color,
       source.boat_origin,source.MEAN_INK,source.measurement_axes)

def change(index, base):
    if not FIRST <= index < LAST:
        return base
    real = (index + SHIFT)/FPS
    picture_time = float(VISIT(real)) if 115.4 < real < 120.45 else real
    pose = pose_time(picture_time)
    revised = revision.scene(pose,API,real-starts[ids.index('54a')],story_time=real)
    # A continuous replacement of one graph shot. The short handles are in the
    # existing holds around this passage, while the underlying geometry agrees.
    mix=source.ease(index,FIRST,FIRST+14)*(1-source.ease(index,LAST-15,LAST))
    return cv.addWeighted(revised,mix,base,1-mix,0)

def render(baseline, review, target):
    cap=cv.VideoCapture(str(baseline))
    if cap.get(cv.CAP_PROP_FRAME_COUNT) < END:
        raise ValueError('The baseline is shorter than the review interval.')
    process=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24',
                      '-s','1280x720','-r','30','-i','pipe:0','-i',str(review),
                      '-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p',
                      '-preset','fast','-crf','15','-threads:v','6','-colorspace','bt709',
                      '-color_primaries','bt709','-color_trc','bt709',
                      '-c:a','copy','-movflags','+faststart',str(target)],stdin=sp.PIPE)
    try:
        last=-1
        for index in range(END):
            if REMOVE[0] <= index < REMOVE[1]:
                continue
            t=index/FPS
            camera=float(HOUSE_CLOCK(t)) if 134.4 < t < 142.3 else t
            desired=round(camera*FPS)
            while last < desired:
                ok,original=cap.read()
                if not ok:
                    raise RuntimeError(f'Input ended at frame {last}')
                last+=1
            image=original.copy()
            edit(image,t,desired/FPS)
            playback=index if index < REMOVE[0] else index-SHIFT
            process.stdin.write(change(playback,image).tobytes())
    finally:
        cap.release()
        process.stdin.close()
        result=process.wait()
    if result:
        raise RuntimeError(f'Encoder failed with status {result}')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('review',type=Path)
    parser.add_argument('target',type=Path)
    opts=parser.parse_args()
    render(opts.baseline,opts.review,opts.target)
