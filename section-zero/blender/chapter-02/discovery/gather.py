from pathlib import Path
import subprocess as sp,json,hashlib,sys
P=Path
sys.path.insert(0,'r2')
from compare import clock
from revise import frames
base=P('Direction-Chapter-02-Concept-Space-R2.mp4')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='c402da107baae146c1a1b1de18efbb31de19caab60d51e2c299c1870058a672d'
W=P('windows')
S=P('src')
if not (S/'048.mp4').exists():
 sp.run(['ffmpeg','-v','error','-y','-i',base,'-map','0:v','-c','copy','-f','segment','-segment_frames',','.join(map(str,range(240,11608,240))),'-reset_timestamps','1','-segment_format','mp4','-segment_format_options','movie_timescale=48000:video_track_timescale=15360','-avoid_negative_ts','disabled',S/'%03d.mp4'],check=True)
if '--prepare' in sys.argv:quit()
old=json.load(open('r2/proof/exposures.json'))['frames']
changes=[];sources=[];raw=[];clips=[];timing=[]
for i,start in enumerate(range(1,11609,240)):
 if 3361<=start<=8401:
  v=W/f'{start}.mp4'
  rows=json.load(open(W/f'{start}.json'))
  assert [r['frame'] for r in rows]==list(range(start,start+240))
  timing.append((start,rows[-1]['elapsed']))
  for r in rows:
   f=r['frame'];raw.append([f,r['rgb']])
   if r['rgb']!=old[f-1][1]:changes.append(f)
 else:
  v=S/f'{i:03}.mp4'
 assert v.exists()
 clips.append("file '"+v.as_posix()+"'")
(S/'index.txt').write_text('\n'.join(clips)+'\n')
P('picture.ffconcat').write_text('ffconcat version 1.0\n'+'\n'.join(clips)+'\n')
target=P('Picture.mp4')
sp.run(['ffmpeg','-v','error','-y','-safe','1','-f','concat','-i','picture.ffconcat','-map','0:v','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movie_timescale','48000','-video_track_timescale','15360','-avoid_negative_ts','disabled','-movflags','+faststart',target],check=True)
pts=clock(target)['checked_pts']
a,b=frames(base),frames(target)
assert len(a)==len(b)==pts==11608
delta=[i for i,(x,y) in enumerate(zip(a,b),1)if x!=y]
assert min(delta)>=3361 and max(delta)<=8640
assert all(3473<=n<=5154 or 5277<=n<=8528 for n in changes),[n for n in changes if not (3473<=n<=5154 or 5277<=n<=8528)][:15]
report={'master':sha(target),'frames':pts,'rerendered':len(raw),'raw_changes':len(changes),'changed_packets':len(delta),'intervals':[[v[0],v[-1],len(v)] for v in [[n for n in changes if 3473<=n<=5154],[n for n in changes if 5277<=n<=8528]]],'render_seconds':sum(t for s,t in timing),'windows':timing}
print(report)
P('r3/review/picture.json').write_text(json.dumps(report,indent=1))
P('r3/review/renders.json').write_text(json.dumps(raw))
