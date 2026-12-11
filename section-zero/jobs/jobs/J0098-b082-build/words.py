import json,os,subprocess,numpy as np
os.environ['HF_HOME']='/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=1)
W='/home/hatch/workspace/section-zero/polish/plans/jobs/J0084-voice-ravi-full/wav/'
out={}
for b in 'abcd':
    f=W+f'B082{b}_voice.wav'
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language='en',beam_size=5,word_timestamps=True)
    out['B082'+b]=[(w.word.strip(),round(w.start,3),round(w.end,3)) for s in segs for w in s.words]
    print('B082'+b,out['B082'+b],flush=True)
json.dump(out,open('words.json','w'),indent=1)
