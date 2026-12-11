import os,sys,glob,subprocess,numpy as np,json
os.environ.setdefault('HF_HOME',os.path.expanduser('~/workspace/tools/hf'))
from faster_whisper import WhisperModel
M={k:WhisperModel(k,device='cpu',compute_type='int8') for k in ('base.en','small.en')}
TRIM="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse"
os.makedirs('tmp',exist_ok=True); res={}
files=sys.argv[1:]
for f in files:
    tr='tmp/'+os.path.basename(f).rsplit('.',1)[0]+'.wav'
    subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-af',TRIM,'-ar','48000','-ac','1','-c:a','pcm_s24le',tr],check=True)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',tr,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    d=len(a)/16000; r={'speech':round(d,3),'total':round(d+0.1,3)}
    for k,m in M.items():
        segs,_=m.transcribe(a,word_timestamps=True,language='en')
        ws=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in segs for w in s.words]
        r[k]=' '.join(w[0] for w in ws)
        hb=[w for w in ws if 'houseboat' in w[0].lower()]
        if hb: r[k+'_hb']=hb[0]
    # internal gap: min 10ms RMS in houseboat span (from small)
    if 'small.en_hb' in r:
        s,e=r['small.en_hb'][1],r['small.en_hb'][2]; seg=a[int(s*16000):int(e*16000)]
        n=160; rms=[20*np.log10(np.sqrt(np.mean(seg[i:i+n]**2))+1e-9) for i in range(0,len(seg)-n,n)]
        r['hb_min_db']=float(round(min(rms),1)) if rms else None
        # longest run below -40 dB
        run=best=0
        for v in rms: run=run+1 if v<-40 else 0; best=max(best,run)
        r['hb_gap_ms']=best*10
    res[f]=r; print(os.path.basename(f),json.dumps(r,default=float))
json.dump(res,open("eval.json","w"),default=float)
