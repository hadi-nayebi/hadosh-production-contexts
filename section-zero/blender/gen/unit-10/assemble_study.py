"""Assemble 3,450 verified pictures, the map clip and the optional Unit 9 R1 lead-in."""
import subprocess as sp,hashlib,sys,json,os,wave
from pathlib import Path
P=Path(__file__).resolve().parent
mix=P/'filmwork/audio/Study.wav'
def run(*args):
 sp.run(['ffmpeg','-loglevel','error','-xerror','-n','-nostdin','-threads','2','-filter_threads','1',*map(str,args)],check=True)
def h(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def names(files,path):
 path.write_text(''.join("file '"+str(f.resolve()).replace("'","'\\''")+"'\n" for f in files))
def assemble(d,stage,prev=None,br=None):
 stage.mkdir(parents=True,exist_ok=True)
 files=sorted(d.glob('0????.mp4'))
 assert [int(f.stem)for f in files]==list(range(1,1051,90))+list(range(1051,2911,90))+list(range(2911,3451,90))
 groups=[('Direction-Unit-10-Ride-and-Sphere',files,0.),('Direction-Unit-10-Word-Sphere',[f for f in files if int(f.stem)>2910],97.)]
 if prev and br:
  assert h(prev)=='949c808f2221b122f9ff33b1e5a3e9e0e164bd17358f67305a6762efb56556db'
  assert h(br)=='25d09563608b2cd9e3f032ca40ef8feec7506c5b791c2603b6487140bdece41e'
  lead=stage/'lead.mp4'
  run('-ss','78','-i',prev,'-map','0:v:0','-frames:v','360','-an','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-preset','fast','-crf','13','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale',90000,lead)
  with wave.open(str(br))as a,wave.open(str(mix))as b,wave.open(str(stage/'lead.wav'),'wb')as c:
   c.setparams(b.getparams())
   c.writeframes(a.readframes(48000*13));b.setpos(48000);c.writeframes(b.readframes(48000*114))
  groups.append(('Direction-09-into-10-Sphere',[lead]+files,-12.))
 for name,items,offset in groups:
  listing=stage/(name+'.txt');names(items,listing)
  opts=['-f','concat','-safe',0,'-i',listing]
  if offset>0:opts+=['-ss',offset]
  opts+=['-i',mix if offset>=0 else stage/'lead.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-ar',48000,'-ac',2,'-b:a','320k','-video_track_timescale',90000,'-movie_timescale',48000,'-avoid_negative_ts','disabled','-movflags','+faststart']
  path=stage/(name+'.mp4')
  run(*opts,path)
  print(name,path.stat().st_size,h(path),flush=True)
if __name__=='__main__':assemble(*map(Path,sys.argv[1:]))
