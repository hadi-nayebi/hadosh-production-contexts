import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("base.en",device="cpu",compute_type="int8")
out={}
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,word_timestamps=True,vad_filter=False)
    w=[(x.word.strip(),round(x.start,3),round(x.end,3)) for s in segs for x in s.words]
    out[f]=w
    print(f, ' '.join(a for a,_,_ in w))
json.dump(out,open('asr_words.json','w'),indent=1)
