"""Encode the full frame clock from the Blender emitters. Segments never resample time."""
from pathlib import Path
import hashlib,json,time,concurrent.futures as cf,subprocess as sp,sys,os
D=Path(__file__).resolve().parent
cache,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True)
flags=['-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-preset','veryfast','-crf','19.1','-threads','2','-bf','3','-x264-params','b-pyramid=normal:scenecut=0:keyint=90','-video_track_timescale','90000','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv']
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
meta={'inputs':{p.name:sha(p) for p in [D/'film',D/'encode.py',*sorted(cache.glob('*.bin'))]},'flags':flags,'ffmpeg':sp.check_output(['ffmpeg','-version']).decode().splitlines()[0]}
stamp=out/'render.json'
if stamp.exists():
 if json.loads(stamp.read_text())!=meta:raise SystemExit('Changed scene, encoder or renderer. Use a new folder.')
else:
 if any(out.iterdir()):raise SystemExit('Unidentified existing render folder. Use a new folder.')
 stamp.write_text(json.dumps(meta,indent=2))
def run(pair):
 a,b=pair
 path=out/f'p{a:05d}.mp4';tmp=path.with_suffix('.tmp.mp4')
 pin=path.with_suffix('.sha256')
 if path.exists():
  assert pin.read_text().strip()==sha(path),path
  return
 start=time.time()
 with sp.Popen([D/'film',cache,'-',*map(str,range(a,b))],stdout=sp.PIPE) as proc:
  sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','1280x720','-framerate','30','-i','pipe:0','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p',*flags,tmp],stdin=proc.stdout,check=True)
  assert proc.wait()==0
 assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',tmp]))==b-a
 pin.write_text(sha(tmp))
 tmp.rename(path)
 print(path.name, b-a, round(time.time()-start,1),path.stat().st_size,flush=True)
N=(cache/'sky.bin').stat().st_size//76;frames=list(range(1,N+1,270))+[N+1];parts=list(zip(frames,frames[1:]))
if len(sys.argv)>3:parts=[parts[int(i)]for i in sys.argv[3:]]
with cf.ThreadPoolExecutor(max_workers=int(os.getenv('PARALLEL','3')))as pool:
 list(pool.map(run,parts))
if len(sys.argv)>3:sys.exit()
lst=out/'parts.txt';lst.write_text(''.join("file 'p%05d.mp4'\n"%a for a,b in parts))
sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',lst,'-c:v','copy','-video_track_timescale','90000',out/'picture.partial.mp4'],check=True)
movie=out/'picture.partial.mp4'
assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',movie]))==N
(out/'picture.sha256').write_text(sha(movie)+'\n')
movie.replace(out/'picture.mp4')
