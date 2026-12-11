import json,sys,os
os.environ.setdefault('HF_HOME',os.path.expanduser('~/workspace/tools/hf'))
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1] if len(sys.argv)>1 else 'base.en',device='cpu',compute_type='int8')
D=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/assets/audio/voice/placeholder-ravi/')
out={}
for b in 'abcd':
    f=sys.argv[2] if len(sys.argv)>2 and b=='d' else D+f'B082{b}_voice.wav'
    import subprocess,numpy as np
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,word_timestamps=True,language='en')
    w=[[x.word.strip(),round(x.start,3),round(x.end,3)] for s in segs for x in s.words]
    out['B082'+b]=w; print(b,' '.join(x[0] for x in w)); print(w)
json.dump(out,open('align.json','w'),indent=0)
