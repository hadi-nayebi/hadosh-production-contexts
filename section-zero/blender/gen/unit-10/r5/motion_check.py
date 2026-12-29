"""Measure decoded shot motion at 30 samples per second alongside full-frame checksums."""
import numpy as np,subprocess as sp,json,sys
p=sys.argv[1]
with sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-filter_threads','1','-i',p,'-an','-vf','scale=320:180:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)as s:
 a=None;seq=[];brightness=[]
 while (data:=s.stdout.read(320*180)):
  b=np.frombuffer(data,dtype='uint8').astype('int16')
  brightness.append(float(b.mean()))
  if a is not None:seq.append(float(np.abs(a-b).mean()))
  a=b
 assert s.wait()==0 and len(seq)==7577
def features(n):
 c=np.convolve(seq,np.ones(n)/n,mode='valid')
 return {'fastest':[int(c.argmax()+2),round(c.max(),5)],'quietest':[int(c.argmin()+2),round(c.min(),5)]}
print(json.dumps(dict(frames=len(seq)+1,firstFrame=1,differenceAt=[features(n) for n in (1,30,90)],unchanged=sum(x==0 for x in seq),meanBrightness=[min(brightness),max(brightness)],cuts=[int(i+2)for i in np.argsort(seq)[-8:]],checkpoints=[features(1)]),indent=2))
