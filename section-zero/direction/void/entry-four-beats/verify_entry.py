"""Measure the delivered film cell against the actual dark background, including its first frames."""
import cv2 as cv,numpy as np
from render import void
cap=cv.VideoCapture('Computer-entry-two-three-numbers.mp4')
cap.set(cv.CAP_PROP_POS_FRAMES,142)
widths=[]
for i in range(216):
 ok,im=cap.read();assert ok
 delta=cv.absdiff(im,void).max(axis=2)
 ys,xs=np.where(delta>31)
 widths.append(np.ptp(xs)+1)
coef=np.polyfit(np.arange(216),widths,1)
err=max(abs(np.polyval(coef,np.arange(216))-widths))
assert min(np.diff(widths))>0 and err<5,(coef,err,widths[:10])
print('Cell widths at entry and 1, 2, 3, 4, 5, 6, 7 seconds:',widths[::30], 'slope',coef[0],'worst residual',err)
