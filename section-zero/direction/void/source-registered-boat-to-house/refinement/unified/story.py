"""A cause-and-effect blocking pass for Direction, from local coordinates to a book."""
from functools import lru_cache
from pathlib import Path
import json, math, sys, subprocess as sp
import cv2 as cv
import numpy as np
from vector_art import (WIDTH as W, HEIGHT as H, INK, MINT, GOLD, AQUA, LILAC, MUTED, ROSE,
                        text, arrow, dot, line, rgb, pt, glow, ease, blend, mix, sphere, bracket, identity, glyph)

D=Path(__file__).resolve().parent
F=30
C=(622.,393.)
FAMILY=[('boatness',(891,378),AQUA),('house',(773,241),MINT),('wood',(481,223),GOLD),
        ('patrol',(353,302),LILAC)]
OTHERS=[('stone',(335,393)),('sport',(351,506)),('transport',(728,561)),('brick',(595,196)),
        ('age',(532,564)),('location',(477,516)),('size',(913,513)),('speed',(862,280))]
ISLAND=(('English',407,390),('Spanish',869,348),('French',624,138),('German',512,230),
        ('Portuguese',262,188),('Arabic',1039,275),('Hindi',1052,471),('Mandarin',936,592),
        ('Japanese',703,608),('Persian',566,570),('Swahili',302,484),('Swedish',283,312))
KIT=['size','history','speed']
LEFT=('the','small','boat')
RIGHT=('crossed','the','lake')
DEFINITION='A vessel made to travel on water'
PARAGRAPH=('A lantern glowed on the far shore.',
           'The small boat crossed the lake before dawn.',
           'The keeper followed the light and found home.')
CHAPTERS=('Across the lake','Along the coast','Up the river')
ROOT=(1030.,428.)
RAYS={'boatness':(1155,360),'definition':(1148,348),'container':(1147,493),'sentence':(1138,369),
      'paragraph':(1178,396),'chapter':(1164,382),'book':(1208,385)}
V=lambda x:np.asarray(x,dtype=float)

Y,X=np.mgrid[0:H,0:W].astype('f4')
bg=(
    np.array([12.,16.,14.])[None,None,:] +
    np.exp(-((X-640)/717)**2-((Y-423)/430)**2)[...,None]*[14.,14.,6.] +
    np.exp(-((Y-625-.00008*(X-700)**2)/107)**2)[...,None]*[7.,7.,5.]
)
VOID=np.uint8(bg)
if (D/'prior-last.png').is_file():
    BEFORE=cv.imread(str(D/'prior-last.png'))
else: BEFORE=VOID

def cap(im,word,x,y,size=29,c=INK,a=1):
    text(im,word,x,y,size,a,c)
def low(im,a,b,c,w=1):line(im,a,b,c,int(w))
def box(im,x0,y0,x1,y1,fill=(41,52,46),rim=MUTED,strength=1.):
    if strength<.005:return
    x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
    x0=max(0,x0);y0=max(0,y0);x1=min(W-1,x1);y1=min(H-1,y1)
    if x1<=x0 or y1<=y0:return
    roi=im[y0:y1+1,x0:x1+1]
    if strength>=.999:roi[:]=fill
    else:cv.addWeighted(roi,1-strength,np.broadcast_to(np.uint8(fill),roi.shape).copy(),strength,0,dst=roi)
    cv.rectangle(im,(x0,y0),(x1,y1),rgb(np.asarray(rim)*(.55+.34*strength)),1,cv.LINE_AA)
def partial(im,a,b,col,k,width=3.2):
    if k>.001:arrow(im,a,blend(a,b,k),col,width)
def dash(im,a,b,col,count=24,portion=.45):
    for j in range(count):
        low(im,blend(a,b,j/count),blend(a,b,(j+portion)/count),col)
def trail(im,a,b,u,col,arch=0):
    if 0<u<1:
        for q in range(8):
            x=max(0,u-q*.027)
            here=blend(a,b,x)+V((0,-math.sin(x*math.pi)*arch))
            if q==0:
                glow(im,here,20,col,.27);dot(im,here,4.,col)
            else:dot(im,here,max(1.,3.5-q*.27),col*(1-q/8))
