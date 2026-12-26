import subprocess, numpy as np
P='/home/hatch/workspace/projects/section-zero-blender/'
units={'3':P+'unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4','4':P+'unit4-ravi-v2/deliver/Unit-04-Ravi-v5.mp4',
       '5':P+'unit5-ravi-v2/deliver/Unit-05-Ravi-v7-Ab.mp4','6':P+'unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4'}
for u,src in units.items():
    raw=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',src,'-vf','scale=160:90,format=gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
    v=np.frombuffer(raw,'u1').reshape(-1,90,160).astype(np.float32)
    np.save(f'u{u}-dmean.npy',np.r_[0.0,np.abs(np.diff(v,axis=0)).mean((1,2))])
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','16000','-c:a','pcm_s16le',f'u{u}.wav'],check=True)
    print(u,len(v),flush=True)
