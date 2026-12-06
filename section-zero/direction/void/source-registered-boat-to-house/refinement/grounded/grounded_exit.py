"""Return through the same registered CRT and approach the original workshop window."""
from pathlib import Path
import sys

import cv2 as cv
import numpy as np

from vector_art import WIDTH as W, HEIGHT as H, MID, ease, blend, mix


ASSETS=Path(__file__).resolve().with_name("assets")
sys.path.insert(0,str(ASSETS))
import entry
sys.path.pop(0)

SIZE=(W,H)
SCREEN=np.float32(((0,0),(W,0),(W,H),(0,H)))
GLASS=entry.world(entry.m["glass"])
# The paired upper leaves of the original window are opened above its sill.
WINDOW=np.float32(((405,14),(682,14),(680,271),(405,285)))
INNER=np.float32(((416,23),(675,23),(673,261),(416,276)))
TARGET=INNER.mean(axis=0)


class GroundedExit:
    def __init__(self):
        self.stage=self.load("stage.jpg")
        self.outdoor=self.load("river-exterior.jpg")
        self.make_window()
        self.room=entry.room.copy()
        self.room[:H,:W]=self.open_at_rest
        self.anchor_and_direction=(entry.anchor.copy(),entry.ahead.copy())

    @staticmethod
    def load(name):
        bgr=cv.imread(str(ASSETS/name))
        if bgr is None:
            raise FileNotFoundError(name)
        return cv.resize(bgr,SIZE,interpolation=cv.INTER_AREA)

    def make_window(self):
        frame=self.stage.copy()
        cv.fillConvexPoly(frame,np.rint(WINDOW).astype("i4"),(37,45,57),cv.LINE_AA)
        for a,b,color,width in [
            (WINDOW[0],WINDOW[1],(99,114,131),4),
            (WINDOW[3],WINDOW[2],(67,88,113),6),
            (WINDOW[0],WINDOW[3],(73,92,111),7),
            (WINDOW[1],WINDOW[2],(45,63,82),7),
            (INNER[3],INNER[2],(105,119,129),2),
        ]:
            cv.line(frame,tuple(np.int32(a)),tuple(np.int32(b)),color,width,cv.LINE_AA)
        # Leaves are thin side facets above the unchanged original sill and crockery.
        for points,color in [
            ([(399,17),(413,24),(413,272),(396,294)],(68,83,105)),
            ([(677,25),(687,12),(697,270),(676,264)],(55,71,97)),
        ]:
            cv.fillConvexPoly(frame,np.int32(points),color,cv.LINE_AA)
        aperture=np.zeros((H,W),np.uint8)
        cv.fillConvexPoly(aperture,np.rint(INNER).astype("i4"),255,cv.LINE_AA)
        self.window_mask=aperture
        self.near_plate=frame
        self.open_at_rest=self.window_picture(0.)
        assert np.array_equal(self.stage[360:,:],self.open_at_rest[360:,:])

    def far_picture(self,p):
        # The same river plate remains behind the opening and becomes the exterior.
        factor=1.025+.075*p
        far=cv.getRotationMatrix2D(tuple(MID),0.,factor)
        far[:,2]+=(TARGET-MID)*(1-p)*.26
        bgr=cv.warpAffine(self.outdoor,far,SIZE,flags=cv.INTER_LINEAR,
                          borderMode=cv.BORDER_REFLECT101)
        return bgr

    def window_picture(self,p):
        scale=np.exp(np.log(6.1)*p)
        # Pin the aperture during the first part of the push, then center it.
        aim=blend(TARGET,MID,ease(p,0,.92))
        mat=np.column_stack((np.eye(2)*scale,aim-scale*TARGET)).astype("f4")
        near=cv.warpAffine(self.near_plate,mat,SIZE,flags=cv.INTER_LINEAR,
                           borderMode=cv.BORDER_REFLECT101)
        outside=self.far_picture(p)
        # Place the far view at the same center as the aperture. The far plane
        # travels a fraction of the trim's screen motion.
        slide=.43*(TARGET-MID)*(1-p)
        outside=cv.warpAffine(outside,np.float32(((1,0,slide[0]),(0,1,slide[1]))),SIZE,
                              borderMode=cv.BORDER_REFLECT101)
        ring=cv.warpAffine(self.window_mask,mat,SIZE,flags=cv.INTER_LINEAR)
        alpha=cv.GaussianBlur(ring.astype("f4")/255,(0,0),.68)
        return cv.blendLinear(near,outside,1-alpha,alpha)

    def reverse(self,texture,t,duration):
        progress=ease(t,.60,duration-.40)
        # Depart the glass slowly before retracing the rest of the original path.
        p=.82*(1-progress**1.66)
        if progress<=.0001:
            return texture.copy()
        if p<=.0001:
            return self.open_at_rest.copy()
        old=entry
        eye,axes=old.camera(p)
        gh=old.plane_h(eye,axes,old.up,old.anchor)
        wh=old.plane_h(eye,axes,old.walln,old.line[0])
        pan=self.room.copy()
        pan[old.shadow_slice]=np.uint8(pan[old.shadow_slice]*old.shade)
        room=cv.warpPerspective(pan,wh,SIZE,borderMode=cv.BORDER_REPLICATE)
        tabletop=cv.warpPerspective(pan,gh,SIZE,borderMode=cv.BORDER_REPLICATE)
        points=(old.line-eye)@axes.T@old.K.T
        a,b,c=np.cross(points[0],points[1])
        side=np.sign(np.dot((a,b,c),old.K@axes@(old.anchor-eye)))
        below=side*(a*old.pixel_x+b*old.pixel_y+c)>=0
        room[below]=tabletop[below]
        projected=np.ascontiguousarray(old.proj(old.vertices,eye,axes))
        view=eye-old.vertices
        view/=np.linalg.norm(view,axis=1)[:,None]
        light=old.unit(np.array([-.5,.86,-.41]))
        half=view+light
        half/=np.linalg.norm(half,axis=1)[:,None]
        value=np.ascontiguousarray(.69+.33*np.maximum(0,old.norm@light)
                                   +.095*np.maximum(0,np.sum(old.norm*half,axis=1))**18)
        portal=np.zeros((H,W),np.uint8)
        depth=np.full(portal.shape,1e8,np.float32)
        old.draw(W,H,len(old.tri),*[old.ptr(q) for q in (
            projected,old.tri,old.colors,value,old.localverts,old.glassmask,room,portal,depth)])
        if np.any(portal):
            measured=old.proj(GLASS,eye,axes)[:,:2].astype("f4")
            panel=blend(SCREEN,measured,ease(progress,.06,.34)).astype("f4")
            homography=cv.getPerspectiveTransform(SCREEN,panel)
            picture=cv.warpPerspective(texture,homography,SIZE,flags=cv.INTER_LINEAR,
                                       borderMode=cv.BORDER_REPLICATE)
            alpha=cv.GaussianBlur(portal.astype("f4"),(3,3),.48)
            room=cv.blendLinear(room,picture,1-alpha,alpha)
        return mix(texture,room,ease(progress,.006,.14))

    def outside(self,t,duration):
        progress=ease(t,.28,min(7.2,duration-.72))
        return self.window_picture(progress)
