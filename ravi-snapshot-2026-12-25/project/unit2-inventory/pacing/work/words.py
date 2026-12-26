import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=1)
for name in sys.argv[1:]:
    w_=wave.open(name+'.wav'); a=np.frombuffer(w_.readframes(w_.getnframes()),'<i2').astype('float32')/32768
    segs,_=m.transcribe(a,beam_size=5,word_timestamps=True,vad_filter=False,language='en')
    out=[dict(w=w.word.strip(),t0=round(w.start,3),t1=round(w.end,3),f0=int(round(w.start*30))+1) for s in segs for w in s.words]
    json.dump(out,open(name+'-words.json','w'),indent=0); print(name,len(out))
