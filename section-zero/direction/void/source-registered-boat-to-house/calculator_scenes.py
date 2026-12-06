"""Scene geometry for the Section Zero computer exit."""
from functools import lru_cache
from pathlib import Path
import sys

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from language_space import language_scene, TARGET
from concept_map import LAYOUT, COLORS
import render as r

FPS = 30
W, H = 1280, 720
API = (r.arrow, r.line, r.circle, r.glow, r.ease, r.blend)
MINT = np.array((194, 231, 171))
GOLD = np.array((165, 218, 239))
INK = np.array((225, 234, 226))
SLATE = np.array((129, 169, 154))
TOKEN_COLORS = [(182, 191, 123), (221, 163, 219), (120, 194, 231), (164, 218, 239), (232, 171, 126)]
TOKENS = ("the", "concept", "of", "boat", "ness")
TOKEN_OFFSETS = ((14, -17), (-9, -17), (-16, 10), (19, -9), (-9, 16))
OLD_X = (472, 581, 674, 795)
NEW_X = (441, 540, 631, 736, 831)
LIST_X = (128, 228, 320, 412, 510)
ROOT = np.array([868., 438.])
REFERENCE = np.array([1044., 251.])
ENDS = {
    "phrase": np.array([1057., 273.]),
    "definition": np.array([1061., 279.]),
    "sentence": np.array([1091., 315.]),
    "paragraph": np.array([1114., 299.]),
    "book": np.array([1117., 262.]),
}
DEFINITION = ["a vessel made to", "travel on water"]
SENTENCE = ["The small vessel carried", "us across the lake."]
PARAGRAPH = [
    "We untied the vessel at the dock.",
    "The small vessel carried us across the lake.",
    "We tied up on the far shore.",
]
BOOK = [
    ("Leaving the dock", "Ropes and departures"),
    ("Crossing the lake", "Wind and open water"),
    ("Reaching the shore", "Landings and returns"),
]
FONT_PATH = "/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf"
REVIEW_BASE = Path(__file__).resolve().parent


def ease(t, a, b):
    return r.ease(t, a, b)


def blend(a, b, x):
    return r.blend(np.asarray(a), np.asarray(b), x)


def overlay(a, b, fraction):
    return cv.addWeighted(a, 1-fraction, b, fraction, 0)


@lru_cache(maxsize=160)
def glyphs(text, size):
    font = ImageFont.truetype(FONT_PATH, size)
    x0, y0, x1, y1 = font.getbbox(text)
    mask = Image.new("L", (x1-x0+8, y1-y0+8))
    ImageDraw.Draw(mask).text((4-x0, 4-y0), text, fill=255, font=font)
    return np.asarray(mask, dtype="float32") / 255.


def text(im, value, x, y, size=29, opacity=1., color=INK, left=False):
    if opacity < .003:
        return
    mask = glyphs(value, size)
    h, w = mask.shape
    a = round(x - (0 if left else w/2))
    b = round(y-h/2)
    if not (0 <= a and a+w <= W and 0 <= b and b+h <= H):
        raise ValueError((value, a, b, w, h))
    dst = im[b:b+h, a:a+w]
    alpha = mask[..., None] * opacity
    dst[:] = dst*(1-alpha) + np.asarray(color)*alpha


def rect(im, x, y, w, h, opacity, color=(56, 77, 77), border=(103, 138, 130)):
    if opacity <= .004:
        return
    cut = im[y:y+h+1, x:x+w+1]
    layer = np.full_like(cut, color)
    cv.rectangle(layer, (0, 0), (w, h), border, 1, cv.LINE_AA)
    cut[:] = overlay(cut, layer, opacity)


def wire(im, center, i, amount=1., scale=1.):
    if amount < .003:
        return
    radius = round(24*scale)
    cx, cy = tuple(np.rint(center).astype(int))
    color = np.array(TOKEN_COLORS[i])
    stroke = tuple(np.rint(color*.76*amount).astype(float))
    for axes, roll in [((radius, radius), 0), ((radius, max(3, round(.37*radius))), -13),
                        ((max(4, round(.39*radius)), radius), 24)]:
        cv.ellipse(im,(cx, cy),axes,roll,0,360,stroke,1,cv.LINE_AA)
    offset = np.asarray(TOKEN_OFFSETS[i])*scale
    r.arrow(im, (cx, cy), np.array([cx,cy])+offset, color*amount, 3.3*scale)


