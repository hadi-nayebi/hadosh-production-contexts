import json,re,os
os.environ['HF_HOME']='/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
import subprocess,numpy as np
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('base.en',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r"[^a-z0-9' ]","",s.lower().replace('-',' ')).split()
out=[]
for r in json.load(open('lines.json')):
    segs,_=m.transcribe(load(f"wav/{r['beat']}_voice.wav"),beam_size=5,language='en')
    segs=list(segs); t=' '.join(s.text.strip() for s in segs)
    a,b=norm(r['text']),norm(t)
    speech=(segs[-1].end-segs[0].start) if segs else 0
    out.append(dict(beat=r['beat'],asr=t,exact=a==b,diff=[x for x in a if x not in b]+['+'+x for x in b if x not in a]))
    print(r['beat'],a==b,out[-1]['diff'],flush=True)
json.dump(out,open('asr.json','w'),indent=1)
