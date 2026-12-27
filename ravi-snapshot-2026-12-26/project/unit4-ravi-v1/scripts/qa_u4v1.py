import subprocess as sp, json, os
import numpy as np
V='deliver/Unit-04-Ravi-v1.mp4'
raw=sp.run(['ffmpeg','-v','error','-threads','2','-i',V,'-vf','scale=320:180','-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE,check=True).stdout
a=np.frombuffer(raw,dtype=np.uint8).reshape(-1,180,320).astype(np.int16)
mean=a.mean(axis=(1,2)); diff=np.abs(np.diff(a,axis=0)).mean(axis=(1,2))
qa=dict(frames=len(a),black_frames=int((mean<2).sum()),min_mean=float(mean.min()),
  max_jump_frame=int(diff.argmax()+2),max_jump=float(diff.max()),
  jumps_over_20=[int(i+2) for i in np.where(diff>20)[0]])
# music bed levels 0.5s
import soundfile as sf
bed,r=sf.read('work/audio/u4-v1-music-bed.wav',dtype='float64')
lv=[]
for i in range(0,len(bed)-24000,24000):
    x=bed[i:i+24000]; lv.append(round(float(20*np.log10(max(np.sqrt((x**2).mean()),1e-12))),1))
qa['bed_db_0p5s_min']=min(lv); qa['bed_blocks_below_-55']=[(i*0.5,v) for i,v in enumerate(lv) if v<-55]
# shutter: HF burst in effects vs bed around frame 694 and old spot frame ~625 (642-17)
from scipy.signal import butter,sosfilt
sos=butter(4,4000,'hp',fs=48000,output='sos')
def hf(x,frame):
    s=int((frame-1)*1600); h=sosfilt(sos,x[s:s+16000].mean(1)); return round(float(20*np.log10(max(np.sqrt((h**2).mean()),1e-12))),1)
fx,_=sf.read(os.path.expanduser('~/workspace/projects/section-zero-blender/clean-music/units/u4-effects.wav'),dtype='float64')
qa['hf_bed_old_shutter_f625']=hf(bed,625); qa['hf_bed_new_f694']=hf(bed,694); qa['hf_effects_f694']=hf(fx,694)
json.dump(qa,open('logs/qa.json','w'),indent=1); print(json.dumps(qa,indent=1))