def tag(im,label,center,size=23,c=INK):
    x,y=center
    hh,ww=glyph(label,size,'Semibold').shape
    box(im,x-ww/2-13,y-hh/2-5,x+ww/2+13,y+hh/2+5,(36,49,45),c,.92)
    cap(im,label,x,y,size,c)
def small_axes(im,p,n,l,col,width=2.,a=1):
    offsets=[(-l*.85,l*.45),(l*.56,l*.49),(0,-l*.93)]
    for d in offsets:
        partial(im,p,V(p)+d,col*a,ease(n,0,1),width)
    dot(im,p,2.1,col*a)

def base_map(fan=1.,axes=1.,wide=0.,names=True,wood=0.,other_names=True):
    im=VOID.copy()
    house=V(FAMILY[1][1]);boat=V(FAMILY[0][1]);w=V(FAMILY[2][1])
    orbit=V(C)
    for s,p in OTHERS:
        arrow(im,orbit,p,MUTED*.44,2.1)
        if names and other_names:cap(im,s,V(p)[0],V(p)[1]+(24 if V(p)[1]>428 else -17),16,MUTED*.69)
    if wide>0.:
        rng=np.random.default_rng(245)
        for n in range(39):
            phi=float(rng.uniform(0,2*math.pi))
            r=float(rng.uniform(174,339))
            pp=orbit+V((r*math.cos(phi),r*.55*math.sin(phi)))
            val=ease(wide,n*.013,.32+n*.015)
            q=blend(orbit,pp,val)
            if val>.02:
                low(im,orbit,q,MUTED*(.10+.10*val))
                dot(im,q,2.3,MUTED*(.28+.27*val))
    for i,(s,p,col) in enumerate(FAMILY):
        tip=blend(orbit,p,fan)
        partial(im,orbit,tip,col,1.,3.7)
        dot(im,tip,4,col)
        y=tip[1]+(29 if i==0 and wood else (-38 if i in (0,1,2) else -30))
        if names:cap(im,s,tip[0]+(-10 if i==3 else 5),y,24,col)
        if axes>0:
            small_axes(im,tip,axes,33.,col,2.,.87)
    if axes>0:
        small_axes(im,orbit,axes,45.,INK,2.,.96)
    if wood>0:
        b=boat+V((43,-56))
        line(im,boat,b,GOLD*.65,2)
        # A scaled, parallel copy of the material direction approaches boatness.
        u=ease(wood,.10,.71)
        incoming=blend(w,boat,u)
        delta=norm2(w-orbit)*blend(146.,58.,u)
        partial(im,incoming,incoming+delta,GOLD,1.,3.6)
        glow(im,incoming,28,GOLD,.35)
        if wood>.48:
            dot(im,b,4,GOLD);tag(im,'wooden boat',(1020,317),20,GOLD)
    glow(im,orbit,31,MINT,.16)
    return im

def norm2(u):return V(u)/max(1.,np.linalg.norm(u))

def warp(im,scale,dest,home=(622.,393.)):
    m=np.array(((scale,0,dest[0]-scale*home[0]),(0,scale,dest[1]-scale*home[1])),dtype='f4')
    layer=cv.warpAffine(im,m,(W,H),flags=cv.INTER_LINEAR)
    stage=cv.warpAffine(VOID,m,(W,H),flags=cv.INTER_LINEAR)
    return np.uint8(np.clip(VOID.astype(np.int16)+layer.astype(np.int16)-stage.astype(np.int16),0,255))

def language_two(x):
    f=ease(x,0,1)
    im=warp(base_map(wide=.72),blend(.91,.65,f),blend((610.,391.),(397.,402.),f))
    en=V((397.,406.)); es=blend((682.,416.),(865.,379.),f)
    if f>.01:
        small_axes(im,es,f,128.,GOLD,3.5,.84)
        for j in range(9):
            a=j*2.4;r=42+j*5
            p=es+V((r*np.cos(a),.65*r*np.sin(a)))
            partial(im,es,p,MUTED*.55*f,ease(f,.19,.79),1.8)
        p=es+V((100,-28))
        partial(im,es,p,GOLD*f,ease(f,.25,.73),4.)
        cap(im,'Spanish',864,230,32,GOLD,f)
        cap(im,'barco',es[0]+138,es[1]-39,26,GOLD,ease(f,.58,.92))
        cap(im,'English',398,220,33,AQUA,f)
        en_tip=V((571.,404.))
        dash(im,en_tip,p,AQUA*.44*f)
        trail(im,en_tip,p,ease(f,.45,.97),GOLD,24)
        cap(im,'boat',568,426,26,AQUA,f)
    return im

