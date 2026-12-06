"""Tapered shafts and triangulated faces built from the projected sample tips."""
import cv2 as cv
import numpy as np

def surface(im,origin,center,ends,color,strength=1.):
    ends=np.asarray(ends,float)
    if len(ends)<3 or strength<.02:return
    vectors=ends-center
    if np.max(np.linalg.norm(vectors,axis=1))<3:return
    order=np.argsort(np.arctan2(vectors[:,1],vectors[:,0]))
    rim=np.int32(np.rint(ends[order]))
    shade=np.asarray(color,float)
    def ink(level):return tuple(int(v) for v in np.clip(shade*level*strength+[4,8,9],0,255))
    # A softly stepped density gradient makes the narrow end recede into the void.
    polygon=cv.convexHull(np.vstack([rim,np.int32([origin])]))
    cv.fillConvexPoly(im,polygon,ink(.065),cv.LINE_AA)
    for fraction in np.linspace(.12,.94,9):
        level=.065+.17*fraction**1.3
        ring=origin+(rim-origin)*fraction
        hull=cv.convexHull(np.int32(np.rint(np.vstack([ring,rim]))))
        cv.fillConvexPoly(im,hull,ink(level),cv.LINE_AA)
    # Connect the actual neighboring sample tips. Their unequal radii form the ragged edge.
    hub=np.int32(np.rint(center))
    for i,p in enumerate(rim):
        q=rim[(i+1)%len(rim)]
        light=.27+.16*(1+np.sin(i*2.31))/2
        cv.fillConvexPoly(im,np.array([hub,p,q]),ink(light),cv.LINE_AA)
        cv.line(im,p,q,ink(.58),1,cv.LINE_AA)
        cv.line(im,hub,p,ink(.40),1,cv.LINE_AA)
