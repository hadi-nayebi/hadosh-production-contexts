"""Project an exponentially tapered envelope around the existing mean shaft."""
import cv2 as cv
import numpy as np

STATIONS=np.linspace(0,1,27)
# Radius is normalized at both ends; cross-sectional area follows its square.
RADIUS=np.expm1(3.4*STATIONS)/np.expm1(3.4)

def surface(im,origin,center,ends,color,strength=1.):
    ends=np.asarray(ends,float)
    if len(ends)<3 or strength<.02:return
    offsets=ends-center
    if np.max(np.linalg.norm(offsets,axis=1))<3:return
    axis=center-origin
    side=np.array([-axis[1],axis[0]])
    support=offsets@side
    extremes=offsets[[np.argmin(support),np.argmax(support)]]
    spine=origin+STATIONS[:,None]*axis
    left,right=(spine+RADIUS[:,None]*v for v in extremes)
    shade=np.asarray(color,float)
    def ink(value):return tuple(map(int,shade*(value*strength)+[4,8,9]))
    cv.fillPoly(im,[np.rint(np.vstack((left,right[::-1]))).astype('int32')],ink(.12),cv.LINE_AA)
    # Cross-section shading shares the curved outer profile; no straight hull or bands.
    ridge=spine+.22*(left-spine)
    cv.fillPoly(im,[np.rint(np.vstack((ridge,right[::-1]))).astype('int32')],ink(.18),cv.LINE_AA)
    cv.polylines(im,[np.rint(left[9:]).astype('int32')],False,ink(.30),1,cv.LINE_AA)
    cv.polylines(im,[np.rint(right[13:]).astype('int32')],False,ink(.23),1,cv.LINE_AA)
    order=np.argsort(np.arctan2(offsets[:,1],offsets[:,0]))
    rim=np.rint(ends[order]).astype('int32')
    hub=np.rint(center).astype('int32')
    for i,p in enumerate(rim):
        q=rim[(i+1)%len(rim)]
        normal=q-p
        lighting=.28+.12*normal[0]/max(1,np.linalg.norm(normal))
        cv.fillConvexPoly(im,np.array([hub,p,q]),ink(lighting),cv.LINE_AA)
        cv.line(im,p,q,ink(.55),1,cv.LINE_AA)
        cv.line(im,hub,p,ink(.34),1,cv.LINE_AA)
