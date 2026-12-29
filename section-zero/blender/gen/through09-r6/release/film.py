"""Re-render frames from the native scene in independently restartable intervals."""
from pathlib import Path
import subprocess as sp,sys,os,time,hashlib,json
P=Path(__file__).resolve().parent
B=P/'filmwork/unit9-final/Picture-09-GEN.blend'
D=Path(sys.argv[1]).resolve()
D.mkdir(exist_ok=True,parents=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
key=digest(B)+':'+digest(P/'render/vector09.py')+':'+digest(P/'render/emission09.cc')
def lowram():
 info=Path('/proc/meminfo')
 if not info.exists():return False
 return int(info.read_text().split('MemAvailable:')[1].split()[0])<1150000
for j,a in enumerate(range(1,2395,135)):
 if len(sys.argv)>3 and j%int(sys.argv[3])!=int(sys.argv[2]):continue
 b=min(2394,a+134);p=D/f'{a:05}.mp4';log=p.with_suffix('.json')
 if p.exists() and log.exists() and json.loads(log.read_text())==[key,a,b,digest(p)]:continue
 for attempt in range(6):
  while lowram():time.sleep(4)
  tmp=D/f'.{a}_{attempt}_{os.getpid()}.mp4'
  print('RUN',a,b,time.asctime(),flush=True)
  try:
   sp.run(['bash',P/'render/run09.sh',B,'film',str(a),str(b),tmp],check=True)
   q=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,duration_ts,time_base,extradata_hash','-show_data_hash','sha256','-of','json',tmp]))['streams'][0]
   assert (q['time_base'],q['duration_ts'],int(q['nb_read_frames']))==('1/90000',(b-a+1)*3000,b-a+1),q
   print('CHECK',a,q,flush=True)
   tmp.replace(p);log.write_text(json.dumps([key,a,b,digest(p)]));break
  except (sp.CalledProcessError,AssertionError) as exc:
   print(exc,flush=True);time.sleep(6)
 else:raise SystemExit('Failed '+str(a))
