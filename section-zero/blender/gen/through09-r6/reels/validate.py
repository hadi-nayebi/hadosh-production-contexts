"""Decode each completed reel and prove equality to pre-encode YUV."""
from reelplan import *
def validate():
 fixed='--fixed'in sys.argv
 work={'unit-04-fixed':jobs['unit-04']}if fixed else jobs
 out=P/('yuv-04-fixed.json'if fixed else 'yuv.json')
 proofs=json.loads(out.read_text())if out.is_file()else {}
 while True:
  waiting=False
  for k,(a,b) in work.items():
   q=target(k)
   if not q.is_file():waiting=True;continue
   if k in proofs:continue
   record=json.loads(q.with_suffix('.json').read_text())
   assert b-a==record['frames'] and record['bytes']==q.stat().st_size and sha(q)==record['file_sha']
   check(q,b-a)
   h=sp.check_output(FF+['-i',q,'-map','0:v:0','-an','-threads','1','-pix_fmt','yuv420p','-f','hash','-hash','SHA256','-'],text=True).strip().split('=')[1]
   assert h==record['input_yuv'],(k,h,record['input_yuv'])
   proofs[k]=dict(yuv_sha256=h,file_sha256=record['file_sha'],frames=b-a,bytes=q.stat().st_size)
   print('YUV CHECK',k,b-a,h[:12],time.ctime(),flush=True)
   out.write_text(json.dumps(proofs,indent=2)+'\n')
  if not waiting or '--available'in sys.argv:break
  time.sleep(9)
 for k,r in proofs.items():assert r['file_sha256']==sha(target(k))
 if '--available'not in sys.argv:assert set(proofs)==set(work)
 print('VERIFIED',len(proofs),sum(x['frames'] for x in proofs.values()),sum(x['bytes']for x in proofs.values()))
def release():
 from patch04 import final_segments
 parts=final_segments()
 proofs=json.loads((P/'yuv.json').read_text())
 del proofs['unit-04']
 proofs.update(json.loads((P/'yuv-04-fixed.json').read_text()))
 assert set(proofs)=={k for k,_,_ in parts if k!='old'}
 for k,r in proofs.items():assert sha(target(k))==r['file_sha256']
 assert sum(x['frames']for x in proofs.values())==12518
 (P/'verified.json').write_text(json.dumps(proofs,indent=2)+'\n')
 print('RELEASE VERIFIED',len(proofs),sum(x['frames']for x in proofs.values()),sum(x['bytes']for x in proofs.values()))
if __name__=='__main__':
 if '--release'in sys.argv:release()
 else:validate()
