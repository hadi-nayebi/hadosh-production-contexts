from pathlib import Path
import sys,json,subprocess as sp,hashlib,os
from assembly import R,master,review,solo,FF,ahash,ausrc,audio,starts,file,check,sha,sync
def yuv(f,start,n):
 return sp.check_output(FF+['-ss',str(start/30),'-i',f,'-map','0:v','-pix_fmt','yuv420p','-frames:v',str(n),'-f','hash','-hash','SHA256','-']).decode().strip()
def screen(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames,pix_fmt,profile','-of','json',p]))['streams'][0]
def decode(p):
 log=Path(str(p)+'.verify')
 with log.open('wb') as out:
  sp.run(FF+['-v','info','-i',p,'-filter_complex_threads','1','-filter_complex','[0:a]ebur128=peak=true[a]','-map','0:v','-map','[a]','-threads','1','-f','null','-'],stderr=out,check=True)
 text=log.read_text();end=text.rsplit('Summary:',1)[1]
 return dict(stream=screen(p),loudness=end.split('I:')[1].strip().splitlines()[0],true_peak=end.split('Peak:')[1].strip().splitlines()[0])
def full():
 a=decode(review)
 ssim=Path('reels/review.ssim')
 sp.run(FF+['-i',master,'-threads','2','-i',review,'-filter_complex_threads','2','-filter_complex',f'[0:v][1:v]ssim=stats_file={ssim}[out]','-an','-map','[out]','-f','null','-'],check=True)
 rows=[float(r.split('All:')[1].split()[0]) for r in ssim.read_text().splitlines()]
 assert len(rows)==24152
 def block(a,b):
  d=rows[a:b];return dict(first=a+1,last=b,mean=round(sum(d)/len(d),6),minimum=min(d),minimum_frame=a+d.index(min(d))+1)
 report=dict(review=file(review),watch=a,ssim=[block(a,b) for a,b in zip(starts,starts[1:]+[24152])],translation=block(21758+791,21758+1485),overall=block(0,24152),audio_identical=ahash(ausrc)==ahash(review)==ahash(master))
 assert report['audio_identical']
 Path('R6-Review.json').write_text(json.dumps(report,indent=2)+'\n');print(report['overall'],report['translation'],a,flush=True)
def unit():
 check1=decode(solo);assert ahash(solo)==ahash(audio)
 v=yuv(solo,0,2394)
 sets=[json.loads(p.read_text()) for p in sorted(Path('pictures09').glob('0*.json'))]
 Path('R6-Unit.json').write_text(json.dumps({'watch':check1,'file':file(solo),'decoded':v,'aac_matches':True,'intervals':len(sets)},indent=2)+'\n')
 print(check1,v,flush=True)
def joined():
 v=json.loads(Path('R6-Unit.json').read_text())['decoded']
 m=yuv(master,starts[-1],2394);assert m==v,(v,m)
 assert ahash(master)==ahash(ausrc)
 print('Unit 9 exact in master',m,flush=True)
 Path('R6-Match.json').write_text(json.dumps(dict(unit9=m,master_21759_to_24152=m,audio=ahash(master),master_sha=sha(master)))+'\n')
if __name__=='__main__':
 for k in sys.argv[1:]:{'unit':unit,'full':full,'joined':joined}[k]()
