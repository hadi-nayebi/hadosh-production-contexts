"""Restore the continuing underscore from the supplied, verified performance.

Build private work audio from the source clock. Do not treat the output as
the finished mix. Once approved speech has been measured, use the measured
duration and mix against the new dialogue before mastering.
"""
from pathlib import Path
import hashlib,sys,wave,json,subprocess as sp
import numpy as np
P=Path(__file__).parent
A=P/'filmwork'/'audio'
sys.path.insert(0,str(A))
import mix09
SR=48000
N=2394*1600
NEXT=25937862
FADE=32640
def sound(out,new_frames):
    assert new_frames>0 and isinstance(new_frames,int)
    meta=json.loads((A/'mix09.json').read_text())
    src=A/'workshop-underscore.mp3'
    mix=A/'Unit-09.wav'
    m=meta['music']
    assert mix09.digest(src)==m['source_sha256']
    assert mix09.digest(mix)==meta['mix_sha256']
    assert NEXT==m['first_sample']+N and N==meta['samples']
    keys=m['gain_db']
    assert keys[-1][0]==N
    n=new_frames*1600
    start=NEXT-FADE
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(src),'-af',f'atrim=start_sample={start}:end_sample={NEXT+n}','-ar','48000','-ac','2','-f','s16le','-'])
    data=np.frombuffer(raw,dtype='<i2').reshape(-1,2)
    assert len(data)==n+FADE,'The private score does not cover the proposed duration'
    assert np.array_equal(data[:FADE],mix09.pcm(A/'music09.flac')[-FADE:])
    with wave.open(str(A/'Dialogue.wav'),'rb') as f:
        f.setpos(N-FADE)
        assert not any(f.readframes(FADE)), 'New dialogue in the stand-alone fade'
    with wave.open(str(mix),'rb') as f,wave.open(str(out),'wb') as w:
        w.setparams(f.getparams())
        prefix=f.readframes(N-FADE)
        w.writeframesraw(prefix)
        # Replace only the final fade. Keep the supplied dB automation up to
        # the join and return smoothly to the bed over the next three seconds.
        idx=N-FADE
        for a,b in zip(keys,keys[1:]):
            if b[0]<=idx:continue
            j=np.arange(idx,b[0])
            level=a[1]+(b[1]-a[1])*mix09.blend((j-a[0])/(b[0]-a[0]))
            block(data[idx-N+FADE:b[0]-N+FADE],level,w)
            idx=b[0]
        for i in range(0,n,SR):
            j=np.arange(i,min(n,i+SR))
            level=keys[-1][1]+(-19.5-keys[-1][1])*mix09.blend(j/(3*SR))
            block(data[FADE+i:FADE+i+len(j)],level,w)
    with wave.open(str(out),'rb') as f:
        assert f.getnframes()==N+n and f.readframes(N-FADE)==prefix
    return dict(unchanged_pcm_samples=N-FADE,restored_fade=FADE,source_next_sample=NEXT,
           output_samples=N+n,new_dialogue=False,sha256=mix09.digest(out))
def block(y,g,w):
    z=np.rint(y.astype(float)*256*(10.**(g[:,None]/20))).astype('<i4')
    assert abs(z).max()<8388608
    w.writeframesraw(z.view('u1').reshape(-1,4)[:,:3].tobytes())
if __name__=='__main__':
    print(json.dumps(sound(Path(sys.argv[1]),int(sys.argv[2])),indent=2))
