"""Render the supplied Chapter 2 score on the expanded 30 fps chapter clock.
Run python makebed5.py 780 from the project root. The single performance
remains at its original speed, with its exit tied to the original sample.
"""
from pathlib import Path
import hashlib, json, subprocess as sp, sys, os, tempfile
import numpy as np
from scipy import ndimage
ROOT=Path(__file__).resolve().parent
MUSIC=ROOT/'prior5/sound/media/Workshop.mp3'
PRIOR=ROOT/'r2/sound/media/Bed.flac'
DEST=ROOT/'final5/sound/Bed.flac'
PROOF=ROOT/'final5/qa/bed.json'
R=48000
BASE=11608*1600
ORIGIN=3534662
STOP=ORIGIN+BASE

def pcm(path,a,b,kind='s16le'):
    v=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(path),
          '-map','0:a:0','-af',f'atrim=start_sample={a}:end_sample={b}','-f',kind,'-'])
    return np.frombuffer(v,dtype='<i2' if kind=='s16le' else '<f4').reshape(b-a,2)

def digest(x):
    return hashlib.sha256(memoryview(x)).hexdigest()

def ramp(n):
    return np.sin(np.linspace(0,np.pi/2,n,dtype='f'))**2

def envelope(source,delay):
    # Identical gain rule to sound/rebuild.py. Align the 100 ms grid with
    # the source, including when the added time has a partial 100 ms block.
    block=4800
    skip=delay%block
    n=(len(source)-skip)//block
    env=np.empty(n)
    for i in range(n):
        x=source[skip+i*block:skip+(i+1)*block]
        env[i]=(x*x).mean()
    profile=10*np.log10(np.maximum(1e-11,ndimage.gaussian_filter1d(env,18)))
    db=ndimage.gaussian_filter1d(np.clip(-24.2-.72*(profile+19.2),-29.2,-17.9),7)
    return skip+(np.arange(n)+.5)*block,db

