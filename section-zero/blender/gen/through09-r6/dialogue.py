"""Build the viewing and assembly track with an unchanged initial AAC packet sequence."""
import wave,subprocess as sp,sys,json,hashlib,os,shutil
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parent)
src=Path('audio/Original.mp4')
rate=48000
def at(s):return round(s*rate)
cut=(10150*1600+at(83.25))//1024*1024
preroll=8
total=24152*1600
FF=['ffmpeg','-v','error','-xerror','-nostdin','-y','-filter_threads','1','-threads','1']
def pcm(path,n,m):
 raw=sp.check_output(FF+['-ss','%.10f'%(n/rate),'-i',path,'-map','0:a','-af',f'atrim=end_sample={m-n}','-f','f32le','-ac','2','-ar','48000','-'])
 x=np.frombuffer(raw,'<f4').reshape(-1,2)
 assert len(x)==m-n,(n,m,len(x))
 return x
def export():
 prior=Path('audio/base.aac');tail=Path('audio/tail.aac')
 sp.run(FF+['-i',src,'-map','0:a','-frames:a',str(1+cut//1024),'-c:a','copy','-f','adts',prior],check=True)
 p=sp.Popen(FF+['-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','aac','-threads','1','-b:a','192k','-f','adts',tail],stdin=sp.PIPE)
 start=cut-1024*preroll
 # Read continuously to retain the sample grid of the long master, including all music overlaps.
 s=sp.Popen(FF+['-ss','%.10f'%(start/rate),'-i',src,'-map','0:a','-af',f'atrim=end_sample={24500*1600-start}','-ac','2','-ar','48000','-f','f32le','-'],stdout=sp.PIPE)
 pos=start;written=start
 def advance(endpoint,keep=True):
  nonlocal pos,written
  while pos<endpoint:
   n=min(4*rate,endpoint-pos);buf=s.stdout.read(8*n);assert len(buf)==8*n
   if keep:p.stdin.write(buf);written+=n
   pos+=n
 snapshots=[]
 for u,base,a,b,removed in [(5,10150,at(83.68),at(86),348*1600),(6,13306,at(19.6),at(24.89),0),(7,15652,at(72.365),at(104.89),0),(8,18812,at(4.1),at(10.62),0)]:
  start_old=base*1600+a
  advance(start_old)
  dry=pcm(f'audio/{u:02d}.wav',a,b).copy()
  advance(pos+removed,False)
  buf=s.stdout.read((b-a)*8);pos+=b-a
  old=np.frombuffer(buf,'<f4').reshape(-1,2)
  for right,pad in [(False,at(.025 if u==7 else .07)),(True,at(.32 if u==7 else .07))]:
   sl=slice(-pad,None) if right else slice(0,pad)
   comparison=old[sl] if right or not removed else pcm(src,start_old,start_old+pad)
   v=dry[sl]
   alpha=np.sin(np.linspace(0,np.pi/2,pad,dtype='f'))[:,None]**2
   if right:alpha=alpha[::-1]
   snapshots.append(dict(unit=u,side='out' if right else 'in',correlation=round(float(np.corrcoef(comparison.ravel(),v.ravel())[0,1]),6),rms=[round(float(np.std(j)),6) for j in [comparison,v]]))
   dry[sl]=v*alpha+comparison*(1-alpha)
  p.stdin.write(dry.tobytes());written+=b-a
 advance(24500*1600)
 assert written==total and not s.stdout.read(1) and s.wait()==0
 p.stdin.close();assert p.wait()==0
 with prior.open('ab') as dst,tail.open('rb') as stream:
  for i in range(preroll+1):
   h=stream.read(7);assert h[0]==255 and (h[1]&241)==241
   length=(int.from_bytes(h[3:6],'big')>>5)&8191;assert len(stream.read(length-7))==length-7
  shutil.copyfileobj(stream,dst)
 last=(total+1023)//1024
 end=total-(last-1)*1024
 bsf=(r'aac_adtstoasc,setts=ts=(N-1)*DURATION:'+fr'duration=if(eq(N\,{last})\,DURATION*{end}/1024\,DURATION)')
 sp.run(FF+['-f','aac','-i',prior,'-map','0:a:0','-c:a','copy','-bsf:a',bsf,'-movie_timescale','48000','-avoid_negative_ts','disabled','audio/R6.m4a'],check=True)
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json','audio/R6.m4a']))['streams'][0]
 assert info['duration_ts']==total and info['start_pts']==0 and int(info['nb_frames'])==last+1
 def prefix(path):
  return sp.check_output(FF+['-i',path,'-map','0:a','-frames:a',str(1+cut//1024),'-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
 same=prefix(src)
 assert same==prefix('audio/R6.m4a')
 result=dict(samples=total,kept_intro_samples=cut,kept_aac_including_priming=1+cut//1024,intro=same,intervals=snapshots)
 print(result,flush=True)
 Path('audio/sound.json').write_text(json.dumps(result,indent=2)+'\n')
 prior.unlink();tail.unlink()
if __name__=='__main__':export()
