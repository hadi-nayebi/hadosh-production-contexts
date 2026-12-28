"""Join the continuous guide and the new sphere demonstration on the original score."""
import sys,json,subprocess as sp,hashlib,wave
from pathlib import Path
import numpy as np
from mix10 import SR,measure,blend,digest
root=Path(__file__).resolve().parent
def main(track,output):
 rep=json.loads((root/'mix10.json').read_text());score=rep['music']
 assert digest(track)==rep['mix_sha256']
 assert digest(root/'music10.flac')==score['excerpt_sha256']
 voice=root/'Map/Dialogue.wav'
 assert digest(voice)=='ae1a33eda770ec4f341859b00a46f223d10a3ed100cc3b375d0e9fc19894f734'
 n=115*SR;cut=97*SR
 t=sp.check_output(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-ss','97','-i',root/'music10.flac','-t','18','-f','s16le','-'])
 bed=np.frombuffer(t,'<i2').reshape(-1,2)
 assert len(bed)==18*SR
 source=hashlib.sha256()
 with wave.open(str(track))as a,wave.open(str(voice))as b,wave.open(str(output),'wb')as c:
  c.setparams(a.getparams())
  for i in range(97):
   data=a.readframes(SR);source.update(data);c.writeframes(data)
  for j in range(36):
   i=194+j;start=SR*j//2;end=start+SR//2
   gain0,gain1=[row[1] for row in score['gain_db'][i:i+2]]
   ticks=np.arange(start,end)/SR
   level=gain0+(gain1-gain0)*blend((ticks-j/2)*2)
   gain=10.**(level/20.)*(1-blend((ticks-17.12)/.88))
   raw=np.frombuffer(b.readframes(SR//2),'u1').reshape(-1,3).astype(np.int32)
   v=((raw[:,0]<<8)+(raw[:,1]<<16)+(raw[:,2]<<24))>>8
   vals=v.reshape(-1,2)+np.rint(256.*bed[start:end]*gain[:,None]).astype('<i4')
   assert np.max(np.abs(vals))<8388607
   c.writeframes(vals.view('u1').reshape(-1,4)[:,:3].tobytes())
 with wave.open(str(output))as d:
  assert d.getnframes()==n
  check=hashlib.sha256()
  for i in range(97):check.update(d.readframes(SR))
 assert source.digest()==check.digest()
 doc=dict(samples=n,frames=3450,original_mix_through_sample_exclusive=cut,music_start=26427462,study_score_end=26427462+n,guide_lines=19,track_sha256=digest(output),levels=measure(output),ride_pcm=source.hexdigest())
 assert doc['levels']['true_peak_dbtp']<=-1
 print(doc)
 (root/'Study.json').write_text(json.dumps(doc,indent=1)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]),root/'Study.wav')
