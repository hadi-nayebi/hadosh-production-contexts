import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=1)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,beam_size=1)
    print(f.split('/')[-1],"|"," ".join(s.text.strip() for s in segs),flush=True)
