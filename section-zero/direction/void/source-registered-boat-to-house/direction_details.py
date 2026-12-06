"""Secondary directional copies, tip projections and temporary projection keys."""
from functools import lru_cache
import math
import numpy as np
import cv2 as cv
from PIL import Image,ImageFont,ImageDraw
from home_space import area_age,HOMES,LOCATION_CODES

def feed(im,source,origin,displacement,clock,level,line,color):
    # All chevrons stay parallel to their parent offset; fading is strongest at
    # birth and arrival so that the landmark direction remains the brightest mark.
    if level<.002:return
    length=np.linalg.norm(displacement)
    if length<9:return
    axis=displacement/length
    normal=np.array([-axis[1],axis[0]])
    for step in (0,.34,.68):
        elapsed=clock-step
        if elapsed<0:continue
        phase=elapsed%1
        travel=phase*phase*(3-2*phase)
        head=source+(origin-source)*travel+displacement*(.035+.20*travel)
        size=3.5+6.5*travel
        tail=head-axis*size
        strength=level*math.sin(math.pi*phase)**.7
        pigment=np.array(color)*(.36*strength)
        if strength<.09:continue
        line(im,tail,head,pigment,1)
        for sign in [-1,1]:line(im,head,head-axis*size*.39+sign*normal*size*.23,pigment,1)

def member_offsets(name, workshop, purpose, groups):
    if name in ('patrol','sport','transport'):
        return purpose[np.asarray(groups)==name]
    if name in ('wood','brick','stone'):
        return area_age[[home[3]==name for home in HOMES]]
    # These small study projections show variation within the example set.
    # Cluster-centering and normalization happen once, in the wide camera.
    if name=='speed':
        return workshop[:-1]
    if name=='size':
        return area_age[:, [0, 1]] * [1, .22]
    if name=='age':
        return area_age[:, [0, 1]] * [.22, 1]
    return np.column_stack((LOCATION_CODES*65,area_age[:,1]*.65))

FONT='/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'
@lru_cache(None)
def key_image(name,groups):
    im=Image.new('RGBA',(292,104));d=ImageDraw.Draw(im)
    title=ImageFont.truetype(FONT,24)
    body=ImageFont.truetype(FONT,20)
    d.text((10,5),name,font=title,fill=(232,225,203,255))
    d.text((10,45),groups,font=body,fill=(216,232,228,255))
    return np.array(im)[:,:,[2,1,0,3]].copy()

def key(im,where,name,first,second,change,opacity,line,anchor):
    if opacity<=0:return
    x,y=where;w,h=292,82
    col=np.array([142,150,128])*opacity
    edge=np.array([x+w if x<400 else x,y+30])
    line(im,edge,anchor,col*.56,1)
    for i,(label,p) in enumerate([(first,1-change),(second,change)]):
        if p<=0:continue
        slide=round(29*(change if i==0 else change-1))
        tile=key_image(name,label)
        # Fixed concept title, vertically sliding property rows within the key.
        if i==0 or change==1:
            alpha=tile[:38,:,3:4].astype(float)*opacity/255
            reg=im[y:y+38,x:x+w];reg[:]=reg*(1-alpha)+tile[:38,:,:3]*alpha
        sub=tile[39:75]
        yy=y+39-slide
        alpha=sub[:,:,3:4].astype(float)*p*opacity/255
        valid=(np.arange(yy,yy+36)>=y+40)&(np.arange(yy,yy+36)<y+76)
        alpha*=valid[:,None,None]
        reg=im[yy:yy+36,x:x+w];reg[:]=reg*(1-alpha)+sub[:,:,:3]*alpha
    line(im,np.array([x+10,y+39]),np.array([x+w-12,y+39]),col*.48,1)