def render(extra):
    count=(12244+extra)*1600
    delay=count-BASE
    start=STOP-count
    assert delay>=0 and start>=0
    assert digest(MUSIC.read_bytes())=='bd790d65a86d6d8cbf12058e22f1b5c1d1b2e48433bbfeb807edea9d20235dc5'
    assert digest(PRIOR.read_bytes())=='f593eff659acd428019c3b07405638dd19688d703b2330d80eec87539bf9ff38'
    raw=pcm(MUSIC,start,STOP,'f32le')
    bed=raw.copy()
    old=pcm(PRIOR,0,BASE)
    xp,db=envelope(raw,delay)
    for i in range(0,count,R):
        j=min(count,i+R)
        bed[i:j]*=(10**(np.interp(np.arange(i,j),xp,db)/20.))[:,None]
    # The source's quiet release gets exactly the same stereo reflections.
    lo,hi=delay+180*R,delay+189*R
    room=bed[lo:hi].copy()
    tail=np.zeros_like(room)
    for seconds,weight,stereo in [(1.717,.37,1),(2.173,.34,-1),(2.863,.28,1),(3.437,.25,-1)]:
        d=round(R*seconds)
        tail[d:]+=room[:-d,::stereo]*weight
    w=np.r_[ramp(round(4.9*R)),np.ones(round(.8*R)),1-ramp(round(3.3*R))]
    bed[lo:hi]+=w[:,None]*tail
    # Use the furnished incoming waveform exactly during its first 390 ms.
    # Fade the outgoing handle onto the continuous underlying recording.
    a,b=round(.39*R),round(2.45*R)
    bed[:a]=old[:a].astype('f')/32768.
    theta=ramp(b-a)[:,None]*(np.pi/2)
    bed[a:b]=np.cos(theta)*(old[a:b].astype('f')/32768.)+np.sin(theta)*bed[a:b]
    # Reproduce the original exit with its source-clock gain curve.
    t=2*R
    g=np.interp(np.arange(-t,0)/R,[-2,-1,-.7,-.5,-.25,0],[.071,.074,.074,.073,.065,.0579])
    f=ramp(t)[:,None]
    bed[-t:]=bed[-t:]*(1-f)+raw[-t:]*g[:,None]*f
    bed*=32768.
    np.rint(bed,out=bed)
    assert bed.min()>=-32768 and bed.max()<=32767
    q=bed.astype('<i2')
    del bed
    DEST.parent.mkdir(parents=True,exist_ok=True)
    PROOF.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as temp:
        path=Path(temp)/'Bed.flac'
        sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-y',
            '-f','s16le','-ar','48000','-ac','2','-i','-','-map_metadata','-1',
            '-fflags','+bitexact','-flags:a','+bitexact','-c:a','flac','-compression_level',
            '5',str(path)],input=q.tobytes(),check=True)
        check=pcm(path,0,count)
        assert np.array_equal(q,check)
        stream=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
           'stream=duration_ts,sample_rate,channels','-of','json',str(path)]))['streams'][0]
        assert (stream['duration_ts'],int(stream['sample_rate']),stream['channels'])==(count,R,2)
        # Compare every gain-only sample independently against its absolute
        # location in the uninterrupted MP3, and inspect short stereo windows.
        windows=[]
        for u,v in [(b,lo),(hi,count-t)]:
            for i in range(u,v,R//4):
                j=min(i+R//4,v)
                x=raw[i:j].astype('d')
                gain=10**(np.interp(np.arange(i,j),xp,db)/20.)
                pred=np.rint((x*gain[:,None]).astype('f')*32768.).astype('<i2')
                assert np.array_equal(pred,check[i:j]),i
                y=check[i:j].astype('d')/32768.
                xx=(x*x).sum();xy=(x*y).sum();yy=(y*y).sum()
                windows.append((i,float(xy/np.sqrt(xx*yy)),float(20*np.log10(xy/xx))))
        lowest=min(windows,key=lambda r:r[1])
        assert lowest[1]>.995,lowest
        assert np.array_equal(old[:a],check[:a])
        change=np.flatnonzero(np.any(check[delay:]!=old,axis=1))
        last=int(change[-1]+1) if len(change) else 0
        assert last<=12*R,last
        assert np.array_equal(old[-t:],check[-t:])
        assert np.array_equal(old[180*R:189*R],check[lo:hi])
        block=R//20
        blocks=check[:len(check)//block*block].reshape(-1,block,2)
        levels=np.array([10*np.log10(np.maximum((z.astype('d')/32768.)**2,1.e-15).mean()) for z in blocks])
        assert np.max(np.abs(np.diff(db)))<.75
        assert np.min(levels)>-85
        report=dict(samples=count,rate=R,channels=2,frames=count//1600,extra_frames=extra,
          inserted_samples=delay,source_interval=[start,STOP],time_stretch=False,
          pcm_sha256=digest(check),file_sha256=digest(path.read_bytes()),
          workshop_sha256=digest(MUSIC.read_bytes()),prior_sha256=digest(PRIOR.read_bytes()),
          exact_incoming_samples=a,blend_samples=[a,b],room_samples=[lo,hi],room_release_matches_prior=True,
          old_exit_exact=True,unchanged_outbound_sample_count=BASE-last,
          old_exact_from_sample=last,new_exact_from_sample=last+delay,
          contiguous_gain_only_samples_verified=(lo-b)+(count-t-hi),
          stereo_coherence_windows=len(windows),min_coherence=lowest[1],min_coherence_location=lowest[0],
          min_envelope_db=float(db.min()),max_envelope_db=float(db.max()),
          max_gain_change_per_100ms_db=float(np.max(np.abs(np.diff(db)))),
          quietest_50ms_dbfs=float(levels.min()),opening_50ms_dbfs=[round(x,2) for x in levels[:60]],
          output_peak_dbfs=float(20*np.log10(np.max(np.abs(q))/32768.)))
        os.replace(path,DEST)
        PROOF.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in report.items() if k!='opening_50ms_dbfs'},indent=2))
if __name__=='__main__':
    render(int(sys.argv[1]) if len(sys.argv)>1 else 210)
