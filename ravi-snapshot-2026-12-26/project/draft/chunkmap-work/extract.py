# Per-unit picture motion (160x90 grey frame diff) + 16 kHz mono audio + whisper words, from the latest delivered MP4.
import sys, subprocess, numpy as np, json, os
from faster_whisper import WhisperModel
P='/home/hatch/workspace/projects/section-zero-blender/'
units={'3':P+'unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4','4':P+'unit4-ravi-v2/deliver/Unit-04-Ravi-v5.mp4',
       '5':P+'unit5-ravi-v2/deliver/Unit-05-Ravi-v7-Ab.mp4','6':P+'unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4'}
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=1)
for u,src in units.items():
    raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','scale=160:90,format=gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
    v=np.frombuffer(raw,'u1').reshape(-1,90,160).astype(np.float32)
    dm=np.r_[0.0,np.abs(np.diff(v,axis=0)).mean((1,2))]
    np.save(f'u{u}-dmean.npy',dm)
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','16000','-c:a','pcm_s16le',f'u{u}.wav'],check=True)
    import wave; w=wave.open(f'u{u}.wav'); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('float32')/32768
    segs,_=m.transcribe(a,beam_size=5,word_timestamps=True,vad_filter=False,language='en')
    out=[dict(w=x.word.strip(),t0=round(x.start,3),t1=round(x.end,3),f0=int(round(x.start*30))+1) for s in segs for x in s.words]
    json.dump(out,open(f'u{u}-words.json','w'),indent=0)
    print(u,len(dm),'frames',len(out),'words',flush=True)
