"""Rerendered U4 shadows, restricted to the first 18 poses. Keep the remaining video lossless."""
from reelplan import *
import conform
from tempfile import TemporaryDirectory
FIX=R/'u34/fixes/render4'
if not FIX.is_dir():FIX=R/'open/reference/render4'
def final_segments():
 assert target('unit-04-fixed').exists()
 return [('unit-04-fixed' if k=='unit-04' else k,a,b)for k,a,b in SEGMENTS]
def rawframes(source,start,count):
 f=sp.Popen(FF+['-ss',t(start),'-i',source,'-map','0:v:0','-an','-frames:v',str(count),'-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
 for i in range(count):
  b=f.stdout.read(1280*720*3//2);assert len(b)==1382400
  yield b
 assert f.stdout.read(1)==b'' and f.wait()==0
def apply_patch(folder):
 folder=Path(folder)
 base=target('unit-04')
 rec=json.loads(base.with_suffix('.json').read_text())
 assert sha(base)==rec['file_sha'] and rec['frames']==1962
 assert rec['conform']==sha(R/'conform.py') and rec['job']==sha(R/'open/jobs4.json')
 assert all((FIX/f'{k:04}.{s}').is_file()for k in range(1,19)for s in ('json','png'))
 raw=folder/'first.mp4'
 tree=folder/'open';tree.mkdir()
 for p in ('Chapter-1','jobs4.json'):(tree/p).symlink_to(R/'open'/p)
 (tree/'render4').symlink_to(FIX)
 (folder/'audio').symlink_to(R/'audio')
 encoder=sp.Popen(FF+FMT+['-i','pipe:0','-map','0:v:0','-an']+X264+[raw],stdin=sp.PIPE)
 h=hashlib.sha256();frames=[]
 class Sink:
  def write(self,v):
   assert len(v)==1382400
   h.update(v);frames.append(hashlib.sha256(v).digest())
   return encoder.stdin.write(v)
 sink=Sink()
 try:
  os.chdir(folder)
  assert all(conform.references(4)[i]==i for i in range(1,19))
  conform.stream(4,1,18,sink)
  assert len(frames)==18
  os.chdir(P)
  for v in rawframes(base,18,232):sink.write(v)
 finally:
  os.chdir(P);encoder.stdin.close();status=encoder.wait()
 assert status==0 and len(frames)==250
 check(raw,250)
 print('Encoded corrected first GOP',time.ctime(),flush=True)
 listing=folder/'replace.ffconcat'
 listing.write_text("ffconcat version 1.0\nfile '"+str(raw)+"'\nduration "+t(250)+"\nfile '"+str(base)+"'\ninpoint "+t(250)+"\nduration "+t(1712)+"\n")
 final=folder/'final.mp4'
 sp.run(FF+['-copyts','-f','concat','-safe','0','-auto_convert','0','-i',listing,'-map','0:v:0','-c:v','copy','-movie_timescale','48000','-video_track_timescale','90000',final],check=True)
 check(final,1962)
 from splice import packets,sig
 old=packets(base);changed=packets(final)
 assert [sig(r)for r in old[250:]]==[sig(r)for r in changed[250:]]
 assert [sig(r)for r in packets(raw)]==[sig(r)for r in changed[:250]]
 assert all(r['pts']==r['dts']==i*3000 and r['duration']==3000 for i,r in enumerate(changed))
 for i,v in enumerate(rawframes(final,0,250)):assert hashlib.sha256(v).digest()==frames[i],i
 print('First 250 frames exact YUV, 1712 packets copied verbatim',time.ctime(),flush=True)
 for v in rawframes(base,250,1712):h.update(v)
 out=target('unit-04-fixed')
 rec.update(unit='unit-04-fixed',file_sha=sha(final),bytes=final.stat().st_size,input_yuv=h.hexdigest(),baseline=sha(base),
  source='R5 + native Cycles regions with opening shadows disabled',new_shadows=[1,18],first_gop_verified_frames=250,verified_original_tail_packets=1712,
  native_tiles={f.name:sha(f)for f in sorted(FIX.glob('????.*'))if f.suffix in ('.png','.json')})
 out.with_suffix('.json').write_text(json.dumps(rec,indent=2)+'\n')
 final.replace(out)
 print('Corrected Unit 4 ready',out,rec['file_sha'],time.ctime(),flush=True)
if __name__=='__main__':
 with TemporaryDirectory(dir=P)as d:apply_patch(d)
