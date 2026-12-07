"""Draw overlapping material-cost values and the approved phrase construction."""
from pathlib import Path
import json
import cv2 as cv
import numpy as np
import approved_direction as assembly
from focused_review import box_weight, compose, smooth

ROOT=Path(__file__).resolve().parent
PICTURE=ROOT/'Section-Zero-Direction-Approved-Picture-Review.mp4'
CUT=ROOT/'cont-picture-master.mp4'
CLOCK=json.loads((ROOT/'source-ref/final_clock.json').read_text())
CUES=json.loads((ROOT/'cont-cues.json').read_text())
# Illustrative values for individual example houses, never category levels.
COST=np.array([24,36,50,67,32,47,58,72,46,55,68,82],dtype=float)
COST_LEVEL=(COST-COST.mean())*4.0
assert len(np.unique(COST))==12 and all(COST[i:i+4].max()>COST[i+4:i+8].min() for i in (0,4))

def at_word(beat,term):
    key=term.lower().strip('.,?')
    return next(w['start'] for w in CUES[str(beat)] if w['word'].lower().strip('.,?')==key)

def local_houses(render):
    import home_space as homes
    from vector_art import text,dot,glow,INK,MUTED
    old_home=homes.local_house
    lo,hi=447.36,469.97
    cost=at_word(69,'cost')
    contrast=at_word(70,'some')
    def house_scene(im,t):
        if not lo<=t<hi:return im
        def local(out,q,api,labels):
            center,arrow,line,ease,blend=api
            tilt=smooth(t,448.12,451.75)*(1-smooth(t,466.25,469.32))
            lift=smooth(t,cost-.14,cost+2.0)*(1-smooth(t,466.1,469.15))
            yaw=np.radians(18)*tilt
            pitch=np.radians(61)*tilt
            def project(x,y,z):
                return np.array([(x*np.cos(yaw)-y*np.sin(yaw)),
                    (x*np.sin(yaw)+y*np.cos(yaw))*np.cos(pitch)-z*np.sin(pitch)])
            points=np.array([project(x,y,z) for (x,y),z in zip(homes.area_age,COST_LEVEL*lift)])
            axis=assembly.review.envelope(t,447.36,448.2,467.4,469.7)
            ink=np.array([123,146,146])
            cost_axis=assembly.review.envelope(t,cost-0.13,cost+.36,466.7,469.4)
            axes=[('floor area',project(247,0,0),np.array([965.,384.]),axis),
                  ('age',project(0,-150,0),np.array([543.,127.]),axis),
                  ('material cost',np.array([0.,-166.]),np.array([1030.,180.]),cost_axis)]
            for name,vec,where,alpha in axes:
                if alpha<.01:continue
                endpoint=center+vec
                color=ink*alpha
                line(out,center,endpoint,color,1)
                labels.append((name,endpoint,[where],(204,228,220),alpha))
            if cost_axis>.01:
                # Scale cues share the vertical component of the graph.
                sc=np.array([1061.,248.])
                line(out,sc,sc+[0,218],MUTED*cost_axis*.57,1)
                for i in np.linspace(0,1,5):
                    p=sc+[0,i*218]
                    line(out,p+[-4,0],p+[4,0],MUTED*.57*cost_axis,1)
                text(out,'higher',1120,247,19,cost_axis*.87,INK)
                text(out,'lower',1114,466,19,cost_axis*.87,INK)
            pigments=assembly.review.envelope(t,448.23,450.27,466.0,469.4)
            overlap=assembly.review.envelope(t,contrast+.18,contrast+1.0,465.05,466.1)
            for i,(_,_,_,material) in enumerate(homes.HOMES):
                base=np.array([134,185,216])
                hue=blend(base,np.asarray(homes.INK[material]),pigments)
                tip=center+points[i]
                arrow(out,center,tip,hue,4.0)
                spokes=cost_axis*.75
                if spokes>.02:dot(out,tip,3.15,hue*spokes)
                if i in (3,4) and overlap:
                    glow(out,tip,52,hue,.24*overlap)
                    dot(out,tip,5,hue*(.72+.28*overlap))
            if pigments>.01:
                for i,material in enumerate(homes.MATERIALS):
                    point=np.array([474.+154*i,563.])
                    dot(out,point,5,np.asarray(homes.INK[material])*pigments)
                    text(out,material,point[0]+19,point[1],24,pigments,INK,left=True)
        homes.local_house=local
        try:
            drawn=render.frame(round(t*30)-9236)
        finally:
            homes.local_house=old_home
        a=assembly.review.envelope(t,lo,448.02,469.17,hi)
        return cv.addWeighted(im,1-a,drawn,a,0)
    return house_scene

