"""U5-GEN-INPUTS pauses: measure every silence on the Unit 5 v7A voice stem (RMS per frame) and
match it to the word gap from words-u5-v7.json; classify by the punctuation before the gap and judge
against the researched bounds (sentence 0.70-0.95 s, idea/section 1.10-1.50 s, rhetorical ~1.6 s).
Read-only. Run from PROJ: python3 work/u5-gen-inputs/pauses.py > work/u5-gen-inputs/pauses.log"""
import json, wave, math, sys
import numpy as np
P='/home/hatch/workspace/projects/section-zero-blender/'
WAV=P+'unit5-ravi-v2/work/audio/u5-v7A-voice.wav'
W=json.load(open(P+'origin-grid/grammar/ab/words-u5-v7.json'))
import subprocess
info=subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels','-of','csv=p=0',WAV],capture_output=True,text=True,check=True).stdout.strip().split(',')
sr=int(info[0]); ch=int(info[1])
raw=subprocess.run(['ffmpeg','-v','error','-i',WAV,'-f','s16le','-ac','1','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,dtype=np.int16).astype(np.float64)
spf=sr/30.0; nfr=int(math.floor(len(a)/spf))
print('wav',WAV.split('/')[-1],'sr',sr,'channels',ch,'video_frames',nfr)
rms=np.array([math.sqrt(np.mean(a[int(i*spf):int((i+1)*spf)]**2)+1e-12) for i in range(nfr)])
db=20*np.log10(rms/32768.0)
assert np.all(np.isfinite(db))
speech_db=np.percentile(db[db>-60],75) if np.any(db>-60) else None
TH=speech_db-30
print('speech_p75_db',round(float(speech_db),2),'silence_threshold_db',round(float(TH),2))
sil=db<TH
# silences >= 9 frames (0.3 s)
runs=[];i=0
while i<nfr:
    if sil[i]:
        j=i
        while j<nfr and sil[j]: j+=1
        if j-i>=9: runs.append((i+1,j))  # 1-based frames first..last silent
        i=j
    else: i+=1
def word_before(fr):
    best=None
    for k,x in enumerate(W):
        if x['f0']<=fr: best=k
    return best
B={'sentence':(0.70,0.95),'idea':(1.10,1.50),'rhetorical':(1.45,1.75)}
rows=[]
for (s,e) in runs:
    if s==1 or e>=nfr: kind_note='edge'
    k=word_before(s-1); prev=W[k]['w'] if k is not None else '(start)'
    nxt=W[k+1]['w'] if k is not None and k+1<len(W) else '(end)'
    dur=(e-s+1)/30.0
    if s==1: kind='head'
    elif e>=nfr: kind='tail'
    elif prev.endswith('?'): kind='rhetorical'
    elif prev.endswith('.') or prev.endswith('!'): kind='sentence'
    else: kind='mid'
    lo,hi=B.get(kind,(None,None))
    if lo is None: verdict='n/a'
    elif dur>hi+1e-9: verdict='OVER'
    elif dur<lo-1e-9: verdict='UNDER'
    else: verdict='IN'
    rows.append(dict(first=s,last=e,frames=e-s+1,seconds=round(dur,3),before=prev,after=nxt,kind=kind,verdict=verdict))
    print(f"{s:5d}-{e:5d} {e-s+1:4d} f {dur:.3f} s {kind:10s} {verdict:5s} {prev!r} -> {nxt!r}")
json.dump(rows,open(P+'work/u5-gen-inputs/pauses.json','w'),indent=1)
from collections import Counter
print('verdicts',dict(Counter(r['verdict'] for r in rows)),'kinds',dict(Counter(r['kind'] for r in rows)),'silences',len(rows))
