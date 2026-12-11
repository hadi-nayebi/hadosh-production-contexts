"""J0128: voice-only mix of B013-B031 window per voice mode, ASR, compare word order to final_script."""
import json,glob,sys,subprocess,re,difflib,os,numpy as np
SC=sys.argv[1]; FS=sys.argv[2]; OUT=sys.argv[3]; T0,T1=59.0,209.5
root=json.load(open(SC+'/section-zero-b001-035.final.json')); modes=root['voice_modes']['modes']
A={};clips=[]
for f in [SC+'/section-zero-b001-035.final.json']+sorted(glob.glob(SC+'/section-zero/*.json')):
    d=json.load(open(f)); A.update(d.get('assets',{}))
    for r,c in (d.get('audio_runs') or {}).items():
        for x in c:
            t=x.get('time')
            if isinstance(t,list) and isinstance(t[0],(int,float)) and t[1]>T0 and t[0]<T1 and x['id'].startswith(('voice','take')) and t[0]>=T0: clips.append(x)
fs=json.load(open(FS)); fs=fs if isinstance(fs,list) else fs.get('beats') or fs.get('lines')
txt=' '.join(x['text'] for x in fs if isinstance(x,dict) and 'B013'<=x.get('id','')<='B031')
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace("’","'").replace("-"," ").replace("'","")).split()
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
res={}
for mode,spec in modes.items():
    inp=[];flt=[];sel=[]
    for x in sorted(clips,key=lambda c:c['time'][0]):
        v=x.get('voices'); pick={'asset':x['asset']}
        if v:
            pick=None
            for k in spec['order']:
                if v.get(k): pick=v[k] if isinstance(v[k],dict) else {'asset':v[k]}; break
            if pick is None: continue
        c=dict(x); c.update(pick); sel.append((c['time'][0],c['id'],c['asset']))
        i=len(inp)//2; inp+=['-i',SC+'/'+A[c['asset']]['src']]; ss=c.get('sourceStart',0) or 0
        flt.append(f"[{i}:a]atrim={ss}:{ss+c['time'][1]-c['time'][0]:.4f},asetpts=PTS-STARTPTS,volume={c.get('gain',1)},adelay={max(0,int((c['time'][0]-T0)*1000))}:all=1[a{i}]")
    n=len(flt); flt.append(''.join(f'[a{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0[o]')
    w=f'{OUT}/voice_{mode}.wav'
    subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(flt),'-map','[o]','-ac','1','-ar','16000',w],check=True)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',w,'-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language='en',vad_filter=False,initial_prompt='galleon, yacht, runabout, canoe, kayak')
    asr=' '.join(s.text.strip() for s in segs); a_,b_=norm(txt),norm(asr)
    sm=difflib.SequenceMatcher(None,a_,b_); diffs=[(op,' '.join(a_[i1:i2]),' '.join(b_[j1:j2])) for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal']
    res[mode]=dict(ratio=round(sm.ratio(),4),diffs=diffs,clips=sel,asr=asr)
    print(mode,'ratio',round(sm.ratio(),4),'diffs',diffs,flush=True)
json.dump(res,open(f'{OUT}/asr_modes.json','w'),indent=1)