def axis_key():
    from vector_art import text,INK
    from focused_review import frames
    safe=frames(PICTURE,round(523.0*30),1)[0]
    x,y,X,Y=(1117,94,1266,124)
    # Recover the quiet patch below the key in the same shot.
    clean=safe[128:158,x:X].copy()
    feather=box_weight(Y-y,X-x,3)
    def handler(im,t):
        if not 519.83<=t<523.83333:return im
        current=im[98:117,1120:1249]
        strength=float(np.clip((current.mean(2).max()-7)/211,0,1))
        if strength<.013:return im
        compose(im,(x,y,X,Y),clean,feather)
        text(im,'material cost',1121,106,21,strength,INK,left=True)
        return im
    return handler

def phrase(pr):
    from vector_art import GOLD,MINT,INK,bracket,glow,dot,arrow,sphere,layout
    def handler(im,t):
        if not 576.6333333333<=t<598.3:return im
        if t<584.3:
            # Continue the atlas pull-in already approved. Delay the first
            # dictionary phrase until its spoken line. Keep the boat arrow.
            if t<579.01:return im
            dst=pr.MAP_END.copy()
            alpha=smooth(t,579.0,579.61)
            card=smooth(t,578.8,579.88)
            pr.definition_card(dst,1,0,0,show=card)
            glow(dst,pr.PRIOR_TIP,38,GOLD,.21*assembly.review.envelope(t,579.42,579.91,580.70,581.47))
            return cv.addWeighted(im,1-alpha,dst,alpha,0)
        if t<591.1:
            dst=pr.MAP_END.copy()
            words=smooth(t,at_word(88,'each')-.08,at_word(88,'direction')+.21)
            pr.definition_card(dst,1,0,0)
            xs,_=layout(pr.DEF,410,603,26)
            accepted=CUES['88'][:7]
            for i,(x,word) in enumerate(zip(xs,pr.DEF)):
                alpha=smooth(t,accepted[i]['start']-.12,accepted[i]['start']+.19)
                pr.legible(dst,word,(x,367),26,alpha)
                k=smooth(words,.08+i*.037,.52+i*.037)
                sphere(dst,(x,413),word,17,k)
            return dst
        dst=pr.MAP_END.copy()
        pr.definition_card(dst,1,1,1)
        draw=smooth(t,at_word(89,'together')-.3,at_word(89,'together')+.63)
        carry=smooth(t,at_word(89,'point')-.10,at_word(89,'same')+.42)
        exit=1-smooth(t,596.58,598.23)
        start=np.asarray(pr.PRIOR_ROOT,dtype=float)
        tip=np.asarray(pr.PRIOR_TIP,dtype=float)
        # The phrase has one direction whose tip is near the existing boat ray.
        # Each input stays visible; the shared bracket groups them as one phrase.
        result=tip+np.array([23.,26.])
        bracket(dst,105,708,458,draw*exit,MINT)
        for i,(x,_) in enumerate(zip(layout(pr.DEF,410,603,26)[0],pr.DEF)):
            amount=smooth(draw,.12+i*.041,.62+i*.041)*exit
            if amount:cv.line(dst,(round(x),436),(round(x),round(436+17*amount)),tuple(int(c*.50*amount) for c in MINT),1,cv.LINE_AA)
        if carry>.006 and exit>.006:
            end=start+(result-start)*carry
            arrow(dst,start,end,MINT*exit*.82,3.2)
            glow(dst,end,39,MINT,.31*exit*smooth(carry,.38,.95))
        glow(dst,tip,36,GOLD,.22*carry*exit)
        return dst
    return handler

if __name__=='__main__':
    render,priority=assembly.load_computer()
    import sys
    if len(sys.argv)==3:
        assembly.MASTER=Path(sys.argv[1])
        assembly.TARGET=Path(sys.argv[2])
        assembly.apply_patches([(519.83,523.83333,axis_key)])
    else:
        assembly.MASTER=PICTURE
        assembly.TARGET=CUT
        assembly.apply_patches([(447.36,469.97,lambda:local_houses(render)),
                                (519.83,523.83333,axis_key),
                                (579.0,598.30,lambda:phrase(priority))])
