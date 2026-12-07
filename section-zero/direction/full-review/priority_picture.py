"""The boat stays the reference from the language map through the definition test."""
import numpy as np
import cv2 as cv
from vector_art import INK, MINT, GOLD, AQUA, MUTED, ease, blend, mix, line, dot, arrow, glow, text, sphere, layout
import render as old
import prior_scenes as established
from language_space import MAP, TARGET
from concept_map import COLORS, LAYOUT
from functools import lru_cache

ORIGIN=np.array((640.,380.))
FOCUS=(np.array((452.,395.)),np.array((825.,395.)))
PRIOR_ROOT,PRIOR_TIP=established.ROOT,established.REFERENCE
DEF=("A","vessel","made","to","travel","on","water.")
STUDY=('English','Spanish')
FANS={name:TARGET[name] for name in LAYOUT}
M=dict()
for name, (anchor, _) in MAP.items():
    M[name]=np.asarray(anchor,dtype=float)
PROPS=old.D/'fleet'
MAP_END=established.teaching_map(False)
TOKEN_END=established.teaching_map()
DEMO=np.array((418.,493.))

def legible(im,label,pos,size,alpha,color=INK):
    text(im,label,*pos,size,alpha,color)

def fan(im,at,scale,alpha=1.,main=1.,symbol=False):
    if alpha<=.001:return at+scale*FANS['boatness']
    for name,v in FANS.items():
        end=at+scale*v
        col=GOLD*main if name=='boatness' else np.asarray(COLORS[LAYOUT[name][2]])*.54
        arrow(im,at,end,np.asarray(col)*alpha,4.1 if name=='boatness' else 2.1)
    dot(im,at,3.2,np.array(MINT)*alpha)
    if symbol:
        boat_end=at+scale*FANS['boatness']
        glow(im,boat_end,35,GOLD,.20*alpha)
    return at+scale*FANS['boatness']

@lru_cache(1)
def vessel():
    p=cv.imread(str(PROPS/'runabout.png'),-1)
    if p is None:return None
    x,y,w,h=cv.boundingRect(p[:,:,3])
    return cv.resize(p[y:y+h,x:x+w],(94,round(h*94/w)),interpolation=cv.INTER_AREA)