def atlas(amount,hold=0.):
    im=VOID.copy()
    root=(621.,403.)
    for i,(s,x,y) in enumerate(ISLAND):
        start=((397.,406.),(865.,379.))[i] if i<2 else root
        p=blend(start,(x,y),ease(amount,i*.024,.67+i*.022))
        if np.linalg.norm(V(p)-root)<4:continue
        c=AQUA if i==0 else GOLD if i==1 else MUTED
        a=ease(amount,.13+i*.020,.64+i*.022)
        low(im,root,p,c*(.27+.21*a),1)
        small_axes(im,p,(.47+.53*a) if i<2 else a,blend(103.,21.,amount) if i<2 else 17.,c,2.1 if i<2 else 1.8,.73)
        dot(im,p,3.3,c)
        cap(im,s,p[0],p[1]+(-34 if i!=2 else -26),23 if i<2 else 19,c,a)
    dot(im,root,4.,MINT)
    if amount>.75:
        a=ease(amount,.75,1.)
        dd1=V(ISLAND[0][1:]);dd2=V(ISLAND[1][1:])
        dash(im,dd1,dd2,GOLD*.65*a,13)
        trail(im,dd1,dd2,ease(hold,.12,.75),GOLD,15)
    return im

def field(story='boatness'):
    im=VOID.copy()
    for j in range(10):
        ang=-2.3+j*.291
        dd=111+22*math.sin(j*.78)
        p=V(ROOT)+[dd*math.cos(ang),dd*math.sin(ang)]
        low(im,ROOT,p,MUTED*.27,1);dot(im,p,1.8,MUTED*.45)
    return im
def target(im,k,amount=1.):
    color={'boatness':GOLD,'definition':MINT,'container':LILAC,'sentence':AQUA,
           'paragraph':MINT,'chapter':GOLD,'book':LILAC}[k]
    partial(im,ROOT,RAYS[k],color,amount,4.3)
    dot(im,ROOT,3.3,MUTED)
    if k in ('boatness','container') and amount>.68:
        p=RAYS[k];cap(im,k,p[0]-3,p[1]+(-28 if k=='boatness' else 22),21,color,ease(amount,.68,1.))
def slab(im,x,y,w,h,c=MUTED,a=1.):
    box(im,x+6,y+7,x+w+6,y+h+7,(22,31,26),c,.35*a)
    box(im,x,y,x+w,y+h,(38,51,46),c,a)

def token_row(im,ws,start,spacing,y,frac=1.,size=31):
    for i,w in enumerate(ws):
        a=ease(frac,i*.095,.53+i*.085)
        p=(start+i*spacing,y)
        text(im,w,*p,size,a)
        sphere(im,(p[0],p[1]+52),w,18,a)
def measure(im,name,at,c,r=.96):
    sphere(im,at,name,23,r,tint=c)
def plate(im,word,at,c,width=340,size=32,a=1.):
    x,y=at
    slab(im,x-width/2,y-31,width,62,c,a)
    cap(im,word,x,y,size,c,a)

def poly(im,pp,c):
    cv.fillConvexPoly(im,np.round(pp).astype('i4'),rgb(c),cv.LINE_AA)

