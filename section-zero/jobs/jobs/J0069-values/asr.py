import json,re,sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
L=json.load(open('lines.json')); out={}
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace("’","'").replace("-"," ")).split()
for r in L:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','wav/'+r['file'],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,word_timestamps=True,language='en',vad_filter=False)
    words=[w for s in segs for w in s.words]
    txt=' '.join(w.word.strip() for w in words)
    a,b=norm(r['text']),norm(txt)
    import difflib; ratio=difflib.SequenceMatcher(None,a,b).ratio()
    out[r['beat']]=dict(asr=txt,ratio=round(ratio,3),words=[(w.word.strip(),round(w.start,3),round(w.end,3)) for w in words])
    print(r['beat'],round(ratio,3),txt,flush=True)
json.dump(out,open('asr_takes.json','w'),indent=1)
