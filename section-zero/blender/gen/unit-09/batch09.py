"""Restartable 30 fps Cycles render, retaining complete frame intervals on interruption."""
import subprocess,sys,os,pathlib,time,json,tempfile
if not __debug__:raise RuntimeError('Run with assertions enabled')
import render_stamp09
base=pathlib.Path(__file__).resolve().parent
os.chdir(base)
if len(sys.argv)!=4:raise ValueError('Expected cache, first and last frames')
start,end=map(int,sys.argv[2:4])
spec=base/'filmwork/unit9-build/spec/timing.json'
if not 1<=start<=end<=json.loads(spec.read_text())['frames']:
 raise ValueError('Invalid range for the current timing')
folder=pathlib.Path(sys.argv[1]).resolve()
folder.mkdir(parents=True,exist_ok=True)
render_stamp09.verify(folder,create=True)
inputs=render_stamp09.digest(folder/'render-inputs.json')
cache=folder/'poses';cache.mkdir(exist_ok=True)
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MALLOC_ARENA_MAX='2')
os.environ.setdefault('THREADS','8')
def png(f):
 return cache/('%05d.png'%f)
def good(f):
 return render_stamp09.intact(png(f),f,inputs)
def log(*x):print(time.strftime('%H:%M:%S'),*x,flush=True)
def run(a,b):
 dest=folder/('%05d.mp4'%a)
 if render_stamp09.reusable(dest,a,b):return
 tries=0
 while True:
  missing=[f for f in range(a,b+1) if not good(f)]
  if not missing:break
  i=missing[0]
  log('Cycles',i,b,'attempt',tries)
  with open(folder/'blender.log','w') as out:
   result=subprocess.run([sys.executable,'run.py','render',str(cache),*map(str,missing)],stdout=out,stderr=subprocess.STDOUT)
  if result.returncode:
   log('stopped',result.returncode,len([f for f in missing if good(f)]))
   if good(i):tries=0
   if not good(i):
    tries+=1
    if tries>4:raise RuntimeError('check blender.log')
    time.sleep(2)
  else:assert all(good(f) for f in missing)
 log('Encode',a,b)
 with tempfile.NamedTemporaryFile(dir=folder,prefix='encoding-',suffix='.mp4',delete=False) as fp:
  tmp=pathlib.Path(fp.name)
 subprocess.run(['ffmpeg','-y','-v','error','-xerror','-nostdin','-threads','2','-framerate','30','-start_number',str(a),'-i',str(cache/'%05d.png'),'-frames:v',str(b-a+1),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','5','-crf','14','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000',str(tmp)],check=True)
 n=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(tmp)])
 assert int(n)==b-a+1
 render_stamp09.publish(tmp,dest,a,b)
 for f in range(a,b+1):
  if not (f%90==1 or f in [210,211,212,301,555,623,730,873,914,1283,1320,1326,1376,1659,1938,2010,2201,2296,2393,2394]):
   png(f).unlink()
   png(f).with_suffix('.pose.json').unlink()
if __name__=='__main__':
 for a in range(start,end+1,135):run(a,min(a+134,end))
