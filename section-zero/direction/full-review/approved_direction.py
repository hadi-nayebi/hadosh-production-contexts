"""Apply the approved lamp and finish the existing Direction picture transitions."""
from pathlib import Path
from itertools import zip_longest
import json
import sys
import av
import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator
import focused_review as film
import direction_comment_picture as review

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Direction-Comment-Edits.mp4'
TARGET=ROOT/'Section-Zero-Direction-Approved-Picture-Review.mp4'

# Each reconstructed path is bounded by the original scene's entrance and exit.
CAMERA = (
    ((36.60,36.82,37.21,37.65,38.10,38.53,38.80),
     (36.60,36.96,37.23,37.50,37.77,38.17,38.80)),
    ((125.86,126.25,126.71,127.19,127.57,127.92),
     (125.86,126.30,126.65,126.98,127.34,127.92)),
    ((238.43,239.13,239.83,240.62,241.42,242.20,242.88,243.43),
     (238.43,239.12,239.93,240.70,241.45,242.15,242.81,243.43)),
)

def lamp(im,t):
    weight=review.envelope(t,28.29,29.13,30.71,31.15)
    if not weight:return im
    return cv.addWeighted(im,1-weight,review.bulb('B',im.copy()),weight,0)

def resample_camera(output,source):
    # Sample the realized, registered camera path. Optical interpolation between
    # adjoining exposures preserves the existing props and pan/parallax.
    a,b=round(output[0]*30),round(output[-1]*30)
    captured=film.frames(MASTER,a,b-a+1)
    clock=PchipInterpolator(output,source)
    reader=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    ys,xs=np.mgrid[:720,:1280].astype('f4')
    gray=[cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(640,360),interpolation=cv.INTER_AREA) for f in captured]
    last=-1
    forward=backward=None
    def warp(image,flow,alpha):
        return cv.remap(image,xs-flow[:,:,0]*alpha,ys-flow[:,:,1]*alpha,
                        cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    def at(im,t):
        nonlocal last,forward,backward
        if not output[0]<t<output[-1]:
            return im
        p=np.clip(float(clock(t))*30-a,0,len(captured)-1)
        k=int(p)
        mix=np.float32(p-k)
        if mix<.035 or k+1==len(captured):
            return captured[k]
        if mix>.965:return captured[k+1]
        if k!=last:
            forward=cv.resize(reader.calc(gray[k],gray[k+1],None),(1280,720))*2
            backward=cv.resize(reader.calc(gray[k+1],gray[k],None),(1280,720))*2
            last=k
        left=warp(captured[k],forward,mix)
        right=warp(captured[k+1],backward,1-mix)
        return cv.addWeighted(left,1-mix,right,mix,0)
    return at

def load_computer():
    for child in ('source-ref','ground','scopes-0'):
        sys.path.insert(0,str(ROOT/child))
    import render
    import priority_picture
    return render,priority_picture

def origin_handler(render):
    original=render.pose
    side=render.side
    depth=render.depth
    base_offset=9236
    fixed_pose=render.pose_time((round(335.36*30)-base_offset)/30)-28.5
    _,fixed_tips,_=original(fixed_pose,side,render.ease,depth)
    box=(354,213,946,527)
    x,y,X,Y=box
    feather=film.box_weight(Y-y,X-x,14)
    def at(im,t):
        if not 335.31<=t<=342.89:return im
        offset=56*review.envelope(t,335.35,337.40,340.70,342.83)
        if offset<.005:return im
        def pose(u,local,ease,local_depth=None):
            origin,tips,retreat=original(u,local,ease,local_depth)
            if t<338.90:tips=fixed_tips.copy()
            elif t<340.0:
                match=film.smooth(t,338.9,340.)
                tips=fixed_tips*(1-match)+tips*match
            origin=origin+np.array([-offset,offset*.09])
            return origin,tips,retreat
        index=round(t*30)-base_offset
        previous=render.frame(index)[y:Y,x:X]
        render.pose=pose
        try:
            drawn=render.frame(index)[y:Y,x:X]
        finally:
            render.pose=original
        diff=np.max(np.abs(drawn.astype('i2')-previous),axis=2)
        footprint=cv.dilate((diff>1).astype('f4'),np.ones((9,9),np.uint8))
        matte=cv.GaussianBlur(footprint,(0,0),4)[...,None]
        old=im[y:Y,x:X].astype('i2')
        dark=(previous.max(2)<23)&(old.max(2)<23)
        grade=np.median((old-previous)[dark],axis=0) if np.any(dark) else 0
        adjusted=np.clip(drawn.astype('i2')+grade,0,255)
        weight=review.envelope(t,335.30,335.87,342.01,342.88)
        film.compose(im,box,adjusted,feather*matte*weight)
        return im
    return at

def language_handler(priority):
    from vector_art import GOLD, MINT, MUTED, arrow, dot, glow, line
    clock=json.loads((ROOT/'source-ref/final_clock.json').read_text())
    timings={'84':{'words':[dict(word='spanish',start=2.52),dict(word='barco',start=3.52)]}}
    colors=priority.COLORS
    kinds=priority.LAYOUT
    focus=priority.focus_map
    def chart(im,b,t,d,words):
        if b==84:
            # The Spanish neighborhood can be seen before the matching word is read.
            # Keep that direction as the one reveal, with the other rays available.
            for i,(name,root) in enumerate(zip(priority.STUDY,priority.FOCUS)):
                alpha=1. if not i else film.smooth(t,2.30,2.93)
                if alpha<.002:continue
                prim=1. if not i else film.smooth(t,3.43,3.89)
                word='boat' if not i else 'barco'
                tip=root+.62*priority.FANS['boatness']
                for direction,ray in priority.FANS.items():
                    if direction=='boatness':
                        if prim>.01:arrow(im,root,tip,GOLD*prim,4.1)
                    else:
                        arrow(im,root,root+.62*ray,np.asarray(colors[kinds[direction][2]])*.54*alpha,2.1)
                if alpha>.01:
                    dot(im,root,3.2,MINT*alpha)
                    priority.legible(im,name,root+[0,-182],30,alpha)
                if prim>.01:
                    priority.legible(im,word,tip+[12,-29],39,prim,GOLD)
                    glow(im,tip,35,GOLD,.20*prim)
                if i:priority.ceramic_hint(im,root+[0,132],prim*.80)
                else:priority.ceramic_hint(im,root+[0,132],.80)
            return priority.FOCUS[0],priority.FOCUS[0]+.62*priority.FANS['boatness']
        wide=film.smooth(t/d,.08,.56) if b==86 else 1.
        scale=.62+(.18-.62)*wide
        for j,label in enumerate(priority.STUDY):
            p=priority.FOCUS[j]*(1-wide)+priority.M[label]*wide
            tip=priority.fan(im,p,scale,1.,main=True,symbol=True)
            priority.legible(im,label,p+[-42*wide,-182*(1-wide)-57*wide],int(30-8*wide),1.)
            priority.legible(im,'boat' if j==0 else 'barco',tip+[12+29*wide,-29+10*wide],int(39-16*wide),1.,GOLD)
            if wide<.65:
                priority.ceramic_hint(im,p+[0,132],(1-film.smooth(wide,0,.55))*.80)
            if wide:
                line(im,priority.ORIGIN,p,MUTED*wide*.48)
                glow(im,tip,27,GOLD,.23*film.smooth(wide,.05,.48))
        # Open the secondary neighborhoods in a clear sweep, with individual
        # projections and subdued tips. The two demonstrated words stay primary.
        rest=[x for x in priority.M.items() if x[0] not in priority.STUDY]
        for i,(name,p) in enumerate(rest):
            phase=(t/d if b==86 else 1.)
            k=film.smooth(phase,.23+.039*i,.39+.039*i)
            if k<=.001:continue
            root=priority.ORIGIN+(p-priority.ORIGIN)*k
            line(im,priority.ORIGIN,root,MUTED*.43*k)
            angle=np.deg2rad((-19,-4,17,-12,12,22,-26,7,23,0)[i])
            rot=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
            for j,(direction,ray) in enumerate(priority.FANS.items()):
                length=.107+.029*np.sin((i+1)*.91+(j+1)*1.7)
                shade=np.asarray(colors[kinds[direction][2]])*.48*k
                arrow(im,root,root+rot@ray*length*k,shade,1.42)
            dot(im,root,2.4,MINT*.63*k)
            priority.legible(im,name,root+np.asarray(priority.MAP[name][1])*.72,18,k*.83)
        center=priority.FOCUS[0]*(1-wide)+priority.M['English']*wide
        return center,center+scale*priority.FANS['boatness']
    def at(im,t):
        b=next((b for b in (84,86,87) if clock[str(b)]['start']<=t<clock[str(b)]['end']),None)
        if b is None:return im
        scene=clock[str(b)]
        start,stop=scene['start'],scene['end']
        if b==87 and t-start>=2.32:return im
        priority.focus_map=chart
        try:
            f=priority.priority(b,t-start,stop-start,timings.get(str(b),{}),im)
        finally:
            priority.focus_map=focus
        if b==84:
            # Match the existing adjacent cut once both terms have landed.
            a=review.envelope(t,start+.18,start+.50,stop-.91,stop-.50)
        else:
            a=1.
        return cv.addWeighted(im,1-a,f,a,0) if a<1 else f
    return at

def apply_patches(specs, *, stem='approved-picture'):
    film.CURRENT=MASTER
    clips=[]
    for lo,hi,factory in specs:
        (a,_),(b,dts)=film.range_for(lo,hi)
        f=ROOT/f'{stem}-{a}.mp4'
        cached=a!=9988 and '--reuse' in sys.argv and f.exists()
        if not cached:
            action=factory()
            f=film.encode(24,f'{stem}-{a}',a,b,MASTER,lambda im,j:action(im,j/30))
        clips.append((a,b,dts,f))
    with av.open(MASTER) as src,av.open(TARGET,'w',options={'movflags':'+faststart'}) as out:
        video,audio=src.streams.video[0],src.streams.audio[0]
        streams=[out.add_stream_from_template(x) for x in (video,audio)]
        edit,after={},set()
        for a,b,dts,path in clips:
            after.add(dts)
            with av.open(path) as part:
                st=part.streams.video[0]
                for packet in part.demux(st):
                    if packet.dts is None:continue
                    if packet.is_keyframe:packet=film.parameter_sets(st,packet)
                    packet.pts+=a*film.TICKS
                    packet.dts+=a*film.TICKS
                    assert packet.dts not in edit
                    edit[packet.dts]=packet
        for packet in src.demux(video,audio):
            if packet.dts is None:continue
            i=int(packet.stream.index==audio.index)
            if not i:
                if packet.dts in edit:packet=edit.pop(packet.dts)
                elif packet.dts in after:packet=film.parameter_sets(video,packet)
            packet.stream=streams[i]
            out.mux(packet)
        assert not edit
    for stream in ('video','audio'):
        with av.open(MASTER) as src,av.open(TARGET) as published:
            s,t=[getattr(x.streams,stream)[0] for x in (src,published)]
            old_pts,new_pts=[],[]
            for p,q in zip_longest(src.demux(s),published.demux(t)):
                assert p is not None and q is not None and (p.dts,p.duration)==(q.dts,q.duration)
                if p.pts is None:continue
                old_pts.append(p.pts)
                new_pts.append(q.pts)
                if stream=='audio' or not any((a-2)*film.TICKS<=p.dts<=dts for a,b,dts,_ in clips):
                    assert (p.pts,bytes(p))==(q.pts,bytes(q))
            assert sorted(old_pts)==sorted(new_pts)
            print(stream,len(new_pts),flush=True)

if __name__=='__main__':
    render,priority=load_computer()
    specs=[(28.29,31.15,lambda:lamp)]
    specs.extend((x[0],x[-1],lambda x=x,y=y:resample_camera(x,y)) for x,y in CAMERA)
    specs.extend([(335.30,342.89,lambda:origin_handler(render)),
                  (556.89,562.90,lambda:language_handler(priority)),
                  (570.70,578.96,lambda:language_handler(priority))])
    apply_patches(specs)
