import numpy as np
import cv2 as cv

def geometry(t, local, ease):
    retreat = ease(t, .65, 5.5) * (1-ease(t, 26.9, 28.7))
    side_view = ease(t, 6.9, 12.9) * (1-ease(t, 22.4, 26.1))
    angle = np.radians(76)*side_view
    distance = 3650*retreat
    scale = 1/(1+4.3*side_view)
    center = np.array([640.,360.])
    # The camera orbits the common origin, widening to include the full bundle.
    origin = center + np.array([-distance*np.sin(angle)*scale*.50,0])
    tips = origin + np.column_stack((local[:,0]*np.cos(angle)+distance*np.sin(angle),local[:,1]))*scale
    return origin,tips,retreat

def halo(im,center,radius,strength):
    x,y=np.rint(center).astype(int)
    r=int(np.ceil(3*radius))
    left,right=max(0,x-r),min(im.shape[1],x+r+1)
    top,bottom=max(0,y-r),min(im.shape[0],y+r+1)
    yy,xx=np.ogrid[top:bottom,left:right]
    light=np.exp(-((xx-x)**2+(yy-y)**2)/(2*radius**2))*strength
    roi=im[top:bottom,left:right]
    roi[:]=np.clip(roi+light[:,:,None]*np.array([75,115,104]),0,255)
