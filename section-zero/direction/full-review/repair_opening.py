"""Restore Beat 001 audio and remove MEANING from the original tabletop."""
import argparse
from pathlib import Path
import subprocess as sp
from fractions import Fraction
import av
import numpy as np

FRAMES = 250                 # Original first video random access point after the graphic.
VOICE_END = 247*1024         # AAC frame in room tone before Beat 002.
SHAPE = (720,1280,3)

def run(*args, **kw):
    return sp.run(['ffmpeg','-v','error','-nostdin',*map(str,args)],check=True,**kw)

def make_picture(current, path):
    raw = run('-i',current,'-map','0:v','-frames:v',FRAMES,'-pix_fmt','bgr24',
              '-f','rawvideo','-',stdout=sp.PIPE).stdout
    frames = np.frombuffer(raw,np.uint8).reshape(FRAMES,*SHAPE)
    assert len(frames) == FRAMES
    # The original camera, lighting and table are stationary during the prop.
    # Borrow the same table pixels before MEANING enters, clear of other props.
    x0,y0,x1,y1 = 750,506,1140,720
    plate = np.median(frames[119:124,y0:y1,x0:x1,:],axis=0).astype('float32')
    x = np.arange(x1-x0)
    y = np.arange(y1-y0)
    edge = np.minimum(np.minimum(x,x[::-1])[None,:],y[:,None])
    weight = np.clip(edge / 18,0,1)[...,None]
    args = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720',
            '-r','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','15',
            '-threads','6','-bf','2','-g','250','-sc_threshold','0','-vf','scale=out_color_matrix=bt709',
            '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-video_track_timescale','15360',str(path)]
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for i, original in enumerate(frames):
            frame = original.copy()
            if 123 <= i < 197:
                fade = np.clip(min((i-123)/4,(196-i)/9),0,1)
                alpha = weight*fade
                window = frame[y0:y1,x0:x1]
                window[:] = np.rint(window*(1-alpha)+plate*alpha)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('Opening encoder failed')

def parameter_sets(stream, packet):
    data = stream.codec_context.extradata
    size = (data[4]&3)+1
    at = 6
    out = bytearray()
    for count in (data[5]&31, None):
        if count is None:
            count = data[at]
            at += 1
        for _ in range(count):
            n = int.from_bytes(data[at:at+2],'big')
            at += 2
            out.extend(n.to_bytes(size,'big'))
            out.extend(data[at:at+n])
            at += n
    result=av.Packet(bytes(out)+bytes(packet))
    result.pts=packet.pts
    result.dts=packet.dts
    result.duration=packet.duration
    result.time_base=packet.time_base
    result.is_keyframe=packet.is_keyframe
    return result

def packets(container, stream):
    return (p for p in container.demux(stream) if p.dts is not None)

def repaired(current,approved,prefix,output):
    with av.open(current) as movie, av.open(approved) as original, av.open(prefix) as intro:
        old_v,old_a=movie.streams.video[0],movie.streams.audio[0]
        new_v=intro.streams.video[0]
        base_a=original.streams.audio[0]
        assert old_a.codec_context.extradata==base_a.codec_context.extradata
        assert old_v.time_base==new_v.time_base==Fraction(1,15360)
        opening=[]
        for i,p in enumerate(packets(intro,new_v)):
            opening.append((parameter_sets(new_v,p) if i==0 else p,0))
        assert len(opening)==FRAMES
        for p in packets(original,base_a):
            if p.pts>=VOICE_END: break
            opening.append((p,1))
        with av.open(output,'w',options={'movflags':'+faststart'}) as mux:
            vs=mux.add_stream_from_template(old_v)
            avs=mux.add_stream_from_template(old_a)
            streams=(vs,avs)
            opening.sort(key=lambda p:p[0].dts*p[0].time_base)
            def write(p,i):
                p.stream=streams[i]
                mux.mux(p)
            j=0
            first=True
            for p in movie.demux(old_v,old_a):
                if p.dts is None: continue
                i=0 if p.stream.index==old_v.index else 1
                if i==0 and p.dts<(FRAMES-2)*512: continue
                if i==1 and p.pts<VOICE_END: continue
                while j<len(opening) and opening[j][0].dts*opening[j][0].time_base<=p.dts*p.time_base:
                    write(*opening[j])
                    j+=1
                if i==0 and first:
                    assert p.pts==FRAMES*512 and p.is_keyframe
                    p=parameter_sets(old_v,p)
                    first=False
                write(p,i)
            assert j==len(opening)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for argument in ('current','approved','prefix','output'):
        p.add_argument(argument,type=Path)
    a=p.parse_args()
    make_picture(a.current,a.prefix)
    repaired(a.current,a.approved,a.prefix,a.output)


# Opening review rule
# The approved Beat 001 reading is the reference. The “back” comment is
# demonstrated by the existing lookup beat. A graphic-only change requires
# a rendered-frame check across each occurrence, separate from transcript QA.
