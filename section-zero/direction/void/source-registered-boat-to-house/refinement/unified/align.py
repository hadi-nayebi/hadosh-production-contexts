"""Time selected dry narration and check the changed beats in the encoded cut."""
import argparse,json,re
from difflib import SequenceMatcher
from pathlib import Path
import subprocess
import numpy as np
from faster_whisper import WhisperModel
D=Path(__file__).resolve().parent
CUT=6169/30
parser=argparse.ArgumentParser()
parser.add_argument('beats',type=int,nargs='*')
parser.add_argument('--encoded')
parser.add_argument('--model',default='base.en')
parser.add_argument('--cache',default='/tmp/szero/asr')
a=parser.parse_args()
j=json.loads((D/'dialogue.json').read_text())
m=WhisperModel(a.model,device='cpu',compute_type='int8',cpu_threads=3,download_root=a.cache,local_files_only=True)
def normalize(s):
    return re.sub(r'[^a-z0-9]','',s.lower().replace('–','-'))
def recognize(path,t0=None,dt=None):
    cmd=['ffmpeg','-v','error','-nostdin']
    if t0 is not None:cmd+=['-ss',str(t0)]
    cmd+=['-i',str(path)]
    if dt:cmd+=['-t',str(dt)]
    wave=np.frombuffer(subprocess.check_output(cmd+['-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4')
    seq,_=m.transcribe(wave,language='en',beam_size=4,word_timestamps=True,condition_on_previous_text=False)
    return [dict(word=w.word.strip(),start=float(w.start),end=float(w.end),conf=float(w.probability))
            for seg in seq for w in seg.words]
if a.encoded:
    t=json.loads((D/'timeline.json').read_text())
    out={}
    for k in map(str,a.beats or range(67,88)):
        d=t[k];out[k]=recognize(a.encoded,CUT+d['offset'],d['seconds'])
        print(k,' '.join(w['word'] for w in out[k]),flush=True)
    (D/'encoded-speech.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
else:
    f=D/'rehearsal.json'
    raw=json.loads(f.read_text()) if f.exists() else {}
    for k in map(str,a.beats or range(67,88)):
        raw[k]=recognize(D/'takes'/f'{k}.wav')
        print(k,' '.join(w['word'] for w in raw[k]),flush=True)
    f.write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
