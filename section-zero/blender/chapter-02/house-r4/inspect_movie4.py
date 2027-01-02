"""Decode every frame, verify timestamps and compare the acquired AAC to the lossless stem."""
from PIL import Image
import json,sys,hashlib
import numpy as np
from pathlib import Path as P
import subprocess as sp
file=next(P('delivery').glob('*.mp4'))
def hashfile(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def decode(f,ch=2):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(f),'-map','0:a','-f','s16le','-ac',str(ch),'-ar','48000','-']),'<i2').reshape(-1,ch)
def probe(*args):return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(file)]))
streams=probe('-show_streams')['streams']
v,s=streams
assert v['width']==1280 and v['height']==720 and v['r_frame_rate']=='30/1' and int(s['sample_rate'])==48000
assert all(abs(float(j['duration'])-128.2)<.0001 for j in streams)
stamps=probe('-show_entries','packet=pts_time,dts_time','-select_streams','v:0')['packets']
assert all(abs(float(q['pts_time'])-i/30)<1.e-6 for i,q in enumerate(sorted(stamps,key=lambda q:float(q['pts_time'])))) and len(stamps)==3846
assert np.all(np.diff([float(q['dts_time']) for q in stamps])>0)
a=decode('rev/sound/Passage.flac');d=decode(file)[:len(a)]
assert d.shape==a.shape
before=decode('rev/sound/Bed.flac');voice=decode('rev/sound/Voice.flac',1)
sl=slice(8640,-8640)
assert np.array_equal(before[sl].astype('i4')+voice[sl],a[sl])
def corr(a,d):
 x=a.astype('f8').ravel();y=d.astype('f8').ravel()
 return float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()))
similarity=[corr(a[j:j+48000],d[j:j+48000]) for j in range(0,len(a),48000)]
assert min(similarity)>.96

cap=sp.Popen(['ffmpeg','-v','error','-filter_threads','1','-threads','2','-i',str(file),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE);k=0;prev=None;dif=[];same=[];still=0
mini=[];fv=[]
cues=json.loads(P('rev/cues4.json').read_text())
target=[round(30*((r['start']+r['end'])/2-142)) for r in cues]
while True:
 data=cap.stdout.read(1280*720*3)
 if not data:break
 im=Image.frombytes('RGB',(1280,720),data)
 small=np.asarray(im.reduce(4))
 if prev is not None:
  val=np.abs(small.astype('i2')-prev).mean()
  dif.append(val)
  if val<.005:still+=1
  elif still:same.append((still,k-still-1));still=0
 if k in target:mini.append(small)
 if k in [1455,1863,2180,2541,2742,3066,3387]:im.save('rev/qa/display-%d.png'%k)
 if k%24==0:fv.append(np.asarray(im.resize((240,135))))
 prev=small;k+=1
assert cap.wait()==0
assert k==3846 and len(mini)==23
def sheet(m,w):
 m=m+[np.zeros_like(m[-1])]*((-len(m))%w)
 return np.vstack([np.hstack(m[i:i+w]) for i in range(0,len(m),w)])
Image.fromarray(sheet(mini,4)).save('rev/qa/listening.jpg',quality=94)
for i in range(0,len(fv),48):Image.fromarray(sheet(fv[i:i+48],6)).save(f'rev/qa/sequence-{i}.jpg',quality=94)
stats=dict(movie=file.name,movie_sha256=hashfile(file),scene_sha256=hashfile('rev/Chapter-2.blend'),duration_seconds=128.2,pictures=k,frame_rate=30,all_timestamps_checked=True,stereo_sample_rate=48000,pcm_stem_check=True,minimum_one_second_correlation=min(similarity),aac_to_master_correlation=corr(a,d),max_consecutive_picture_differences=[(int(j+1),round(dif[j],3)) for j in np.argsort(dif)[::-1][:10]],quietest_runs=sorted(same,reverse=True)[:6])
P('rev/qa/movie.json').write_text(json.dumps(stats,indent=2))
print(stats)
