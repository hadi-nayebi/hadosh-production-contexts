from pathlib import Path
import sys,subprocess,hashlib,numpy as np
def run(v,time,kind):
 a=['-map','0:v:0','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo'] if kind=='v' else ['-map','0:a:0','-t','0.120','-f','s16le']
 return subprocess.check_output(['ffmpeg','-v','error','-xerror','-ss',f'{time:.6f}','-i',v]+a+['-'])
base=Path(sys.argv[1])
for t in [0, 1/30, 0.5, 8.9, 11.4, 18.04, 23.9, 27.0, 35.1, 45.5, 48.57, 59, 63.94, 65.9, 74, 80.78, 92.5, 98.4, 104.7, 106.6]:
 for kind in ['v','a']:
  a=run(base/'Unit5.mp4',t,kind);b=run(base/'Joined.mp4',337.5+t,kind)
  assert a and a==b,(t,kind,len(a),len(b))
  print(round(t,6),kind,len(a),len(b),a==b, int(np.max(np.abs(np.frombuffer(a,'<i2')-np.frombuffer(b,'<i2')))) if len(a)==len(b) else None)