BOOK_GREEN=np.array((114,151,104.),float)
CREAM=np.array((172,211,225.),float)
def physical(im,u,fold=0.,label=True):
    # A measured 3-D solid with pages, spine, front and back covers. Its projection
    # shares an oblique camera with the leaf motion so thickness is visible.
    u=ease(u,0,1)
    center=blend((485.,424.),(552.,365.),u)
    scale=blend(96.,117.,u)
    def P(p):
        x,y,z=p
        return center+scale*V((.96*x+.27*y,.19*x+.54*y-.90*z))
    def face(pts,c,edge=False):
        pp=[P(q) for q in pts]
        poly(im,pp,c)
        if edge:
            for a,b in zip(pp,np.roll(pp,-1,axis=0)):line(im,a,b,c*1.13,1)
    pp=[P((-2.50,-1.63,0)),P((1.99,-1.63,0)),P((2.33,1.83,0)),P((-2.30,1.96,0))]
    shadow=np.zeros((H,W),np.uint8)
    cv.fillConvexPoly(shadow,np.array(pp,dtype='i4'),150);shadow=cv.GaussianBlur(shadow,(0,0),19)
    im[:]=np.uint8(im*(1-shadow[...,None]*(.45/255.)))
    lx,rx,back,front,z0=-2.,1.93,-1.52,1.64,.245
    face([(lx-.12,back-.10,0),(rx+.14,back-.10,0),(rx+.14,front+.10,0),(lx-.12,front+.10,0)],BOOK_GREEN*.64,True)
    face([(lx,front,.06),(rx,front,.06),(rx,front,z0),(lx,front,z0)],CREAM*.79,True)
    face([(rx,back,.06),(rx,front,.06),(rx,front,z0),(rx,back,z0)],CREAM*.71,True)
    for i in range(7):
        a=.078+i*.022
        line(im,P((lx,front+.006,a)),P((rx,front+.006,a)),CREAM*(.47+.036*i),1)
    # The vertical strip is the actual binding. Colored fore-edge ribbons point
    # to the three chapters already read into the book.
    face([(lx-.105,back-.05,.02),(lx-.105,front+.06,.02),(lx-.105,front+.06,z0+.06),(lx-.105,back-.05,z0+.06)],
         BOOK_GREEN*.79,True)
    for i,c in enumerate((AQUA,GOLD,LILAC)):
        x=-1.62+.20*i
        face([(x,front+.018,.08),(x+.09,front+.018,.08),(x+.09,front+.018,.228),(x,front+.018,.228)],c*.80,False)
    if fold<.97:
        h=.29+fold*.12
        for side in (-1,1):
            edge=-1.98 if side<0 else 1.93
            face([(0,back,h),(edge,back,z0+.06),(edge,front,z0+.06),(0,front,h)],CREAM*(.92 if side<0 else 1.04),True)
            for row in range(8):
                y=back+.32+row*.30
                left,right=(edge+.2,-.22) if side<0 else (.25,edge-.18)
                line(im,P((left,y,h+.014)),P((right-.06*(row%3),y,h+.014)),CREAM*.56,1)
    if fold>.01:
        # Cover rotates about the spine until its top faces the viewer.
        a=(1-fold)*1.33
        a=max(0,a)
        edge_x=lx+4.02*math.cos(a)
        edge_z=z0+.08+4.02*math.sin(a)
        surface=[(lx,back-.05,z0+.08),(edge_x,back-.05,edge_z),
                 (edge_x,front+.05,edge_z),(lx,front+.05,z0+.08)]
        face(surface,BOOK_GREEN*(.78+.22*fold),True)
        if label and fold>.74:
            k=ease(fold,.74,1.)
            tx,ty=P((.15,-.09,z0+.083))
            cap(im,'Finding our way home',tx,ty,27,GOLD,k)
            low(im,blend(P((-.86,.28,z0+.09)),P((.85,.28,z0+.09)),0),P((.85,.28,z0+.09)),GOLD*.77*k,1)

