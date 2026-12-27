"""Rebuild the Unit 5 R4 voice insert at 48 kHz. Use Python 3.10+, NumPy, SciPy and FFmpeg.
The original program and two aligned voice takes are local. This operation does not generate speech.
"""
from pathlib import Path
import tempfile,subprocess,hashlib,json,re,struct
import numpy as np
from scipy import ndimage as ndi,signal as sig

HERE=Path(__file__).resolve().parent
RATE=48000
N=5177600
FF=['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1']
def pcm(path,ch=2):
    raw=subprocess.check_output(FF+['-i',str(path),'-ar','48000','-ac',str(ch),'-f','f32le','-'])
    return np.frombuffer(raw,np.float32).reshape(-1,ch)
def idx(t):
    return int(round(t*RATE))
def smooth(a,width):
    for _ in range(3):a=ndi.uniform_filter1d(a,width)
    return a

def remove_old(y,x):
    # The prior voice master was cut in three places. These are the second
    # and third portions in the film, aligned on their original sample grid.
    base=y.copy()
    for low,high,offset in [(1.98,3.92,58.41),(3.92,6.49,59.11666666666667)]:
        a,b,p=idx(low),idx(high),idx(offset)
        old=x[a:b].astype(np.float64)
        mix=base[a+p:b+p].mean(1).astype(np.float64)
        # Match the existing dynamics locally before subtracting the center voice.
        power=smooth(old*old,432)
        gains=(smooth(mix*old,432)+.0001082)/(power+.0001)
        voice=old*np.clip(gains,.82,1.11)
        # Reduce residual encoder noise only where the removed voice had energy.
        mid=mix-voice
        options=dict(nperseg=2048,noverlap=1792,fs=RATE)
        f,t,V=sig.stft(voice,**options)
        _,_,M=sig.stft(mid,**options)
        _,_,S=sig.stft((base[a+p:b+p,0]-base[a+p:b+p,1])*.5,**options)
        mask=np.minimum(1,(.38*np.abs(S)+.000006)/np.maximum(np.abs(M),1e-8))
        weight=np.minimum(1,ndi.maximum_filter(np.abs(V),size=(3,3))/.0003)
        taper=np.clip((f[:,None]-220.)/500.,.35,1.)
        reduction=ndi.gaussian_filter((1.-mask)*weight*taper,(.6,.65))
        # Favor sustained partials of the underlying bed over brief encoder transients.
        corrected=M*(1.-reduction)
        floor=ndi.median_filter(np.abs(corrected),size=(1,25))
        guard=np.minimum(1.,(1.5*floor+.000001)/np.maximum(1.e-8,np.abs(corrected)))
        _,clean=sig.istft(corrected*guard,**options)
        base[a+p:b+p]+=(clean[:len(mid)]-mix)[:,None]
    # Soften AAC transients left by the old stressed vowel during the new breath.
    a,b=idx(63.47),idx(63.97)
    fragment=base[a:b,:]
    w=np.sin(np.pi*np.clip(np.arange(b-a)/idx(.09),0,1)/2)**2
    w*=w[::-1]
    low=sig.sosfiltfilt(sig.butter(4,1120,fs=RATE,output='sos'),fragment,axis=0)
    fragment+=(low-fragment)*w[:,None]
    return base

def prepare(take):
    # Shorten breath gaps in the new take without removing any spoken sounds.
    for low,high in ((4.760,4.892),(3.992,4.126),(1.175,1.307)):
        a,b=idx(low),idx(high)
        assert np.max(np.abs(take[a:b]))<.015
        f=np.linspace(0,1,480)
        take=np.concatenate((take[:a],take[a:a+480]*(1-f)+take[b:b+480]*f,take[b+480:]))
    out=subprocess.check_output(FF+['-ar','48000','-ac','1','-f','f32le','-i','-','-af','atempo=1.075','-f','f32le','-'],input=take.astype('<f4').tobytes())
    a=np.frombuffer(out,'<f4').copy()
    a[:960]*=np.linspace(0,1,960)
    a[-960:]*=np.linspace(1,0,960)
    # Limit brief peaks using a short gain envelope common to both channels.
    v=.982*a
    gain=np.minimum(1.,.772/np.maximum(1e-6,ndi.maximum_filter1d(abs(v),idx(.046))))
    return v*smooth(gain,idx(.012))

