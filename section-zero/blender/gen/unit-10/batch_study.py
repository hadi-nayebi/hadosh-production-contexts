"""Restartable 30 fps Cycles render, retaining complete frame intervals on interruption."""
import subprocess,sys,os,pathlib,time,hashlib,json
base=pathlib.Path(__file__).resolve().parent
os.chdir(base)
if not (base/'run_study.py').is_file():
 raise FileNotFoundError('Extract the entire review folder, including run_study.py.')
folder=pathlib.Path(sys.argv[1]).resolve()
folder.mkdir(parents=True,exist_ok=True)
cache=folder/'poses';cache.mkdir(exist_ok=True)
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MALLOC_ARENA_MAX='2')
os.environ.setdefault('THREADS','8')
os.environ.setdefault('SAMPLES','3')
def png(f):
 return cache/('%05d.png'%f)
def good(f):
 p=png(f)
 if not p.exists():return False
 with p.open('rb') as handle:
  if p.stat().st_size<300:return False
  handle.seek(-8,2);return handle.read(4)==b'IEND'
def log(*x):print(time.strftime('%H:%M:%S'),*x,flush=True)
def run(a,b):
 if (folder/('%05d.mp4'%a)).exists():return
 tries=0
 while True:
  missing=[f for f in range(a,b+1) if not good(f)]
  if not missing:break
  i=missing[0]
  log('Cycles',i,b,'attempt',tries)
  with open(folder/'blender.log','w') as out:
   result=subprocess.run([sys.executable,'run_study.py','render',str(cache),str(i)+':'+str(b)],stdout=out,stderr=subprocess.STDOUT)
  if result.returncode:
   log('stopped',result.returncode,len([f for f in missing if good(f)]))
   if not good(i):
    tries+=1
    if tries>20:raise RuntimeError('check blender.log')
    time.sleep(5)
  else:assert all(good(f) for f in missing)
 log('Encode',a,b)
 tmp=folder/'temp.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-xerror','-nostdin','-threads','2','-framerate','30','-start_number',str(a),'-i',str(cache/'%05d.png'),'-frames:v',str(b-a+1),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','5','-crf','14','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000',str(tmp)],check=True)
 n=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(tmp)])
 assert int(n)==b-a+1
 tmp.rename(folder/('%05d.mp4'%a))
 for f in range(a,b+1):
  png(f).unlink()
if __name__=='__main__':
 start,end=map(int,sys.argv[2:4])
 for a in range(start,end+1,90):run(a,min(a+89,end))
