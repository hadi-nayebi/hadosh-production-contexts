"""Revised text-calculator scenes. All narration lives in the timeline."""
from functools import lru_cache
import json
from pathlib import Path

import cv2 as cv
import numpy as np

import render as old
from concept_map import COLORS, LAYOUT
from language_space import MAP, TARGET, language_scene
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
PARAGRAPH_CARDS=("A deserted dock","Across the lake","Someone waiting")
CHAPTER_CARDS=("Reaching the island","Along the coast","Down the river")
JOURNEY_TITLE="Journeys by boat"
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


@lru_cache(maxsize=2)
def teaching_map(label=True):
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
    if label:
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
        return self.view(n,self.plan[str(n)]["seconds"]-1/FPS) if n>=74 else self.base

    def join(self,n,t,body,out=.70):
        return mix(self.hold(n-1),body,ease(t,.02,out))

    def language_map(self):
        return language_scene(old.void.copy(),73,1.,LAYOUT,COLORS,PREVIOUS_API)

    def beat74(self,t,c):
        im=self.language_map()
        spanish=c.cue("barco",1.25)
        recall=ease(t,spanish-.39,spanish+.38)
        release=1-ease(t,c.seconds-1.4,c.seconds-.27)
        for name,label,offset in (("English","boat",(80,-10)),("Spanish","barco",(49,50))):
            tip=np.asarray(MAP[name][0])+.13*TARGET["boatness"]
            strength=recall*release
            glow(im,tip,34,GOLD,.28*strength)
            dot(im,tip,3.4,GOLD*strength)
            shift=np.asarray(offset,dtype=float)
            line(im,tip,tip+shift*.58,GOLD*.49*strength)
            text(im,label,*(tip+shift),22,strength,GOLD)
        return self.join(74,t,im,.53)

    def dictionary(self,im,amount=1.,definition=1.,headword=0.,y=166):
        soft_box(im,76,y,670,308,.78*amount,(35,47,45))
        text(im,"Dictionary",126,y+46,25,amount,MUTED,left=True)
        line(im,(101,y+65),(716,y+65),MUTED*.65*amount)
        text(im,"boat",133,y+124,42,headword*amount,GOLD,left=True)
        soft_box(im,121,y+83,156,62,(1-headword)*amount,(58,72,70))
        if headword<.90:
            line(im,(144,y+114),(252,y+114),(INK*(1-headword)*.45)*amount,2)
        a=amount*definition
        words(im,DEFINITION,404,y+211,width=604,size=26,rad=18,alpha=a,spread=19)
        return im

    def reading_surface(self):
        return teaching_map(False).copy()

    def beat75(self,t,c):
        focus=c.cue("english",4.0)-.55
        z=ease(t,focus,focus+1.32)
        origin=np.asarray(MAP["English"][0],float)
        target=origin+.13*TARGET["boatness"]
        world=self.language_map()
        if .008<z<.992:
            start=blend(origin,ROOT,z)
            end=blend(target,REFERENCE,z)
            world=mix(world,old.void,ease(z,.10,.74))
            arrow(world,start,end,GOLD*(.70+.25*z),3.+z)
            dot(world,start,3.5,MINT*(.45+.40*z))
        im=mix(world,self.reading_surface(),ease(z,.65,1.))
        covered=c.cue("dictionary",5.4)-.33
        self.dictionary(im,ease(t,covered,covered+.86),0.)
        return self.join(75,t,im,.55)

    def beat76(self,t,c):
        im=self.reading_surface()
        self.dictionary(im,1.,ease(t,.55,1.16))
        return self.join(76,t,im,.47)

    def beat77(self,t,c):
        im=self.reading_surface()
        self.dictionary(im,1.,1.,ease(t,c.cue("boat",.5),c.cue("boat",.5)+.65))
        return self.join(77,t,im,.38)

    def beat78(self,t,c):
        im=self.reading_surface()
        starts=c.cue("words",3.4)-.10
        card=1-ease(t,starts-.52,starts+.37)
        self.dictionary(im,card,1.,1.)
        reveal=ease(t,starts,starts+.64)
        for x,name in zip(layout(PHRASE,412,670,39)[0],PHRASE):
            text(im,name,x,349,39,reveal)
        sphere(im,(412,438),"boatness",29,reveal,vector=REFERENCE-ROOT,tint=GOLD)
        text(im,"boatness",1098,174,34,reveal,GOLD)
        glow(im,REFERENCE,44,GOLD,.26*pulse(t,c.cue("common",2.6),.55))
        return self.join(78,t,im,.33)

    def beat79(self,t,c):
        im=teaching_map().copy()
        part=c.cue("sphere",1.9)-.12
        introduce=ease(t,part,part+.54)
        sphere(im,(412,438),"boatness",29,1-introduce,vector=REFERENCE-ROOT,tint=GOLD)
        for i,(x,name) in enumerate(zip(layout(PHRASE,412,670,39)[0],PHRASE)):
            show=ease(t,part+.18*i,part+.66+.18*i)
            text(im,name,x,349,39,1.)
            sphere(im,(x,406),name,28,show,highlight=pulse(t,part+.21*i))
            line(im,(x-14,436),(x+14,436),MUTED*.57*ease(t,c.cue("tokens",4.9)-.23,c.cue("tokens",4.9)+.42))
        return self.join(79,t,im,.34)

    def beat80(self,t,c):
        im=teaching_map().copy()
        cut=c.cue("boat",3.55)-.23
        separate=ease(t,cut,cut+.78)
        suffix=ease(t,c.cue("ending",3.4)-.19,c.cue("ending",3.4)+.46)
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
        relation=c.cue("together",4.3)-1.06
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
        cue=c.cue("phrase",2.9)-.36
        merge=ease(t,.31,cue+.38)
        xs,size=layout(PHRASE,405,700,37,42)
        for i,(x,name) in enumerate(zip(xs,PHRASE)):
            if name=="boatness":
                move=blend((415.,472.),(x,313.),merge)
                glyph=blend((415.,535.),(x,370.),merge)
                text(im,name,*move,41-4*merge,1.,GOLD)
                sphere(im,glyph,name,34-8*merge,1.,vector=PHRASE_TIP-ROOT,tint=MINT)
            else:
                show=ease(t,.49+i*.19,1.04+i*.22)
                text(im,name,x,313,size,show)
                sphere(im,(x,370),name,27,show)
        strike=c.cue("reference",3.67)-.28
        for i,x in enumerate(xs):
            color=MINT if i==3 else identity(PHRASE[i])[1]
            beam(im,(x,398),strike+i*.19,strike+1.35+i*.09,t,color,bow=53+11*i)
        rise=ease(t,strike+1.43,strike+2.23)
        result(im,PHRASE_TIP,MINT,rise,1,5.2)
        text(im,"the concept of boatness",405,492,34,rise,INK)
        sphere(im,(405,548),"boatness",27,rise,vector=PHRASE_TIP-ROOT,tint=MINT)
        bracket(im,xs[0]-26,xs[-1]+40,419,ease(t,1.4,2.17),MUTED*.79)
        return self.join(82,t,im,.52)

    def card_face(self,im,alpha=1.):
        soft_box(im,61,334,690,235,.44*alpha,(36,54,52))

    def beat83(self,t,c):
        im=teaching_map().copy()
        result(im,PHRASE_TIP,MINT,1,.64,4.4)
        text(im,"the concept of boatness",400,224,32,1.)
        sphere(im,(400,270),"boatness",21,vector=PHRASE_TIP-ROOT,tint=MINT)
        cue=c.cue("words",1.24)
        reveal=ease(t,cue-.36,cue+.53)
        self.card_face(im,reveal)
        p=words(im,DEFINITION,400,397,width=685,size=30,rad=19,alpha=reveal,spread=24)
        turn=c.cue("contribute",5.44)-.66
        for i,x in enumerate(p):
            b0=turn+.12*i
            beam(im,(x,452),b0,turn+1.56+.04*i,t,identity(DEFINITION[i])[1],bow=74+i*8)
        port(im,AQUA,pulse(t,turn+1.59,.38)*.98)
        return self.join(83,t,im,.47)

    def beat84(self,t,c):
        im=teaching_map().copy()
        text(im,"the concept of boatness",400,224,32,1.)
        sphere(im,(400,270),"boatness",21,vector=PHRASE_TIP-ROOT,tint=MINT)
        self.card_face(im)
        words(im,DEFINITION,400,397,width=685,size=30,rad=19,alpha=1.,spread=24)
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

    def counterexample(self,im,change=0.):
        previous,old_size=layout(DEFINITION,400,685,30,24)
        current,new_size=layout(COUNTER,400,685,33,34)
        shared={0:0,1:1,6:4}
        for i,name in enumerate(DEFINITION):
            if i in shared:
                at=current[shared[i]]
                slide=blend(previous[i],at,change)
                text(im,name,slide,397,blend(old_size,new_size,change))
                sphere(im,(slide,445),name,19+3*change,highlight=.74*np.sin(np.pi*change) if i in (1,6) else 0.)
            else:
                away=1-ease(change,.04,.55)
                text(im,name,previous[i],397,old_size,away)
                sphere(im,(previous[i],445),name,19,away)
        for i in (2,3):
            show=ease(change,.43,1.)
            text(im,COUNTER[i],current[i],397,new_size,show)
            sphere(im,(current[i],445),COUNTER[i],22,show)
        return current

    def beat85(self,t,c):
        im=teaching_map().copy()
        result(im,PHRASE_TIP,MINT,opacity=.68)
        result(im,DEF_TIP,AQUA,opacity=.45)
        self.card_face(im)
        change=ease(t,c.cue("storing",2.35)-.58,c.cue("storing",2.35)+.71)
        p=self.counterexample(im,change)
        text(im,"the concept of boatness",400,224,32,1.-.46*change)
        sphere(im,(400,270),"boatness",21,1.-.46*change,vector=PHRASE_TIP-ROOT,tint=MINT)
        who=c.cue("turns",5.3)-.70
        for i,x in enumerate(p):
            beam(im,(x,475),who+.10*i,who+1.36+.06*i,t,identity(COUNTER[i])[1],bow=34+14*i)
        amount=ease(t,who+1.15,who+2.02)
        result(im,CONTAINER_TIP,LILAC,amount)
        text(im,"container",1115,547,30,amount,LILAC)
        return self.join(85,t,im,.38)

    def beat86(self,t,c):
        im=teaching_map().copy()
        intro=c.cue("calculator",3.65)-.08
        named=ease(t,intro,intro+.60)
        text(im,"Text calculator",411,174,45,named,GOLD)
        result(im,PHRASE_TIP,MINT,opacity=.70)
        result(im,DEF_TIP,AQUA,opacity=.66)
        result(im,CONTAINER_TIP,LILAC,opacity=.90)
        text(im,"container",1115,547,30,.83,LILAC)
        self.card_face(im)
        p=self.counterexample(im,1.)
        result_word=c.cue("direction",5.7)
        strike=c.cue("words",4.9)-.14
        for i,x in enumerate(p):
            beam(im,(x,475),strike+i*.13,strike+1.08+i*.06,t,identity(COUNTER[i])[1],bow=43+7*i)
        glow(im,CONTAINER_TIP,38,LILAC,.30*pulse(t,result_word+.74,.67))
        return self.join(86,t,im,.39)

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
        bracket(im,132,657,557,rise,MUTED)
        sphere(im,(400,598),"crossing",25,rise,vector=SENTENCE_TIP-ROOT,tint=MINT)
        accept=ease(t,c.cue("dictionary",1.65)-.22,c.cue("small",2.6)+.65)
        return mix(self.hold(86),im,accept)

    def beat88(self,t,c):
        im=teaching_map().copy()
        result(im,SENTENCE_TIP,MINT,opacity=.55,thick=3.)
        parts=[("departure",246,GOLD),("crossing",351,MINT),("arrival",456,LILAC)]
        find=[c.cue("dock",2.45),c.cue("crossing",3.25),c.cue("shore",5.4)]
        finish=c.cue("whole",c.seconds-2.1)-.40
        for i,(name,y,color) in enumerate(parts):
            cue=find[i]-.46
            reveal=ease(t,cue,cue+.75) if i!=1 else ease(t,.35,.88)
            if i==1:
                soft_box(im,91,y-23,630,84,.33*reveal)
            text(im,PARAGRAPH[i],113,y,25,reveal,INK,left=True)
            sphere(im,(400,y+43),name,16,reveal,highlight=pulse(t,find[i]),
                   vector=SENTENCE_TIP-ROOT if i==1 else None,tint=color)
            beam(im,(420,y+43),find[i],find[i]+1.27,t,color,bow=48+10*i)
            if i<2:
                line(im,(108,y+76),(700,y+76),MUTED*.28*reveal)
        amount=ease(t,finish,finish+.88)
        result(im,PARAGRAPH_TIP,MINT,amount)
        bracket(im,108,704,541,amount,MUTED*.82)
        sphere(im,(400,583),"lake trip",26,amount,vector=PARAGRAPH_TIP-ROOT,tint=MINT)
        return self.join(88,t,im,.86)

    def card_illustration(self,im,name,center,alpha):
        x,y=center
        water=AQUA*.58*alpha
        terrain=MINT*.69*alpha
        detail=GOLD*.87*alpha
        if name in ("A deserted dock","Someone waiting"):
            for a,b in (((-40,0),(22,0)),((-31,8),(23,8)),((20,-3),(20,16)),((2,1),(2,14))):
                line(im,(x+a[0],y+a[1]),(x+b[0],y+b[1]),terrain,2)
            line(im,(x-39,y+15),(x+40,y+15),water)
            if name=="Someone waiting":
                dot(im,(x+12,y-13),3.,detail)
                line(im,(x+12,y-10),(x+12,y+1),detail,2)
            return
        if name=="Across the lake":
            for i in (-13,7):
                line(im,(x-44,y+i),(x+44,y+i),water)
            line(im,(x-13,y),(x+13,y),detail,2)
            line(im,(x+13,y),(x+21,y-6),detail,2)
            return
        if name=="Reaching the island":
            cv.ellipse(im,(x+10,y), (25,13),0,0,360,rgb(terrain),1,cv.LINE_AA)
            arrow(im,(x-45,y+8),(x-5,y+1),detail,2.)
            return
        if name=="Along the coast":
            path=[(-43,9),(-19,6),(-1,-1),(18,-10),(43,-12)]
        else:
            path=[(-42,-10),(-15,-4),(-3,6),(17,10),(42,4)]
        for q,r in zip(path,path[1:]):
            line(im,(x+q[0],y+q[1]),(x+r[0],y+r[1]),terrain,2)
            line(im,(x+q[0],y+q[1]+7),(x+r[0],y+r[1]+7),water)
        arrow(im,(x-10,y+14),(x+17,y+14),detail,2.)

    def panels(self,im,names,t,c,title,focus):
        centers=(186,416,646)
        chapter=focus=="across"
        focus_index=1 if chapter else 0
        cues=(c.cue("abandoned",2.2)-.48,.20,c.cue("waiting",3.7)-.12) if chapter else (
              .20,c.cue("coast",3.5)-.36,c.cue("river",5.1)-.33)
        for i,(x,name) in enumerate(zip(centers,names)):
            trajectory=ease(t,cues[i],cues[i]+.81)
            y=round(316-30*(1-trajectory))
            for j in range(3,0,-1):
                soft_box(im,x-96+j*3,y-j*3,192,119,.28*trajectory,
                         (57+4*i,76+3*i,75+2*i))
            soft_box(im,x-96,y,192,119,.84*trajectory,(46+4*i,70+3*i,71+2*i))
            if name=="Reaching the island":
                text(im,"Reaching",x,y+23,22,trajectory,INK)
                text(im,"the island",x,y+47,22,trajectory,INK)
            else:
                text(im,name,x,y+29,22,trajectory,INK)
            self.card_illustration(im,name,(x,y+76),trajectory)
            if i==focus_index:
                edge=(x-95,y-1,x+95,y+118)
                frame_outline(im,[(edge[0],edge[1]),(edge[2],edge[1]),(edge[2],edge[3]),(edge[0],edge[3])],MINT,.65*trajectory)
            sphere(im,(x,y+150),name,23,trajectory,
                   highlight=.62*pulse(t,c.cue(focus,2.2)) if i==focus_index else 0.,
                   vector=PARAGRAPH_TIP-ROOT if i==focus_index and chapter else
                   CHAPTER_TIP-ROOT if i==focus_index else None,
                   tint=MINT if i==focus_index else None)
        if title:
            reveal=c.cue("chapter",5.75)-.25
            text(im,title,418,246,37,ease(t,reveal,reveal+.64),GOLD)
        return centers

    def beat89(self,t,c):
        im=teaching_map().copy()
        result(im,PARAGRAPH_TIP,MINT,opacity=.43,thick=3.)
        positions=self.panels(im,PARAGRAPH_CARDS,t,c,"Reaching the island","across")
        accent=c.cue("ending",5.45)-.60
        for i,x in enumerate(positions):
            beam(im,(x,494),accent+i*.25,accent+1.43+i*.09,t,identity(PARAGRAPH_CARDS[i])[1],bow=45+i*17)
        rise=ease(t,accent+1.64,accent+2.44)
        result(im,CHAPTER_TIP,AQUA,rise)
        bracket(im,111,724,535,rise,MUTED*.83)
        sphere(im,(418,576),"chapter",28,rise,vector=CHAPTER_TIP-ROOT,tint=AQUA)
        return self.join(89,t,im,1.18)

    def beat90(self,t,c):
        im=teaching_map().copy()
        result(im,CHAPTER_TIP,AQUA,opacity=.42,thick=3.)
        positions=self.panels(im,CHAPTER_CARDS,t,c,None,"crossing")
        accent=c.cue("book",5.27)-.77
        for i,x in enumerate(positions):
            beam(im,(x,494),accent+i*.19,accent+1.32+i*.08,t,identity(CHAPTER_CARDS[i])[1],bow=42+i*17)
        rise=ease(t,accent+1.52,accent+2.44)
        result(im,BOOK_TIP,LILAC,rise,1.,4.8)
        bracket(im,111,724,535,rise,MUTED*.83)
        sphere(im,(418,576),"book",28,rise,vector=BOOK_TIP-ROOT,tint=LILAC)
        text(im,"One book",418,246,37,rise,GOLD)
        return self.join(90,t,im,1.08)

    def beat91(self,t,c):
        im=self.hold(90).copy()
        subject=c.cue("journeys",2.6)-.10
        aim=c.cue("boatness",4.4)-.23
        title=ease(t,subject,subject+.65)
        fresh=im.copy()
        fresh[201:258,188:650]=old.void[201:258,188:650]
        text(fresh,JOURNEY_TITLE,418,246,37,1.,GOLD)
        im[201:258,188:650]=mix(im[201:258,188:650],fresh[201:258,188:650],title)
        port(im,MINT,pulse(t,subject,.48)*.74)
        glow(im,BOOK_TIP,42,LILAC,.32*pulse(t,subject,.78))
        glow(im,REFERENCE,38,GOLD,.31*pulse(t,aim,.91))
        line(im,BOOK_TIP,REFERENCE,MUTED*.50*ease(t,aim,aim+.72),1)
        return im

    def beat92(self,t,c):
        world=old.void.copy()
        # Recall the exact workshop snapshot while distinguishing the axes.
        photo_path=ASSETS/"workshop-three-directions.png"
        source=self.snapshot(photo_path)
        show=ease(t,.58,1.34)
        backdrop=world[162:162+source.shape[0],89:89+source.shape[1]]
        backdrop[:]=mix(backdrop,source,show*.93)
        frame_outline(world,[(87,160),(591,160),(591,468),(87,468)],MUTED,.68*show)
        origin=np.array((786.,423.))
        end=(np.array((1053,493)),np.array((635,493)),np.array((793,201)))
        marks=("size","history","speed")
        cues=tuple(c.cue(x,2.7+i*.4)-.15 for i,x in enumerate(marks))
        if show>.005:
            dot(world,origin,4.1,MINT*show)
        for i,(q,name,col) in enumerate(zip(end,marks,(MINT,LILAC,GOLD))):
            p=ease(t,cues[i],cues[i]+.61)
            if p>.005:
                arrow(world,origin,blend(origin,q,p),col*p,5.)
                text(world,name,q[0],q[1]-24 if i==2 else q[1]+31,27,p,col)
        return self.join(92,t,world,1.24)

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
        move=ease(t,c.cue("learns",2.98)-.50,c.seconds-1.1)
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
