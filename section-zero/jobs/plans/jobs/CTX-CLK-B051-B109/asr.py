import numpy as np, json
from faster_whisper import WhisperModel
a=np.fromfile('a.raw',dtype=np.int16).astype(np.float32)/32768
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3)
segs,_=m.transcribe(a,word_timestamps=True,language='en',beam_size=5)
W=[]
for s in segs:
    for w in s.words: W.append({'w':w.word.strip(),'s':round(w.start+318+0.10,2),'e':round(w.end+318+0.10,2)})
json.dump(W,open('words.json','w'),indent=0)
print(len(W))
