"""Retire the old survey before drawing the new tray graph during the third-axis orbit."""
from pathlib import Path
import sys

import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator

import approved_direction as edit
import focused_review as film

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'Section-Zero-Direction-Restored-House.mp4'
TARGET=ROOT/'Section-Zero-Direction-Restored-Workshop-Handoff.mp4'
FIRST,LAST=7148,7173
OLD,NEW=7155,7173

def handoff():
    sys.path.insert(0,str(ROOT/'scopes-1'))
    import spatial
    scene=spatial.s
    clock=PchipInterpolator(
        np.arange(238.,243.41,.2),
        [7,7,7,9,12,18,25,33,41,49,56,62,68,73,78,83,86,91,94,99,104,110,115,121,128,135,143,143],
    )
    warp={}
    for frame in range(FIRST,LAST+1):
        phase=scene.ease(float(clock(frame/30))/143.1,0,1)
        corners=scene.project(scene.camera(phase),scene.world)
        warp[frame]=cv.getPerspectiveTransform(np.float32(scene.rect),np.float32(corners))

    def project(image,frame,reverse=False):
        matrix=np.linalg.inv(warp[frame]) if reverse else warp[frame]
        return cv.warpPerspective(image,matrix,(1280,720),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    clean=scene.tray[:,:,:3][:,:,::-1].astype('f4').copy()
    old=project(film.frames(SOURCE,OLD,1)[0],OLD,True).astype('f4')
    new=project(film.frames(SOURCE,NEW,1)[0],NEW,True).astype('f4')
    # Keep the rim, surrounding props and room in their original rendered exposures.
    outline=scene.outline.copy()
    center=outline.mean(0)
    outline=center+(outline-center)*np.array([.945,.91])
    inside=np.zeros(clean.shape[:2],np.uint8)
    cv.fillConvexPoly(inside,np.int32(np.rint(outline)),255,cv.LINE_AA)
    quiet=(inside>100)&(old.mean(2)>145)&(new.mean(2)>145)
    for k in range(3):
        same=quiet&(abs(old[:,:,k]-new[:,:,k])<4)
        assert np.count_nonzero(same)>10000
        clean[:,:,k]+=np.median(((old+new)*.5-clean)[:,:,k][same])
    inside=cv.GaussianBlur(inside,(0,0),3.5).astype('f4')/255
    def at(im,time):
        frame=round(time*30)
        weight=film.smooth(frame,FIRST,OLD)*(1-film.smooth(frame,7169,LAST))
        if not weight:return im
        outgoing=1-film.smooth(frame,7153,7159)
        incoming=film.smooth(frame,7159,7169)
        plate=old*outgoing+new*incoming+clean*(1-outgoing-incoming)
        plate=np.uint8(np.clip(np.rint(plate),0,255))
        film.compose(im,(0,0,1280,720),project(plate,frame),project(inside,frame)[...,None]*weight)
        return im
    return at

if __name__=='__main__':
    edit.MASTER,edit.TARGET=SOURCE,TARGET
    edit.apply_patches([(FIRST/30,LAST/30,handoff)],stem='third-axis-handoff')
