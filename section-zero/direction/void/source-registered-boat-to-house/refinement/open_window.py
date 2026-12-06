"""Keep the CRT and open-window layers registered throughout both dolly moves."""
import ctypes
from pathlib import Path
import subprocess as sp

import cv2 as cv
import numpy as np

from vector_art import WIDTH as W, HEIGHT as H, MID, ease, blend, mix


def unit(a):
    return a/np.linalg.norm(a)


def ptr(a):
    return ctypes.c_void_p(a.ctypes.data)


class WindowExit:
    def __init__(self,assets):
        self.assets=Path(assets)
        self.room=self.load("open-workshop.jpg")
        self.river=self.load("river-exterior.jpg")
        # The visible opening is the empty space even when the shutters are projected.
        self.corners=np.array(((459,104),(821,104),(822,537),(459,537)),dtype=np.float64)
        self.aperture_center=self.corners.mean(axis=0)
        yy,xx=np.mgrid[:H,:W]
        self.x,self.y=xx.astype('float32'),yy.astype('float32')
        rawmask=np.zeros((H,W),np.uint8)
        water=np.array(((.08,.66),(.29,.399),(.44,.352),(.62,.37),(.83,.44),
                        (.94,.52),(.90,.59),(.76,.60),(.51,.55),(.48,.753),
                        (.31,.824),(.15,.76)))
        cv.fillPoly(rawmask,[np.rint(water*(W,H)).astype('int32')],255,cv.LINE_AA)
        self.flow=cv.GaussianBlur(rawmask.astype('float32')/255,(0,0),9.0)
        data=np.load(self.assets/"mesh.npz")
        self.vertices=np.ascontiguousarray(data["vertices"],dtype="f4")
        self.triangles=np.ascontiguousarray(data["triangles"],dtype="i4")
        self.normals=np.ascontiguousarray(data["normals"],dtype="f4")
        self.colors=np.ascontiguousarray(data["colors"],dtype="u1")
        names=np.char.lower(data["names"].astype(str))
        self.glass_mask=np.ascontiguousarray((np.char.find(names,"glass")>=0)[data["part"]],dtype="u1")
        self.glass=np.asarray(data["glass"])
        self.glass=self.glass[np.lexsort((self.glass[:,0],-self.glass[:,2]))][[0,1,3,2]]
        binary=self.assets/"raster.so"
        source=self.assets/"raster.cpp"
        if not binary.exists() or binary.stat().st_mtime<source.stat().st_mtime:
            sp.run(["g++","-O3","-shared","-fPIC",str(source),"-o",str(binary)],check=True)
        self.draw=ctypes.CDLL(str(binary)).draw
        self.gc=self.glass.mean(axis=0)

    def load(self,file):
        im=cv.imread(str(self.assets/file))
        if im is None:
            raise FileNotFoundError(file)
        return cv.resize(im,(W,H),interpolation=cv.INTER_AREA)

    def flow_river(self,t):
        a=np.sin(.32*self.y+.013*self.x-3.4*t)
        b=np.sin(.158*self.y-.016*self.x-2.2*t)
        return cv.remap(self.river,self.x+(a+.36*b)*self.flow,
                        self.y+.25*b*self.flow,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)

    def compose(self,t,near,far,reveal=1.):
        river=cv.warpAffine(self.flow_river(t),far,(W,H),
                            flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        if reveal<=.001:
            return river
        window=cv.warpAffine(self.room,near,(W,H),
                             flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        ring=cv.transform(self.corners[None],near)[0]
        inner=np.zeros((H,W),np.uint8)
        cv.fillConvexPoly(inner,np.rint(ring).astype("i4"),255,cv.LINE_AA)
        # The thin contact edge remains warm on the frame without tinting the outdoors.
        alpha=cv.GaussianBlur(inner.astype("f4")/255,(0,0),1.17)
        alpha=1-(1-alpha)*reveal
        return cv.blendLinear(window,river,1-alpha,alpha)

    def leave_window(self,t,length):
        progress=ease(t,.28,7.42)
        depth=np.exp(np.log(5.65)*progress)
        aim=blend(self.aperture_center,MID,progress)
        near=np.column_stack((np.eye(2)*depth,aim-depth*self.aperture_center)).astype("f4")
        # The far side moves only slightly while the sill and shutters pass the lens.
        far_scale=1.025+.073*progress
        rotation=-.35*(1-progress)
        far=cv.getRotationMatrix2D(tuple(MID),rotation,far_scale)
        far[:,2]+=(-10*(1-progress),34*(1-progress)-3*ease(t,6.15,length))
        edge=1-ease(progress,.96,1.)
        return self.compose(t,near,far,edge)

    def basis(self,eye,target):
        f=unit(target-eye)
        side=unit(np.cross(f,(0.,0.,1.)))
        vert=np.cross(f,side)
        # Y down on screen and Z forward.
        return np.array((side,vert,f))

    def project(self,world,eye,basis,focal):
        projected=(world-eye)@basis.T
        depth=projected[:,2:]
        return np.column_stack((MID+focal*projected[:,:2]/np.maximum(depth,.003),depth))

    def leave_monitor(self,diagram,t,length):
        advance=ease(t,.82,7.99)
        pan=ease(t,4.43,8.52)
        eye=blend(self.gc+(0.,-.462,0.),(.12,-2.21,1.11),advance)
        target=blend(self.gc,np.array((-.12,-.24,.55)),advance)
        # Shift the view left from the physical CRT toward the already sharp opening.
        eye+=np.array((-.34,-.16,.04))*pan
        target+=np.array((-2.58,.74,.24))*pan
        axes=self.basis(eye,target)
        focal=1110.-224.*pan
        wide=self.leave_window(0.,9.)
        if pan<.999:
            base_scale=1+.23*(1-pan)*advance
            m=cv.getRotationMatrix2D(tuple(MID),0,base_scale)
            m[:,2]+=np.array((88.*(1-pan)*advance,-20*(1-pan)*advance))
            room=cv.warpAffine(wide,m,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
        else:
            room=wide.copy()
        if advance<.001:
            return diagram.copy()
        if pan>.996:
            return room
        projected=self.project(self.vertices,eye,axes,focal)
        projected=np.ascontiguousarray(projected)
        screen=self.project(self.glass,eye,axes,focal)[:,:2].astype('f4')
        # A soft contact shadow stays anchored to the keyboard and cabinet feet.
        floor=self.project(np.array(((-.50,-.67,0),(.49,-.67,0),(.49,.30,0),(-.50,.30,0))),
                           eye,axes,focal)
        if advance>.36:
            shadow=np.zeros((H,W),np.uint8)
            cv.fillConvexPoly(shadow,np.rint(floor[:,:2]).astype('i4'),210,cv.LINE_AA)
            amount=cv.GaussianBlur(shadow.astype("f4")/255,(0,0),9.3)*.26
            room[:]=np.uint8(room*(1-amount[...,None]))
        facing=(eye-self.vertices).astype(float)
        facing/=np.linalg.norm(facing,axis=1)[:,None]
        sun=unit(np.array((-.46,-.31,.79)))
        half=facing+sun
        half/=np.linalg.norm(half,axis=1)[:,None]
        light=np.ascontiguousarray(.68+.32*np.maximum(0,self.normals@sun)
                                   +.089*np.maximum(0,np.sum(self.normals*half,axis=1))**20)
        mask=np.zeros((H,W),np.uint8)
        depth=np.full((H,W),1e8,np.float32)
        self.draw(W,H,len(self.triangles),*[ptr(q) for q in (
            projected,self.triangles,self.colors,light,self.vertices,self.glass_mask,room,mask,depth)])
        if np.all(np.isfinite(screen)) and np.any(mask):
            given=np.float32(((0,0),(W,0),(W,H),(0,H)))
            matrix=cv.getPerspectiveTransform(given,screen)
            span=(np.linalg.norm(screen[1]-screen[0])+np.linalg.norm(screen[2]-screen[3]))*.5
            spread=min(3.2,max(0.,(W/max(1.,span)-1.0)*.67))
            texture=diagram
            if spread>.16:
                # Antialias the dense coordinate field before it fits into the CRT.
                # Keep the numerals and concept rays on the unaffected glass layer.
                texture=diagram.copy()
                grid=texture[220:556,87:609]
                grid[:]=cv.GaussianBlur(grid,(0,0),spread)
            picture=cv.warpPerspective(texture,matrix,(W,H),flags=cv.INTER_LINEAR,
                                       borderMode=cv.BORDER_REPLICATE)
            # The map keeps its geometry within the glass and gets one subdued reflection.
            beam=np.clip(1-np.abs((self.x+0.32*self.y)-(905-430*advance))/94,0,1)**2
            picture=np.uint8(np.clip(picture+(beam*ease(t,1.56,3.83)*14)[...,None],0,255))
            alpha=cv.GaussianBlur(mask.astype("f4"),(0,0),.62)
            room=cv.blendLinear(room,picture,1-alpha,alpha)
        return mix(diagram,room,ease(t,.76,1.39))
