from pathlib import Path
import numpy as np
import json
from scipy.signal import correlate, resample_poly, butter, sosfiltfilt
from repair_848 import pcm, RATE
from time import monotonic
MASTER=Path('Section-Zero-Direction-Approved-Picture-Review.mp4')
spec=json.load(open('source-ref/final_clock.json'))
source_refs={j:Path(f'source-ref/voice/{j}.wav') for j in [30,68,69,70,87,88]}
source_refs[89]=Path('ground/takes/voice76.wav')
def read_audio(path):
 from repair_848 import ff
 import subprocess as sp
 return np.frombuffer(ff('-i',path,'-vn','-ac',2,'-ar',RATE,'-f','f32le','-',stdout=sp.PIPE).stdout,'<f4').reshape(-1,2)
def trim_center(stem,th=.018):
    x=np.abs(stem)
    peak=x.max()
    ind=np.flatnonzero(x>=peak*th)
    return max(0,ind[0]-200),min(len(x),ind[-1]+200)
def subtract(old,raw):
    dry=raw.mean(1)
    first,last=trim_center(dry)
    old_mid=old.mean(1)
    if last-first>len(old_mid):last=first+len(old_mid)
    stem=dry[first:last]
    curve=correlate(old_mid,stem,mode='valid',method='fft')
    index=int(curve.argmax())
    segment=old_mid[index:index+len(stem)]
    score=np.corrcoef(segment,stem)[0,1]
    ratio=np.dot(segment,stem)/np.dot(stem,stem)
    return index-first,score,ratio
if __name__=='__main__':
 for j,p in source_refs.items():
    a,b=(round(spec[str(j)][k]*RATE) for k in ('start','end'))
    old=pcm(MASTER,a,b)
    stem=read_audio(p)
    k,sc,g=subtract(old,stem)
    print(j,k/RATE,sc,g,flush=True)