class Beat:
    def __init__(self,plan):
        self.plan=plan
    @lru_cache(maxsize=42)
    def hold(self,k):
        if k==66:return BEFORE
        return self.view(k,self.plan[str(k)]['seconds']-1/F)
    def join(self,im,k,t,d=.45):
        return mix(self.hold(k-1),im,ease(t,.015,d)) if t<d else im
    def cue(self,k,word,otherwise):
        d=self.plan[str(k)]
        for w in d.get('words',[]):
            if w['word'].lower().strip('.,?;!')==word:
                return float(w['start'])
        return otherwise
    def view(self,k,t):
        duration=self.plan[str(k)]['seconds']
        p=t/duration
        c=lambda word,value:self.cue(k,word,value*duration)
        if k==67:
            im=base_map(axes=0.,wood=ease(t,c('wood',.34)-.32,duration*.78))
            return self.join(im,k,t,.56)
        if k==68:
            q=ease(t,c('three',.25)-.46,c('fifteen',.76)-.06)
            im=base_map(axes=q,other_names=False)
            a=ease(t,c('fifteen',.76)-.20,c('fifteen',.76)+.49)
            text(im,'3 + 4 × 3 = 15',641,621,51,a,GOLD,style='Bold')
            text(im,'directions in this sketch',641,665,23,a,INK)
            return self.join(im,k,t,.48)
        if k==69:
            a=ease(t,c('twelve',.25)-.25,c('twelve',.25)+.72)
            more=ease(t,c('fraction',.52)-.36,duration*.91)
            im=base_map(axes=1.,wide=more)
            text(im,'12,288',640,83,73,a,GOLD,style='Bold')
            text(im,'dimensions · largest GPT-3',642,140,23,a,INK)
            return self.join(im,k,t,.78)
        if k==70:
            a=ease(t,c('english',.32)-.32,c('english',.32)+.62)
            q=ease(t,.16,duration*.61)
            im=warp(base_map(wide=1.),blend(1.,.90,q),blend(C,(612.,416.),q))
            text(im,'English',638,102,44,a,AQUA)
            b=ease(t,c('barco',.53)-.17,c('barco',.53)+.35)
            text(im,'barco',1040,240,30,b,GOLD)
            return self.join(im,k,t,.85)
        if k==71:
            amount=ease(t,c('word',.23)+.40,c('spanish',.82)+.70)
            im=language_two(amount)
            return self.join(im,k,t,.56)
        if k==72:
            a=ease(t,c('step',.31)-.50,duration*.80)
            im=atlas(a,p)
            return self.join(im,k,t,max(1.,c('step',.31)+.77))
        if k==73:
            im=field()
            a=ease(t,.36,1.54)
            slab(im,122,253,726,250,MUTED,a)
            box(im,170,288,389,346,(54,66,58),MUTED,a)
            text(im,'Dictionary',186,217,28,a,INK,left=True)
            text(im,DEFINITION,485,423,33,a)
            target(im,'boatness',a)
            return self.join(im,k,t,1.0)
        if k==74:
            im=self.hold(73).copy()
            a=ease(t,c('boat',.56)-.14,c('boat',.56)+.50)
            if a>0.:
                box(im,170,288,389,346,(43,54,46),GOLD,a)
                text(im,'boat',279,318,34,a,GOLD)
            glow(im,RAYS['boatness'],36,GOLD,a*.20)
            return im
        if k==75:
            im=field()
            target(im,'boatness',.85)
            split=ease(t,c('two',.55)-.48,c('two',.55)+1.05)
            slab(im,194,237,556,224,MUTED)
            text(im,'boatness',471,313,48,1-split,GOLD)
            sphere(im,(471,386),'boatness',27,1-split,tint=GOLD)
            for x,s,col in [(blend(470.,344.,split),'boat',GOLD),(blend(470.,598.,split),'ness',AQUA)]:
                text(im,s,x,313,43,split,col)
                sphere(im,(x,389),s,25,split,tint=col)
            return self.join(im,k,t,.68)
        if k==76:
            im=self.hold(75).copy()
            a=ease(t,c('together',.66)-.42,c('together',.66)+1.21)
            bracket(im,278,661,445,1.,MUTED)
            for x,col in [(344.,GOLD),(598.,AQUA)]:
                trail(im,(x,437),(471.,553.),a,col,-18)
            plate(im,'boatness',(471,556),GOLD,250,34,a)
            measure(im,'boatness',(471,631),GOLD,a)
            return im
        if k==77:
            im=field()
            target(im,'boatness',.97)
            a=ease(t,c('near',.23)-.30,c('near',.23)+.76)
            b=ease(t,c('store',.63)-.35,c('store',.63)+.67)
            slab(im,148,255,741,178,MINT)
            positions=(193,274,375,457,557,659,768)
            original=('A','vessel','made','to','travel','on','water')
            switched=('A','vessel','made','to','store','','water')
            for x,before,after in zip(positions,original,switched):
                if before==after:
                    if before=='water': x=blend(x,662.,b)
                    text(im,before,x,313,30,1.,INK)
                    sphere(im,(x,382),before,16,.98,tint=MINT)
                else:
                    text(im,before,x,313,30,1-b,INK)
                    sphere(im,(x,382),before,16,1-b,tint=MINT)
                    if after:
                        text(im,after,x,313,30,b,LILAC)
                        sphere(im,(x,382),after,16,b,tint=LILAC)
            target(im,'definition',a)
            target(im,'container',b)
            trail(im,(876,387),RAYS['container'],b,LILAC,20)
            return self.join(im,k,t,.68)
        if k==78:
            im=self.hold(77).copy()
            a=ease(t,c('calculator',.22)-.31,c('calculator',.22)+.51)
            text(im,'Text calculator',520,177,57,a,GOLD,style='Bold')
            pulse=ease(p,.60,.80)-ease(p,.82,1.)
            glow(im,RAYS['container'],35,LILAC,.42*pulse)
            return im
        if k==79:
            im=field()
            a=ease(t,c('one',.28)-.22,c('one',.28)+.41)
            b=ease(t,c('other',.45)-.21,c('other',.45)+.57)
            collect=ease(t,c('did',.73)-.20,duration-.24)
            for group,x,color,width,open_ in [
                           (('The','small','boat'),305,AQUA,327,a),
                           (('crossed','the','lake'),680,GOLD,341,b)]:
                slab(im,x-width/2,279,width,62,color,open_)
                widths=[glyph(word,31,'Semibold').shape[1] for word in group]
                q=x-(sum(widths)+22)/2
                for i,(word,width) in enumerate(zip(group,widths)):
                    at=q+width/2
                    text(im,word,at,310,31,open_,color)
                    sphere(im,(at,369),word,15,open_,tint=color)
                    trail(im,(at,390),(x,421),ease(collect,-.08+i*.08,.86+i*.055),color,8)
                    q+=width+11
                measure(im,' '.join(group),(x,421),color,open_*(.20+.80*collect))
            return self.join(im,k,t,.63)
        if k==80:
            im=field()
            a=ease(t,c('crossed',.26)-.20,c('sentence',.65)+.32)
            merging=ease(a,.46,.97)
            aphrase='The small boat'; bphrase='crossed the lake.'
            ax=blend(305.,342.,a); bx=blend(680.,583.,a)
            slab(im,ax-163,279,327,62,AQUA,1-merging)
            slab(im,bx-170,279,341,62,GOLD,1-merging)
            slab(im,158,276,663,67,MINT,merging)
            text(im,aphrase,ax,310,31,1.,AQUA)
            text(im,'crossed the lake',bx,310,31,1-merging,GOLD)
            text(im,bphrase,bx,310,31,merging,GOLD)
            for x,col,s in [(blend(305.,326.,a),AQUA,'The small boat'),
                            (blend(680.,641.,a),GOLD,'crossed the lake')]:
                measure(im,s,(x,421),col,1.-.23*a)
                trail(im,(x,451),(483,515),ease(a,.19,1.),col,15)
            bracket(im,162,811,476,a,INK)
            measure(im,'The small boat crossed the lake',(483,532),MINT,a)
            target(im,'sentence',a)
            return self.join(im,k,t,.39)
        if k==81:
            im=field()
            a=ease(t,c('lantern',.14)-.25,c('lantern',.14)+.66)
            b=ease(t,c('dawn',.50)-.32,c('dawn',.50)+.69)
            d=ease(t,c('keeper',.65)-.18,c('keeper',.65)+.77)
            for y,s,col,k1 in [(242,PARAGRAPH[0],GOLD,a),(353,PARAGRAPH[1],AQUA,b),(464,PARAGRAPH[2],MINT,d)]:
                if y==353:
                    yy=blend(310.,353.,ease(t,.25,1.10))
                    slab(im,111,yy-31,740,62,col)
                    x=147
                    text(im,'The small boat crossed the lake',x,yy,31,1.,col,left=True)
                    w=glyph('The small boat crossed the lake',31,'Semibold').shape[1]
                    text(im,'before dawn.',x+w+8,yy,31,b,col,left=True)
                    text(im,'.',x+w-3,yy,31,1-b,col,left=True)
                else:
                    plate(im,s,(480,y),col,740,31,k1)
                measure(im,s,(885,y),col,k1)
            target(im,'sentence',.73)
            return self.join(im,k,t,.72)
        if k==82:
            im=field()
            a=ease(t,c('together',.5)-.29,c('paragraph',.64)+.48)
            slab(im,88,183,834,348,MINT,.30+.70*a)
            for j,(s,col) in enumerate(zip(PARAGRAPH,(GOLD,AQUA,MINT))):
                y=blend(242+j*111,247+j*78,a)
                cap(im,s,485,y,31,col)
                measure(im,s,(873,y),col,.87)
                trail(im,(904,y),(897,530),ease(a,.15+j*.11,1.),col,8)
            bracket(im,119,860,505,a,INK)
            measure(im,'keeper paragraph',(494,589),MINT,a)
            target(im,'paragraph',a)
            return self.join(im,k,t,.60)
        if k==83:
            im=field()
            a=ease(t,c('chapter',.26)-.31,c('chapter',.26)+.66)
            b=ease(t,c('promise',.16)-.35,c('promise',.16)+.42)
            z=ease(t,c('dock',.70)-.40,c('dock',.70)+.47)
            passages=(
              ('The keeper had promised to return.', 'By morning, the wind would turn.'),
              PARAGRAPH,
              ('A neighbor met the boat at the dock.', 'The keeper was home before sunrise.'))
            for j,(rows,col,active) in enumerate(zip(passages,(GOLD,AQUA,MINT),(b,1,z))):
                y=(222,370,526)[j]
                h=132 if j==1 else 84
                slab(im,167,y-h/2,650,h,col,active)
                for i,row in enumerate(rows):
                    text(im,row,483,y+(i-(len(rows)-1)/2)*37,24,active,col)
                measure(im,rows[0],(857,y),col,active)
            text(im,'Across the lake',491,115,42,a,GOLD)
            out=ease(t,c('dock',.69)+.06,duration-.38)
            bracket(im,166,873,584,out,MUTED)
            measure(im,'chapter across the lake',(485,634),GOLD,out)
            target(im,'chapter',out)
            return self.join(im,k,t,.74)
        if k==84:
            im=field()
            b=ease(t,c('coast',.45)-.51,c('coast',.45)+.47)
            z=ease(t,c('river',.62)-.42,c('river',.62)+.45)
            fold=ease(t,c('book',.77)-.16,c('book',.77)+1.12)
            show=ease(t,.02,.76)
            physical(im,show,fold)
            if fold<.995:
                for j,(s,col,a) in enumerate(zip(CHAPTERS,(AQUA,GOLD,LILAC),(show,b,z))):
                    cap(im,s,272+j*275,148,25,col,a*(1-fold))
                    trail(im,(270+j*275,177),(564,322+j*14),ease(a,.28,1.),col,17)
            target(im,'book',fold)
            return self.join(im,k,t,.66)
        if k==85:
            a=ease(t,c('same',.65)-.28,duration-.3)
            return mix(self.hold(84),screen_map(),a)
        return screen_map().copy()

