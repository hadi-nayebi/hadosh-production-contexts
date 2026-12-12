import json, re, numpy as np, difflib
B='/home/hatch/workspace/section-zero/polish/plans/'
W=json.load(open('words.json'))
script=json.load(open(B+'.sz_jobs_base/jobs/P062-full-video/final_script.json'))
ids=[x['id'] for x in script]; beats=script[:ids.index('B036')]
norm=lambda s: re.sub(r"[^a-z0-9']","",s.lower().replace('’',"'"))
aw=[norm(w['w']) for w in W]
a=np.fromfile('a.raw',dtype=np.int16).astype(np.float32)/32768; T0=0.0
fr=160; n=len(a)//fr; rms=20*np.log10(np.sqrt((a[:n*fr].reshape(n,fr)**2).mean(1))+1e-9)
def onset(t, win=0.6, th=-35):
    # first 10ms frame >th within [t-win, t+win], preceded by >=80ms below th
    s=max(0,int((t-win-T0)*100)); e=int((t+win-T0)*100)
    for k in range(max(s,8),e):
        if rms[k]>th and (rms[k-8:k]<=th).all(): return round(T0+k/100,2)
    return None
def offset(t, win=0.6, th=-35):
    s=max(0,int((t-win-T0)*100)); e=int((t+win-T0)*100)
    last=None
    for k in range(s,min(e,len(rms)-8)):
        if rms[k]>th and (rms[k+1:k+9]<=th).all(): last=round(T0+(k+1)/100,2)
    return last
fc=json.load(open('/home/hatch/workspace/section-zero/assets-intake/review/final_clock.json'))
fcs=[(int(k),v['start'],v['end']) for k,v in fc.items()]
ct=json.load(open(B+'observe/cut_times.json'))
out=[]; pos=0
for b in beats:
    toks=[norm(t) for t in b['text'].split()]; toks=[t for t in toks if t]
    best=None
    # search window from pos
    for st in range(pos, min(len(aw), pos+400)):
        if aw[st]!=toks[0] and (len(toks)<2 or aw[st:st+2]!=toks[:2]): 
            if difflib.SequenceMatcher(None,aw[st:st+3],toks[:3]).ratio()<0.67: continue
        seg=aw[st:st+len(toks)+3]
        sm=difflib.SequenceMatcher(None,seg,toks)
        r=sum(m.size for m in sm.get_matching_blocks())/len(toks)
        if best is None or r>best[0]: best=(r,st,sm)
        if r>0.9: break
    rec={'id':b['id'],'kind':b.get('kind'),'src':b.get('src'),'n':len(toks)}
    if best and best[0]>=0.6:
        r,st,sm=best
        blocks=[m for m in sm.get_matching_blocks() if m.size]
        last=st+blocks[-1].a+blocks[-1].size-1
        sw,ew=W[st],W[last]
        rec.update(match=round(r,2),asr_s=sw['s'],asr_e=ew['e'],w0=sw['w'],w1=ew['w'],
                   lastword_is_last=(blocks[-1].b+blocks[-1].size==len(toks)))
        rec['rms_s']=onset(sw['s']); rec['rms_e']=offset(ew['e'])
        near=min(fcs,key=lambda x:abs(x[1]-sw['s'])); rec['fc']=near
        nc=[c for c in ct if abs(c[1]-sw['s'])<1.5]; rec['ct']=nc[0] if nc else None
        pos=last+1
    else:
        rec['match']=round(best[0],2) if best else 0
    out.append(rec)
json.dump(out,open('align.json','w'),indent=1)
for r in out: print(r)
