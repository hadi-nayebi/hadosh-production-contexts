"""Project the Direction overlays with independent text, sphere and arrow layers."""
from functools import lru_cache
from pathlib import Path
from hashlib import blake2s
import math

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
MID = np.array((640.,360.))
FONT_DIR = Path("/usr/share/fonts/truetype/open-sans")
INK = np.array((225,234,229), dtype=float)
MINT = np.array((178,230,190), dtype=float)
GOLD = np.array((160,217,245), dtype=float)
AQUA = np.array((228,204,146), dtype=float)
LILAC = np.array((225,171,218), dtype=float)
MUTED = np.array((120,155,153), dtype=float)
ROSE = np.array((156,166,240), dtype=float)
PALETTE=np.array([MINT,AQUA,GOLD,LILAC,np.array((188,194,237)),np.array((216,183,140))])


def ease(t,a,b):
    p=float(np.clip((t-a)/(b-a),0,1)) if b > a else float(t>=b)
    return p*p*(3-2*p)


def blend(a,b,t):
    return np.asarray(a)*(1-t)+np.asarray(b)*t


def rgb(v):
    return tuple(map(int,np.clip(v,0,255)))


def pt(p):
    return tuple(np.rint(np.asarray(p)*16).astype(int))


def mix(a,b,f):
    if f<=0:
        return a.copy()
    if f>=1:
        return b.copy()
    return cv.addWeighted(a,1-f,b,f,0)


def line(im,a,b,color,width=1):
    cv.line(im,pt(a),pt(b),rgb(color),width,cv.LINE_AA,4)


def dot(im,at,r,color):
    cv.circle(im,pt(at),round(r*16),rgb(color),-1,cv.LINE_AA,4)


def arrow(im,a,b,color,width=4.0):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    d=b-a
    n=np.linalg.norm(d)
    if n<2.:
        return
    d/=n
    normal=np.array((-d[1],d[0]))
    half=max(1.,width*.47)
    neck=b-d*min(n*.31,8+width*1.35)
    ink=np.asarray(color)
    for poly,shade in [
        ((a+normal*half,neck+normal*half,neck,a),.86),
        ((a,neck,neck-normal*half,a-normal*half),1.00),
        ((neck+normal*width*1.35,b,neck),1.09),
        ((neck,b,neck-normal*width*1.35),.88)
    ]:
        cv.fillConvexPoly(im,np.rint(np.array(poly)*16).astype('int32'),rgb(ink*shade),cv.LINE_AA,4)


def glow(im, p, radius, color, alpha):
    if alpha < .004:
        return
    x,y=np.asarray(p)
    l,t=max(0,round(x-radius)),max(0,round(y-radius))
    r,b=min(WIDTH,round(x+radius+1)),min(HEIGHT,round(y+radius+1))
    if r<=l or b<=t:
        return
    xs=(np.arange(l,r)[None,:]-x)/(radius*.33)
    ys=(np.arange(t,b)[:,None]-y)/(radius*.33)
    effective=np.exp(-.5*(xs*xs+ys*ys))*alpha
    block=im[t:b,l:r]
    block[:]=np.uint8(np.clip(block+effective[...,None]*np.asarray(color),0,255))


@lru_cache(maxsize=560)
def glyph(text,size,style):
    font=ImageFont.truetype(str(FONT_DIR/("OpenSans-"+style+".ttf")),size)
    x0,y0,x1,y1=font.getbbox(text)
    im=Image.new("L",(x1-x0+6,y1-y0+6))
    ImageDraw.Draw(im).text((3-x0,3-y0),text,font=font,fill=255)
    return np.asarray(im,dtype=np.float32)/255


def text(im,value,x,y,size=30,opacity=1,color=INK,style="Semibold",left=False):
    if opacity<.004 or not value:
        return
    mask=glyph(value,int(size),style)
    h,w=mask.shape
    a,b=round(x if left else x-w/2),round(y-h/2)
    x0,x1=max(0,a),min(WIDTH,a+w)
    y0,y1=max(0,b),min(HEIGHT,b+h)
    if x0>=x1 or y0>=y1:
        return
    roi=im[y0:y1,x0:x1]
    alpha=mask[y0-b:y1-b,x0-a:x1-a,None]*opacity
    roi[:]=roi*(1-alpha)+color*alpha


