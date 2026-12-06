"""Check the live origin in the encoded review and the alignment of the photographed junction."""
import cv2 as cv
import numpy as np
from render import C,side,flat,turning_offsets,im3,cell3,p3,layer,s3
assert np.allclose(turning_offsets(0),flat) and np.allclose(turning_offsets(1),side)
movie=cv.VideoCapture('Direction-from-boat-to-house.mp4')
movie.set(cv.CAP_PROP_POS_FRAMES,501)
from render import frame as render_frame
for i in range(105):
 ok,frame=movie.read()
 assert ok
 # Match the decoded junction against the corresponding uncompressed junction.
 # Grayscale registration separates position from chroma subsampling at thin shafts.
 reference=cv.cvtColor(render_frame(501+i-210),cv.COLOR_BGR2GRAY)[344:377,624:657]
 region=cv.cvtColor(frame[339:382,619:662],cv.COLOR_BGR2GRAY)
 match=cv.matchTemplate(region,reference,cv.TM_CCOEFF_NORMED)
 _,score,_,where=cv.minMaxLoc(match)
 assert score>.96 and where==(5,5),(i,score,where)
photo=render_frame(684-210)
movie.set(cv.CAP_PROP_POS_FRAMES,684)
ok,frame=movie.read()
assert ok and np.abs(frame[344:377,624:657].astype(float)-photo[344:377,624:657]).mean()<8
print('Reference vectors, 105 consecutive encoded pivot frames, and photographed junction verified.')
# Sample the registered start and end of the local speed orbit on the current clock.
from render import starts,ids
start=starts[ids.index('47')]+7
stop=starts[ids.index('48')]+7
for timestamp in (start+.10,stop-.10):
 movie.set(cv.CAP_PROP_POS_FRAMES,round(timestamp*30))
 ok,still=movie.read()
 assert ok and np.abs(still.astype(float)-render_frame(round((timestamp-7)*30))).mean()<2.5
