from pathlib import Path
import sys,subprocess,hashlib,numpy as np
def run(v,time,kind):
 a=['-map','0:v:0','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo'] if kind=='v' else ['-map','0:a:0','-t','0.120','-f','s16le']
 return subprocess.check_output(['ffmpeg','-v','error','-xerror','-ss',f'{time:.6f}','-i',v]+a+['-'])
base=Path(sys.argv[1])
for t in [0,1/30,.5,2.12,8.9,11.4,14.52,17.21,18.24,19.76,20.57,24,27.0,33,35.1,35.41,39,40.22,41.54,42.11,42.87,43.56,43.85,44.15,44.52,44.88,45.5,48.57,51.88,52.47,53.6,53.73,54.31,55.4,59.56,61.81,63.94,65.9,68.53,74,75.37,80.78,88.54,92.5,98.4,98.67,99.73,100.99,102.98,103.4,104.7,106.6]:
 for kind in ['v','a']:
  a=run(base/'Unit5.mp4',t,kind);b=run(base/'Joined.mp4',337.5+t,kind)
  assert a and a==b,(t,kind,len(a),len(b))
  print(round(t,6),kind,len(a),len(b),a==b, int(np.max(np.abs(np.frombuffer(a,'<i2')-np.frombuffer(b,'<i2')))) if len(a)==len(b) else None)