def outline(im, a, b, col, gain):
    if gain > .005:
        r.line(im, np.asarray(a), np.asarray(b), np.array(col)*gain, 1)


def working_map(progress=1.):
    im = r.void.copy()
    start=np.array((600.,315.))
    origin=blend(start,ROOT,progress)
    tip=blend(start+.4615*TARGET["boatness"],REFERENCE,progress)
    r.glow(im, origin, 31, .90)
    motifs=(
        ("house",(125,-154)),("age",(208,-54)),("location",(212,41)),
        ("transport",(116,85)),("brick",(32,-187)),("wood",(-53,-127)),
    )
    for name,vector in motifs:
        direction=blend(.4615*TARGET[name],vector,progress)
        r.arrow(im,origin,origin+direction,SLATE*.42,2.1)
    r.arrow(im,origin,tip,GOLD*.91,5)
    r.circle(im,origin,4.8,np.array((187,212,205)))
    r.circle(im,tip,3.1,GOLD)
    label=blend((787,208),(1054,217),progress)
    text(im,"boatness",*label,31,.95,GOLD)
    if progress<.83:
        long_origin=blend((-520,662),(-180,605),progress)
        r.line(im,long_origin,origin,np.array((185,196,171))*(1-progress)**2,2)
        text(im,"English",493+126*progress,180+52*progress,21,(1-progress)**2)
    return im


def token_group(im, centers, y, opacity=1., index=None, shift=0., scale=1.):
    for i, (word, x) in enumerate(zip(TOKENS, centers)):
        x = x+shift
        highlight = index is not None and i == index
        a = opacity*(1. if index is None or highlight else .71)
        text(im, word, x, y-48*scale, round(29*scale), a, TOKEN_COLORS[i] if highlight else INK)
        if highlight:
            r.glow(im,(x,y),28*scale,.62*opacity)
        wire(im, (x,y), i, a, scale)


def trace(im, start, end, progress, opacity=1, color=MINT, bend=0.):
    if progress <= .006 or opacity < .003:
        return
    a,b = np.asarray(start,float),np.asarray(end,float)
    color=np.asarray(color)
    def arc(p):
        return (1-p)*a+p*b+p*(1-p)*np.array((0.,bend))
    low=max(0.,progress-.27)
    for f,g in zip(np.linspace(low,progress,9)[:-1],np.linspace(low,progress,9)[1:]):
        # Draw only the trailing span so old routes clear from the map.
        if g-f<.0001:
            continue
        q=(g-low)/(progress-low)
        stroke=tuple(map(int,color*opacity*(.20+.45*q)))
        cv.line(im,tuple(np.rint(arc(f)*16).astype(int)),
                tuple(np.rint(arc(g)*16).astype(int)),stroke,1,cv.LINE_AA,4)
    if progress<.996:
        r.circle(im,arc(progress),2.3+1.3*opacity,color*opacity)


def result(im, key, opacity=1., progress=1., prior=None):
    target = ENDS[key]
    if prior:
        end = ENDS[prior]
        r.arrow(im, ROOT, end, MINT*.44*opacity, 2.8)
        r.circle(im, end, 2.2, MINT*.55*opacity)
    if progress>.004 and opacity>.004:
        tip = blend(ROOT,target,progress)
        r.arrow(im,ROOT,tip,MINT*opacity,5.2)
        r.circle(im,tip,3.4,MINT*opacity)
        if progress>.965:
            r.glow(im,tip,13,.40*opacity)


class Clock:
    """Read cue points from the accepted take. Every motion retains a fallback."""
    def __init__(self, row):
        self.row = row
        self.seconds = row["seconds"]

    def cue(self, word, fallback, occurrence=0, edge="start"):
        matches = [w for w in self.row.get("words",[]) if w["word"].lower().strip(".,?!’") == word]
        return matches[occurrence][edge] if len(matches)>occurrence else fallback


