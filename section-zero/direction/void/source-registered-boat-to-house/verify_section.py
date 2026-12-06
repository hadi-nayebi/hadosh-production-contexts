"""Verify durations, canonical projections, word cues, decoded frames and sound."""
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from render import N, frame, side, depth, ease, local_offsets, C, pose
from shot_clock import starts, ids, durations, pose_time

movie=Path(sys.argv[1])
def ffjson(args):
    return json.loads(subprocess.check_output(args))
streams=ffjson(['ffprobe','-v','error','-show_streams','-of','json',str(movie)])['streams']
video=next(s for s in streams if s['codec_type']=='video')
audio=next(s for s in streams if s['codec_type']=='audio')
assert int(video['nb_frames'])==210+N
assert video['avg_frame_rate']=='30/1' and video['width']==1280 and video['height'] in (720,810)
assert abs(float(audio['duration'])-(210+N)/30)<.04
assert all(5<=d<=10 for d in durations)
rows=json.loads(Path('review-word-timing.json').read_text())
captions=' '.join(line.strip() for line in Path('Direction-review.srt').read_text().splitlines()
                  if line.strip() and not line.isdigit() and '-->' not in line)
assert captions==' '.join(r['line'] for r in rows)
times=[w['start'] for r in rows for w in r['words']]
assert np.all(np.diff(times)>=0)
origin,points,_=pose(0,side,ease,depth)
assert np.allclose(points-origin,side)
assert np.allclose(local_offsets(1).mean(axis=0),[0,0])
values=[]
for u in np.arange(5.8,14.1,1/30):
    anchor,ends,_=pose(u,side,ease,depth)
    values.append(np.linalg.norm(ends.mean(0)-anchor))
values=np.array(values)
assert values.max()>750
# Starting gently is crucial. Measure initial change against the main turn.
rate=np.abs(np.diff(values))*30
assert max(rate[:40]) < max(rate)*.14
cap=cv.VideoCapture(str(movie))
errors=[]
for k,d in zip(ids,durations):
    t=starts[ids.index(k)]+7
    for fraction in [.08,.48,.90]:
        idx=round((t+d*fraction)*30)
        cap.set(cv.CAP_PROP_POS_FRAMES,idx)
        ok,img=cap.read()
        assert ok
        target=frame(idx-210)
        errors.append(float(cv.absdiff(img[:720],target).mean()))
cap.release()
assert max(errors)<3.4,max(errors)
print(f"{len(ids)} complete beats; {len(errors)} sampled pictures; maximum mean absolute pixel error {max(errors):.3f}.")
print(f"{video['nb_frames']} frames; video {video['duration']} s; sound {audio['duration']} s.")
print(f"Initial projected shaft speed {max(rate[:40]):.1f} pixels/pose-second vs peak {max(rate):.1f}.")

# Across the actual houseboat transfer, compare both screen projections. A
# parallel copy can translate and change length without changing its angle.
import purpose_return
capture=[]
draw_difference=purpose_return.difference
def trace_difference(image,start,end,*args):
    capture.append((start.copy(),end.copy()))
    return draw_difference(image,start,end,*args)
purpose_return.difference=trace_difference
checks=0
try:
    for t in np.linspace(starts[ids.index('56')],starts[ids.index('57')],75):
        capture.clear()
        frame(round(t*30))
        if len(capture)!=2:continue
        first=capture[0][1]-capture[0][0]
        second=capture[1][1]-capture[1][0]
        cosine=first@second/(np.linalg.norm(first)*np.linalg.norm(second))
        assert cosine>.99999,(t,cosine)
        checks+=1
finally:
    purpose_return.difference=draw_difference
assert checks>55,checks
print(f"Matched directions of original and moving copy in {checks} transfer samples.")