def ceramic_hint(im,center,alpha):
    src=vessel()
    if src is None or alpha<=.001:return
    h,w=src.shape[:2]
    p=np.rint(center).astype(int)
    x,y=p-[w//2,h//2]
    if x<2 or x+w>1278 or y<2 or y+h>718:return
    roi=im[y:y+h,x:x+w]
    a=src[:,:,3,None]*(alpha/255)
    roi[:]=roi*(1-a)+src[:,:,:3]*a

def gate(clock,word,default,after=.28):
    for row in clock.get('words',[]):
        if row['word'].lower().strip('.,?!').replace('boteness','boatness')==word:
            return row['start']+after
    return default

def focus_map(im,b,t,d,clock):
    f=t/d
    wide=0
    if b==86:wide=ease(f,.08,.56)
    if b==87:wide=1
    first=FOCUS[0].copy()
    second=FOCUS[1].copy()
    first=blend(first,M['English'],wide)
    second=blend(second,M['Spanish'],wide)
    first_scale=.62 if b!=83 else blend(.84,.62,ease(f,.10,.74))
    scale=blend(first_scale,.18,wide)
    for j,(label,p) in enumerate(zip(STUDY,(first,second))):
        emerge=1. if j==0 or b>=85 else (0 if b==83 else ease(t,gate(clock,'spanish',1.8)-.35,gate(clock,'spanish',1.8)+.85))
        if j and emerge<=0:continue
        tip=fan(im,p,scale,emerge,main=True,symbol=True)
        word='boat' if j==0 else 'barco'
        legible(im,label,p+[-42*wide,-182*(1-wide)-57*wide],int(30-8*wide),emerge)
        legible(im,word,tip+[12+29*wide,-29+10*wide],int(39-16*wide),emerge,GOLD)
        if b in (83,84,85) and (b==85 or (j==1 and b==84) or b==83):
            delay = gate(clock,'barco',2.5)-.10 if j else gate(clock,'boat',2.75)-.15
            if b==85:
                delay=1.25+j*.47
            signal=ease(t,delay,delay+.84)
            if 0<signal<1:
                point=blend(p,tip,signal)
                glow(im,point,32,GOLD,.29*emerge)
                dot(im,point,2.8,GOLD*.92*emerge)
        if wide<.65:
            ceramic_hint(im,p+[0,132], emerge*(1-ease(wide,0,.55))*.80)
        if wide:
            line(im,ORIGIN,p,MUTED*wide*.52,1)
    if b in (86,87):
        for i,(name,p) in enumerate((x for x in M.items() if x[0] not in STUDY)):
            level=ease(wide,.07+i*.057,.30+i*.057)
            if level<=0:continue
            at=blend(ORIGIN,p,level)
            line(im,ORIGIN,at,MUTED*.50*level,1)
            fan(im,at,.155,alpha=level*.76,main=.7)
            offset=np.asarray(MAP[name][1],float)
            legible(im,name,at+offset*.72,18,level*.85)
    return first,first+scale*FANS['boatness']

def definition_card(im,head,visible,bead,show=1.,progress=1.):
    established.soft_box(im,76,166,670,308,.87*show,(35,47,45))
    legible(im,'Dictionary',(152,213),25,show,MUTED)
    line(im,(101,231),(716,231),MUTED*.65*show)
    text(im,'boat',133,279,42,head*show,GOLD,left=True)
    if head<1:
        established.soft_box(im,121,250,156,62,(1-head)*show,(58,72,70))
        line(im,(144,280),(252,280),INK*(1-head)*.45*show,2)
    xs,_=layout(DEF,410,603,26)
    for j,(x,word) in enumerate(zip(xs,DEF)):
        strength=ease(progress, j*.095,j*.095+.30)*visible*show
        legible(im,word,(x,367),26,strength)
        sphere(im,(x,413),word,17,strength*bead)

def priority(b,t,d,clock,entry):
    f=t/d
    if b in (83,84,85,86):
        im=old.void.copy()
        focus_map(im,b,t,d,clock)
        if b==83:
            return mix(entry,im,ease(t,.10,1.40))
        return im
    if b==87:
        im=old.void.copy()
        start,tip=focus_map(im,b,t,d,clock)
        collapse=ease(t,.28,2.32)
        im=mix(im,old.void,collapse)
        start=blend(start,PRIOR_ROOT,collapse)
        tip=blend(tip,PRIOR_TIP,collapse)
        if collapse>.003:
            arrow(im,start,tip,GOLD,4.0)
            dot(im,start,4,MINT)
        im=mix(im,MAP_END,ease(collapse,.80,1.))
        cover=ease(t,gate(clock,'cover',2.6)-.3,gate(clock,'cover',2.6)+.55)
        definition_card(im,1-cover,0,0,ease(t,.87,2.95))
        return im
    if b in (88,89):
        im=MAP_END.copy()
        if b==88:
            motion=ease(t,gate(clock,'vessel',.62)-.28,gate(clock,'water',2.35)+.20)
            definition_card(im,0,1,0,progress=motion)
        else:
            head=ease(t,.65,1.12)
            definition_card(im,head,1,ease(t,3.5,4.8))
            glow(im,PRIOR_TIP,37,GOLD,.18*ease(t,2.1,3.1))
        return im
    im=TOKEN_END.copy()
    if b==90:
        onset=gate(clock,'boatness',2.8)
        live=ease(t,onset-.30,onset+.40)
        old_card=MAP_END.copy()
        definition_card(old_card,1.,1.,1.)
        im=mix(old_card,im,live)
        split=ease(t,gate(clock,'split',3.55),gate(clock,'ending',6.)+.38)
        word_level=live*(1-ease(split,.15,.75))
        legible(im,'boatness',(416,340),43,word_level,GOLD)
        sphere(im,(416,409),'boatness',28,word_level)
        for name,x in (('boat',332),('ness',506)):
            at=blend(416,x,split)
            a=ease(split,.24,.86)*live
            legible(im,name,(at,340),40,a)
            sphere(im,(at,409),name,28,a)
        return im
    if b==91:
        for name,x in (('boat',332),('ness',506)):
            legible(im,name,(x,340),40,1)
            sphere(im,(x,409),name,28)
        k=ease(t,gate(clock,'sketch',4.2)-.1,gate(clock,'direction',6.)+.4)
        # Grouping conveys composition. There is no drawn sum or arithmetic claim.
        line(im,(306,454),(532,454),GOLD*.67*k)
        legible(im,'boatness',DEMO,38,k,GOLD)
        sphere(im,DEMO+[0,62],'boatness',27,k,vector=PRIOR_TIP-PRIOR_ROOT,tint=GOLD)
        return im
    return im
