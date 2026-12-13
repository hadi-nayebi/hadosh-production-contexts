import sys,subprocess,re,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8')
T="So speed needs its own direction, perpendicular to both. Can you find it?"
def norm(s): return re.sub(r"[^a-z0-9 ]","",s.lower().replace("'",'').replace('-',' ')).split()
for p in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,beam_size=5,language='en',vad_filter=False)
    t=' '.join(s.text.strip() for s in segs)
    print(p,'|',t,'| exact' if norm(t)==norm(T) else '| MISMATCH')
