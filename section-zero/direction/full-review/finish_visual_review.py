"""Finish the four bounded Section Zero visual changes on the current master."""
from pathlib import Path
import json
import math
import numpy as np
import cv2 as cv
import approved_direction as assembly
import focused_review as film

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Direction-Three-Directions.mp4'
TARGET=ROOT/'Section-Zero-Direction-Visual-Review.mp4'
E=film.smooth

def fade(t,a,b,c,d):
    return E(t,a,b)*(1-E(t,c,d))

def plate_arrivals():
    # The first five examples are already on the tray. Prepare independent
    # mattes from the actual clean and settled exposures of the fixed shot.
    opening=194.6333333333
    closing=197.07
    roi=(290,248,1101,621)
    x,y,X,Y=roi
    first=film.frames(MASTER,round(opening*30),1)[0][y:Y,x:X]
    last=film.frames(MASTER,round(196.97*30),1)[0][y:Y,x:X]
    pins=json.loads((ROOT/'scopes-0/pins.json').read_text())
    origin=(688-x,489-y)
    cues=[
        ('coracle',(303,307,426,356),194.70,194.98),
        ('longship',(555,289,699,336),195.08,195.34),
        ('trireme',(707,293,835,340),195.40,195.66),
        ('carrack',(792,254,918,300),195.68,195.94),
        ('speedboat',(553,527,727,576),196.02,196.27),
        ('houseboat',(742,569,913,618),196.31,196.59),
        ('hovercraft',(928,558,1095,609),196.64,196.92),
    ]
    shapes=[]
    for name,(l,u,r,b),start,end in cues:
        point=np.array(pins[name])-np.array([x,y])
        plate=np.zeros((Y-y,X-x),np.uint8)
        cv.rectangle(plate,(l-x,u-y),(r-x,b-y),255,-1)
        width=14
        on_plate=np.clip(point,[l-x,u-y],[r-x,b-y])
        stroke=np.zeros_like(plate)
        cv.line(stroke,origin,tuple(np.rint(point).astype(int)),255,width,cv.LINE_AA)
        cv.line(stroke,tuple(np.rint(point).astype(int)),tuple(np.rint(on_plate).astype(int)),255,10,cv.LINE_AA)
        cv.circle(stroke,tuple(np.rint(point).astype(int)),7,255,-1,cv.LINE_AA)
        shapes.append((cv.GaussianBlur(plate,(0,0),1.2).astype('f4')/255,
                       cv.GaussianBlur(stroke,(0,0),.9).astype('f4')/255,start,end))
    support=np.maximum.reduce([np.maximum(a,b) for a,b,_,_ in shapes])
    # Exposure differences belonging to the already-present examples are
    # outside the newcomer mattes. In particular, protect each old arrow tip.
    keep=np.zeros((Y-y,X-x),np.uint8)
    for name in ('canoe','kayak','galleon','yacht','runabout'):
        p=np.rint(np.array(pins[name])-[x,y]).astype(int)
        cv.circle(keep,tuple(p),5,255,-1,cv.LINE_AA)
    support*=1-cv.GaussianBlur(keep,(0,0),.75).astype('f4')/255
    union=np.maximum.reduce([a for a,_,_,_ in shapes])
    outer=film.box_weight(Y-y,X-x,6)
    def at(im,t):
        if not opening<=t<closing:return im
        if t<opening+.04:
            reset=E(t,opening,opening+.04)
        else:
            reset=1.
        reset*=1-E(t,196.91,closing)
        if reset<=0:return im
        art=np.zeros((Y-y,X-x),np.float32)
        for matte,stroke,a,b in shapes:
            line_alpha=E(t,a-.04,b-.05)
            plaque_alpha=E(t,a+.055,b)
            art=np.maximum(art,np.maximum(stroke*(1-union)*line_alpha,matte*plaque_alpha))
        # Keep the authored settled pixels exact while a layer is coming on.
        reveal=np.clip(art,0,1)[...,None]
        restored=first*(1-reveal)+last*reveal
        film.compose(im,roi,restored,support[...,None]*outer*reset)
        return im
    return at

