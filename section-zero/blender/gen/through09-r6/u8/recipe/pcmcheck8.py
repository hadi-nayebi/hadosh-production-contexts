"""Check timebase and compare the dry narration with the approved Unit 8 track."""
from pathlib import Path
import hashlib,sys,mmap,struct,json
def wave_view(mm):
 assert mm[:4]==b'RIFF' and mm[8:12]==b'WAVE'
 idx=12
 while idx<len(mm):
  typ,size=struct.unpack_from('<4sI',mm,idx)
  idx+=8
  if typ==b'fmt ':
   codec,ch,rate,byte_rate,align,bits=struct.unpack_from('<HHIIHH',mm,idx)
   assert codec in (1,65534) and ch==2 and rate==48000 and align==6 and bits==24
  if typ==b'data':
   assert size==5270400*6
   return idx
  idx+=size+(size%2)
 raise ValueError('Missing PCM')
def compare(base,edited):
 with open(base,'rb') as a,open(edited,'rb') as b,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as x,mmap.mmap(b.fileno(),0,access=mmap.ACCESS_READ) as y:
  i,j=wave_view(x),wave_view(y)
  diffs=[]
  for f in range(3294):
   k=f*9600
   if x[i+k:i+k+9600]!=y[j+k:j+k+9600]:diffs.append(f+1)
  print(base.name,len(diffs),min(diffs),max(diffs))
  return dict(old=base.name,new=edited.name,source_sha256=hashlib.sha256(x).hexdigest(),revised_sha256=hashlib.sha256(y).hexdigest(),changed_frame_blocks=len(diffs),first_different_frame=min(diffs),last_different_frame=max(diffs),identical_frame_blocks=3294-len(diffs))
if __name__=='__main__':
 src,dst,out=map(Path,sys.argv[1:])
 info=dict(dry=compare(src/'Dialogue.wav',dst/'Direction-08-R6-Dry.wav'),mix=compare(src/'Unit-08.wav',dst/'Direction-08-R6.wav'))
 out.write_text(json.dumps(info,indent=2)+'\n')
