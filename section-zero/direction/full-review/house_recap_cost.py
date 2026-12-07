"""Keep the selected house-axis name consistent when the concept map returns."""
from pathlib import Path
import cv2 as cv
import numpy as np
import approved_direction as assembly
import focused_review as film
from continuous_direction_picture import ROOT,CUT

def make():
    from vector_art import text
    x,y,X,Y=1040,217,1193,252
    row=np.s_[y:Y,x:X]
    source=film.frames(CUT,706*30,1)[0]
    ref=cv.cvtColor(source[row].copy(),cv.COLOR_BGR2GRAY)
    glyph=np.uint8(ref>101)*255
    mask=cv.dilate(glyph,np.ones((3,3),np.uint8))
    color=np.median(source[row][ref>160],axis=0)
    def patch(im,t):
        if not 692<=t<712:return im
        patch=im[row]
        value=cv.cvtColor(patch,cv.COLOR_BGR2GRAY)
        if value.max()<68:return im
        score=cv.matchTemplate(value,ref,cv.TM_CCOEFF_NORMED)[0,0]
        if score<.85:return im
        alpha=np.clip((np.percentile(value[mask>0],96)-30)/(np.percentile(ref[mask>0],96)-30),0,1)
        im[row]=cv.inpaint(patch.copy(),mask,2,cv.INPAINT_TELEA)
        text(im,'material cost',1043,233,22,float(alpha),color,left=True)
        return im
    return patch

if __name__=='__main__':
    assembly.load_computer()
    assembly.MASTER=CUT
    assembly.TARGET=ROOT/'cont-picture-final.mp4'
    assembly.apply_patches([(692,712,make)])