def pair_comparison():
    # Recover the start and the two arrow tips from the same workshop
    # projection used to draw the stage. Their real screen gap is ~8.6 px.
    import workshop_geometry as geo
    from vector_art import glow
    start=geo.origin3
    places={}
    cues=(('houseboat',(439.,461.),(176,222,169),(290,462,451,500),272.19),
          ('cutter',(555.,476.),(144,218,255),(535,477,631,513),274.19))
    for name,leader,color,box,spoken in cues:
        seat=np.array(geo.state['points'][name],float)
        tip=geo.project(seat+[0,0,geo.origin_world[2]])
        places[name]=(tip,np.array(leader),np.asarray(color),box,spoken)
    assert 7<np.linalg.norm(places['cutter'][0]-places['houseboat'][0])<11
    def at(im,t):
        if not 272.07<=t<280.95:return im
        paired=fade(t,276.76,277.27,280.34,280.95)
        for name,(tip,leader,color,box,spoken) in places.items():
            intro=fade(t,spoken-.10,spoken+.22,spoken+.70,spoken+1.11)
            if name=='cutter':
                intro=max(intro,fade(t,273.0,273.24,273.72,274.0)*.76)
            # A moving highlight stays on the existing nameplate leader.
            k=E(t,spoken+.07,spoken+.64)
            if 0<k<1:
                glow(im,leader+(tip-leader)*k,25,color,.20*intro)
            attention=max(intro,paired*.82)
            if attention>.003:
                glow(im,tip,30,color,.21*attention)
                face=im.copy()
                center=tuple(np.rint(tip*16).astype(int))
                cv.circle(face,center,round(4.15*16),(41,72,67),-1,cv.LINE_AA,4)
                cv.circle(face,center,round(2.88*16),tuple(int(c) for c in color),-1,cv.LINE_AA,4)
                cv.addWeighted(im,1-attention,face,attention,0,dst=im)
                l,u,r,b=box
                area=im[u:b,l:r]
                key=np.clip((area.mean(2)-102)/80,0,1)
                film.compose(im,box,color,key[...,None]*film.box_weight(b-u,r-l,6)*attention*.16)
            if paired:
                sweep=E(t,276.82,277.41)
                if 0<sweep<1:
                    where=start+(tip-start)*sweep
                    glow(im,where,22,color,.18*paired)
        return im
    return at

