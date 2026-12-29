"""Pre-09 edits. Local cut references below are zero-based, half open."""
from build import *
SEGMENTS=[
 ('old',0,5250),
 ('unit-03',5250,8188),
 ('unit-04',8188,10150),
 ('unit-05',0,2808),
 ('unit-06',0,2346),
 ('keep-07a',15652,15815),
 ('old',15815,17402),
 ('unit-07',1750,3160),
 ('keep-08a',18812,18815),
 ('old',18815,18990),
 ('change-08a',178,315),
 ('keep-08b',19127,19315),
 ('old',19315,19632),
 ('change-08b',820,914),
 ('keep-08c',19726,19815),
 ('old',19815,21207),
 ('change-08c',2395,2470),
 ('keep-08d',21282,21315),
 ('old',21315,21793),
 ('change-08d',2981,3086),
 ('keep-08e',21898,22065),
 ('old',22065,22106)]
assert sum(hi-lo for _,lo,hi in SEGMENTS)==21758
jobs={k:(a,b)for k,a,b in SEGMENTS if k!='old'}
def original(key):return key=='old'or key.startswith('keep')
def target(k):return P/(k+'.mp4')
def ready(k):
 a,b=jobs[k]
 if k in ('unit-03','unit-04'):
  u=int(k[-1])
  if not (R/f'open/work{u}.log').read_text().rstrip().endswith('Blender quit'):return False
  import conform
  need={x for n,x in conform.references(u).items() if x and (a-start[u-1])<n<=(b-start[u-1])}
  return all((R/f'open/render{u}'/f'{f:04}.{ext}').is_file()for f in need for ext in ('png','json'))
 if k=='unit-07':return (R/'u7/final-join.json').is_file()
 if k.startswith('change-08'):return (R/f'u8/out/{a+1:05}-{b:05}.mp4').is_file()
 return True
def partial(k):
 import conform
 u=int(k[-1]);a,b=jobs[k];n=b-a
 first=a-start[u-1]+1;last=b-start[u-1]
 assert (u,first,last)in ((3,1147,4084),(4,1,1962))
 tmp=target(k).with_suffix('.partial.mp4')
 proc=sp.Popen(FF+FMT+['-i','pipe:0','-map','0:v','-an']+X264+[str(tmp)],stdin=sp.PIPE)
 class Sink:
  def __init__(self):self.h=hashlib.sha256();self.n=0
  def write(self,buf):
   assert len(buf)==1280*720*3//2
   self.h.update(buf);self.n+=1
   if self.n%300==0:print('CONFORM',u,self.n,n,flush=True)
   return proc.stdin.write(buf)
 sink=Sink();then=time.time()
 try:conform.stream(u,first,last,sink)
 finally:
  proc.stdin.close()
  rc=proc.wait()
 assert rc==0 and sink.n==n,(rc,sink.n)
 check(tmp,n)
 record=dict(unit=k,file_sha=sha(tmp),frames=n,bytes=tmp.stat().st_size,input_start=a,input_yuv=sink.h.hexdigest(),source='R5 + native Cycles regions',conform=sha(R/'conform.py'),job=sha(R/f'open/jobs{u}.json'),local_inclusive=[first,last])
 (P/(k+'.json')).write_text(json.dumps(record,indent=2)+'\n');tmp.replace(target(k))
 print('CONFORM DONE',k,n,record['bytes'],round(time.time()-then,2),flush=True)
def produce(k):
 a,b=jobs[k]
 if original(k):return file_reel(k,MASTER,a,b)
 if k=='unit-07':
  src=R/'u7/Picture-07-f1751-f3160.mp4'
  assert sha(src)==json.loads((R/'u7/final-join.json').read_text())['sha256']
 elif k.startswith('change-08'):src=R/f'u8/out/{a+1:05}-{b:05}.mp4'
 elif k in ('unit-05','unit-06'):src=R/f'u56/Picture-0{k[-1]}.mp4'
 else:return partial(k)
 assert int(info(src)['nb_frames'])==b-a
 return file_reel(k,src,0,b-a)
def render():
 order=['unit-05','unit-06','unit-07']+[k for k in jobs if k.startswith('change')]+[k for k in jobs if k.startswith('keep')]+['unit-04','unit-03']
 assert set(order)==set(jobs)
 last=None
 while True:
  todo=[k for k in order if not target(k).exists()]
  if not todo:break
  todo_ready=[k for k in todo if ready(k)]
  if not todo_ready:
   if todo!=last:print('WAIT',todo,flush=True);last=todo
   time.sleep(8);continue
  k=todo_ready[0]
  print('START',k,time.ctime(),flush=True)
  produce(k)
 print('REELS COMPLETE',time.ctime())
if __name__=='__main__':render()
