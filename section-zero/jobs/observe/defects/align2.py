import json,sys,subprocess,numpy as np
from faster_whisper import WhisperModel
R='/home/hatch/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/'
d=json.load(open('/home/hatch/workspace/section-zero/polish/plans/observe/work/scene_v18.json'))
A=d['assets']; A=A if isinstance(A,dict) else {a['id']:a for a in A}
clips={c['id']:c for c in d['audio']}
m=WhisperModel('base.en',device='cpu',compute_type='int8',download_root='/home/hatch/workspace/tools/hf/hub',cpu_threads=1)
# pulse -> (clip id, word, occurrence)
P0=[('pulse-numbers-b007','voice-07','numbers',0),('pulse-four-b010','voice-10','four',0),
   ('pulse-numbers-b021','voice-021','numbers',0),('pulse-galleon-b024','voice-024','galleon',0),
   ('pulse-canoe-b032','voice-b032-01','canoe',0),('pulse-kayak-b032','voice-b032-01','kayak',0),
   ('pulse-canoe-b032b','voice-b032-03','canoe',0),('pulse-houseboat-b034','voice-034','houseboat',0),
   ('pulse-speedboat-b034','voice-034','speedboat',0)]
P=[('pulse-four-b010','voice-10','4',0),('pulse-numbers-b021','voice-021','numbers',0)]
cache={};out=[]
S=d['signals'];C=d['cues']
for pid,cid,w,k in P:
    c=clips[cid]; f=R+A[c['asset']]['src'] if not A[c['asset']]['src'].startswith('/') else A[c['asset']]['src']
    if cid not in cache:
        sr=16000; y=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,dtype=np.float32).copy()
        segs,_=m.transcribe(y,word_timestamps=True,language='en')
        words=[(x.word.strip(),x.start,x.end) for s in segs for x in s.words]
        hop=int(sr*0.005); env=np.array([np.sqrt(np.mean(y[i:i+hop]**2)) for i in range(0,len(y)-hop,hop)])
        cache[cid]=(words,env)
    words,env=cache[cid]
    ws=[x for x in words if x[0].lower().strip('.,?!"').rstrip('s').startswith(w[:6]) and (w!='numbers' or x[0].lower().strip('.,?!').endswith('s'))]
    if len(ws)<=k: out.append((pid,'WORD NOT FOUND',[x[0] for x in words])); continue
    _,s,e=ws[k]; ss=c.get('sourceStart',0); t0=c['time'][0]-ss
    i0=max(0,int((s-0.12)/0.005)); i1=int((s+0.12)/0.005); ie=int((e+0.05)/0.005)
    v=i0+int(np.argmin(env[i0:i1])); pk=env[v:ie].max(); lo=env[v]
    j=v+int(np.argmax(env[v:ie]>lo+0.3*(pk-lo)))
    onset=t0+j*0.005
    sig=S[pid]; at=sig['at']; at=C[at] if isinstance(at,str) else at[0]
    peak=at+sig.get('attack',0.15)
    out.append(dict(pulse=pid,word=w,whisper_start=round(t0+s,3),energy_onset=round(onset,3),at=round(at,3),peak=round(peak,3),offset_ms=round((peak-onset)*1000)))
for o in out: print(o)
json.dump(out,open('pulse_align_b010_b021.json','w'),indent=1)