@lru_cache(maxsize=1)
def screen_map():
    im=base_map(axes=1.,wide=1.,wood=.94,names=True)
    text(im,'12,288',640,77,87,1.,GOLD,style='Bold')
    text(im,'dimensions · largest GPT-3',640,140,25,1.,INK)
    return im

def render(args):
    plan=json.loads(Path(args.plan).read_text())
    b=Beat(plan)
    if args.screen:
        cv.imwrite(str(D/'closing-map.png'),screen_map())
        return
    if args.samples:
        d=D/'proof';d.mkdir(exist_ok=True)
        for k in range(67,86):
            for j,p in enumerate((.15,.55,.93)):
                cv.imwrite(str(d/f'{k}-{j}.jpg'),b.view(k,plan[str(k)]['seconds']*p))
        return
    k=int(args.beat);t=plan[str(k)]['seconds']
    path=D/'renders'/f'{k}.mp4'
    cmd=['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-framerate','30','-i','-',
      '-an','-c:v','libx264','-crf','17','-preset','veryfast','-threads','2','-bf','0','-x264-params','repeat-headers=1',
      '-pix_fmt','yuv420p','-video_track_timescale','15360',str(path)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for frame in range(round(t*F)):
            proc.stdin.write(b.view(k,frame/F).tobytes())
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError(path)
    print(k,len(range(round(t*F))),flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--plan',default='timeline.json');p.add_argument('--beat');p.add_argument('--screen',action='store_true')
    p.add_argument('--samples',action='store_true')
    render(p.parse_args())
