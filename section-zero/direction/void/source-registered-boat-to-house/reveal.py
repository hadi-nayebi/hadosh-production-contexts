from pathlib import Path
import math
import cv2 as cv
import numpy as np

# One spatial coordinate and clock across the side view and average reveal.
fleet_order=['canoe','galleon','tugboat','kayak','houseboat','trireme','ferry','coracle','yacht','cutter','longship','runabout','racing shell','hovercraft','catamaran']
sprites=[]
for name in fleet_order:
    sprite=cv.imread(str(Path(__file__).parent/'fleet'/(name+'.png')),cv.IMREAD_UNCHANGED)
    sprite[:,:,:3]=np.clip(sprite[:,:,:3].astype(float)*1.38+12,0,255)
    sprites.append(sprite)
def stream(im,t):
    for index,sprite in enumerate(sprites):
        x=int(round(1280+index*210-(t-5.7)*181))
        a=max(0,x);b=min(im.shape[1],x+sprite.shape[1])
        if a>=b:continue
        part=sprite[:,a-x:b-x]
        alpha=np.minimum(1,part[:,:,3:4].astype(float)/205)
        roi=im[76:181,a:b]
        roi[:]=roi*(1-alpha)+part[:,:,:3]*alpha

def pose(t,flat,ease):
    retreat=ease(t,1.15,5.65)*(1-ease(t,28.6,30.45))
    turn=ease(t,7.2,13.35)*(1-ease(t,24.7,28.10))
    angle=math.radians(73)*turn
    depth=3600*retreat
    scale=1/(1+3.0*turn)
    span=depth*math.sin(angle)*scale
    origin=np.array([640-span*.5,360+60*turn])
    tips=origin+np.column_stack((span+flat[:,0]*math.cos(angle)*scale,flat[:,1]*scale))
    return origin,tips,retreat
def glow(im,origin,radius,amount):
    x,y=np.rint(origin).astype(int)
    w=math.ceil(radius)
    yy,xx=np.ogrid[-w:w+1,-w:w+1]
    normalized=np.minimum(1.,np.hypot(xx,yy)/radius)
    # A narrow luminous core and a broad Gaussian skirt fade into the void.
    g=(.42*np.exp(-12*normalized**2)+.58*np.exp(-4*normalized**2))
    g*=amount*(1-normalized**6)**2
    roi=im[y-w:y+w+1,x-w:x+w+1]
    roi[:]=np.clip(roi+g[:,:,None]*np.array([62,83,75]),0,255)
