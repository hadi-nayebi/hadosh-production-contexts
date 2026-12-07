"""Picture changes for specific Section Zero review comments, plus the bulb A/B."""
import argparse
from pathlib import Path
from itertools import zip_longest
import cv2 as cv
import numpy as np
import av
import focused_review as film

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Audio-Join-Corrected.mp4'
TARGET=ROOT/'Section-Zero-Direction-Comment-Edits.mp4'

def envelope(t,a,b,c,d):
    return film.smooth(t,a,b)*(1-film.smooth(t,c,d))

def warm(im,box,center,spread,level,color=(188,236,253)):
    x,y,X,Y=box
    v,u=np.ogrid[y:Y,x:X]
    k=np.exp(-.5*(((u-center[0])/spread[0])**2+((v-center[1])/spread[1])**2))
    film.compose(im,box,np.asarray(color),k[...,None]*film.box_weight(Y-y,X-x,12)*level)

def fleet(im,t):
    # Coracle is already the first arrival near canoe/kayak. Track its ray
    # before the larger vessels arrive instead of adding a second label.
    k=envelope(t,194.72,194.99,195.35,195.91)
    warm(im,(264,292,435,389),(362,336),(40,14),k*.22)
    return im

def grid_handler():
    reference=film.frames(MASTER,round(244.30*30),1)[0][638:704,199:394].copy()
    def grid(im,t):
        im=grid_wave(im,t)
        if 244.0 <= t <= 244.20:
            film.compose(im,(199,638,394,704),reference,film.box_weight(66,195,5))
        return im
    return grid

def grid_wave(im,t):
    # Recover the actual etched grid as line detail. Light only that detail
    # in a front-to-back wave within the existing projection, leaving the
    # ceramic models and bracket legible.
    if not 243.87<=t<=244.47:return im
    box=(102,490,1162,691)
    x,y,X,Y=box
    patch=im[y:Y,x:X]
    gray=cv.cvtColor(patch,cv.COLOR_BGR2GRAY).astype('f4')
    dark=cv.GaussianBlur(gray,(0,0),1.9)-gray
    strength=np.clip((dark-1.25)/9,0,1)
    shape=np.zeros_like(gray,dtype=np.uint8)
    cv.fillConvexPoly(shape,np.array([(113-x,540-y),(473-x,491-y),(1158-x,606-y),(775-x,684-y)]),255)
    for X0,Y0,X1,Y1 in ((195,553,393,652),(464,564,516,616),(575,518,772,648)):
        cv.rectangle(shape,(X0-x,Y0-y),(X1-x,Y1-y),0,-1)
    v,u=np.ogrid[y:Y,x:X]
    depth=v-0.14*(u-475)
    ring=np.exp(-.5*((depth-(649-173*film.smooth(t,243.87,244.47)))/16)**2)
    bounds=cv.GaussianBlur(shape,(0,0),2)/255
    moment=envelope(t,243.87,243.98,244.30,244.47)
    alpha=(.66*strength+.11)*ring*bounds*moment
    film.compose(im,box,np.array([195,230,217]),alpha[...,None])
    return im

def pair(im,t):
    # Illuminate the actual engraved faces, one cue then the comparison.
    # Geometry, shaft colors and relative positions are untouched.
    for box,level in (
       ((534,477,633,513),envelope(t,274.36,274.75,276.75,277.28)*.22+
         envelope(t,277.27,277.66,279.90,280.63)*.15),
       ((288,459,453,499),envelope(t,277.27,277.66,279.90,280.63)*.15)):
        x,y,X,Y=box
        patch=im[y:Y,x:X]
        lit=np.clip((patch[:,:,1].astype('f4')-85)/80,0,1)
        film.compose(im,box,np.array([170,248,232]),lit[...,None]*film.box_weight(Y-y,X-x,6)*level)
    return im

def local_axis_handler():
    # Sample the settled endpoints. The first two words come from the same
    # line throughout, with a clean swap confined to the third word.
    x,y,X,Y=(930,78,1235,142)
    old,new=[film.frames(MASTER,round(s*30),1)[0][y:Y,x:X].copy() for s in (523.0,525.2)]
    late=new.copy()
    change=1118-x
    late[:,:change]=old[:,:change]
    weight=film.box_weight(Y-y,X-x,3)
    def local(im,t):
        a=envelope(t,523.04,523.23,525.20,525.50)
        if not a:return im
        mixed=old if t<523.83 else late
        film.compose(im,(x,y,X,Y),mixed,weight*a)
        # After it lands, give the changed word a short mint emphasis.
        target=(1119,89,1210,111)
        xx,yy,XX,YY=target
        crop=im[yy:YY,xx:XX]
        fg=np.clip((crop.mean(2)-38)/130,0,1)
        film.compose(im,target,np.array([193,239,206]),fg[...,None]*film.box_weight(YY-yy,XX-xx,3)*
                     envelope(t,523.96,524.23,524.63,525.17)*.52)
        return im
    return local

def language(im,t):
    # A shared highlight visits both already-selected tips simultaneously.
    # The existing pair of wireframe vessels answers what the match means.
    k=envelope(t,565.20,565.72,567.03,567.70)
    for x in (583,957):
        warm(im,(x-60,232,x+61,320),(x,273),(19,17),k*.27)
    hint=envelope(t,566.09,566.53,568.75,569.47)
    for x in (452,825):
        y=526
        box=(x-51,y-20,x+48,y+21)
        x0,y0,x1,y1=box
        tile=im[y0:y1,x0:x1]
        wire=np.clip((tile[:,:,1].astype('f4')-19)/31,0,1)
        film.compose(im,box,np.array([183,229,217]),wire[...,None]*film.box_weight(y1-y0,x1-x0,7)*hint*.47)
    return im