def mix():
    z=pcm(HERE/'previous.m4a')[:N]
    bed=remove_old(z,pcm(HERE/'original.wav',1).ravel())
    v=prepare(pcm(HERE/'line.wav',1).ravel())
    a=idx(60.155)
    out=bed.copy()
    out[a:a+len(v)]+=v[:,None]
    return z,bed,out

def packets(audio):
    # This project uses a single AAC-LC track. Its sample sizes are in stsz.
    pos=audio.index(b'stsz')+8
    assert struct.unpack_from('>II',audio,pos)==(0,5058)
    sizes=np.frombuffer(audio,dtype='>u4',count=5058,offset=pos+8)
    start=audio.index(b'mdat')+4
    ends=np.r_[0,np.cumsum(sizes,dtype=np.int64)]+start
    assert ends[-1]==len(audio)
    return ends,[audio[a:b] for a,b in zip(ends,ends[1:])]

def splice(program,updated):
    # AAC priming at the front of the original remains untouched. Give the
    # replacement encoder a second of handle at each end and discard it.
    frames=1024
    first,last=2808,3091
    pre=first-48
    samples=updated[pre*frames:(last+48)*frames]
    params=['-ar','48000','-ac','2','-f','f32le','-i','-','-c:a','aac',
            '-b:a','256k','-f','adts','-']
    new=subprocess.check_output(FF+params,input=np.asarray(samples,'<f4').tobytes())
    adts=[];i=0
    while i<len(new):
        assert new[i]==255 and new[i+1]&0xf1==0xf1
        n=(new[i+3]&3)*2048+new[i+4]*8+(new[i+5]>>5)
        adts.append(new[i+7:i+n]);i+=n
    assert len(adts)==last-first+97
    offsets,units=packets(program)
    a,b=first+1,last+1
    units[a:b]=adts[49:-48]
    header=bytearray(program[:offsets[0]])
    sizes=np.array([len(s) for s in units],dtype='>u4')
    updated_offsets=np.r_[0,np.cumsum(sizes,dtype=np.int64)]+len(header)
    sizes_at=program.index(b'stsz')+16
    header[sizes_at:sizes_at+sizes.nbytes]=sizes.tobytes()
    # Retain the old chunk boundaries and timeline. Only file offsets change.
    table=program.index(b'stco')+8
    count=struct.unpack_from('>I',program,table)[0]
    for idx_ in range(count):
        pos=table+4+idx_*4
        past=struct.unpack_from('>I',program,pos)[0]
        packet=int(np.searchsorted(offsets,past))
        assert offsets[packet]==past
        struct.pack_into('>I',header,pos,updated_offsets[packet])
    struct.pack_into('>I',header,len(header)-8,int(sizes.sum())+8)
    return header+b''.join(units),a,b

def main():
    source=HERE/'previous.m4a'
    previous=source.read_bytes()
    old,_,new=mix()
    result,a,b=splice(previous,new)
    target=HERE.parent/'R4'/'Unit-05A.m4a'
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/target.name
        path.write_bytes(result)
        old_pk=packets(previous)[1]
        new_pk=packets(result)[1]
        assert old_pk[:a]==new_pk[:a] and old_pk[b:]==new_pk[b:]
        check=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
        assert int(check['duration_ts'])==N and check['time_base']=='1/48000' and int(check['channels'])==2
        actual=pcm(path)[:N]
        assert np.array_equal(old[:(a-1)*1024],actual[:(a-1)*1024])
        assert np.array_equal(old[(b+1)*1024:],actual[(b+1)*1024:])
        assert np.max(np.abs(actual))<1.
        print('Original AAC packets kept',a+len(old_pk)-b,'of',len(old_pk))
        print('Edited packet interval in seconds',(a-1)*1024/RATE,(b-1)*1024/RATE)
        print('Rebuilt SHA-256',hashlib.sha256(result).hexdigest())
        target.write_bytes(result)
if __name__=='__main__':
    main()
