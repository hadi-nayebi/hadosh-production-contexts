"""Read the SAVED post-edit scene so all native drivers evaluate from scratch."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from direction8 import *
def render_segment(dst,a,b):
 setup()
 dst.mkdir(parents=True,exist_ok=True)
 stem=f'{a:05d}-{b:05d}'
 cache=dst/stem
 cache.mkdir(exist_ok=True)
 digest=dst/(stem+'.render.sha256')
 stamp=cache/'source'
 sig=sha(__file__)+' '+sha(bpy.data.filepath)
 if not stamp.exists():stamp.write_text(sig)
 assert stamp.read_text()==sig
 assert 'Direction R6' in s and not (dst/(stem+'.mp4')).exists()
 with digest.open('w') as receipt:
  for f in range(a,b+1):
   still=cache/('%05d.png'%f)
   if not still.exists() or still.read_bytes()[-8:-4]!=b'IEND':
    s.render.filepath=str(still)
    s.frame_set(f)
    assert not s.node_tree.nodes['Live side glass'].check
    assert f<round(s['score_start']*30)+1
    bpy.ops.render.render(write_still=True)
   pic=still.read_bytes()
   assert pic[-8:-4]==b'IEND'
   print(hashlib.sha256(pic).hexdigest(),still.name,file=receipt,flush=True)
   print('FRAME',f,flush=True)
if __name__=='__main__':
 d,pos=sys.argv[sys.argv.index('--')+1:]
 render_segment(Path(d).resolve(),*segments[int(pos)-1])