def bulb(option, im):
    box=(533,201,813,252)
    x,y,X,Y=box
    patch=im[y:Y,x:X]
    b=patch.astype('f4')
    letters=np.clip((b[:,:,0]-82)/68,0,1)*np.clip((46-b[:,:,2]+b[:,:,0])/35,0,1)
    film.compose(im,box,np.array([172,231,248]),letters[...,None]*film.box_weight(Y-y,X-x,5)*.72)
    if option=='A':
        # Read the filament against the existing dark glass.
        warm(im,(912,199,952,246),(932,220),(8,6),.83,(205,246,255))
        warm(im,(900,189,963,254),(932,220),(13,13),.25,(102,203,255))
    else:
        # Take the lamp a step further by letting its light register on
        # the CRT lid and the neighboring bench as well as in the glass.
        warm(im,(841,143,1034,294),(932,220),(33,30),.44,(75,166,240))
        warm(im,(898,182,971,260),(932,218),(17,14),.88,(186,240,255))
        lid=np.zeros(im.shape[:2],np.uint8)
        cv.fillConvexPoly(lid,np.array([(879,278),(885,272),(935,275),(1068,302),
                                       (1072,314),(1047,341),(868,305)]),255)
        lid=cv.GaussianBlur(lid,(0,0),4)
        v,u=np.ogrid[:720,:1280]
        falloff=np.exp(-.5*(((u-927)/56)**2+((v-289)/26)**2))
        level=lid.astype('f4')/255*falloff
        im[:]=np.clip(im.astype('f4')+level[...,None]*np.array([11,39,64]),0,255)
        film.compose(im,box,np.array([127,204,250]),letters[...,None]*film.box_weight(Y-y,X-x,5)*.51)
    return im

def stills():
    frame=film.frames(MASTER,round(29.6*30),1)[0]
    from PIL import Image,ImageDraw,ImageFont
    canvas=Image.new('RGB',(1280,732),(17,23,27))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
    for i,option in enumerate(('A','B')):
        f=bulb(option,frame.copy())
        source=Image.fromarray(f[:,:,::-1])
        canvas.paste(source.resize((630,354),Image.Resampling.LANCZOS),(i*640+5,42))
        crop=source.crop((511,166,1003,302)).resize((620,171),Image.Resampling.LANCZOS)
        canvas.paste(crop,(i*640+10,430))
        draw.text((i*640+13,9),option+(' · Filament' if option=='A' else ' · Light spills onto the set'),font=font,fill='white')
    canvas.crop((0,0,1280,616)).save(ROOT/'Section-Zero-Bulb-Decision.jpg',quality=93)

def build():
    ranges=((194.70,195.91,fleet),(243.87,244.47,grid_handler()),(274.35,280.64,pair),
            (523.04,525.50,local_axis_handler()),(565.20,569.47,language))
    film.CURRENT=MASTER
    clips=[]
    for lo,hi,action in ranges:
        (a,_),(b,dts)=film.range_for(lo,hi)
        path=film.encode(36,f'comment-patch-{a}',a,b,MASTER,lambda im,j: action(im,j/30))
        clips.append((a,b,dts,path))
    with av.open(MASTER) as src,av.open(TARGET,'w',options={'movflags':'+faststart'}) as out:
        video,audio=src.streams.video[0],src.streams.audio[0]
        streams=[out.add_stream_from_template(x) for x in (video,audio)]
        edits={}
        after=set()
        for a,b,dts,path in clips:
            after.add(dts)
            with av.open(path) as part:
                sv=part.streams.video[0]
                for packet in part.demux(sv):
                    if packet.dts is None:continue
                    if packet.is_keyframe:packet=film.parameter_sets(sv,packet)
                    packet.pts+=a*film.TICKS
                    packet.dts+=a*film.TICKS
                    assert packet.dts not in edits
                    edits[packet.dts]=packet
        for packet in src.demux(video,audio):
            if packet.dts is None:continue
            audio_track=int(packet.stream.index==audio.index)
            if not audio_track:
                if packet.dts in edits:packet=edits.pop(packet.dts)
                elif packet.dts in after:packet=film.parameter_sets(video,packet)
            packet.stream=streams[audio_track]
            out.mux(packet)
        assert not edits
    for stream in ('video','audio'):
        with av.open(MASTER) as original,av.open(TARGET) as published:
            s,t=[getattr(x.streams,stream)[0] for x in (original,published)]
            old_pts,new_pts=[],[]
            for p,q in zip_longest(original.demux(s),published.demux(t)):
                assert p is not None and q is not None
                assert (p.dts,p.duration)==(q.dts,q.duration)
                if p.pts is None:continue
                old_pts.append(p.pts)
                new_pts.append(q.pts)
                if stream=='audio' or not any((a-2)*film.TICKS<=p.dts<=dts for a,b,dts,_ in clips):
                    assert (p.pts,bytes(p))==(q.pts,bytes(q))
            assert sorted(old_pts)==sorted(new_pts)
            print(stream,len(new_pts))
    print([(a,b) for a,b,_,_ in clips])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('stills','build'))
    opt=parser.parse_args()
    {'stills':stills,'build':build}[opt.mode]()
