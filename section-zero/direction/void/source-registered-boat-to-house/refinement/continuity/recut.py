"""Restore the original chart progression and keep its reference ray through the recut."""
from functools import lru_cache
from pathlib import Path
import argparse
import json

import cv2 as cv
import numpy as np

from conceptual_scenes import Film as Grounded, CLOCK, PULSE, SENTENCE, SENTENCE_TIP, PARA_TIP, BOOK_TIP
from prior_scenes import ROOT, REFERENCE, DEF_TIP, MAP, TARGET, beam, result
from render_revision import render, section_tail
from story import physical
from vector_art import (
    WIDTH, HEIGHT, AQUA, GOLD, LILAC, MINT, MUTED, INK,
    arrow, blend, bracket, dot, ease, glow, layout, line, mix, sphere, text,
)
import render as original

D = Path(__file__).resolve().parent
MAP_ROOT = np.array((640., 360.))
MAP_BOAT = np.array((953., 337.))
MAP_WOOD = np.array((476., 174.))
ENGLISH_ROOT = np.asarray(MAP["English"][0], dtype=float)
ENGLISH_TIP = ENGLISH_ROOT + .13*TARGET["boatness"]
CUT = 8029

def project_layer(frame, old_origin, new_origin, old_tip, new_tip):
    """Map a projected direction and its origin to their tracked endpoints."""
    z = complex(*(new_tip-new_origin))/complex(*(old_tip-old_origin))
    a = np.array(((z.real,-z.imag),(z.imag,z.real)))
    matrix = np.column_stack((a,new_origin-a@old_origin))
    picture = cv.warpAffine(frame, matrix, (WIDTH, HEIGHT),
                            flags=cv.INTER_LINEAR, borderMode=cv.BORDER_CONSTANT)
    shade = cv.warpAffine(original.void,matrix,(WIDTH,HEIGHT),flags=cv.INTER_LINEAR)
    return np.uint8(np.clip(original.void.astype(np.int16)+picture.astype(np.int16)-shade,0,255))

def small_phrase(im,label,x,y,color,alpha):
    text(im,label,x,y,21,alpha,color)
    sphere(im,(x,y+32),label,16,alpha,tint=color)