def bracket(im,x0,x1,y,alpha,color=MUTED):
    if alpha<.005:
        return
    ink=color*alpha
    line(im,(x0,y-7),(x0,y),ink)
    line(im,(x0,y),(x1,y),ink)
    line(im,(x1,y),(x1,y-7),ink)


@lru_cache(maxsize=250)
def identity(unit):
    key=unit.lower().strip(".,’!?:\"")
    prescribed={
        "the":(-51,MINT),"concept":(-123,LILAC),"of":(-45,AQUA),
        "boat":(-28,GOLD),"ness":(111,np.array((233,180,126))),
        "boatness":(-47,GOLD),"vessel":(-48,MINT),"water":(12,AQUA),
        "journey":(-31,MINT),"chapter":(-31,MINT),
    }
    if key in prescribed:
        a,c=prescribed[key]
    else:
        vals=blake2s(key.encode(),digest_size=3).digest()
        a=vals[0]*1.41-180
        c=PALETTE[vals[1]%len(PALETTE)]
    return a,np.asarray(c,dtype=float)


def sphere(im,p,name,radius=22,alpha=1,rotation=0,highlight=0,vector=None,tint=None):
    """A token keeps its symbol orientation and hue wherever it travels."""
    if alpha<=.005:
        return
    radius=max(3,int(round(radius)))
    x,y=np.asarray(p,dtype=float)
    center=(round(x),round(y))
    angle,color=identity(name)
    if vector is not None:
        angle=math.degrees(math.atan2(vector[1],vector[0]))
    if tint is not None:
        color=np.asarray(tint,dtype=float)
    if highlight>.002:
        glow(im,(x,y),radius*1.7,color,.21*alpha*highlight)
    ink=rgb(color*alpha*(.59+.18*highlight))
    cv.ellipse(im,center,(radius,radius),0,0,360,ink,1,cv.LINE_AA)
    cv.ellipse(im,center,(radius,round(radius*.39)),-13+rotation,0,360,ink,1,cv.LINE_AA)
    cv.ellipse(im,center,(max(2,round(radius*.42)),radius),23+rotation,0,360,ink,1,cv.LINE_AA)
    d=math.radians(angle+rotation)
    target=np.array((x,y))+np.array((math.cos(d),math.sin(d)))*radius*.77
    arrow(im,(x,y),target,color*alpha,1.5+radius*.077)


def layout(parts,cx,width,size,spread=28):
    lengths=[glyph(p,size,"Semibold").shape[1] for p in parts]
    total=sum(lengths)+spread*(len(parts)-1)
    ratio=max(0.65,min(1,width/total))
    if ratio<1:
        size=max(17,round(size*ratio))
        lengths=[glyph(p,size,"Semibold").shape[1] for p in parts]
        spread*=ratio
        total=sum(lengths)+spread*(len(parts)-1)
    x=cx-total/2
    positions=[]
    for l in lengths:
        positions.append(x+l/2)
        x+=l+spread
    return positions,size


def words(im,parts,cx,y,width=660,size=33,rad=21,alpha=1,emphasized=None,spread=28,symbols=True):
    positions,scale=layout(tuple(parts),cx,width,size,spread)
    for i,(piece,x) in enumerate(zip(parts,positions)):
        hold=1. if emphasized is None else (1. if i==emphasized else .70)
        _,color=identity(piece)
        text(im,piece,x,y,scale,alpha*hold,color if i==emphasized else INK)
        if symbols:
            sphere(im,(x,y+rad+29),piece,rad,alpha*hold,highlight=float(i==emphasized))
    return positions


def trace(im,a,b,t,opacity,color,bow=0.):
    if t<=.001 or opacity<.005:
        return
    a,b=np.asarray(a),np.asarray(b)
    f=np.linspace(max(0,t-.30),t,13)
    path=(1-f[:,None])*a+f[:,None]*b+(f*(1-f))[:,None]*np.array((0.,bow))
    ink=np.asarray(color)*opacity
    for i,(p,q) in enumerate(zip(path[:-1],path[1:])):
        line(im,p,q,ink*(.19+.45*i/12))
    if t<.997:
        dot(im,path[-1],2.7,ink)
        glow(im,path[-1],13.,ink,.15)
