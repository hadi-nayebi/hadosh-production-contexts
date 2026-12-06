"""Five timing-preserving Direction corrections, using the continuity renderer."""
from pathlib import Path
import argparse
import json

import cv2 as cv
import numpy as np

from conceptual_scenes import (CLOCK, DEFINITION, LANTERN, CROSSING, PURPOSE, ARRIVAL,
                               PARA_TIP, PHRASE_TIP, TRIP_TIP, BOOK_TIP, carry_arrow, SOFT)
from prior_scenes import ROOT, DEF_TIP, beam, result, teaching_map
from recut import Film as Continuity
from render_revision import render, section_tail
from vector_art import AQUA, GOLD, LILAC, MINT, MUTED, INK, text, sphere, ease, blend, glow, line, mix, identity, arrow, dot, layout

D = Path(__file__).resolve().parent
CUT_OFFSET = 8029/30
FULL_OFFSET = 9137/30

class Film(Continuity):
    def token_word(self, im, split, emphasize=0.):
        for name,x,end in [('boat',414,333),('ness',414,503)]:
            point=blend(x,end,split)
            color=identity(name)[1]
            text(im,name,point,330,38,split,color)
            sphere(im,(point,380),name,22,split,highlight=emphasize)
        text(im,'boatness',414,330,38,1.-split,GOLD)
        return (333,503)

    def beat77(self,t,c):
        im=teaching_map().copy()
        example=c.cue('boatness',2.75)
        split=c.cue('split',5.0)
        self.token_word(im,ease(t,split-.20,split+.53))
        return mix(self.hold(76),im,ease(t,example-.49,example+.36))

    def beat78(self,t,c):
        im=teaching_map().copy()
        ending=c.cue('ending',1.9)
        points=self.token_word(im,1.,.65*ease(t,ending-.25,ending+.2)*(1-ease(t,ending+.58,ending+1.08)))
        cue=c.cue('share',4.15)-.55
        for j,(x,word) in enumerate(zip(points,('boat','ness'))):
            beam(im,(x,415),cue+.17*j,cue+1.15,t,identity(word)[1],(418,498),48+17*j)
        made=ease(t,cue+.73,cue+1.55)
        text(im,'boatness',418,502,36,made,GOLD)
        carry_arrow(im,'boatness',418,555,PHRASE_TIP,made)
        tail=c.cue('boatness',6.58)-.38
        beam(im,(449,554),tail-.28,tail+.76,t,GOLD,ROOT,-46)
        result(im,PHRASE_TIP,MINT,ease(t,tail+.12,tail+.85),.84)
        return self.join(78,t,im,.38)

    def beat79(self,t,c):
        im=teaching_map().copy()
        text(im,'the concept of boatness',414,224,35,1.)
        carry_arrow(im,'boatness',414,273,PHRASE_TIP,1.,rad=20)
        result(im,PHRASE_TIP,MINT,opacity=.96)
        first=c.cue('definition',.90)
        self.definition_card(im,presence=ease(t,first-.32,first+.47))
        start=c.cue('describes',1.55)
        eta=ease(t,start-.38,start+.65)
        old,_=layout(DEFINITION,414,660,31,23)
        for i,x in enumerate(old):
            beam(im,(x,470),start-.52+.09*i,start+.31+.06*i,t,
                 identity(DEFINITION[i])[1],ROOT,54+8*i)
        result(im,DEF_TIP,AQUA,eta,1.,4.)
        carry_arrow(im,'definition',414,519,DEF_TIP,eta,AQUA,23)
        if eta>.005:
            text(im,'boat',1197,225,27,eta,AQUA)
            line(im,(1161,227),DEF_TIP,AQUA*.59*eta)
        return self.join(79,t,im,.53)

    def beat85(self,t,c):
        im=self.journey_map(PARA_TIP)
        chapter=c.cue('chapter',4.8)
        coast=c.cue('coast',6.3)
        river=c.cue('river',7.2)
        sh=ease(t,.31,1.24)
        fold=ease(t,chapter-.38,chapter+.68)
        sh=sh*(1-ease(fold,.01,.49))
        paragraph=ease(fold,.55,1.)
        SOFT(im,64,201,685,368,.63,(33,52,49))
        SOFT(im,80,218,645,round(blend(321,208,fold)),.66,(51,78,69))
        text(im,'Across the lake',113,251,28,ease(t,chapter-.20,chapter+.48),GOLD,left=True)
        rows=[
            ('Before dawn', 'The keeper set out to get home.', c.cue('dawn',1.20)),
            ('The crossing', 'The boat crossed the lake.', c.cue('crosses',2.10)),
            ('The landing', 'A lantern showed the keeper where to land.', c.cue('lantern',3.6)),
        ]
        for j,(label,action,at) in enumerate(rows):
            cue=ease(t,at-.60,at+.43)
            text(im,label,114,268+j*85,24,cue*sh,GOLD,left=True)
            text(im,action,114,300+j*85,26,cue*sh,INK,left=True)
            if j<2 and cue*sh>.025:line(im,(111,325+j*85),(699,325+j*85),MUTED*.30*cue*sh)
        for j,s in enumerate((LANTERN,CROSSING,PURPOSE,ARRIVAL)):
            text(im,s,113,288+j*30,27,paragraph,INK,left=True)
        carry_arrow(im,'lantern journey',700,336,PARA_TIP,paragraph,AQUA,23)
        for label,y,word,col,tip in [('Home along the coast',471,coast,MINT,TRIP_TIP),
                                     ('Home up the river',537,river,LILAC,BOOK_TIP)]:
            appears=ease(t,word-.48,word+.30)
            text(im,label,113,y,29,appears,INK,left=True)
            carry_arrow(im,label,673,y,tip,appears,col,22)
        coast_set=ease(t,coast-.48,coast+.30)
        if coast_set>.02:line(im,(97,497),(712,497),MUTED*.29*coast_set)
        return self.join(85,t,im,.88)

    def house_rays(self,im,weight_boat=1.,weight_house=1.,extent=1.,extent_boat=1.,extent_house=1.):
        switch=getattr(self,'use_location',0.)
        for y,title,features,col,weight,amount in (
            (188,'House neighborhood',('floor area','age','material'),MINT,weight_house,extent_house),
            (465,'Boat neighborhood',('speed','age','size'),AQUA,weight_boat,extent_boat),
        ):
            alpha=extent*(.56+.44*weight)
            SOFT(im,897,y-32,297,205,.86*alpha,(42,61,57))
            text(im,title,1045,y+5,29,alpha,INK)
            start=np.array((1031.,y+110))
            ends=((963.,y+127),(1093.,y+124),(1031.,y+43))
            shifts=((-12,27),(39,18),(61,3))
            for i,(end,label,shift) in enumerate(zip(ends,features,shifts)):
                focus=amount if i==0 else 0.
                shown=extent*(.45+.46*weight+.09*focus)
                ink=(LILAC if i==1 else col)*shown
                arrow(im,start,blend(start,end,.61+.39*extent),ink,2.8+focus*.83)
                x,y2=np.asarray(end)+shift
                if label=='material':
                    text(im,label,x,y2,23,shown*(1-switch),INK)
                    text(im,'location',x,y2,23,shown*switch,INK)
                else:
                    text(im,label,x,y2,23,shown,INK)
                if i==0:
                    glow(im,end,29,col,.25*focus*extent)
            dot(im,start,4,col*alpha)

    def selected_view(self,loc=0.,focus=0.,together=1.,number=0.):
        self.use_location=loc
        try:
            return self.recap(wood=1.,house=focus,together=together,number=number)
        finally:
            self.use_location=0.

    def beat89(self,t,c):
        choose=c.cue('swap',3.75)
        switch=ease(t,choose-.19,choose+.56)
        focus=ease(t,choose-.82,choose+.12)*(1.-ease(t,choose+.65,choose+1.5))
        im=self.selected_view(switch,.57*focus,together=ease(t,.55,1.56))
        return mix(self.hold(188),im,ease(t,0,.69))

    def beat90(self,t,c):
        number=ease(t,c.cue('twelve',2.35)-.27,c.cue('twelve',2.35)+.82)
        return self.selected_view(1.,number=number)

    def beat91(self,t,c):
        return self.selected_view(1.,number=1.)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('prior',type=Path)
    parser.add_argument('--beat',type=int)
    parser.add_argument('--screen',action='store_true')
    args=parser.parse_args()
    plan=json.loads((D/'timeline.json').read_text())
    film=Film(section_tail(args.prior),plan)
    if args.screen:
        cv.imwrite(str(D/'assets'/'closing-map.png'),film.hold(91))
    else:
        render(film,args.beat,plan[str(args.beat)],D/'renders'/f'{args.beat}.mp4')
