import os,sys,subprocess,numpy as np
os.environ['HF_HOME']='/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8')
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(a,beam_size=5,language='en'); print(f,'|',' '.join(x.text for x in s),flush=True)