def single_house_dissolve():
    # Sustain one projected mesh at the end of the house hold. Register the
    # five visible mesh landmarks and keep the shaft rooted while it turns.
    from scipy.spatial import Delaunay
    x,y,X,Y=(719,132,877,252)
    box=(x,y,X,Y)
    width,height=X-x,Y-y
    offset=np.array([x,y],dtype="f4")
    fixed=[[x,y],[X-1,y],[X-1,Y-1],[x,Y-1],[740,241],[756,226]]
    pa=np.array(fixed+[[781,137],[854,139],[845,205],[775,192],[809,173]],dtype='f4')-offset
    pb=np.array(fixed+[[786,143],[845,160],[830,186],[797,186],[807,172]],dtype='f4')-offset
    first=film.frames(MASTER,round(537.23*30),1)[0][y:Y,x:X].copy()
    second=film.frames(MASTER,round(538.33*30),1)[0][y:Y,x:X].copy()
    triangles=Delaunay((pa+pb)*.5).simplices
    yy,xx=np.mgrid[0:height,0:width].astype('f4')
    edges=film.box_weight(height,width,8)
    def at(im,t):
        if not 537.23<t<538.35:return im
        u=E(t,537.22,538.33)
        dst=(pa*(1-u)+pb*u).astype('f4')
        maps=[np.stack([xx,yy],axis=2).copy(),np.stack([xx,yy],axis=2).copy()]
        for ids in triangles:
            mask=np.zeros((height,width),np.uint8)
            cv.fillConvexPoly(mask,np.rint(dst[ids]*16).astype('i4'),1,cv.LINE_8,4)
            ys,xs=np.nonzero(mask)
            sample=np.column_stack((xs,ys)).astype('f4')
            for net,source in zip(maps,(pa,pb)):
                f=cv.getAffineTransform(dst[ids],source[ids]).astype('f4')
                net[ys,xs]=sample@f[:,:2].T+f[:,2]
        images=[cv.remap(frame,net,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
                for net,frame in zip(maps,(first,second))]
        morphed=cv.addWeighted(images[0],1-u,images[1],u,0)
        amount=fade(t,537.23,537.34,538.27,538.35)
        film.compose(im,box,morphed,edges*amount)
        return im
    return at

def callout_handoff():
    # The widescreen key and compact end-labels occupy different regions.
    # Fade the outgoing key first, so each concept has one readable label.
    turn=single_house_dissolve()
    reference=film.frames(MASTER,round(538.60*30),1)[0]
    windows=((931,49,1280,133),(985,397,1280,470))
    sources=[]
    for x,y,X,Y in windows:
        tile=reference[y:Y,x:X].copy()
        sources.append(((x,y,X,Y),tile,film.box_weight(Y-y,X-x,5)))
    # Retire the last bit of each original leader with the detailed title.
    for a,b in (((899,104),(935,76)),((979,398),(989,424))):
        x=min(a[0],b[0])-5
        y=min(a[1],b[1])-5
        X=max(a[0],b[0])+6
        Y=max(a[1],b[1])+6
        alpha=np.zeros((Y-y,X-x),np.uint8)
        cv.line(alpha,(a[0]-x,a[1]-y),(b[0]-x,b[1]-y),255,5,cv.LINE_AA)
        alpha=cv.GaussianBlur(alpha,(0,0),1.1).astype('f4')/255
        sources.append(((x,y,X,Y),reference[y:Y,x:X].copy(),alpha[...,None]))
    # The prior house-hold matte reached the lower pixels of the compact title.
    # Recover that small title area from the exact corresponding source frames.
    compact=(811,104,896,135)
    x,y,X,Y=compact
    initial,last=round(535.13*30),round(538.31*30)
    previous=ROOT/'Section-Zero-Direction-Review-Final.mp4'
    images=np.concatenate([film.frames(previous,k,min(24,last-k))[:,y:Y,x:X].copy()
                           for k in range(initial,last,24)])
    compact_feather=film.box_weight(Y-y,X-x,4)
    def at(im,t):
        level=fade(t,535.14,535.85,538.05,538.30)
        if level:
            for box,clean,mask in sources:
                film.compose(im,box,clean,mask*level)
            k=round(t*30)-initial
            if 0<=k<len(images):
                strength=fade(t,535.18,535.50,538.11,538.29)
                film.compose(im,compact,images[k],compact_feather*strength)
        return turn(im,t)
    return at

def language_atlas(priority):
    from vector_art import GOLD,MINT,INK,MUTED,arrow,dot,glow,line,mix
    # The margins carry the language names. Keep two larger, registered
    # neighborhoods and the only gold tips in the main reading area.
    exterior=(('German','French','Portuguese','Swahili','Arabic'),
              ('Persian','Hindi','Bengali','Mandarin Chinese','Japanese'))
    onset=570.70
    handoff=576.6333333333
    finish=579.03
    focus_end=(np.array([427.,370.]),np.array([820.,370.]))
    def geometry(t):
        wide=E(t,onset+.23,onset+1.64)
        roots=[a+(b-a)*wide for a,b in zip(priority.FOCUS,focus_end)]
        size=.62-.074*wide
        tips=[p+priority.FANS['boatness']*size for p in roots]
        return wide,roots,size,tips
    def secondary(im,p,i,opacity):
        if opacity<.003:return
        # Each neighborhood receives its own projected footprint and rays.
        ac=np.radians((-31,-18,22,36,-11,13,-29,35,-16,22)[i])
        rot=np.array([[np.cos(ac),-np.sin(ac)],[np.sin(ac),np.cos(ac)]])
        t=np.linspace(0,2*np.pi,45)
        poly=np.array([np.cos(t)*62,np.sin(t)*31]).T@rot.T*.87*opacity+p+[0,7]
        plate=im.copy()
        cv.fillConvexPoly(plate,np.rint(poly).astype(int),(33,53,52),cv.LINE_AA)
        alpha=.28*opacity
        cv.addWeighted(im,1-alpha,plate,alpha,0,dst=im)
        cv.polylines(im,[np.rint(poly).astype(int)],True,tuple(int(c*.32*opacity) for c in MINT),1,cv.LINE_AA)
        angles=(15,50,102,161,215,251,299)
        colors=(priority.COLORS['made'],priority.COLORS['property'],priority.COLORS['natural'],priority.COLORS['activity'])
        for k,a in enumerate(angles):
            rad=np.radians(a+11*np.sin((k+2)*(i+1)))
            radius=(44+16*np.cos((i+2)*(k+3)*.79))*opacity
            offset=rot@np.array([math.cos(rad)*radius,math.sin(rad)*radius*.69])
            shade=np.asarray(colors[k%len(colors)])*.70*opacity
            arrow(im,p,p+offset,shade,1.64)
        dot(im,p,2.3,MINT*.76*opacity)
    def diagram(im,t,detach=0):
        wide,roots,scale,tips=geometry(t)
        visible=1-detach
        for j,(p,tip) in enumerate(zip(roots,tips)):
            if visible>.005:
                if j==1 or detach==0:
                    priority.fan(im,p,scale,visible,main=True,symbol=True)
                else:
                    for key,offset in priority.FANS.items():
                        if key=='boatness':continue
                        shade=np.asarray(priority.COLORS[priority.LAYOUT[key][2]])*.54*visible
                        arrow(im,p,p+scale*offset,shade,2.1)
                priority.legible(im,priority.STUDY[j],p+[0,-182+43*wide],round(30-3*wide),visible)
                priority.legible(im,('boat','barco')[j],tip+[12,-29],round(39-4*wide),visible,GOLD)
                priority.ceramic_hint(im,p+[0,132-4*wide],visible*.80)
        if wide>.001:
            for row,langs in enumerate(exterior):
                for column,name in enumerate(langs):
                    delay=onset+.78+.26*column+.28*row
                    phase=E(t,delay,delay+.72)
                    op=phase*visible
                    pos=np.array([159+240*column,(129,582)[row]],float)
                    pos[1]+=(9 if not row else -9)*(1-phase)
                    secondary(im,pos,column+5*row,op)
                    priority.legible(im,name,pos+[0,(-57,60)[row]],24,.94*op,INK)
        a=fade(t,571.90,572.40,574.48,575.23)*visible
        if a>.005:
            p0,p1=tips
            for i in range(25):
                u=i/25
                v=u+.018
                def path(k):return p0+(p1-p0)*k+[0,-18*math.sin(math.pi*k)]
                line(im,path(u),path(v),GOLD*a*.55,2)
            travel=E(t,572.25,573.64)
            if .001<travel<.999:
                point=path(travel)
                glow(im,point,26,GOLD,.30*a)
                dot(im,point,2.5,GOLD*a)
            for p in tips:glow(im,p,28,GOLD,.18*a)
        return roots,tips
    def at(im,t):
        if not onset<=t<finish:return im
        dst=priority.old.void.copy()
        collapse=E(t,handoff+.15,handoff+2.20)
        roots,tips=diagram(dst,t,collapse)
        if collapse>0:
            src=roots[0]+(priority.PRIOR_ROOT-roots[0])*collapse
            end=tips[0]+(priority.PRIOR_TIP-tips[0])*collapse
            arrow(dst,src,end,GOLD,4.1)
            dot(dst,src,3.2,MINT)
            dst=mix(dst,priority.MAP_END,E(collapse,.79,1))
            card=E(t,handoff+.87,handoff+2.95)
            priority.definition_card(dst,1,0,0,show=card)
        if t>578.73:
            a=E(t,578.73,579.03)
            return mix(dst,im,a)
        return dst
    return at

SPECS=((194.60,197.34,plate_arrivals),(272.05,280.95,pair_comparison),
       (535.13,538.36,callout_handoff))

if __name__=='__main__':
    import argparse
    arg=argparse.ArgumentParser()
    arg.add_argument('--preview',action='store_true')
    arg.add_argument('--reuse',action='store_true')
    flags=arg.parse_args()
    _,priority=assembly.load_computer()
    assembly.MASTER=MASTER
    assembly.TARGET=TARGET
    spec=(*SPECS,(570.69,579.04,lambda:language_atlas(priority)))
    if flags.preview:
        from PIL import Image,ImageDraw
        times=[(194.8,195.2,195.5,196.18,196.45,196.77,197.02,197.25),
               (272.3,273.28,274.45,276.98,277.34,278.3,279.58,280.91),
               (535.20,535.65,535.92,536.23,536.55,537.02,537.52,538.15),
               (570.79,571.48,572.16,573.71,575.44,576.6,577.75,578.8)]
        for i,((a,b,create),ts) in enumerate(zip(spec,times)):
            output=Image.new('RGB',(1600,452))
            draw=ImageDraw.Draw(output)
            edit=create()
            for j,t in enumerate(ts):
                original=film.frames(MASTER,round(t*30),1)[0].copy()
                image=Image.fromarray(edit(original,t)[:,:,::-1]).resize((400,225))
                x,y=j%4*400,j//4*226
                output.paste(image,(x,y))
                draw.text((x+5,y+5),str(t),fill='white')
            output.save(ROOT/f'visual-review-preflight-{i}.jpg',quality=94)
    else:
        assembly.apply_patches(spec)
