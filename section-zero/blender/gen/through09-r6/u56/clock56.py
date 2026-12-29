"""Verify decoded display order, PCM sample clock and continuity at the camera handoff."""
from pathlib import Path
from PIL import Image
import subprocess as sp,json,wave,hashlib
import numpy as np
root=Path(__file__).resolve().parent;ev=root/'evidence'
def frame(u,f):
 a=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{(f-1)/30:.7f}','-threads','1','-filter_threads','1','-i',str(root/f'Picture-0{u}.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
 return np.frombuffer(a,np.uint8).reshape(720,1280,3).astype(np.int16)
def diff(a,b):return round(float(np.mean(np.abs(a-b))),5)
out={}
for u,N,folder in [(5,2808,'five'),(6,2346,'six')]:
 p=root/f'Picture-0{u}.mp4'
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration:stream=time_base','-of','json',str(p)]))
 dt=meta['streams'][0]['time_base'];assert dt=='1/15360';packets=meta['packets']
 assert sorted(x['pts'] for x in packets)==list(range(0,N*512,512))
 assert [x['dts'] for x in packets]==list(range(-1024,(N-2)*512,512))
 assert set(x['duration'] for x in packets)=={512}
 wav=root/f'{folder}/filmwork/unit{u}-build/Unit-0{u}.wav'
 with wave.open(str(wav),'rb') as a:
  assert (a.getframerate(),a.getnchannels(),a.getnframes())==(48000,2,N*1600)
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 assert sha(wav)==json.loads((root/f'scene0{u}.json').read_text())['audio']['sha256']
 assert sha(p)==json.loads((ev/f'picture0{u}.json').read_text())['sha256']
 near=[frame(u,f) for f in range(1999,2003)]
 out[f'unit_{u}']={'pictures':len(packets),'movie_time_base':dt,'each_picture_ticks':512,'sample_rate_hz':48000,'stereo_sample_frames':N*1600,'RGB_MAE_255_across_1999_2002':[diff(a,b) for a,b in zip(near,near[1:])]}
 # The camera is moving rapidly at this cut in Unit 5. Compare the change
 # to adjacent motion, then match each side to its own independent pose.
 a,b,c=out[f'unit_{u}']['RGB_MAE_255_across_1999_2002']
 assert b<=max(a,c)*1.25+.5
 if u==5:
  for k in (2000,2001):
   sample=root/f'pose5-{k}.ppm'
   if not sample.exists():continue
   raw=np.array(Image.open(sample),dtype=np.int16)
   row=[diff(raw,f) for f in near]
   assert row.index(min(row))==k-1999 and min(row)<3
   out[f'unit_{u}'][f'rendered_{k}_vs_decoded_1999_through_2002']=row
out['unit_5_to_unit_6_RGB_MAE_255']=diff(frame(5,2808),frame(6,1))
assert out['unit_5_to_unit_6_RGB_MAE_255']<3
ref=root.parent/'u7/old/00001.png'
if ref.exists():
 img=np.asarray(Image.open(ref).convert('RGB')).astype(np.int16)
 six=frame(6,2346)
 point=lambda a:np.median(a[222:227,534:539],axis=(0,1)).astype(int).tolist()
 out['shared_castle_palace']={'landing_6':point(six),'entrance_7':point(img),'full_frame_RGB_MAE_255':diff(six,img),'entrance_7_reference_sha256':sha(ref)}
 assert max(abs(x-y) for x,y in zip(point(six),point(img)))<8
(ev/'clock.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
