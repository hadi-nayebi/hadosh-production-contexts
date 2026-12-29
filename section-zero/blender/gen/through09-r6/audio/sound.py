"""Rebuild the edited passages. Run beside the voice sources and the original numbered sound folders."""
from pathlib import Path
import json, subprocess as sp, sys, os, wave, hashlib
import numpy as np
os.chdir(Path(__file__).resolve().parent)
R=48000
def t(q):return round(q*R)
def decode(p,s,d,R=48000,ch=2):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-ss',str(s),'-i',p,'-t',str(d),'-f','f32le','-ar',str(R),'-ac',str(ch),'-']),np.float32).reshape(-1,ch)
def put(name,x,bits):
 with wave.open(name+'.wav','wb') as h:
  h.setparams((2,bits//8,R,0,'NONE','not compressed'))
  if bits==16: h.writeframes(x.astype('<i2').tobytes())
  else:
   assert bits==24
   for i in range(0,len(x),R*4): h.writeframes(x[i:i+R*4].astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
def ramp(n):return np.sin(np.linspace(0,np.pi/2,n,dtype='f'))**2
def session(n,lines,gain,length):
 src=decode({6:'p3.wav',7:'p1.wav',8:'p2.wav'}[n],0,40,ch=1).reshape(-1)
 dry=np.zeros(length,np.float32)
 info=[]
 for tag,a,b,dst,msg in lines:
  srcfile={6:"p3.wav",7:"p1.wav",8:"p2.wav"}[n]
  x,y=t(a),t(b)
  if tag=="B081":srcfile="p4.wav"
  signal=src if tag!="B081" else decode(srcfile,0,5,ch=1).reshape(-1)
  z=t(dst); pad=min(t(.067),len(signal)-y,x)
  body=signal[x-pad:y+pad].copy()*np.float32(10**(gain/20))
  body[:pad]*=ramp(pad);body[-pad:]*=ramp(pad)[::-1]
  assert not np.any(dry[z-pad:z+y-x+pad])
  peak=np.abs(body);lim=.75+.095*np.tanh((peak-.75)/.095)
  dry[z-pad:z+y-x+pad]=np.where(peak>.75,np.sign(body)*lim,body)
  info.append(dict(id=tag,file=srcfile,start=dst,end=round((z+y-x)/R,6),text=msg,source_start_sample=x,source_end_sample=y,programme_start_sample=z,rate=R,trim_db=gain))
 Path(f'{n:02}.json').write_text(json.dumps(info,indent=2)+'\n')
 return dry
def seven():
 lines=[
 ('B078',.266708,2.6645,72.95,'Size, age, and speed started as measurements.'),
 ('B078',3.020208,4.913458,75.84,'Now each is an idea we can point to.'),
 ('B078.1',5.082667,5.742583,78.10,'So is water.'),
 ('B078.1',6.189,6.767958,79.18,'Or glass.'),
 ('B081',.242875,3.556208,80.48,'What if we choose each axis to show what these ideas have in common?'),
 ('B081.1',10.698833,13.0045,84.45,'Water, wood, and stone come from nature.'),
 ('B081.2',13.541417,15.948,87.60,'Boats, houses, and bricks are things we make.'),
 ('B081.3',16.422542,18.33725,90.90,'Size, age, and speed describe them.'),
 ('B082',18.744792,21.34825,94.00,'Patrol, sport, and transport are things we do.'),
 ('B079',21.716833,25.068125,97.82,"We've given objects, properties, and activities a place on the same map."),
 ('B079',25.380208,26.547833,102.35,"That's our concept space.")]
 frames=3160*1600
 edit=session(7,lines,-.93,frames)
 offset=t(72.4)
 with wave.open('seven/Unit-07-voice.wav') as h: dry=np.frombuffer(h.readframes(frames),'<i2').copy().reshape(-1,2)
 dry[offset:]=np.rint(edit[offset:]*32768).astype('<i2')[:,None]
 put('07-dry',dry,16)
 bed=np.memmap('seven/pickup/score.s16le',np.int16,'r').reshape(-1,2)
 assert len(bed)==frames
 for i in range(0,frames,R):
  y=dry[i:i+R].astype(np.int32)+bed[i:i+R]
  assert np.max(abs(y))<32768,(i,y.min(),y.max(),bed.min(),bed.max())
  dry[i:i+R]=y
 print('seven peak',abs(dry).max()/32768)
 put('07',dry,16)
def eight():
 lines=[('B079.2',.233708,5.36558,4.85,'With arrows of equal length, the tips trace a sphere. In higher dimensions, a hypersphere.')]
 frames=3294*1600
 edit=session(8,lines,-.2,frames)
 a,b=t(4.16),t(10.58)
 new=np.rint(edit[a:b]*8388608).astype('<i4')[:,None]
 prev=np.rint(decode('eight/Dialogue.wav',a/R,(b-a)/R)*8388608).astype('<i4')
 for source,out in [('Dialogue','08-dry'),('Unit-08','08')]:
  with wave.open(out+'.wav','wb') as h:
   h.setparams((2,3,R,0,'NONE','not compressed'))
   raw=sp.Popen(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i','eight/'+source+'.wav','-f','s24le','-'],stdout=sp.PIPE)
   h.writeframes(raw.stdout.read(a*6))
   crop=raw.stdout.read((b-a)*6)
   chunk=np.frombuffer(crop,'u1').reshape(-1,3)
   x=np.zeros((len(chunk),4),'u1');x[:,1:]=chunk
   X=(x.view('<i4').reshape(-1,2)>>8)
   if source=='Dialogue':assert np.array_equal(X,prev)
   X+=new-prev
   print(out,'peak',np.max(abs(X))/8388608)
   assert np.max(abs(X))<8388608
   h.writeframes(X.view('u1').reshape(-1,4)[:,:3].tobytes())
   while True:
    block=raw.stdout.read(6*R)
    if not block:break
    h.writeframes(block)
   assert raw.wait()==0 and h.getnframes()==frames
def five():
 x=decode('Original.mp4',10150/30,105.2)
 a,b,d=t(84.263),t(84.596),348*1600
 assert len(x)==3156*1600
 w=np.linspace(0,np.pi/2,b-a)[:,None].astype('f')
 y=x[:2808*1600].copy();y[a:b]=x[a:b]*np.cos(w)+x[a+d:b+d]*np.sin(w)
 y[b:]=x[b+d:]
 assert np.max(abs(y))<1
 put('05',np.rint(y*32768),16)
 Path('05.json').write_text(json.dumps([dict(id='boatness',start=81.6,end=84.24,text="Let's make up a word for it. Boatness."),dict(id='return',start=85.2,end=88.35,text='Now look back down that arrow toward the local origin.')],indent=2)+'\n')
def six():
 frames=2346*1600
 x=decode('Original.mp4',13306/30,78.2).copy()
 assert len(x)==frames
 lines=[('purpose',.217333,1.332917,19.99,"Let's choose a different three."),('purpose',1.817917,2.372625,21.42,'This time,'),('purpose',2.816542,4.872875,22.23,'we want to know what each boat is used for.')]
 dry=session(6,lines,-.33,frames)
 a,b=t(19.64),t(24.8)
 # The studio score is a shared input. Align by direct channel difference against the released mix.
 # The conformed excerpt can be supplied instead of the whole track.
 bed=Path('Bed-06.wav')
 if not bed.exists():
  assert hashlib.sha256(Path('score.mp3').read_bytes()).hexdigest()=='bd790d65a86d6d8cbf12058e22f1b5c1d1b2e48433bbfeb807edea9d20235dc5'
  score=decode('score.mp3',(20508997+a)/R,(b-a)/R)
  put('Bed-06',np.rint(score*8388608),24)
 score=decode(str(bed),0,(b-a)/R)
 ref=x[a:b]
 match=np.corrcoef(np.diff(ref,axis=1)[:,0],np.diff(score,axis=1)[:,0])[0,1]
 print('channel difference match',match)
 assert match>.76
 n=t(.246)
 w=np.ones(b-a,np.float32);w[:n]=ramp(n);w[-n:]=ramp(n)[::-1]
 gain=np.interp(np.arange(b-a)+a,[t(v) for v in (19.64,19.92,20.25,21.65,22.35,24.8)],[.114,.10,.073,.070,.055,.055]).astype('f')
 x[a:b]=ref*(1-w)[:,None]+(score*gain[:,None]+dry[a:b,None])*w[:,None]
 print('six peak',np.max(abs(x)))
 assert np.max(abs(x))<1
 put('06',np.rint(x*32768),16)
if __name__=="__main__":
 for k in sys.argv[1:]: globals()[k]()
