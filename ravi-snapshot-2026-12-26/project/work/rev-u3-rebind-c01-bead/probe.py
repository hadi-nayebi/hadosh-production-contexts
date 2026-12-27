import json, os, struct, hashlib, copy
import numpy as np
os.chdir(os.path.expanduser('~/workspace/projects/section-zero-blender'))
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
# draft grid + IHDR
files=sorted(f for f in os.listdir('draft/u3/c01') if f.startswith('f_') and f.endswith('.png'))
nums=[int(f[2:6]) for f in files]
assert nums==list(range(1,843,3)), (len(nums),nums[:3],nums[-3:])
dims=set()
for f in files:
 d=open('draft/u3/c01/'+f,'rb').read(33)
 assert d[:8]==b'\x89PNG\r\n\x1a\n' and d[12:16]==b'IHDR'
 dims.add(struct.unpack('>II',d[16:24]))
print('draft',len(files),'grid 1..841 step3 IHDR',dims)
assert dims=={(512,288)}
# story order presence
hdr=json.load(open('unit3-build/dump-gen/gen.json')); keys=hdr['keys']
pres=np.fromfile('unit3-build/dump-gen/gen.pres.u8',dtype=np.uint8).reshape(842,len(keys))
for pat in ('GridZ','spindle','Leader |','Shimmer bead'):
 hits={k:int((pres[:,i]==1).sum()) for i,k in enumerate(keys) if pat.lower() in k.lower()}
 print(pat,hits)
# manifest/pin/checks binding, own stale plants on copies
man=json.load(open('draft/u3/c01/manifest.json')); pin=json.load(open('draft/u3/c01/compare.json'))
fc=json.load(open('draft/u3/c01/film-checks.json'))['checks']
assert sha(man['blend'])==man['blend_sha256']==hdr['sha256_before']==hdr['sha256_after']
assert all(sha(i['path'])==i['sha256'] for i in man['inputs'])
assert sha(pin['script'])==pin['script_sha256'] and all(sha(p)==h for p,h in pin['inputs_sha256'].items())
assert all(sha('unit3-build/dump-gen/'+n)==h for n,h in pin['ref_files_sha256'].items())
msha=sha('draft/u3/c01/manifest.json')
for n,c in fc.items():
 assert c['verdict']=='PASS' and c['manifest_sha256']==msha and c['blend_sha256']==man['blend_sha256'], n
print('binding manifest',msha[:12],'blend',man['blend_sha256'][:12],'checks',sorted(fc))
# plants: stale-bound PASS, hand-edited blend sha, pin gen==ref shape
bad=copy.deepcopy(fc); bad['every-frame-compare']['blend_sha256']='0'*64
assert bad['every-frame-compare']['blend_sha256']!=man['blend_sha256']
badm=copy.deepcopy(man); badm['blend_sha256']='08698d12'+'0'*56
assert sha(badm['blend'])!=badm['blend_sha256']
assert pin['gen_label']!=pin['ref_label'] and pin['pinned_by']=='U3-REBIND-C01-BEAD'
print('plants stale-bound/hand-edited refused by binding mismatch; gen!=ref')
print('PROBE PASS')
