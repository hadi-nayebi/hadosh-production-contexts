"""Revised text-calculator scenes. All narration lives in the timeline."""
from functools import lru_cache
import json
from pathlib import Path

import cv2 as cv
import numpy as np

import render as old
from concept_map import COLORS, LAYOUT
from language_space import language_scene
from vector_art import (
    WIDTH, HEIGHT, MID, INK, MINT, GOLD, AQUA, LILAC, ROSE, MUTED,
    ease, blend, mix, line, dot, arrow, glow, text, sphere, bracket,
    trace, words, identity, layout, rgb,
)

FPS=30
ROOT=np.array((927.,441.))
REFERENCE=np.array((1100.,215.))
PHRASE_TIP=np.array((1098.,222.))
DEF_TIP=np.array((1108.,215.))
CONTAINER_TIP=np.array((1131.,511.))
SENTENCE_TIP=np.array((1142.,294.))
PARAGRAPH_TIP=np.array((1151.,274.))
CHAPTER_TIP=np.array((1134.,254.))
BOOK_TIP=np.array((1119.,247.))
PHRASE=("the","concept","of","boatness")
TOKENS=("the","concept","of","boat","ness")
DEFINITION=("a","vessel","made","to","travel","on","water")
COUNTER=("a","vessel","for","storing","water")
SENTENCE=(("The","small","vessel","carried"),("us","across","the","lake."))
PARAGRAPH=("The vessel waited at the dock.","The small vessel carried us across the lake.","We tied up on the far shore.")
PARAGRAPH_CARDS=("At the dock","Across the lake","At the far shore")
CHAPTER_CARDS=("Boats on lakes","Coastal journeys","Boats on rivers")
SUMMARY_LABELS=("Token","Word","Phrase","Sentence","Paragraph","Chapter","Book")
ASSETS=Path(__file__).with_name("assets")
PREVIOUS_API=(old.arrow,old.line,old.circle,old.glow,old.ease,old.blend)


class Clock:
    def __init__(self,row):
        self.row=row
        self.seconds=row["seconds"]

    def cue(self,word,fallback,n=0,edge="start"):
        items=[t for t in self.row["words"] if t["word"].lower().strip(".,?!—’") == word]
        return items[n][edge] if len(items)>n else fallback


def port(im,color,amount):
    glow(im,ROOT,35,color,.27*amount)
    dot(im,ROOT,4.3,color*amount)


def result(im,target,color,progress=1.,opacity=1.,thick=4.4,mark=True):
    if progress<=.002 or opacity<=.005:
        return
    endpoint=blend(ROOT,target,progress)
    arrow(im,ROOT,endpoint,color*opacity,thick)
    if mark:
        dot(im,endpoint,2.7,color*opacity)
    if progress>.96 and mark:
        glow(im,endpoint,12,color,.16*opacity)


def frame_outline(im,points,color,alpha=1.):
    if alpha<.004:
        return
    for a,b in zip(points,points[1:]+points[:1]):
        line(im,a,b,color*alpha)


def beam(im,source,t0,t1,t,color,target=ROOT,bow=65.,hang=.35):
    rise=ease(t,t0,t1)
    fall=1-ease(t,t1+hang,t1+hang+.4)
    trace(im,source,target,rise,fall*.88,color,bow)


def pulse(t,cue,width=.45):
    return ease(t,cue-.12,cue+.19)*(1-ease(t,cue+width,cue+width+.58))


def soft_box(im,x,y,w,h,alpha,color=(47,67,67)):
    if alpha<.003:
        return
    roi=im[y:y+h,x:x+w]
    slab=np.empty_like(roi)
    slab[:]=color
    cv.rectangle(slab,(0,0),(w-1,h-1),(95,127,121),1,cv.LINE_AA)
    roi[:]=mix(roi,slab,alpha)


@lru_cache(maxsize=1)
def teaching_map():
    im=old.void.copy()
    endpoints=np.array([
        (815,281),(883,219),(966,190),(1040,192),(1100,215),
        (1137,257),(1170,329),(1177,421),(1131,511),(1066,535),(968,548)
    ])
    for i in range(len(endpoints)-1):
        a,b=endpoints[i:i+2]
        poly=np.int32([ROOT,a,b])
        cv.fillConvexPoly(im,poly,rgb((22+i*.8,29+i,27+i)),cv.LINE_AA)
    for i,tip in enumerate(endpoints):
        arrow(im,ROOT,tip,MUTED*(.43 if i in (0,7,8) else .29),2)
    result(im,REFERENCE,GOLD,.999,.92,4.9)
    port(im,MINT,.78)
    text(im,"boatness",1098,174,34,1.,GOLD)
    return im


