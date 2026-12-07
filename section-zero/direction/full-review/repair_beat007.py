"""Restore the original Beat 007 performance with one term substituted."""
from pathlib import Path
import argparse, subprocess as sp
import av
import numpy as np
from scipy.io import wavfile

S=48000
BYTES=2*4
PACK=1024
START=1120*PACK
STOP=1464*PACK
OLD=(28.714,29.435)
DONOR=(598.720,599.490)

def ff(*args,**kw):
    return sp.run(['ffmpeg','-v','error','-nostdin',*map(str,args)],check=True,**kw)

def decode(path,until):
    data=ff('-i',path,'-t',until,'-map','0:a','-ac','2','-ar',S,'-f','f32le','-',stdout=sp.PIPE).stdout
    return np.frombuffer(data,'<f4').reshape(-1,2).copy()

def prepare(current,approved,output):
    source,begin,finish=current,*DONOR
    donor=ff('-i',source,'-map','0:a','-af',f'atrim=start={begin}:end={finish},asetpts=PTS-STARTPTS',
       '-ac','2','-ar',S,'-f','f32le','-',stdout=sp.PIPE).stdout
    target_a,target_b=(round(t*S) for t in OLD)
    duration=(target_b-target_a)/S-.023
    tempo=(len(donor)/BYTES/S)/duration
    result=ff('-f','f32le','-ar',S,'-ac',2,'-i','-','-af',f'atempo={tempo:.8f}',
              '-f','f32le','-',input=donor,stdout=sp.PIPE).stdout
    patch=np.frombuffer(result,'<f4').reshape(-1,2).copy()
    bed=decode(approved,31.25)
    current_line=decode(current,32.)
    a,b=target_a,target_b
    # Room tone comes from the adjacent pause in the same approved take.
    quiet=bed[round(26.50*S):round(26.70*S)]
    base=np.tile(quiet,(1+(b-a)//len(quiet),1))[:b-a].copy()
    pre=400
    n=min(len(patch),b-a-pre-150)
    patch=patch[:n]
    ramp=np.linspace(0,1,330,dtype='f4')[:,None]
    patch[:len(ramp)]*=ramp
    patch[-len(ramp):]*=ramp[::-1]
    base[pre:pre+n]=patch*.88
    # Blend the edges of the term into the original take's adjacent consonants.
    edge=160
    fade=np.linspace(0,1,edge,dtype='f4')[:,None]
    base[:edge]=base[:edge]*fade+bed[a:a+edge]*(1-fade)
    base[-edge:]=base[-edge:]*(1-fade)+bed[b-edge:b]*fade
    bed[a:b]=base

    block=current_line[START:STOP].copy()
    old=bed[START:STOP]
    assert len(block)==len(old)
    k=1200
    ramp=np.linspace(0,1,k,dtype='f4')[:,None]
    revised=old.copy()
    revised[:k]=revised[:k]*ramp+block[:k]*(1-ramp)
    revised[-k:]=revised[-k:]*(1-ramp)+block[-k:]*ramp
    wavfile.write(output,S,revised)
    return output

def install(movie,patch,out):
    transport=out.with_name('beat007-patch.m4a')
    ff('-y','-i',patch,'-c:a','aac','-b:a','256k',transport)
    with av.open(movie) as original,av.open(transport) as replacement,av.open(out,'w',options={'movflags':'+faststart'}) as dst:
        v,a=original.streams.video[0],original.streams.audio[0]
        ra=replacement.streams.audio[0]
        assert a.codec_context.extradata==ra.codec_context.extradata
        outs=[dst.add_stream_from_template(v),dst.add_stream_from_template(a)]
        packets={}
        for p in replacement.demux(ra):
            if p.pts is not None and p.pts>=0 and p.pts+START<STOP:
                p.pts+=START
                p.dts+=START
                packets[p.pts]=p
        assert list(packets)==list(range(START,STOP,PACK))
        for p in original.demux(v,a):
            if p.dts is None:continue
            i=int(p.stream.index==a.index)
            if i and p.pts in packets:p=packets.pop(p.pts)
            p.stream=outs[i]
            dst.mux(p)
        assert not packets

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('current',type=Path)
    arg.add_argument('approved',type=Path)
    arg.add_argument('output',type=Path)
    opt=arg.parse_args()
    tmp=opt.output.with_name('beat007-patch.wav')
    prepare(opt.current,opt.approved,tmp)
    install(opt.current,tmp,opt.output)