class Scenes:
    def __init__(self, beat77_last, entries):
        self.base = beat77_last
        self.rows = entries
        self.stage = working_map()
        self.river = None
        self.room = None
        self.entrance = None

    def view(self,n,t):
        return getattr(self,"beat"+str(n))(t,Clock(self.rows[str(n)]))

    @lru_cache(maxsize=12)
    def hold(self,n):
        return self.view(n,self.rows[str(n)]["seconds"]-1/FPS)

    def beat78(self,t,c):
        # Recreate the prior last frame, then change only the word-and-token strip.
        cut=c.cue("boat",5.12)
        split_at=cut-.42
        split=ease(t,split_at,split_at+.78)
        suffix=ease(t,cut+.28,cut+.87)
        shift=ease(t,2.03,split_at+.82)
        marks=ease(t,c.cue("tokens",3.13)-.28,c.cue("tokens",3.13)+.48)
        im=language_scene(r.void.copy(),77,1.,LAYOUT,COLORS,API)
        for i,word in enumerate(TOKENS[:3]):
            x=(1-shift)*OLD_X[i]+shift*NEW_X[i]
            text(im,word,x,480,30)
            width=(44,71,31)[i]
            outline(im,(x-width/2,498),(x+width/2,498),TOKEN_COLORS[i],.58*marks)
            wire(im,(x,537),i)
        x=blend((OLD_X[-1],0),(NEW_X[3],0),split)[0]
        if split < .995:
            from text_calculator import sphere
            text(im,"boatness",OLD_X[-1],480,29,1-split)
            sphere(im,(OLD_X[-1],537),"boatness",1-split,r.arrow)
        if split > .005:
            text(im,"boat",x,480,29,split,GOLD)
            sx=blend((OLD_X[-1],0),(NEW_X[4],0),split)[0]
            text(im,"ness",sx,480,29,max(.4*split,suffix),TOKEN_COLORS[4])
            wire(im,(x,537),3,split)
            wire(im,(sx,537),4,suffix)
            outline(im,(x-29,498),(x+29,498),TOKEN_COLORS[3],split*.68)
            outline(im,(sx-28,498),(sx+28,498),TOKEN_COLORS[4],suffix*.68)
            bracket_alpha=ease(t,split_at+.55,split_at+1.12)
            for a,b in [((699,456),(703,456)),((699,456),(699,570)),((699,570),(703,570)),
                        ((868,456),(864,456)),((868,456),(868,570)),((868,570),(864,570))]:
                outline(im,a,b,GOLD,.55*bracket_alpha)
        return overlay(self.base,im,ease(t,.07,.64))

    def beat79(self,t,c):
        previous=self.hold(78)
        toward=ease(t,.26,1.85)
        im=working_map(toward) if toward < 1. else self.stage.copy()
        phrase_time=c.cue("order",4.85)
        index=min(4,int((t-phrase_time)/.47)) if t>=phrase_time and t<phrase_time+2.35 else None
        centers=blend(NEW_X,LIST_X,toward)
        token_group(im,centers,537-135*toward,index=index,scale=1.0)
        opacity=ease(t,phrase_time,phrase_time+.26)
        for i in range(4):
            a=(LIST_X[i]+29,402)
            b=(LIST_X[i+1]-30,402)
            if index is None or i<index:
                r.arrow(im,np.asarray(a),np.asarray(b),SLATE*.67*opacity,1.5)
        return overlay(previous,im,ease(t,.05,.43))

    def beat80(self,t,c):
        im=self.stage.copy()
        token_group(im,LIST_X,402)
        start=c.cue("together",.92)
        for i,x in enumerate(LIST_X):
            enter=start+i*.17
            depart=ease(t,enter-.07,enter+.38)*(1-ease(t,enter+.36,enter+.8))
            if depart>.001:
                r.glow(im,np.array((x,402)),28,.84*depart)
            k=ease(t,enter,start+1.83+i*.105)
            trace(im,(x,429),ROOT,k,(1-ease(t,3.20,4.05))*.95,TOKEN_COLORS[i],50+i*22)
        hit=max(start+2.18,c.cue("idea",3.04)-.12)
        result(im,"phrase",progress=ease(t,hit,hit+1.01))
        named=c.cue("boatness",6.20)-.15
        echo=ease(t,named-.2,named+.24)*(1-ease(t,named+.55,named+1.28))
        if echo>.001:
            r.glow(im,REFERENCE,26,.81*echo)
        text(im,"the concept of boatness",318,301,33,ease(t,3.89,4.60))
        return overlay(self.hold(79),im,ease(t,.04,.61))

    def text_lines(self, im, lines, alpha=1., y=338, size=34):
        for i,line in enumerate(lines):
            text(im,line,114,y+46*i,size,alpha,left=True)

    def beat81(self,t,c):
        im=self.stage.copy()
        result(im,"phrase",opacity=.51)
        # Keep the phrase visible during the comparison with the definition.
        text(im,"the concept of boatness",114,251,31,.92,INK,left=True)
        outline(im,(114,283),(545,283),SLATE,.29)
        start=c.cue("vessel",3.04)-.46
        line_gap=46
        for i,line in enumerate(DEFINITION):
            a=ease(t,start+.35*i,start+.35*i+.63)
            text(im,line,114,342+line_gap*i,38,a,INK,left=True)
        point=c.cue("points",5.1)-.08
        trace(im,(418,391),ROOT,ease(t,point-1.06,point+.11),
              (1-ease(t,point+1.12,point+1.83))*.95,MINT,53)
        result(im,"definition",progress=ease(t,point+.11,point+1.02))
        return overlay(self.hold(80),im,ease(t,.14,1.45))

    def beat82(self,t,c):
        im=self.stage.copy()
        cross=c.cue("across",4.5)-.14
        first=c.cue("small",1.21)
        primary=ease(t,first-.37,first+.40)
        added=ease(t,cross-.22,cross+.37)
        text(im,SENTENCE[0],114,335,37,primary,INK,left=True)
        text(im,SENTENCE[1],114,385,37,added,INK,left=True)
        outline(im,(163,410),(421,410),(214,191,123),.83*added)
        trace(im,(427,410),ROOT,ease(t,cross,cross+1.02),
              (1-ease(t,cross+1.14,cross+2.10))*.87,(214,191,123),32)
        old=ENDS["definition"]
        move=ease(t,cross+.91,cross+1.77)
        new_tip=blend(old,ENDS["sentence"],move)
        r.arrow(im,ROOT,old,MINT*.40,2.7)
        if move>.005:
            r.arrow(im,ROOT,new_tip,MINT,5.2)
            r.circle(im,new_tip,3.1,MINT)
        return overlay(self.hold(81),im,ease(t,.12,.61))

    def beat83(self,t,c):
        im=self.stage.copy()
        grouping=ease(t,1.35,3.05)
        ys=[286,354,422]
        outline(im,(88,258),(88,450),MINT,.65*grouping)
        outline(im,(88,258),(106,258),MINT,.65*grouping)
        outline(im,(88,450),(106,450),MINT,.65*grouping)
        beats=(c.cue("dock",4.8)-.12, c.cue("dock",4.8)+.18,
               c.cue("shore",6.0)-.19)
        for i,(line,y) in enumerate(zip(PARAGRAPH,ys)):
            start=(1.46,.62,2.07)[i]
            alpha=ease(t,start,start+.68)
            pull=ease(t,beats[i]-.04,beats[i]+.27)*(1-ease(t,beats[i]+.47,beats[i]+.93))
            text(im,line,119,y,29,alpha,blend(INK,MINT,pull),left=True)
            trace(im,(712,y+4),ROOT,ease(t,beats[i]+.14,beats[i]+1.01),
                  (1-ease(t,beats[i]+.77,beats[i]+1.24))*.80,
                  blend(MINT,GOLD,.25*i),28+19*i)
        cue=beats[-1]+.91
        result(im,"paragraph",prior="sentence",progress=ease(t,cue,cue+.88))
        return overlay(self.hold(82),im,ease(t,.11,.62))

    def paper(self, im, index, progress, collapse):
        center=blend((215+177*index,371),(395,372),collapse)
        width=round(152-31*collapse)
        height=round(129+14*collapse)
        x,y=np.rint(center-(width/2,height/2)).astype(int)
        for p in range(3,-1,-1):
            rect(im,x+p*3,y-p*3,width,height,progress*(.38 if p else .93),
                 (61+index*6,81+index*4,81), (98,132,125))
        title=BOOK[index][0]
        title_alpha=progress*(1-collapse)
        text(im,title,center[0],center[1]-18,16,title_alpha,INK)
        for j,fraction in enumerate((.73,.58,.65)):
            w=width*fraction/2
            outline(im,(center[0]-w,center[1]+12+15*j),(center[0]+w,center[1]+12+15*j),
                    MINT, title_alpha*.67)

    def book(self,im,alpha):
        if alpha<=.005:
            return
        x,y=340,297
        for i in range(6,-1,-1):
            rect(im,x+2*i,y+2*i,128,159,.84*alpha,
                 (113,134,129) if i else (64,91,78),
                 (156,178,162) if i else (143,190,162))
        outline(im,(358,304),(358,447),MINT,alpha*.72)
        text(im,"Boat",413,342,23,alpha,INK)
        text(im,"journeys",413,375,23,alpha,INK)
        outline(im,(371,402),(436,402),GOLD,alpha*.77)

    def beat84(self,t,c):
        im=self.stage.copy()
        all_pages=c.cue("together",6.4)-.18
        collapse=ease(t,all_pages-1.05,all_pages+.36)
        for i in (1,0,2):
            p=ease(t,1.28+.28*i,2.08+.28*i)
            self.paper(im,i,p*(1-ease(collapse,.70,1.)),collapse)
        title=c.cue("journeys",4.3)
        text(im,"Boat journeys",393,250,38,ease(t,title-.45,title+.27)*(1-collapse),GOLD)
        self.book(im,ease(collapse,.55,.95))
        trace(im,(490,407),ROOT,ease(t,all_pages+.05,all_pages+1.12),
              (1-ease(t,all_pages+1.2,all_pages+1.94))*.94,MINT,47)
        result(im,"book",prior="paragraph",progress=ease(t,all_pages+1.09,all_pages+1.88))
        return overlay(self.hold(83),im,ease(t,.20,1.64))

    def beat85(self,t,c):
        im=self.stage.copy()
        overlay_start=c.cue("calculator",1.25)-.22
        text(im,"Text calculator",389,231,43,ease(t,overlay_start,overlay_start+.63),GOLD)
        colors=(np.array((195,229,177)),np.array((221,194,136)),
                np.array((142,223,228)),np.array((211,175,232)))
        units=(("phrase",1),("sentence",2),("paragraph",3),("book",4))
        use=c.cue("pieces",3.75)-.46
        for i,((name,n),color) in enumerate(zip(units,colors)):
            x=142+164*i
            k=ease(t,2.10+.24*i,2.86+.24*i)
            for j in range(n):
                width=77-j*8
                outline(im,(x-width/2,336+13*j),(x+width/2,336+13*j),color,.83*k)
            text(im,name,x,421,28,k,INK)
            # Each scale has its own calculation and result.
            now=use+.41*i
            trace(im,(x,446),ROOT,ease(t,now,now+1.41),
                  (1-ease(t,now+1.3,now+1.75))*.85,color,57+9*i)
            point=ease(t,now+1.21,now+2.02)
            if point>.005:
                a=blend(ROOT,ENDS[name],point)
                r.arrow(im,ROOT,a,color,4.1)
                r.circle(im,a,2.7,color)
        return overlay(self.hold(84),im,ease(t,.21,1.70))

    def load_space(self):
        if self.entrance is not None:
            return
        # Import the same registered CRT geometry used in the approved opening.
        self.workshop = Path(__import__("os").environ["SECTION_ZERO_WORKSHOP"])
        self.room=cv.imread(str(self.workshop/"stage.jpg"))
        if self.room is None:
            raise FileNotFoundError(self.workshop/"stage.jpg")
        sys.path.insert(0,str(self.workshop))
        from entry import frame
        self.entrance=frame
        raw=cv.imread(str(REVIEW_BASE/"river-exterior.jpg"))
        if raw is None:
            raise FileNotFoundError(REVIEW_BASE/"river-exterior.jpg")
        self.river=cv.resize(raw,(W,H),interpolation=cv.INTER_AREA)
        self.water_y,self.water_x=np.mgrid[:H,:W].astype(np.float32)
        mask=np.zeros((H,W),np.uint8)
        bounds=np.float32([[.03,.63],[.28,.395],[.44,.34],[.64,.36],[.82,.43],
                           [.97,.53],[.96,.58],[.77,.64],[.52,.564],[.49,.74],
                           [.30,.83],[.12,.78]])
        cv.fillPoly(mask,[np.rint(bounds*(W,H)).astype('int32')],255,cv.LINE_AA)
        self.water_mask=cv.GaussianBlur(mask.astype(np.float32)/255.,(0,0),11.)

    def beat86(self,t,c):
        self.load_space()
        retreat=ease(t,c.cue("change",2.65)-.12,5.13)
        previous=self.hold(85)
        scale=1-.974*retreat
        transform=np.float32([[scale,0,640*(1-scale)],[0,scale,360*(1-scale)]])
        # The text and arrows recede inside the original void. Keep the void itself stationary.
        art=previous.astype(np.float32)-r.void
        layer=cv.warpAffine(art,transform,(W,H),flags=cv.INTER_LINEAR)
        opacity=1-ease(t,4.18,5.20)
        retreating=np.uint8(np.clip(r.void+layer*opacity,0,255))
        approach=1-ease(t,4.49,8.76)
        workshop=self.entrance(self.room,approach)
        return overlay(retreating,workshop,ease(t,4.51,5.66))

    def river_view(self,t,fraction):
        # Move only open-water reflections. The boat, near bank and trees stay fixed in world.
        wave=np.sin(self.water_y*.34+self.water_x*.009-3.6*t)
        beat=np.sin(self.water_y*.17-self.water_x*.019-2.5*t)
        water=cv.remap(self.river,self.water_x+(wave+.34*beat)*self.water_mask,
                       self.water_y+.23*beat*self.water_mask,cv.INTER_LINEAR,
                       borderMode=cv.BORDER_REPLICATE)
        scale=1.012+.067*fraction
        return cv.warpAffine(water,np.float32([[scale,0,(1-scale)*W*.5-7*fraction],
                                              [0,scale,(1-scale)*H*.5-3*fraction]]),
                             (W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)

    def beat87(self,t,c):
        self.load_space()
        # Track one pane of the original window. The river is visible through it as we pass.
        advance=ease(t,.06,4.45)
        scale=1+10.2*advance
        center=np.array((650.,77.))
        transform=np.column_stack((np.eye(2)*scale, np.array((640.,360.))*advance
                                    +center*(1-advance)-center*scale)).astype(np.float32)
        indoor=cv.warpAffine(self.room,transform,(W,H),flags=cv.INTER_CUBIC,
                             borderMode=cv.BORDER_REPLICATE)
        pane=np.array(((567,12),(726,13),(726,137),(569,141)),dtype=np.float32)
        shape=cv.transform(pane[None,...],transform)[0]
        mask=np.zeros((H,W),np.uint8)
        cv.fillConvexPoly(mask,np.rint(shape).astype('int32'),255,cv.LINE_AA)
        opacity=ease(t,1.05,2.81)
        clear=ease(t,4.12,4.97)
        alpha=cv.GaussianBlur(mask.astype(np.float32)/255.,(0,0),3.2)*opacity
        alpha=alpha+(1-alpha)*clear
        exterior=self.river_view(t,ease(t,1.94,c.seconds-.20))
        result=cv.blendLinear(indoor,exterior,1-alpha,alpha)
        if t<.24:
            result=overlay(self.hold(86),result,ease(t,0,.24))
        return result
