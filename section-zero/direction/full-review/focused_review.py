"""Apply confirmed Direction fixes and render two like-for-like title cue samples."""
from pathlib import Path
import subprocess as sp
from fractions import Fraction
import av
import cv2 as cv
import numpy as np

from repair_opening import parameter_sets
cv.setNumThreads(1)
ROOT=Path(__file__).resolve().parent
CURRENT=ROOT/'Section-Zero-Direction-Full-Review-Cut.mp4'
APPROVED=ROOT/'approved.mp4'
PRIOR=ROOT/'prior.mp4'
FPS=30
TICKS=512
SHAPE=(720,1280,3)

def ff(*args, **kw):
    return sp.run(['ffmpeg','-v','error','-nostdin',*map(str,args)],check=True,**kw)

def frames(path,start,count):
    data=ff('-ss',f'{start/FPS:.9f}','-i',path,'-an','-frames:v',count,
            '-pix_fmt','bgr24','-f','rawvideo','-',stdout=sp.PIPE).stdout
    out=np.frombuffer(data,np.uint8).reshape(-1,*SHAPE)
    assert len(out)==count,(path,start,count,len(out))
    return out

def smooth(t,a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return float(x*x*(3-2*x))

def box_weight(h,w,margin):
    x=np.arange(w)
    y=np.arange(h)
    d=np.minimum(np.minimum(x,x[::-1])[None,:],np.minimum(y,y[::-1])[:,None])
    return np.clip(d/margin,0,1)[...,None]

def compose(im,roi,source,weight):
    x,y,X,Y=roi
    tile=im[y:Y,x:X]
    tile[:]=np.uint8(np.clip(np.rint(tile*(1-weight)+source*weight),0,255))

def keyframes(path):
    with av.open(path) as m:
        st=m.streams.video[0]
        return [(p.pts//TICKS,p.dts) for p in m.demux(st) if p.is_keyframe and p.pts is not None]

def range_for(a,b):
    k=keyframes(CURRENT)
    return max(x for x in k if x[0]<=round(a*FPS)),min(x for x in k if x[0]>=round(b*FPS))

def encode(p,name,start,stop,src,handler):
    target=ROOT/(name+'.mp4')
    with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720',
                   '-r','30','-i','pipe:0','-an','-c:v','libx264','-crf','15','-preset','veryfast',
                   '-threads','4','-bf','2','-g','250','-sc_threshold','0','-x264-params','sps-id=1:repeat-headers=1','-vf','scale=out_color_matrix=bt709',
                   '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                   '-video_track_timescale','15360',str(target)],stdin=sp.PIPE) as enc:
        for i in range(start,stop,p):
            batch=frames(src,i,min(p,stop-i))
            for j,base in enumerate(batch,i):
                enc.stdin.write(handler(base.copy(),j).tobytes())
        enc.stdin.close()
        assert enc.wait()==0
    return target

def foot_patch(start,stop):
    # The preview frame and stage drawing agree on the warm speedboat contact
    # point. The cool houseboat contact is just beside it and stays distinct.
    roi=(448,572,509,628)
    x,y,X,Y=roi
    restore_a,restore_b=round(250.62*FPS),round(256.55*FPS)
    clean=frames(APPROVED,restore_a-101,restore_b-restore_a)[:,y:Y,x:X].copy()
    mix=box_weight(Y-y,X-x,10)
    rim=np.zeros((Y-y,X-x),np.uint8)
    cv.ellipse(rim,(477-x,601-y),(9,5),0,0,360,255,2,cv.LINE_AA)
    outer=np.zeros_like(rim)
    cv.ellipse(outer,(477-x,601-y),(9,5),0,0,360,255,4,cv.LINE_AA)
    def apply(im,j):
        t=j/FPS
        if restore_a<=j<restore_b:
            strength=smooth(t,250.62,250.81)*(1-smooth(t,256.34,256.55))
            compose(im,roi,clean[j-restore_a],mix*strength)
        a=smooth(t,245.02,245.37)*(1-smooth(t,253.83,254.40))
        if a:
            compose(im,roi,np.array([233,242,246]),outer[...,None]/255*a*.78)
            compose(im,roi,np.array([27,77,143]),rim[...,None]/255*a)
        return im
    return encode(36,'fixed-foot',start,stop,CURRENT,apply)

def title_patch(start,stop):
    # This is the exact prior concept-map patch before the title was added.
    roi=(505,40,777,103)
    x,y,X,Y=roi
    a,b=round(520.33*FPS),round(526.41*FPS)
    prior_offset=9236
    clean=frames(PRIOR,a-prior_offset,b-a)[:,y:Y,x:X].copy()
    weight=box_weight(Y-y,X-x,11)
    def apply(im,j):
        if a<=j<b:
            t=j/FPS
            level=smooth(t,520.33,520.47)*(1-smooth(t,526.26,526.41))
            compose(im,roi,clean[j-a],weight*level)
        return im
    return encode(36,'fixed-title',start,stop,CURRENT,apply)

def fixed_full():
    spans=[]
    for lo,hi,method in [(244.90,256.55,foot_patch),(520.33,526.41,title_patch)]:
        (a,da),(b,db)=range_for(lo,hi)
        spans.append((a,da,b,db,method(a,b)))
    target=ROOT/'Section-Zero-Checks-01-Full-Cut.mp4'
    with av.open(CURRENT) as src, av.open(target,'w',options={'movflags':'+faststart'}) as out:
        sv,sa=src.streams.video[0],src.streams.audio[0]
        v=out.add_stream_from_template(sv)
        a=out.add_stream_from_template(sa)
        streams=(v,a)
        edits={}
        first_after=set()
        for l,dl,r,dr,f in spans:
            with av.open(f) as part:
                vp=part.streams.video[0]
                first=True
                for pkt in part.demux(vp):
                    if pkt.dts is None:continue
                    if first:
                        pkt=parameter_sets(vp,pkt)
                        first=False
                    pkt.pts+=l*TICKS
                    pkt.dts+=l*TICKS
                    edits[pkt.dts]=pkt
                first_after.add(dr)
        n=0
        for pkt in src.demux(sv,sa):
            if pkt.dts is None:continue
            i = int(pkt.stream.index==sa.index)
            if i==0:
                if pkt.dts in edits:
                    pkt=edits.pop(pkt.dts)
                    n+=1
                elif pkt.dts in first_after:
                    pkt=parameter_sets(sv,pkt)
            pkt.stream=streams[i]
            out.mux(pkt)
        assert not edits
        assert n==sum(r-l for l,_,r,_,_ in spans)
    print('updated spans',[(l,r) for l,_,r,_,_ in spans],flush=True)
    return target

def cue_options():
    # Both versions match the same title, onset, underlying motion and audio.
    # The only intended difference is whether light stays on the glass or spills.
    name=(523,196,816,257)
    bulb=(886,158,978,303)
    baseline=frames(CURRENT,round(24.3*FPS),1)[0]
    prop=frames(CURRENT,round(29.68*FPS),1)[0]
    x,y,X,Y=name
    clear_title=baseline[y:Y,x:X].copy()
    named=prop[y:Y,x:X].copy()
    values=named.astype('f4')
    saturation=(values[:,:,2]-values[:,:,0])
    lettering=np.clip((values.mean(2)-108)/51,0,1)*np.clip((66-saturation)/45,0,1)
    named[:]=np.clip(values+lettering[...,None]*np.array([-24,8,28]),0,255)
    wt=box_weight(Y-y,X-x,9)
    x,y,X,Y=bulb
    empty_bulb=baseline[y:Y,x:X].copy()
    lit_bulb=prop[y:Y,x:X].copy()
    wb=box_weight(Y-y,X-x,9)
    gx,gy=np.meshgrid(np.arange(856,1010),np.arange(154,303))
    distance=(gx-934)**2+(gy-222)**2

    l,r=round(23.9*FPS),round(31.80*FPS)
    for design in ('A','B'):
        def fn(im,j):
            t=j/FPS
            # The old baked assets are absent until their original entrance.
            # Recover the same set beneath them when they would conflict.
            alpha=smooth(t,24.60,25.00)*(1-smooth(t,30.95,31.64))
            opacity=smooth(t,25.40,25.79)*alpha
            compose(im,name,clear_title,wt*alpha)
            compose(im,bulb,empty_bulb,wb*alpha)
            compose(im,name,named,wt*opacity)
            compose(im,bulb,lit_bulb,wb*opacity)
            roi=(856,154,1010,303)
            falloff=np.exp(-distance/(2*(10 if design=='A' else 23)**2))
            radius=box_weight(149,154,17)[...,0]
            amount=falloff*radius*opacity*(.47 if design=='A' else .31)
            compose(im,roi,np.array([91,197,255]),amount[...,None])
            return im
        picture=encode(36,'bulb-picture-'+design,l,r,CURRENT,fn)
        ff('-y','-i',picture,'-ss',f'{l/FPS:.9f}','-i',CURRENT,'-t',f'{(r-l)/FPS:.9f}',
           '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k',
           '-movflags','+faststart',ROOT/('Section-Zero-Bulb-'+design+'.mp4'))
    print('Built matched A/B options',flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='fix':fixed_full()
    elif sys.argv[1]=='options':cue_options()