class Film:
    def __init__(self,base,plan):
        self.base=base
        self.plan=plan

    def view(self,n,t):
        return getattr(self,f"beat{n}")(t,Clock(self.plan[str(n)]))

    @lru_cache(maxsize=25)
    def hold(self,n):
        return self.view(n,self.plan[str(n)]["seconds"]-1/FPS) if n>=78 else self.base

    def join(self,n,t,body,out=.70):
        return mix(self.hold(n-1),body,ease(t,.02,out))

    def language_map(self):
        return language_scene(old.void.copy(),77,1.,LAYOUT,COLORS,PREVIOUS_API)

    def beat78(self,t,c):
        # The audience sees the input and can guess the destination before the lesson resolves it.
        im=self.language_map()
        start=c.cue("vessel",1.5)-.1
        reveal=ease(t,start,start+.75)
        # Let the shaft settle behind the question text without drawing through the letters.
        lower=np.clip((np.arange(HEIGHT,dtype='f4')-434)/106,0,1)
        shade=1-lower*.47*reveal
        im[:]=np.uint8(im*shade[:,None,None])
        positions=words(im,DEFINITION,670,514,width=889,size=33,rad=21,alpha=reveal,spread=34)
        for x in positions:
            line(im,(x-11,597),(x+11,597),MUTED*.50*reveal)
        where=c.cue("where",6.7)
        aperture=pulse(t,where,1.1)
        glow(im,(700,224),72,GOLD,.26*aperture)
        dot(im,(700,224),3.1,GOLD*(.65+.35*aperture))
        return self.join(78,t,im,.84)

    def beat79(self,t,c):
        im=teaching_map().copy()
        show=ease(t,.46,1.15)
        ptr=c.cue("sphere",2.45)
        hi=min(3,int((t-ptr)/.38)) if ptr<=t<ptr+1.52 else None
        xs=words(im,PHRASE,412,349,width=670,size=39,rad=28,alpha=show,emphasized=hi)
        cue=c.cue("tokens",6.4)
        for x in xs:
            line(im,(x-14,438),(x+14,438),MUTED*.76*ease(t,cue-.14,cue+.6))
        return self.join(79,t,im,.50)

    def beat80(self,t,c):
        im=teaching_map().copy()
        cut=c.cue("boat",3.55)-.23
        separate=ease(t,cut,cut+.78)
        suffix=ease(t,c.cue("four",5.4)-.19,c.cue("four",5.4)+.46)
        old_x,_=layout(PHRASE,412,670,39)
        new_x=(131,260,369,502,628)
        for i,name in enumerate(TOKENS[:3]):
            x=blend(old_x[i],new_x[i],separate)
            text(im,name,x,349,38,1.)
            sphere(im,(x,406),name,27)
        prior=old_x[3]
        exit=1-ease(separate,0,.57)
        text(im,"boatness",prior,349,39,exit)
        sphere(im,(prior,406),"boatness",28,exit)
        for name,x,show in (("boat",blend(prior,new_x[3],separate),ease(separate,.30,1.)),
                            ("ness",blend(prior,new_x[4],separate),suffix)):
            _,tint=identity(name)
            text(im,name,x,349,38,show,tint)
            sphere(im,(x,406),name,27,show,highlight=pulse(t,cut+.4))
            if show>.005:
                line(im,(x-24,444),(x+24,444),tint*.65*show)
        bracket(im,466,667,477,ease(t,cut+.38,cut+1.40),GOLD*.77)
        return self.join(80,t,im,.38)

    def beat81(self,t,c):
        im=teaching_map().copy()
        show=ease(t,.42,1.13)
        inputs=words(im,("boat","ness"),315,271,width=460,size=45,rad=32,alpha=show,spread=92)
        relation=c.cue("together",4.3)-.31
        for i,x in enumerate(inputs):
            color=identity(("boat","ness")[i])[1]
            beam(im,(x,344),relation+i*.22,relation+1.29+i*.12,t,color,(415.,501.),75-29*i)
        out=ease(t,relation+1.12,relation+1.91)
        text(im,"boatness",415,472,41,out,GOLD)
        sphere(im,(415,535),"boatness",34,out,highlight=pulse(t,relation+1.5),
               vector=PHRASE_TIP-ROOT,tint=MINT)
        bracket(im,inputs[0]-45,inputs[-1]+46,370,show*.62)
        cue=c.cue("direction",5.9)-.10
        beam(im,(459,536),cue+.33,cue+1.39,t,GOLD,ROOT,-36)
        result(im,PHRASE_TIP,MINT,ease(t,cue+.93,cue+1.66),.87)
        return self.join(81,t,im,.52)

    def beat82(self,t,c):
        im=teaching_map().copy()
        p=words(im,TOKENS,405,311,width=700,size=37,rad=26,alpha=ease(t,.40,1.11),spread=42)
        strike=c.cue("contribute",2.9)-.31
        for i,x in enumerate(p):
            color=identity(TOKENS[i])[1]
            beam(im,(x,378),strike+i*.19,strike+1.43+i*.09,t,color,bow=56+11*i)
        rise=ease(t,strike+1.9,strike+2.74)
        result(im,PHRASE_TIP,MINT,rise,1,5.2)
        text(im,"the concept of boatness",405,492,34,rise,INK)
        sphere(im,(405,548),"boatness",27,rise,vector=PHRASE_TIP-ROOT,tint=MINT)
        bracket(im,p[0]-26,p[-1]+28,412,ease(t,1.4,2.17),MUTED*.79)
        return self.join(82,t,im,.51)

    def beat83(self,t,c):
        im=teaching_map().copy()
        result(im,PHRASE_TIP,MINT,1,.64,4.4)
        text(im,"the concept of boatness",400,224,32,1.)
        sphere(im,(400,270),"boatness",21,vector=PHRASE_TIP-ROOT,tint=MINT)
        cue=c.cue("definition",1.24)
        reveal=ease(t,cue-.22,cue+.52)
        p=words(im,DEFINITION,400,399,width=750,size=30,rad=19,alpha=reveal,spread=24)
        turn=c.cue("direction",5.44)-.27
        for i,x in enumerate(p):
            b0=turn+.12*i
            beam(im,(x,452),b0,turn+1.56+.04*i,t,identity(DEFINITION[i])[1],bow=74+i*8)
        port(im,AQUA,pulse(t,turn+1.59,.38)*.98)
        return self.join(83,t,im,.52)

    def beat84(self,t,c):
        im=teaching_map().copy()
        text(im,"the concept of boatness",400,224,32,1.)
        sphere(im,(400,270),"boatness",21,vector=PHRASE_TIP-ROOT,tint=MINT)
        words(im,DEFINITION,400,399,width=750,size=30,rad=19,alpha=1.,spread=24)
        result(im,PHRASE_TIP,MINT,opacity=.76)
        landing=c.cue("beside",1.4)-.34
        draw=ease(t,landing,landing+.86)
        result(im,DEF_TIP,AQUA,draw,1.,4.2)
        if draw>.95:
            glow(im,(1101,221),54,GOLD,.23*pulse(t,landing+.83,.72))
            dot(im,PHRASE_TIP,3.8,MINT)
            dot(im,DEF_TIP,3.6,AQUA)
            line(im,PHRASE_TIP,DEF_TIP,INK*.75)
        sphere(im,(400,527),"definition",28,draw,vector=DEF_TIP-ROOT,tint=AQUA)
        bracket(im,95,713,490,draw,MUTED*.74)
        return self.join(84,t,im,.43)

    def beat85(self,t,c):
        im=teaching_map().copy()
        result(im,PHRASE_TIP,MINT,opacity=.64)
        result(im,DEF_TIP,AQUA,opacity=.42)
        show=ease(t,.37,1.12)
        p=words(im,COUNTER,417,360,width=740,size=38,rad=27,alpha=show,spread=35)
        for i,key in enumerate(COUNTER):
            if key in ("vessel","water"):
                x=p[i]
                cue=c.cue(key,3.,1)
                a=pulse(t,cue,.42)
                glow(im,(x,414),44,identity(key)[1],.27*a)
        who=c.cue("meaning",5.3)-.19
        for i,x in enumerate(p):
            beam(im,(x,436),who+.10*i,who+1.42+.06*i,t,identity(COUNTER[i])[1],bow=34+14*i)
        amount=ease(t,who+1.44,who+2.23)
        result(im,CONTAINER_TIP,LILAC,amount)
        text(im,"container",1115,547,30,amount,LILAC)
        return self.join(85,t,im,.53)

    def beat86(self,t,c):
        im=teaching_map().copy()
        angle=c.cue("learns",4.1)-.20
        line1=words(im,PHRASE,401,254,width=660,size=34,rad=22,alpha=ease(t,.55,1.23),spread=29)
        line2=words(im,DEFINITION,401,421,width=725,size=28,rad=20,alpha=ease(t,.86,1.44),spread=22)
        bend=ease(t,angle,angle+2.04)
        for endpoint,color in [((1063,265),MINT),((1144,238),AQUA),((1078,203),LILAC)]:
            result(im,blend(endpoint,DEF_TIP,bend),color,1,.60+.22*bend,3.0,False)
        for points,y in ((line1,320),(line2,478)):
            for i,x in enumerate(points):
                beam(im,(x,y),angle-.51+i*.07,angle+.89+i*.10,t,MUTED*.92,bow=30)
        text(im,"training",401,149,34,ease(t,.29,1.14),GOLD)
        return self.join(86,t,im,.57)

    def beat87(self,t,c):
        im=teaching_map().copy()
        result(im,DEF_TIP,AQUA,opacity=.42,thick=3.1)
        cross=c.cue("across",2.42)-.14
        first=c.cue("small",1.07)-.23
        a=words(im,SENTENCE[0],402,276,width=680,size=36,rad=25,alpha=ease(t,first,first+.59),spread=36)
        b=words(im,SENTENCE[1],402,443,width=680,size=36,rad=25,alpha=ease(t,cross,cross+.62),spread=36)
        for i,x in enumerate(a):
            beam(im,(x,347),cross-.32+i*.09,cross+1.29+i*.035,t,GOLD,bow=35)
        for i,x in enumerate(b):
            beam(im,(x,515),cross+.32+i*.15,cross+1.46+i*.08,t,AQUA,bow=25)
        change=c.cue("crossing",6.47)-.88
        rise=ease(t,change,change+1.0)
        result(im,SENTENCE_TIP,MINT,rise)
        bracket(im,132,657,560,rise,MUTED)
        return self.join(87,t,im,.47)

    def beat88(self,t,c):
        im=teaching_map().copy()
        result(im,SENTENCE_TIP,MINT,opacity=.44,thick=3.)
        parts=[("departure",263,GOLD),("crossing",375,AQUA),("arrival",487,LILAC)]
        find=[c.cue("departure",3.25),c.cue("crossing",4.0),c.cue("arrival",4.7)]
        for i,(name,y,color) in enumerate(parts):
            reveal=ease(t,.68+.21*i,1.28+.21*i)
            text(im,PARAGRAPH[i],113,y,25,reveal,INK,left=True)
            sphere(im,(400,y+43),name,15,reveal,highlight=pulse(t,find[i]))
            beam(im,(420,y+43),find[i],find[i]+1.27,t,color,bow=48+10*i)
            if i<2:
                line(im,(108,y+76),(700,y+76),MUTED*.28*reveal)
        amount=ease(t,find[-1]+1.44,find[-1]+2.31)
        result(im,PARAGRAPH_TIP,MINT,amount)
        return self.join(88,t,im,.48)

    def panels(self,im,names,t,c,title,kind):
        centers=(210,418,626)
        for i,(x,name) in enumerate(zip(centers,names)):
            trajectory=ease(t,.68+.25*i,1.6+.25*i)
            y=round(325-34*(1-trajectory))
            for j in range(3,0,-1):
                soft_box(im,x-79+j*3,y-j*3,158,105,.28*trajectory,
                         (57+4*i,76+3*i,75+2*i))
            soft_box(im,x-79,y,158,105,.82*trajectory,(46+4*i,70+3*i,71+2*i))
            text(im,name,x,y+28,16,trajectory,INK)
            for z,w in enumerate((83,67,75)):
                line(im,(x-w/2,y+51+11*z),(x+w/2,y+51+11*z),MUTED*.62*trajectory)
            sphere(im,(x,y+143),name,20,trajectory)
        text(im,title,418,246,37,ease(t,1.62,2.16),GOLD)
        return centers

    def beat89(self,t,c):
        im=teaching_map().copy()
        result(im,PARAGRAPH_TIP,MINT,opacity=.43,thick=3.)
        positions=self.panels(im,PARAGRAPH_CARDS,t,c,"One chapter","paragraphs")
        accent=c.cue("journey",4.37)-.38
        for i,x in enumerate(positions):
            beam(im,(x,494),accent+i*.25,accent+1.43+i*.09,t,identity(PARAGRAPH_CARDS[i])[1],bow=45+i*17)
        rise=ease(t,accent+1.64,accent+2.44)
        result(im,CHAPTER_TIP,AQUA,rise)
        bracket(im,111,724,535,rise,MUTED*.83)
        sphere(im,(418,576),"chapter",28,rise,vector=CHAPTER_TIP-ROOT,tint=AQUA)
        return self.join(89,t,im,.48)

    def beat90(self,t,c):
        im=teaching_map().copy()
        result(im,CHAPTER_TIP,AQUA,opacity=.42,thick=3.)
        positions=self.panels(im,CHAPTER_CARDS,t,c,"One book","chapters")
        accent=c.cue("overall",5.27)-.53
        for i,x in enumerate(positions):
            beam(im,(x,494),accent+i*.19,accent+1.32+i*.08,t,identity(CHAPTER_CARDS[i])[1],bow=42+i*17)
        rise=ease(t,accent+1.52,accent+2.44)
        result(im,BOOK_TIP,LILAC,rise,1.,4.8)
        bracket(im,111,724,535,rise,MUTED*.83)
        sphere(im,(418,576),"book",28,rise,vector=BOOK_TIP-ROOT,tint=LILAC)
        return self.join(90,t,im,.48)

    def beat91(self,t,c):
        im=teaching_map().copy()
        named=c.cue("calculator",1.62)-.18
        text(im,"Text calculator",408,165,49,ease(t,named,named+.64),GOLD)
        final=(PHRASE_TIP+(-44,43),PHRASE_TIP+(-24,25),PHRASE_TIP,SENTENCE_TIP,
               PARAGRAPH_TIP,CHAPTER_TIP,BOOK_TIP)
        chosen=(GOLD,LILAC,MINT,AQUA,ROSE,AQUA,LILAC)
        positions=((130,294),(305,294),(480,294),(655,294),(213,494),(388,494),(563,494))
        by=c.cue("pieces",2.92)-.12
        for i,(name,end,col,position) in enumerate(zip(SUMMARY_LABELS,final,chosen,positions)):
            x,y=position
            appear=ease(t,by-.45+.17*i,by+.19+.17*i)
            text(im,name,x,y,24,appear,INK)
            sphere(im,(x,y+48),name,22,appear,vector=end-ROOT,tint=col)
            for j in range(min(i+1,4)):
                line(im,(x-23+j*2,y-41+7*j),(x+23-j*2,y-41+7*j),col*.51*appear)
            beam(im,(x,y+77),by+.28*i,by+1.56+.24*i,t,col,bow=38+i*7)
            result(im,end,col,ease(t,by+1.57+.24*i,by+2.27+.24*i),.84,3.0)
        return self.join(91,t,im,max(.57,named+.19))

    def beat92(self,t,c):
        im=teaching_map().copy()
        world=old.void.copy()
        # Recall the exact workshop snapshot while distinguishing the axes.
        photo_path=ASSETS/"workshop-three-directions.png"
        source=self.snapshot(photo_path)
        show=ease(t,.58,1.34)
        backdrop=world[162:162+source.shape[0],89:89+source.shape[1]]
        backdrop[:]=mix(backdrop,source,show*.93)
        frame_outline(world,[(87,160),(591,160),(591,468),(87,468)],MUTED,.68*show)
        # Re-center the projection on a second group while all three coordinate axes stay present.
        first=np.array((786.,423.))
        o=blend(first,np.array((851.,410.)),ease(t,c.cue("origins",2.0)-.33,c.cue("groups",3.4)+.51))
        offset=o-first
        end=(np.array((1053,493)),np.array((635,493)),np.array((793,201)))
        marks=("size","history","speed")
        cue=c.cue("axes",4.10)
        cues=(cue-.39,cue-.10,cue+.23)
        if show>.005:
            dot(world,first,2.8,MUTED*.59*show)
            if np.linalg.norm(first-o)>1:
                trace(world,first,o,1.,show*.7,MINT,-41.)
            dot(world,o,4.1,MINT*show)
        for i,(q,name,col) in enumerate(zip(end,marks,(MINT,LILAC,GOLD))):
            p=ease(t,cues[i],cues[i]+.61)
            if p>.005:
                q=q+offset
                arrow(world,o,blend(o,q,p),col*p,5.)
                text(world,name,q[0],q[1]-24 if i==2 else q[1]+31,27,p,col)
        return self.join(92,t,mix(im,world,ease(t,.04,.66)),.55)

    @lru_cache(maxsize=2)
    def snapshot(self,path):
        im=cv.imread(str(path))
        if im is None:
            raise FileNotFoundError(path)
        return cv.resize(im,(500,304),interpolation=cv.INTER_AREA)

    def dimensions(self,t,begin,complete=False,receding=0.):
        im=old.void.copy()
        reveal=1. if complete else ease(t,begin-.47,begin+1.98)
        width_count,height_count=128,96
        # Reposition the coordinate layer independently of the number and the concept map.
        slide=ease(receding,.31,1.)
        title=ease(receding,0.,.73)
        grid_x,grid_y=blend((565,132),(98,231),slide)
        dx=5.-1.15*slide
        dy=4.-.73*slide
        n=round(width_count*height_count*reveal)
        indices=np.arange(n)
        yy=np.rint(grid_y+(indices//width_count)*dy).astype('i4')
        xx=np.rint(grid_x+(indices%width_count)*dx).astype('i4')
        values=np.linspace(.52,.98,n,dtype=np.float32)
        im[yy,xx]=np.uint8(MINT*values[:,None])
        im[yy+1,xx]=np.uint8(MINT*(values*.68)[:,None])
        if n>0:
            outline=ease(reveal,.13,.67)
            left,top=grid_x-7,grid_y-8
            right,bottom=grid_x+width_count*dx+5,grid_y+height_count*dy+5
            frame_outline(im,[(left,top),(right,top),(right,bottom),(left,bottom)],MUTED,outline*.60)
        number=1. if complete else ease(t,begin-.05,begin+.76)
        size=91-36*title
        x,top=blend((326,233),(345,113),title)
        text(im,"12,288",x,top,int(size),number,GOLD,style="Bold")
        text(im,"dimensions",x,top+86-34*title,int(39-10*title),number,INK)
        text(im,"Largest GPT-3",x,top+160-72*title,int(29-8*title),number,MUTED)
        return im

    def beat93(self,t,c):
        value=c.cue("twelve",2.4)-.1
        im=self.dimensions(t,value)
        return self.join(93,t,im,max(.81,value+.28))

    def beat94(self,t,c):
        move=ease(t,c.cue("view",2.98)-.46,6.76)
        im=self.dimensions(t,0,complete=True,receding=move)
        onto=teaching_map().copy()
        result(onto,PHRASE_TIP,MINT,opacity=.74)
        result(onto,DEF_TIP,AQUA,opacity=.85)
        result(onto,BOOK_TIP,LILAC,opacity=.65)
        # Reveal the concept projection from the right without a second set of numerals.
        width=ease(move,.56,.98)
        edge=np.clip((np.arange(WIDTH)-666)/85,0,1)*width
        im=np.uint8(im*(1-edge[None,:,None])+onto*edge[None,:,None])
        return im

    @lru_cache(maxsize=1)
    def exterior(self):
        from open_window import WindowExit
        return WindowExit(ASSETS)

    def beat95(self,t,c):
        prev=self.hold(94)
        body=self.exterior().leave_monitor(prev,t,c.seconds)
        return mix(prev,body,ease(t,.09,1.13))

    def beat96(self,t,c):
        body=self.exterior().leave_window(t,c.seconds)
        return mix(self.hold(95),body,ease(t,.01,.48))