class Film(Grounded):
    def view(self,n,t):
        return getattr(self,f"beat{n}")(t,CLOCK(self.plan[str(n)]))

    def reading_camera(self, source, start):
        origin = blend(ENGLISH_ROOT,ROOT,start)
        tip = blend(ENGLISH_TIP,REFERENCE,start)
        # Fade the outer network before bringing in the enlarged local fan.
        # Keep its selected ray solid during the change of reference frame.
        picture = project_layer(source,ENGLISH_ROOT,origin,ENGLISH_TIP,tip)
        cropped = mix(picture,original.void,ease(start,.19,.79))
        im = mix(cropped,self.reading_surface(),ease(start,.67,1.))
        if .025 < start < .98:
            a=ease(start,.025,.19)*(1-ease(start,.86,.98))
            arrow(im,origin,tip,GOLD*.94,3.2+1.6*start)
            glow(im,tip,22,GOLD,.14*a)
        return im

    def beat74(self,t,c):
        source = super().beat74(t,c)
        cue=c.cue("covered",3.65)
        move=ease(t,cue+.37,c.seconds-.15)
        im=self.reading_camera(source,move) if move>.001 else source
        self.dictionary(im,ease(move,.79,1.),0.)
        return im

    def beat75(self,t,c):
        im=self.reading_surface()
        noun=c.cue("vessel",.8)
        self.dictionary(im,1.,ease(t,noun-.36,noun+.64))
        return self.join(75,t,im,.40)

    def beat82(self,t,c):
        im=self.journey_map(DEF_TIP,.38)
        cue=c.cue("boat",.67)
        crossed=c.cue("crossed",1.37)
        action=ease(t,crossed-.22,crossed+.50)
        self.page(im,lift=ease(t,cue-.26,cue+.62))
        subject=ease(t,cue-.43,cue+.41)
        points,size=layout(SENTENCE,405,612,39,34)
        for i,(x,word) in enumerate(zip(points,SENTENCE)):
            k=subject if i<2 else action
            text(im,word,x,326,size,k)
            sphere(im,(x,377),word,21,k)
        merge_cue=c.cue("direction",4.39)
        group=ease(t,crossed+.30,merge_cue-.29)
        turn=ease(t,merge_cue-.25,merge_cue+.75)
        for low,high,label,color,active in [(0,1,"The boat",GOLD,subject),(2,4,"crossed the lake",AQUA,action)]:
            x=(points[low]+points[high])/2
            bracket(im,points[low]-29,points[high]+28,425,active*(1-turn),color)
            small_phrase(im,label,x,460,color,active*group*(1-turn))
            beam(im,(x,489),merge_cue-.17,merge_cue+.80,t,color,(405,519),28)
        sphere(im,(405,523),"lake crossing",25,turn,vector=SENTENCE_TIP-ROOT,tint=AQUA)
        result(im,SENTENCE_TIP,AQUA,turn)
        return self.join(82,t,im,.64)

    def beat86(self,t,c):
        name=c.cue("book",3.19)
        build=ease(t,name-.62,name+1.25)
        bound=ease(t,name+.28,name+1.74)
        stage=mix(self.hold(85),self.journey_map(PARA_TIP),ease(build,.02,.83))
        for j,(s,p,col) in enumerate((
                ("Across the lake",(202,299),AQUA),
                ("Home along the coast",(235,471),MINT),
                ("Home up the river",(227,537),LILAC))):
            k=ease(t,name-.83+j*.15,name+.46+j*.15)
            text(stage,s,*(blend(p,(380+106*j,285+22*j),k)),23,4*k*(1-k),col)
            beam(stage,p,name-.80+j*.13,name+.53+j*.12,t,col,(551,367),21+j*7)
        if build>.001:
            book=stage.copy()
            physical(book,1.,bound)
            stage=mix(stage,book,build)
        result(stage,BOOK_TIP,LILAC,ease(t,name+.27,name+1.72))
        sphere(stage,(491,571),"Finding our way home",25,bound,vector=BOOK_TIP-ROOT,tint=LILAC)
        return stage

    def beat87(self,t,c):
        # Motion keeps the shared origin and ray. Fade the neighborhood fan
        # before growing the surrounding global graph to prevent double labels.
        move=ease(t,.75,2.76)
        origin=blend(ROOT,MAP_ROOT,move)
        tip=blend(REFERENCE,MAP_BOAT,move)
        chart=project_layer(self.established(),MAP_ROOT,origin,MAP_BOAT,tip)
        old=mix(self.hold(86),original.void,ease(t,.14,.98))
        im=mix(old,chart,ease(move,.44,.92))
        if .04<move<.94:
            visible=ease(t,.82,1.04)*(1-ease(move,.85,.94))
            arrow(im,origin,tip,blend(GOLD,np.asarray((214,181,119)),move)*visible,4.3)
        if move>.995:
            for tag,xy,color in (("houseboat",(951,336),AQUA),("home",(801,174),MINT)):
                glow(im,xy,42,color,.24*PULSE(t,c.cue(tag,3.4),.8))
        return im

    def beat88(self,t,c):
        # Enter from the exact established map. Inset reveals inherit its rays.
        return super().beat88(t,c)

    def recap(self,wood=0.,more=0.,number=0.,shared=0.,house=0.,together=0.):
        im=self.map_environment(1.,number=number,focus_house=house,
                                shared=shared,together=together)
        transform=lambda p: np.asarray(p)*.60+[25.,225.]
        origin=transform(MAP_ROOT)
        boat=transform(MAP_BOAT)
        w=transform(MAP_WOOD)
        if more>.003:
            rng=np.random.default_rng(206)
            for i in range(19):
                angle=rng.uniform(0,2*np.pi)
                radius=rng.uniform(70,178)
                tip=origin+np.array((np.cos(angle),.67*np.sin(angle)))*radius
                k=ease(more,i*.018,.48+i*.021)
                if k>.005:
                    line(im,origin,blend(origin,tip,k),MUTED*.35*k)
                    dot(im,blend(origin,tip,k),2.,MUTED*.63*k)
        if wood>.003:
            leaf=MINT*.94
            u=ease(wood,.11,.72)
            carry=blend(w,boat,u)
            direction=(w-origin)*.30
            a=ease(wood,.05,.23)
            glow(im,w,29,leaf,.19*a*(1-.4*u))
            arrow(im,carry,carry+direction,leaf*a,2.65)
            if wood>.66:
                p=carry+direction
                dot(im,p,3.,leaf)
                label=ease(wood,.66,.95)
                line(im,p,blend(p,(597,506),label),GOLD*.53*label)
                text(im,"wooden boat",601,525,20,label,GOLD)
        return im

    def beat188(self,t,c):
        a=ease(t,c.cue("wood",2.7)-.15,c.cue("both",6.9)+.42)
        im=self.recap(wood=a,house=1.-ease(t,.03,1.))
        return mix(self.hold(88),im,ease(t,0,.68))

    def beat89(self,t,c):
        b=c.cue("more",4.4)
        k=ease(t,b-.18,b+1.05)
        same=ease(t,c.cue("neighborhoods",6.05,1)-1.96,c.cue("neighborhoods",6.05,1)-.24)
        im=self.recap(wood=1.,more=k,house=1.-ease(t,.10,1.),together=same,shared=ease(t,.42,1.64)*.8)
        return mix(self.hold(188),im,ease(t,0,.72))

    def beat90(self,t,c):
        n=ease(t,c.cue("twelve",2.35)-.27,c.cue("twelve",2.35)+.82)
        return self.recap(wood=1.,more=1.,together=1.,shared=.80,number=n)

    def beat91(self,t,c):
        return self.recap(wood=1.,more=1.,together=1.,shared=.80,number=1.)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prior',type=Path)
    parser.add_argument('--screen',action='store_true')
    parser.add_argument('--beat',type=int)
    args=parser.parse_args()
    plan=json.loads((D/'timeline.json').read_text())
    film=Film(section_tail(args.prior),plan)
    if args.screen:
        cv.imwrite(str(D/'closing-map.png'),film.hold(91))
    else:
        render(film,args.beat,plan[str(args.beat)],D/'renders'/f'{args.beat}.mp4')
