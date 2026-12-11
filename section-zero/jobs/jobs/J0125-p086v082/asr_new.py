import os,json,subprocess,numpy as np
os.environ['HF_HOME']='/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
out={}
for x in 'bd':
    f=f'wt2/system/scenes/assets/audio/voice/placeholder-ravi/B082{x}_voice.wav'
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language='en',beam_size=5,word_timestamps=True)
    out['B082'+x]=[[w.word.strip(),round(w.start,2),round(w.end,2)] for s in segs for w in s.words]
json.dump(out,open('words_new.json','w')); print(json.dumps(out))
