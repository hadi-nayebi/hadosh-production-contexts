import json,re,os,sys,difflib
os.environ['HF_HOME']='/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
import subprocess,numpy as np
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
L=json.load(open('lines.json')); ids=sys.argv[1:] or [r['id'] for r in L]
out=json.load(open('asr.json')) if os.path.exists('asr.json') else {}
num={'twelve thousand':'12000'}
def norm(s):
    s=s.lower().replace("’","'").replace('-',' ')
    s=re.sub(r"\b12,?000\b","twelve thousand",s)
    return re.sub(r"[^a-z' ]","",s).split()
for r in L:
    if r['id'] not in ids or not os.path.exists('wav/'+r['file']): continue
    segs,_=m.transcribe(load('wav/'+r['file']),language='en',beam_size=5)
    txt=' '.join(s.text.strip() for s in segs)
    a,b=norm(r['text']),norm(txt); ratio=difflib.SequenceMatcher(None,a,b).ratio()
    miss=[w for w in a if w not in b]
    out[r['id']]=dict(asr=txt,ratio=round(ratio,3),missing=miss)
    print(r['id'],round(ratio,3),miss,'|',txt,flush=True)
json.dump(out,open('asr.json','w'),indent=1)
