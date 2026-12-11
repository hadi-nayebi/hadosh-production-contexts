import json,re,subprocess,difflib,numpy as np,sys
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
V=json.load(open('ravi_wavs/VARIANTS.json'))
fs=json.load(open('../P062-full-video/final_script.json')); fs=fs if isinstance(fs,list) else fs.get('beats') or fs.get('lines')
T={x['id']:x['text'] for x in fs if isinstance(x,dict) and 'id' in x}
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace("’","'").replace("-"," ").replace("'","")).split()
for v in V:
    if v['mode']!='both': continue
    for who,p in (('hadi',v['hadi']),):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','wt4/system/scenes/'+p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
        t=' '.join(s.text.strip() for s in m.transcribe(a,language='en',initial_prompt='galleon, yacht, runabout, canoe, kayak')[0])
        r=difflib.SequenceMatcher(None,norm(T[v['beat']]),norm(t)).ratio()
        print(v['beat'],who,round(r,3),'| SCRIPT:',T[v['beat']],'| ASR:',t,flush=True)
