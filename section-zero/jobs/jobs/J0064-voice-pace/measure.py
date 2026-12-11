import json,subprocess,numpy as np,os
L=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/assets/voice/lines/')
ours=json.load(open('asr_words.json')); m=list(json.load(open('asr_master.json')).values())[0]
lines=[('B032-01','The canoe and kayak pointed almost the same way.'),('B032-02','Their direction gave us a clue to their meaning.'),('B032-03','Now look at the canoe and the hovercraft.'),('B032-04','Their arrows point almost opposite ways.'),('B032-05','Yet both are boats.'),('B033-01','Keep that picture for later.')]
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def span(a,th=-40):
    fr=400; e=np.array([20*np.log10(np.sqrt(np.mean(a[i:i+fr]**2))+1e-9) for i in range(0,len(a)-fr,fr//2)])
    idx=np.where(e>th+20*np.log10(np.max(np.abs(a))+1e-9))[0]
    return idx[0]*fr/2/16000,(idx[-1]*fr/2+fr)/16000
def f0range(a):
    fr=640;hop=160;f=[]
    for i in range(0,len(a)-fr,hop):
        x=a[i:i+fr]; 
        if np.sqrt(np.mean(x**2))<0.02*np.max(np.abs(a)): continue
        x=x-x.mean(); c=np.correlate(x,x,'full')[fr-1:]
        lo,hi=16000//300,16000//70; k=lo+np.argmax(c[lo:hi])
        if c[k]>0.5*c[0]: f.append(16000/k)
    f=np.array(f); p5,p50,p95=np.percentile(f,[5,50,95]); return p50,12*np.log2(p95/p5)
cut_idx=0; rows=[]
for lid,txt in lines:
    n=len(txt.split()); a=load(L+lid+'_voice.wav'); s,e=span(a)
    # cut: consecutive words from master
    w=m[cut_idx:cut_idx+n]; cut_idx+=n
    cs,ce=w[0][1],w[-1][2]
    # cut word starts slightly late on first word; use energy span within window
    seg=load('cut_master_196_222.wav')
    p50,rng=f0range(a)
    rows.append((lid,n,len(a)/16000,e-s,n/(e-s),ce-cs,n/(ce-cs),p50,rng))
mc=load('cut_master_196_222.wav')
print('| line | words | file s | speech s (ours) | w/s ours | speech s (cut) | w/s cut | ours/cut speed | F0 med Hz | F0 range st |')
print('|---|---|---|---|---|---|---|---|---|---|')
for r in rows: print(f'| {r[0]} | {r[1]} | {r[2]:.2f} | {r[3]:.2f} | {r[4]:.2f} | {r[5]:.2f} | {r[6]:.2f} | {r[4]/r[6]:.2f}× | {r[7]:.0f} | {r[8]:.1f} |')
# gaps in cut between sentences
g=[]; idx=0
for lid,txt in lines:
    n=len(txt.split()); idx+=n
    if idx<len(m): g.append(round(m[idx][1]-m[idx-1][2],2))
print('cut sentence gaps (word-boundary, s):',g)
