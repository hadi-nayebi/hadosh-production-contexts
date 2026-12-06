"""Carry the boat demonstration into one journey, then recall the established map."""
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np

import render as old
import prior_scenes as prev
from grounded_exit import GroundedExit
from vector_art import (
    WIDTH, HEIGHT, MID, INK, MINT, GOLD, AQUA, LILAC, MUTED,
    ease, blend, mix, line, dot, arrow, glow, text, sphere, bracket,
    words, identity, layout,
)

FPS=30
ROOT=prev.ROOT
REFERENCE=prev.REFERENCE
PHRASE_TIP=prev.PHRASE_TIP
DEF_TIP=prev.DEF_TIP
CONTAINER_TIP=prev.CONTAINER_TIP
DEFINITION=("a","vessel","made","to","travel","on","water")
CONTAINER=("a","vessel","made","to","store","water")
PHRASE=("the","concept","of","boatness")
SENTENCE=("The","boat","crossed","the","lake")
EXTENSION=("before","dawn","to","bring","the","keeper","home.")
CROSSING="The boat crossed the lake before dawn"
PURPOSE="to bring the keeper home."
LANTERN="A lantern was waiting on the far shore."
ARRIVAL="The keeper saw it and knew where to land."
SENTENCE_TIP=np.array((1124.,280.))
TRIP_TIP=np.array((1154.,313.))
PARA_TIP=np.array((1141.,269.))
BOOK_TIP=np.array((1111.,251.))
ASSETS=Path(__file__).with_name("assets")
RESULTS=prev.result
SOFT=prev.soft_box
BEAM=prev.beam
PULSE=prev.pulse
CLOCK=prev.Clock


def set_arrow(im, name, x, y, size, alpha, rad=21, color=None):
    text(im,name,x,y,size,alpha,INK if color is None else color)
    sphere(im,(x,y+rad+28),name,rad,alpha)


def carry_arrow(im,name,x,y,tip,alpha,color=MINT,rad=25):
    sphere(im,(x,y),name,rad,alpha,vector=tip-ROOT,tint=color)


