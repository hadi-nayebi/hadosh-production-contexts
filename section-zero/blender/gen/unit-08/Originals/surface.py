"""Rebuild the single revision from a supplied performance, leaving prior takes intact."""
from pathlib import Path
from prepare import process
import tempfile,sys,wave,hashlib
base=Path(__file__).resolve().parent
def read(p):
 with wave.open(str(p),'rb') as f:
  assert f.getparams()[:3]==(1,3,48000)
  return f.readframes(f.getnframes())
with tempfile.TemporaryDirectory() as d:
 take=Path(d)/'Surface.wav'
 result=process(base/'raw/Surface.wav',take,2400,228480,.56,.802)
 print('Surface',result['lufs'],result['true_peak_dbtp'])
 # The previous word ends at 35.66 seconds. The voice file begins at 32.42.
 # Splice at silence and leave a 0.49 s natural pause before the new phrase.
 old=read(base/'R5/B079.5.wav')
 cut=round(3.61*48000)
 pcm=bytearray(old[:cut*3])
 # Fade only the residual room tone before the edit.
 import numpy as np
 a=np.frombuffer(bytes(pcm[-960*3:]),dtype='u1').reshape(-1,3).astype('i4')
 b=(((a[:,0]|a[:,1]<<8|a[:,2]<<16)<<8)>>8)
 assert max(abs(b))<8389
 y=np.rint(b*.5*(1+np.cos(np.linspace(0,np.pi,960)))).astype('<i4')
 pcm[-960*3:]=y.view('u1').reshape(-1,4)[:,:3].tobytes()
 pcm+=read(take)
 target=base.parent/'filmwork/audio/Takes/B079.5.wav'
 if '--write' in sys.argv:
  with wave.open(str(target),'wb') as w:
   w.setparams((1,3,48000,0,'NONE','not compressed'));w.writeframes(pcm)
 assert read(target)==pcm
 print('Verified B079.5',len(pcm)//3,hashlib.sha256(pcm).hexdigest())
