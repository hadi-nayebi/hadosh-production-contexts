"""Cut selected recordings into mono 48 kHz 24-bit voice edit sources."""
from pathlib import Path
import hashlib, json, subprocess, warnings
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
ROOT=Path(__file__).resolve().parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def cmd(af,x):
    args=['ffmpeg','-nostdin','-hide_banner','-v','error','-f','f32le','-ar','48000','-ac','1','-i','pipe:0','-af',af,'-f','f32le','-']
    return np.frombuffer(subprocess.check_output(args,input=x.astype('<f4').tobytes()),dtype='<f4')
def cut(spec):
    p=ROOT/spec['source']
    assert sha(p)==spec['source_sha256']
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
        r,a=wavfile.read(p)
    assert r==24000 and a.ndim==1 and a.dtype==np.int16
    s,e=spec['cut_samples']
    parts=[]
    for t,delta in spec['pause_edits_samples']+[[e,0]]:
        assert 0<=s<t<=e<=len(a)
        chunk=a[s:t].astype(float)/65536  # 6.02 dB interpolation headroom
        # All internal cuts sit in room between complete words. Taper both edges.
        ramp=np.sin(np.linspace(0,np.pi/2,round(.005*r)))**2
        chunk[:len(ramp)]*=ramp
        chunk[-len(ramp):]*=ramp[::-1]
        parts.append(chunk)
        if delta>0:
            parts.append(np.zeros(delta))
        s=t-min(0,delta)
    src=resample_poly(np.concatenate(parts),2,1,window=('kaiser',9.))
    scale=spec['tempo']
    if scale!=1:
        # Preserve consonants through the filter startup / shutdown latency.
        pad=round(.16*48000)
        y=cmd(f'atempo={scale}',np.pad(src,pad))
        start=round(pad/scale)
        out_len=round(len(src)/scale)
        assert len(y)>=start+out_len
        src=y[start:start+out_len]
    assert np.max(np.abs(src))<1
    out=ROOT/spec['output']
    out.parent.mkdir(parents=True,exist_ok=True)
    args=['ffmpeg','-nostdin','-hide_banner','-v','error','-f','f32le','-ar','48000','-ac','1','-i','pipe:0','-c:a','pcm_s24le','-bitexact','-y',str(out)]
    subprocess.run(args,input=src.astype('<f4').tobytes(),check=True)
    return out
if __name__=='__main__':
    d=json.loads((ROOT/'edits.json').read_text())
    for spec in d['edits']:
        p=cut(spec)
        assert sha(p)==spec['sha256'],p.name
        print(p.name, 'verified')
