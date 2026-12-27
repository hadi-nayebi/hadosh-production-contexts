import subprocess,numpy as np,sys,json
src,out=sys.argv[1],sys.argv[2]
W,H=320,180
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
prev=None;mad=[];frac=[];maxd=[]
while True:
  b=p.stdout.read(W*H)
  if len(b)<W*H: break
  f=np.frombuffer(b,np.uint8).astype(np.int16)
  if prev is None: mad.append(0);frac.append(0);maxd.append(0)
  else:
    d=np.abs(f-prev); mad.append(float(d.mean())); frac.append(float((d>6).mean())); maxd.append(int(d.max()))
  prev=f
np.save(out,np.array([mad,frac,maxd]))
print(len(mad))
