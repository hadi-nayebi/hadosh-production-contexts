"""Check the live origin in the encoded review and the alignment of the photographed junction."""
import cv2 as cv
import numpy as np
from render import C,side,flat,turning_offsets,im3,cell3,p3,layer,s3
assert np.allclose(turning_offsets(0),flat) and np.allclose(turning_offsets(1),side)
movie=cv.VideoCapture('Computer-entry-two-three-numbers.mp4')
movie.set(cv.CAP_PROP_POS_FRAMES,501)
for _ in range(105):
 ok,frame=movie.read()
 assert ok
 delta=np.abs(frame[360,640].astype(float)-np.array([171,189,177]))
 assert delta.max()<18,delta
photo=im3.copy()
layer(photo,cell3,p3,C,np.eye(2)*s3,1)
movie.set(cv.CAP_PROP_POS_FRAMES,684)
ok,frame=movie.read()
assert ok and np.abs(frame[344:377,624:657].astype(float)-photo[344:377,624:657]).mean()<8
print('Reference vectors, 105 consecutive encoded pivot frames, and photographed junction verified.')