class Film(prev.Film):
    def view(self,n,t):
        return getattr(self,f"beat{n}")(t,CLOCK(self.plan[str(n)]))

    def beat74(self,t,c):
        return super().beat74(t,c)

    def beat75(self,t,c):
        collapse=ease(t,.06,1.34)
        im=mix(self.hold(74),self.reading_surface(),collapse)
        moving=4*collapse*(1-collapse)
        if moving>.004:
            start=blend(np.array((640.,360.)),ROOT,collapse)
            tip=blend(np.array((981.,151.)),REFERENCE,collapse)
            arrow(im,start,tip,GOLD*.38*moving,3.7)
            glow(im,tip,28,GOLD,.17*moving)
        mark=c.cue("vessel",.8)
        self.dictionary(im,ease(t,.24,1.06),ease(t,mark-.42,mark+.23))
        return im

    def beat76(self,t,c):
        im=self.reading_surface()
        mark=c.cue("boat",.82)
        self.dictionary(im,1.,1.,ease(t,mark-.08,mark+.50))
        glow(im,REFERENCE,34,GOLD,.20*PULSE(t,c.cue("direction",5.2)))
        return self.join(76,t,im,.34)

    def tokens(self,im,split,emphasis=0.):
        before,size=layout(PHRASE,412,693,36,35)
        after,_=layout(("the","concept","of","boat","ness"),412,693,36,35)
        for i,s in enumerate(PHRASE[:3]):
            x=blend(before[i],after[i],split)
            set_arrow(im,s,x,330,36,1.,22)
        set_arrow(im,"boatness",before[-1],330,36,1-ease(split,.16,.67),22,GOLD)
        for i,s in enumerate(("boat","ness"),3):
            x=blend(before[-1],after[i],split)
            alpha=ease(split,.35,1.)
            color=identity(s)[1]
            text(im,s,x,330,size,alpha,color)
            sphere(im,(x,380),s,22,alpha,highlight=emphasis)
        bracket(im,after[3]-33,after[4]+36,420,ease(split,.65,1.),GOLD*.66)
        return after

    def beat77(self,t,c):
        im=prev.teaching_map().copy()
        cue=c.cue("parts",4.0)
        reveal=ease(t,cue-.37,cue+.56)
        self.tokens(im,reveal,.55*PULSE(t,c.cue("pieces",1.32,1)))
        # Keep the revealed dictionary card visible until the actual token example starts.
        if t<cue-.37:
            return mix(self.hold(76),im,ease(t,.25,cue-.20))
        return im

    def beat78(self,t,c):
        im=prev.teaching_map().copy()
        points=self.tokens(im,1.,.65*PULSE(t,c.cue("ending",2.0)))
        cue=c.cue("share",4.15)-.55
        for j in (3,4):
            x=points[j]
            BEAM(im,(x,416),cue+.17*(j-3),cue+1.15,t,identity(("boat","ness")[j-3])[1],
                 (418,498),48+17*(j-3))
        made=ease(t,cue+.73,cue+1.55)
        text(im,"boatness",418,502,36,made,GOLD)
        carry_arrow(im,"boatness",418,555,PHRASE_TIP,made)
        tail=c.cue("boatness",6.58)-.38
        BEAM(im,(449,554),tail-.28,tail+.76,t,GOLD,ROOT,-46)
        RESULTS(im,PHRASE_TIP,MINT,ease(t,tail+.12,tail+.85),.84)
        return self.join(78,t,im,.38)

    def definition_card(self,im,new=0.,presence=1.):
        SOFT(im,61,321,705,244,.70*presence,(42,58,55))
        old,_=layout(DEFINITION,414,660,31,23)
        after,_=layout(CONTAINER,414,660,31,23)
        keep={0:0,1:1,2:2,3:3,6:5}
        for j,name in enumerate(DEFINITION):
            if j in keep:
                x=blend(old[j],after[keep[j]],new)
                set_arrow(im,name,x,394,31,presence,20)
                if name in ("vessel","water"):
                    glow(im,(x,443),30,identity(name)[1],.29*np.sin(np.pi*new)*presence)
            else:
                set_arrow(im,name,old[j],394,31,presence*(1-ease(new,.0,.57)),20)
        set_arrow(im,"store",after[4],394,31,presence*ease(new,.45,1.),20,GOLD)
        return blend(old[1],after[1],new),blend(old[-1],after[-1],new)

    def beat79(self,t,c):
        im=prev.teaching_map().copy()
        text(im,"the concept of boatness",414,224,35,1.)
        carry_arrow(im,"boatness",414,273,PHRASE_TIP,1.,rad=20)
        RESULTS(im,PHRASE_TIP,MINT,opacity=.96)
        mark=c.cue("definition",.9)
        self.definition_card(im,presence=ease(t,mark-.39,mark+.48))
        land=c.cue("lands",5.75)-.47
        eta=ease(t,land,land+.97)
        old,_=layout(DEFINITION,414,660,31,23)
        for i,x in enumerate(old):
            BEAM(im,(x,470),land-.82+.11*i,land+.21+.065*i,t,identity(DEFINITION[i])[1],
                 ROOT,54+8*i)
        RESULTS(im,DEF_TIP,AQUA,eta,1,4.0)
        line(im,PHRASE_TIP,DEF_TIP,INK*.74*eta,1)
        carry_arrow(im,"definition",414,519,DEF_TIP,eta,AQUA,23)
        return self.join(79,t,im,.53)

    def beat80(self,t,c):
        im=prev.teaching_map().copy()
        text(im,"the concept of boatness",414,224,35,.8)
        carry_arrow(im,"boatness",414,273,PHRASE_TIP,.72,rad=20)
        RESULTS(im,PHRASE_TIP,MINT,opacity=.75)
        RESULTS(im,DEF_TIP,AQUA,opacity=.60)
        store=c.cue("store",3.50)
        move=ease(t,store-.52,store+.70)
        vx,wx=self.definition_card(im,move)
        for x,name in ((vx,"vessel"),(wx,"water")):
            nth=2 if name=="vessel" else 1
            glow(im,(x,444),33,identity(name)[1],.30*PULSE(t,c.cue(name,5.0,nth)))
        at=c.cue("container",6.86)
        rise=ease(t,at-.55,at+.39)
        RESULTS(im,CONTAINER_TIP,LILAC,rise,1.,5.0)
        text(im,"container",1116,544,32,rise,LILAC)
        carry_arrow(im,"container",414,519,CONTAINER_TIP,rise,LILAC,23)
        return self.join(80,t,im,.37)

    def beat81(self,t,c):
        im=self.hold(80).copy()
        name=c.cue("calculator",2.1)-.14
        show=ease(t,name,name+.53)
        # Use a quiet header band above both eyes of the comparison.
        text(im,"Text calculator",418,120,48,show,GOLD)
        enter=c.cue("goes",4.2)
        output=c.cue("comes",5.36)
        BEAM(im,(414,528),enter-.30,output+.28,t,LILAC,ROOT,104)
        glow(im,CONTAINER_TIP,44,LILAC,.29*PULSE(t,output+.35,.62))
        return im

    def journey_map(self,last=None,opacity=.58):
        im=prev.teaching_map().copy()
        if last is not None:
            RESULTS(im,last,MINT,opacity=opacity,thick=3.4)
        return im

    def page(self,im,alpha=1.,lift=1.):
        y=round(blend(321.,204.,lift))
        SOFT(im,64,y,685,569-y,.62*alpha,(33,52,49))

    def crossing(self,im,enter,more=0.,finish=0.,alpha=1.,action=None):
        # The same five words keep their positions. The new clause joins below them.
        pts,size=layout(SENTENCE,405,612,39,34)
        for i,(x,word) in enumerate(zip(pts,SENTENCE)):
            show=enter if i<2 or action is None else action
            set_arrow(im,word,x,326,size,show*alpha,23)
        extra=words(im,EXTENSION,405,417,width=637,size=29,rad=19,
                    alpha=more*alpha,spread=17)
        bracket(im,116,694,487,finish*alpha,MUTED*.85)
        return pts,extra

    def beat82(self,t,c):
        im=self.journey_map(DEF_TIP,.38)
        start=c.cue("boat",.68)-.42
        self.page(im,lift=ease(t,start-.28,start+.81))
        a=ease(t,start,start+.75)
        move=c.cue("done",3.0)-.27
        step=c.cue("crossed",1.75)-.12
        action=ease(t,step,step+.69)
        p,_=self.crossing(im,a,action=action)
        glow(im,(p[1],377),34,identity("boat")[1],.16*PULSE(t,step,.42))
        for i,x in enumerate(p):
            BEAM(im,(x,393),move+.1*i,move+1.04+.08*i,t,identity(SENTENCE[i])[1],ROOT,54+5*i)
        out=ease(t,c.cue("crossing",5.66)-.44,c.cue("crossing",5.66)+.72)
        RESULTS(im,SENTENCE_TIP,AQUA,out,1)
        carry_arrow(im,"lake crossing",405,523,SENTENCE_TIP,out,AQUA,25)
        return self.join(82,t,im,.63)

    def beat83(self,t,c):
        im=self.journey_map(SENTENCE_TIP)
        self.page(im)
        clause=c.cue("before",1.8)-.14
        add=ease(t,clause,clause+.91)
        _,extra=self.crossing(im,1.,add,add)
        why=c.cue("purpose",5.7)-.70
        for i,x in enumerate(extra):
            BEAM(im,(x,475),why+.095*i,why+1.14+.06*i,t,identity(EXTENSION[i])[1],ROOT,64+3*i)
        out=ease(t,why+.73,why+1.67)
        carry_arrow(im,"lake crossing",405,523,SENTENCE_TIP,1-out,AQUA,25)
        carry_arrow(im,"keeper",405,523,TRIP_TIP,out,MINT,25)
        RESULTS(im,TRIP_TIP,MINT,out,.92)
        return self.join(83,t,im,.36)

    def paragraph(self,im,t,c):
        first=ease(t,c.cue("lantern",.75)-.37,c.cue("lantern",.75)+.42)
        last=ease(t,c.cue("keeper",3.1)-.20,c.cue("keeper",3.1)+.56)
        regroup=ease(t,.27,1.14)
        self.page(im)
        SOFT(im,80,339,648,109,.49,(52,76,69))
        text(im,LANTERN,115,255,28,first,left=True)
        carry_arrow(im,"lantern",699,285,DEF_TIP,first,GOLD,17)
        text(im,CROSSING,115,363,29,regroup,left=True)
        text(im,PURPOSE,115,402,29,regroup,left=True)
        carry_arrow(im,"keeper",699,390,TRIP_TIP,regroup,MINT,19)
        text(im,ARRIVAL,115,493,26,last,left=True)
        carry_arrow(im,"arrival",699,523,CONTAINER_TIP,last,LILAC,17)
        return first,last,regroup

    def beat84(self,t,c):
        im=self.journey_map(TRIP_TIP)
        self.paragraph(im,t,c)
        group=c.cue("together",6.3)-.18
        for i,(y,color) in enumerate(((285,GOLD),(390,MINT),(523,LILAC))):
            BEAM(im,(689,y),group+.17*i,group+1.12+.12*i,t,color,ROOT,58+16*i)
        result=ease(t,group+.79,group+1.79)
        bracket(im,89,696,582,result,MUTED*.85)
        carry_arrow(im,"lantern journey",401,615,PARA_TIP,result,AQUA,27)
        RESULTS(im,PARA_TIP,AQUA,result,1.)
        return self.join(84,t,im,1.02)

    def article(self,im,t,c):
        first=ease(t,.31,.87)
        coast=c.cue("sea",4.5)-.39
        river=c.cue("river",6.4)-.40
        next_one=ease(t,coast,coast+.55)
        last=ease(t,river,river+.53)
        SOFT(im,64,201,685,366,.60,(33,52,49))
        # Reuse the real sentences in the first chapter, then add one line per new journey.
        SOFT(im,80,218,645,208,.67*first,(51,78,69))
        text(im,"Across the lake",113,251,28,first,GOLD,left=True)
        for i,s in enumerate((LANTERN,CROSSING,PURPOSE,ARRIVAL)):
            text(im,s,113,288+i*30,27,first,INK,left=True)
        carry_arrow(im,"lantern journey",700,336,PARA_TIP,first,AQUA,23)
        text(im,"Home along the coast",113,471,29,next_one,INK,left=True)
        carry_arrow(im,"coastal journey",673,471,TRIP_TIP,next_one,MINT,22)
        line(im,(97,497),(712,497),MUTED*.29*next_one)
        text(im,"Home up the river",113,537,29,last,INK,left=True)
        carry_arrow(im,"river journey",673,537,BOOK_TIP,last,LILAC,22)
        return river

    def beat85(self,t,c):
        im=self.journey_map(PARA_TIP)
        stage=self.article(im,t,c)
        connection=ease(t,stage+.28,stage+1.07)
        bracket(im,94,697,568,connection,MUTED)
        return self.join(85,t,im,1.04)

    def beat86(self,t,c):
        im=self.hold(85).copy()
        title=c.cue("about",3.64)
        name=ease(t,title-.41,title+.58)
        text(im,"Finding our way home",405,138,46,name,GOLD)
        for i,(y,color) in enumerate(((336,AQUA),(471,MINT),(537,LILAC))):
            BEAM(im,(701,y),title-.73+.14*i,title+.61+.13*i,t,color,ROOT,54+11*i)
        out=ease(t,title+.30,title+1.26)
        RESULTS(im,BOOK_TIP,LILAC,out,1.,4.7)
        carry_arrow(im,"finding home",400,619,BOOK_TIP,out,LILAC,27)
        glow(im,PARA_TIP,34,AQUA,.21*PULSE(t,c.cue("crossing",5.5)))
        return im

    @lru_cache(maxsize=1)
    def established(self):
        im=cv.imread(str(ASSETS/"established-concept-map.png"))
        if im is None:
            raise FileNotFoundError("established concept map")
        return im

    @staticmethod
    def house_rays(im,weight_boat=1.,weight_house=1.,extent=1.,extent_boat=1.,extent_house=1.):
        for y,title,items,col,weight,amount in (
            (188,"House neighborhood",("floor area","age","material"),MINT,weight_house,extent_house),
            (465,"Boat neighborhood",("speed","age","size"),AQUA,weight_boat,extent_boat),
        ):
            alpha=extent*(.56+.44*weight)
            SOFT(im,897,y-32,297,205,.86*alpha,(42,61,57))
            text(im,title,1045,y+5,29,alpha,INK)
            start=np.array((1031.,y+110))
            endpoints=np.array(((963.,y+127),(1093.,y+124),(1031.,y+43)))
            shifts=((-12,27),(39,18),(61,3))
            for i,(end,item,where) in enumerate(zip(endpoints,items,shifts)):
                focus=amount if i==0 else 0.
                shown=extent*(.45+.46*weight+.09*focus)
                ink=(LILAC if i==1 else col)*shown
                arrow(im,start,blend(start,end,.61+.39*extent),ink,2.8+focus*.83)
                text(im,item,*(end+where),23,shown,INK)
                if i==0:
                    glow(im,end,29,col,.25*focus*extent)
            dot(im,start,4,col*alpha)

    def map_environment(self,reframe=1.,number=0.,focus_boat=0.,focus_house=0.,shared=0.,together=0.):
        source=self.established()
        scale=1-.40*reframe
        pan=blend((0.,0.),(25.,225.),reframe)
        h=np.float32(((scale,0,pan[0]),(0,scale,pan[1])))
        occupied=cv.warpAffine(np.ones(source.shape[:2],np.float32),h,(WIDTH,HEIGHT))
        if reframe>.002:
            occupied=cv.GaussianBlur(occupied,(0,0),3.+8.*reframe)
        room=cv.warpAffine(source,h,(WIDTH,HEIGHT),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        room=cv.blendLinear(old.void,room,1-occupied,occupied)
        if reframe>.01:
            a=ease(reframe,.40,.97)
            ep_b=scale*np.array((953.,337.))+pan
            ep_h=scale*np.array((801.,173.))+pan
            for ep,climb,turn,target,col,strong in (
                (ep_h,(682.,333.),(837.,266.),(901.,251.),MINT,focus_house),
                (ep_b,(746.,424.),(851.,482.),(900.,520.),AQUA,focus_boat),
            ):
                points=[ep,*[blend(ep,q,a) for q in (climb,turn,target)]]
                tint=col*a*(.31+.55*strong)
                for i,(left,right) in enumerate(zip(points,points[1:])):
                    if i==2:
                        arrow(room,left,right,tint,2.15)
                    else:
                        line(room,left,right,tint,2)
                glow(room,ep,34,col,.21*strong*a)
            self.house_rays(room,.66+.34*focus_boat,.64+.36*focus_house,a,focus_boat,focus_house)
            if together>.004:
                node=np.array((816.,409.))
                for v,col in [((901.,308.),MINT),((900.,523.),AQUA)]:
                    q=np.asarray(v,float)
                    line(room,node,q,col*.73*a*together,3)
                dot(room,node,5.,GOLD*a*together)
                SOFT(room,748,365,143,32,a*together*.94,(26,44,43))
                text(room,"houseboat",819,388,25,a*together,GOLD)
            if shared>.003:
                marks=[(1093,312),(1211,312),(1211,589),(1093,589)]
                for start,end in zip(marks,marks[1:]):
                    u=np.asarray(start,float);v=np.asarray(end,float)
                    d=np.linalg.norm(v-u);unit=(v-u)/d
                    for p in np.arange(0,d,13):
                        line(room,u+unit*p,u+unit*min(d,p+5),LILAC*.65*shared,1)
        if number>.004:
            text(room,"12,288",424,113,89,number,GOLD,style="Bold")
            text(room,"dimensions",426,173,39,number,INK)
            text(room,"Largest GPT-3",427,210,26,number,MUTED)
        return room

    def beat87(self,t,c):
        im=self.established().copy()
        for tag,xy,color in (("houseboat",(951,336),AQUA),("live",(801,174),MINT)):
            flash=PULSE(t,c.cue(tag if tag!="live" else "home",3.4),.73)
            glow(im,xy,47,color,.35*flash)
        return self.join(87,t,im,.88)

    def beat88(self,t,c):
        begin=c.cue("boat",.88)
        house=c.cue("house",4.2)
        k=ease(t,begin-.48,begin+1.34)
        boat=ease(t,begin-.08,begin+.45)*(1-ease(t,house-.40,house+.46))
        home=ease(t,house-.20,house+.60)
        return self.map_environment(k,focus_boat=boat,focus_house=home)

    def beat89(self,t,c):
        different=c.cue("neighborhoods",6.05,1)
        return self.map_environment(1.,focus_house=1.-ease(t,.10,1.),
                                    shared=ease(t,c.cue("three",1.1),c.cue("three",1.1)+.87)*.80,
                                    together=ease(t,different-1.96,different-.24))

    def beat90(self,t,c):
        intro=c.cue("twelve",2.35)
        number=ease(t,intro-.27,intro+.82)
        return self.map_environment(1.,number=number,together=1.,shared=.80)

    def beat91(self,t,c):
        return self.map_environment(1.,number=1.,together=1.,shared=.80)

    @lru_cache(maxsize=1)
    def exit_set(self):
        return GroundedExit()

    def beat92(self,t,c):
        return self.exit_set().reverse(self.hold(91),t,c.seconds)

    def beat93(self,t,c):
        return self.exit_set().outside(t,c.seconds)
