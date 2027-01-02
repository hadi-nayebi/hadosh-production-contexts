"""Rebuild the continuous music and dialogue stems from the furnished recordings.
The gain editor uses their lossless renders. Rebuilding stems requires NumPy and SciPy.
"""
import argparse, json, hashlib, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from scipy import signal, ndimage
from mix import HERE, clock, read, require, verify_media, read_pcm, digest

RATE = 48000
N = clock()[2]
OFF = 3534662
MUSIC = 'media/Workshop.mp3'
BED = 'media/Bed.flac'
VOICE = 'media/Narration.flac'
MIX = 'media/Continuous.flac'
EARLY = 8246400
LATE = 13302400


def decode(key,start,stop,ch=2):
    return read_pcm(verify_media(key),start,stop,'f32le',ch)


def ramp(n):
    return np.sin(np.linspace(0,np.pi/2,n,dtype='f'))**2


def render(path,pcm):
    args=['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-y',
          '-f','s16le','-ar','48000','-ac',str(pcm.shape[1]),'-i','-',
          '-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact',
          '-c:a','flac','-compression_level','5',str(path)]
    sp.run(args,input=pcm.tobytes(),check=True)


def remove_reference(program,ref):
    """Complex centre-channel response estimated in isolated held notes of the old AAC.
    Cancel that response in overlapping windows. The soft residual mask is dominated
    by the known recording, so exposed speech consonants are left alone.
    """
    nfft=4096
    freq=np.fft.rfftfreq(nfft,1/RATE)
    hz=[0,25,42,55,70,85,110,135,180,240,300,380,500,700,1050,1500,2100,2800,4300,6000,9000,14000,24000]
    re=[0,0,5,18,36,41,48,51,54,56,57,57,58,59,61,62,59,53,35,20,0,0,0]
    im=[0,-5,-48,-58,-47,-41,-32,-26,-17,-11,-6,0,5,11,19,24,27,32,43,47,48,38,0]
    H=((np.interp(freq,hz,re)+1j*np.interp(freq,hz,im))*.001).astype('complex64')[:,None]
    p=dict(nperseg=nfft,noverlap=3*nfft//4)
    A=signal.stft(ref,**p)[2]*H
    B=signal.stft(program,**p)[2]
    R=B-A
    # Preserve uncontaminated speech. Smooth the low-level correction across nearby bins.
    floor=ndimage.gaussian_filter(abs(A),(.85,1.15))
    m=abs(R)**2/(abs(R)**2+(.58*floor)**2+2.e-13)
    residual=R*ndimage.gaussian_filter(m,(.42,.48))
    return signal.istft(residual,**p)[1][:len(program)]


def recover(old,raw):
    ref=raw[2849862:2849862+EARLY].copy()
    for cut,end,shift in [(391200,411840,2977862),(4044624,4060608,OFF)]:
        ref[cut:end]*=1-ramp(end-cut)
        ref[cut:end]+=raw[shift+cut:shift+end]*ramp(end-cut)
        ref[end:]=raw[shift+end:shift+EARLY]
    # Match the louder return pickup and the inherited exit before subtraction.
    for a,b,k in [(4044624,4128000,[[84.263,1.],[84.8,1.52],[85.93,1.52],[86,1.]]),
                  (8083200,EARLY,[[168.4,1.],[170.5,.31],[171.8,0.]])]:
        ref[a:b]*=np.interp(np.arange(a,b)/RATE,*zip(*k))
    out=np.empty(EARLY,'f')
    for i in range(0,EARLY,8*RATE):
        j=min(EARLY,i+8*RATE)
        l=max(0,i-8192)
        h=min(EARLY,j+8192)
        out[i:j]=remove_reference(old[l:h],ref[l:h])[i-l:j-l]
    # Silence only the known score-only handles. Keep all voice attack and release.
    for a,b in [(0,.66),(8.09,8.93),(84.31,85.17),(113.29,113.486),(118.154,118.46),(170.62,171.8)]:
        a,b=round(a*RATE),round(b*RATE)
        if a: out[a-2400:a]*=1-ramp(2400)
        if b!=EARLY: out[b:b+1440]*=ramp(1440)
        out[a:b]=0
    out[5447328:5671392]=decode('media/Purpose-voice.flac',0,224064,1)[:,0]
    return out


def quantize(x):
    y=np.rint(x*32768.)
    require(y.max()<=32767 and y.min()>=-32768,'PCM would clip')
    return y.astype('<i2')


def dialogue():
    v=np.empty((N,1),'<i2')
    old=decode('media/Approved.flac',0,EARLY).mean(1)
    raw=decode(MUSIC,0,OFF+EARLY).mean(1)
    v[:EARLY,0]=quantize(recover(old,raw))
    for i,j,name in [(EARLY,LATE,'Homes'),(LATE,N,'Sphere')]:
        v[i:j]=quantize(decode('media/'+name+'-voice.flac',0,j-i,1))
    return v


def bed():
    source=decode(MUSIC,OFF,OFF+N).copy()
    # Compress changes in score density with slow, non-speech-driven automation.
    block=4800
    n=N//block
    env=np.empty(n)
    for i in range(n):
        x=source[i*block:(i+1)*block]
        env[i]=(x*x).mean()
    profile=10*np.log10(np.maximum(1e-11,ndimage.gaussian_filter1d(env,18)))
    db=ndimage.gaussian_filter1d(np.clip(-24.2-.72*(profile+19.2),-29.2,-17.9),7)
    xp=(np.arange(n)+.5)*block
    for i in range(0,N,RATE):
        j=min(N,i+RATE)
        gain=10**(np.interp(np.arange(i,j),xp,db)/20.)
        source[i:j]*=gain[:,None]
    # Let the last note of the supplied recording ring into its quietest release.
    # Four diffuse stereo reflections, no note synthesis or transport change.
    start=round(180*RATE)
    end=round(189*RATE)
    room=source[start:end].copy()
    tail=np.zeros_like(room)
    for seconds,weight,stereo in [(1.717,.37,1),(2.173,.34,-1),(2.863,.28,1),(3.437,.25,-1)]:
        d=round(RATE*seconds)
        tail[d:]+=room[:-d,::stereo]*weight
    w=np.r_[ramp(round(4.9*RATE)),np.ones(round(.8*RATE)),1-ramp(round(3.3*RATE))]
    source[start:end]+=w[:,None]*tail
    # Preserve Chapter One's outgoing ring at frame 1. Its music has a different phase.
    # Carry the tail over the continuous new bed, with a short original PCM handle.
    t=round(2.45*RATE)
    left=decode(MUSIC,11713934,11713934+t)*.057
    b=round(.39*RATE)
    head=decode('media/Approved.flac',0,b)
    f=ramp(b)[:,None]
    left[:b]=head*(1-f)+left[:b]*f
    z=ramp(t)[:,None]*(np.pi/2)
    source[:t]=np.cos(z)*left+np.sin(z)*source[:t]
    # Match the following chapter's clock, waveform and gain at the outbound edge.
    tail=RATE*2
    right=decode(MUSIC,OFF+N-tail,OFF+N)
    g=np.interp(np.arange(-tail,0)/RATE,[-2,-1,-.7,-.5,-.25,0],[.071,.074,.074,.073,.065,.0579])
    f=ramp(tail)[:,None]
    source[-tail:]=source[-tail:]*(1-f)+right*g[:,None]*f
    return quantize(source)


def make(folder):
    voice=dialogue()
    print('Voice range',int(voice.min()),int(voice.max()),flush=True)
    render(folder/VOICE,voice)
    music=bed()
    render(folder/BED,music)
    total=np.empty_like(music)
    for i in range(0,N,RATE):
        s=slice(i,i+RATE)
        block=voice[s].astype('i4')+music[s]
        require(block.min()>=-32768 and block.max()<=32767,'Master would clip')
        total[s]=block
    print('Master range',int(total.min()),int(total.max()),flush=True)
    render(folder/MIX,total)
    return hashlib.sha256(memoryview(total)).hexdigest()


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/'media').mkdir()
        h=make(root)
        doc=read('stems.json')
        require(h==doc['pcm_sha256'],'Source render changed')
        for item in [VOICE,BED,MIX]:
            rebuilt=read_pcm(root/item,0,N,channels=1 if item==VOICE else 2)
            original=read_pcm(verify_media(item),0,N,channels=rebuilt.shape[1])
            require(np.array_equal(original,rebuilt),f'Changed PCM in {item}')
        print('Matched all lossless stem samples and chapter master',h)
