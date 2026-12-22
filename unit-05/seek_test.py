from pathlib import Path
import sys,subprocess,hashlib,numpy as np
def run(v,time,kind):
 a=['-map','0:v:0','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo'] if kind=='v' else ['-map','0:a:0','-t','0.120','-f','s16le']
 return subprocess.check_output(['ffmpeg','-v','error','-xerror','-ss',f'{time:.6f}','-i',v]+a+['-'])
base=Path(sys.argv[1])
for t in [0,1/30,.5,2.12,8.9,11.4,12.99,14.52,17.21,18.24,19.76,20.57,21.40,22.60,23.50,24,27.0,33,35.1,35.41,39,40.22,41.54,42.11,42.87,43.56,43.85,44.15,44.52,44.88,45.5,48.57,51.88,51.63,51.70,52.27,53.6,54.46,54.53,55.49,55.83,56.20,56.27,57.0,57.30,57.94,59.04,60.12,61.56,62.41,63.07,62.03,62.97,64.05,64.24,65.9,66.6,68.53,71.11,72.34,73.18,74,75.37,78.85,79.55,80.93,82.53,83.08,84.01,84.76,85.63,86.46,87.44,88.07,90.34,92.89,94.61,95.06,95.40,96.07,97.33,98.4,98.67,99.73,100.99,102.98,103.4,104.7,106.6]:
 for kind in ['v','a']:
  a=run(base/'Unit5.mp4',t,kind);b=run(base/'Joined.mp4',337.5+t,kind)
  assert a and a==b,(t,kind,len(a),len(b))
  print(round(t,6),kind,len(a),len(b),a==b, int(np.max(np.abs(np.frombuffer(a,'<i2')-np.frombuffer(b,'<i2')))) if len(a)==len(b) else None)
