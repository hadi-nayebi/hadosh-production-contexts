"""Assemble the final films. Keep the source mix and the prior full-quality film beside the staged sources."""
from pathlib import Path
import subprocess as sp,os,sys,json,hashlib
R=Path(__file__).resolve().parent
os.chdir(R)
sys.path.insert(0,str(R/'reels'))
from build import info,check,file_reel,sha
from splice import packets,sig,linepath
solo=R/'Direction-Unit-09-R6.mp4'
master=R/'Direction-Units-01-09-R6.mp4'
review=R/'Direction-Units-01-09-R6-Review.mp4'
prefix=R/'reels/pre09.ffconcat';ausrc=R/'audio/R6.m4a'
audio=R/'u9/Monitor.m4a'
starts=[0,1356,4104,8188,10150,12958,15304,18464,21758]
FF=['ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_threads','1','-threads','2']
mov=['-video_track_timescale','90000','-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart']
def file(p):
 return {'name':p.name,'size':p.stat().st_size,'sha256':sha(p)}
def ahash(p):
 return sp.check_output(FF+['-i',p,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
def audio_ok(source,target,n):
 d=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=time_base,start_pts,duration_ts,channels','-of','json',target]))['streams']
 assert len(d)==1 and d[0]['channels']==2 and d[0]['start_pts']==0 and d[0]['time_base']=='1/48000' and d[0]['duration_ts']==1600*n,d
 assert ahash(source)==ahash(target)
def sync(p,n):
 v=info(p); assert v['start_pts']==0 and v['duration_ts']==3000*n and v['time_base']=='1/90000' and int(v['nb_frames'])==n,v
 assert v['avg_frame_rate']==v['r_frame_rate']=='30/1' and v['width']==1280 and v['height']==720 and v['pix_fmt']=='yuv420p',v
 got=packets(p)
 assert len(got)==n and sorted(r['pts'] for r in got)==[3000*i for i in range(n)]
 assert all(r['dts']==got[0]['dts']+3000*i and r['duration']==3000 for i,r in enumerate(got))
 return got
def mux(plan,mix,out,n,name):
 if not out.exists():
  sp.run(FF+['-copyts','-f','concat','-safe','0','-auto_convert','0','-i',plan,'-i',mix,'-map','0:v','-map','1:a','-c','copy','-metadata','title='+name]+mov+[out],check=True)
 a=sync(out,n);audio_ok(mix,out,n)
 b=packets(plan,True)
 assert [sig(r) for r in a]==[sig(r) for r in b]
 print(file(out),flush=True)
def unit():
 spec=['ffconcat version 1.0'];sha0=None
 for a in range(1,2395,135):
  b=min(2394,a+134);p=R/'pictures09'/f'{a:05}.mp4'
  meta=json.loads(p.with_suffix('.json').read_text());assert meta[1:]==[a,b,sha(p)]
  v=info(p);h=v['extradata_hash']
  if not sha0:sha0=(meta[0].split(':')[1:],h)
  assert sha0==(meta[0].split(':')[1:],h)
  proof=json.loads((R/'release/checks/label-change.json').read_text())
  key=meta[0].split(':')[0]
  assert key==proof['corrected'] or (key==proof['original'] and (b<proof['redraw'][0] or a>proof['redraw'][1]))
  assert v['time_base']=='1/90000' and v['duration_ts']==3000*(b-a+1)
  spec.extend([linepath(p),f'duration {(b-a+1)/30:.12f}'])
 plan=R/'pictures09/solo.ffconcat';plan.write_text('\n'.join(spec)+'\n')
 mux(plan,audio,solo,2394,'Direction · 9 · Language space')
def album():
 r9=file_reel('unit-09',solo,0,2394)
 assert json.loads((R/'reels/pre09.json').read_text())['listing_sha256']==sha(prefix)
 # The concat demuxer truncates every duration to integer microseconds.
 # Pin the final entrance to its absolute sample so the 22 cuts cannot
 # accumulate a 90 kHz tick of drift upon entering the final interval.
 from decimal import Decimal
 lines=prefix.read_text().rstrip().splitlines()
 assert lines[-1].startswith('duration ')
 before=sum(int(Decimal(z.split()[1])*1000000) for z in lines[:-1] if z.startswith('duration '))
 final=round(starts[-1]*1e6/30)-before
 assert abs(float(lines[-1].split()[1])-final/1e6)<.00003
 lines[-1]=f'duration {final/1e6:.6f}'
 plan=R/'reels/master.ffconcat'
 plan.write_text('\n'.join(lines+[linepath(r9),'duration 79.800000'])+'\n')
 test=packets(plan,True)
 assert len(test)==24152 and all(z['pts']==z['dts']==i*3000 and z['duration']==3000 for i,z in enumerate(test))
 del test
 mux(plan,ausrc,master,24152,'Direction · Units 1–9 · R6 master')
 check(master,24152)
 receipt=dict(master=file(master),solo=file(solo),frames=24152,fps=30,starts=starts,audio_samples=24152*1600,audio_track=ahash(master),source_audio=ahash(solo))
 (R/'R6-Assembly.json').write_text(json.dumps(receipt,indent=2)+'\n')
def encode(rate=848):
 # AAC is already conformed and verified. Leave the original channel samples in place.
 video=['-i',master,'-map','0:v','-c:v','libx264','-preset',os.getenv('ENCODER_PRESET','fast'),'-threads','4','-b:v',str(rate)+'k','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-passlogfile','reels/watch']
 if not review.exists():
  sp.run(FF+video+['-pass','1','-an','-f','null','-'],check=True)
  print('Rate analysis complete',flush=True)
  sp.run(FF+video+['-pass','2','-map','0:a','-c:a','copy','-metadata','title=Direction · Units 1–9 · R6']+mov+[review],check=True)
 sync(review,24152);audio_ok(ausrc,review,24152)
 print(file(review),flush=True)
 assert review.stat().st_size<104857600
if __name__=='__main__':
 for step in sys.argv[1:]:{'unit':unit,'album':album,'encode':encode}[step]()
