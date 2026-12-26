"""Relocate only Blender 4.3 library and font fields in working copies. Do not touch originals."""
from pathlib import Path
import struct,zstandard as z,hashlib,os,sys
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
assert root!=out
inputs={'unit1-build/assets/u1_props.blend':'4ce23bf9417f06159ff9623aae0399d438e01b7b152c0cb8df5a16b3a7c448b8','unit2-build/assets/u2_props.blend':'234bb5e748006b0a513fb68edd5ab4d04b6006e7375704543825c0b280df5309','kit/workshop_set.blend':'ec7ac065122f5ac061c0f21ec025bc0844d17c6fe00fee9736838269e56f8b6f'}
for rel,sha in inputs.items():
 src=root/rel
 assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
 x=bytearray(z.ZstdDecompressor().stream_reader(src.open('rb')).read())
 assert x[:12]==b'BLENDER-v403'
 pos=12; count=0
 while pos+24<=len(x):
  kind,sz=struct.unpack_from('<4sI',x,pos); start=pos+24; pos=start+sz
  if kind not in [b'LI\0\0',b'VF\0\0']:continue
  i=start+208
  old=bytes(x[i:i+1024]).split(b'\0')[0]
  if not old or old==b'<builtin>':continue
  name=Path(old.decode()).name
  target=out/'kit'/('fonts' if name.endswith('.ttf') else '')/name
  assert target.is_file(),target
  new=('//'+os.path.relpath(target,(out/rel).parent)).encode()
  assert len(new)<=len(old) and sz>=1232
  x[i:i+len(old)]=new.ljust(len(old),b'\0');count+=1
 (out/rel).write_bytes(z.ZstdCompressor(level=3).compress(x))
 print(rel,count,flush=True)
