import json, hashlib, os, struct, math, glob
P='/home/hatch/workspace/projects/section-zero-blender'
h=json.load(open(P+'/unit3-build/dump-gen-c06/gen.json')); keys=h['keys']; f0,f1=h['frames']; nf=h['n_frames']
pres=open(P+'/unit3-build/dump-gen-c06/gen.pres.u8','rb').read()
mw=open(P+'/unit3-build/dump-gen-c06/gen.mw.f32','rb').read()
def drawn_frames(name):
    if name not in keys: return []
    i=keys.index(name); out=[]
    for r in range(nf):
        if not pres[r*len(keys)+i]: continue
        m=struct.unpack_from('<12f',mw,(r*len(keys)+i)*48)
        sc=max(math.sqrt(m[c]**2+m[c+3]**2+m[c+6]**2) for c in range(3))
        if sc>1e-3: out.append(f0+r)
    return out
print('dump frames',h['frames'],'keys',len(keys),'not_evaluated',h['not_evaluated'],'seal',h['sha256_before']==h['sha256_after'],h['sha256_before'][:8])
print('GridZ/spindle keys',[k for k in keys if 'GridZ' in k or 'spindle' in k.lower()])
for n in ('Leader thread | carrack','Leader thread | houseboat','B035 | Copper line','Fleet | Houseboat','Fleet | Speedboat','Shimmer bead | speedboat | rim','Shimmer bead | speedboat | core'):
    d=[f for f in drawn_frames(n) if 3462<=f<=4084]
    print(n,'drawn in C6',(d[0],d[-1],len(d)) if d else None)
fleet=[k for k in keys if k.startswith('Fleet |')]
words=[k for k in keys if k.startswith('Word |')]
for f in (3462,3643,3644,3800,3926,3938,4084):
    print('f',f,'fleet shapes',sum(f in drawn_frames(k) for k in fleet),'word labels',sum(f in drawn_frames(k) for k in words))
# pin + manifest live binding
pin=json.load(open(P+'/draft/u3/c06/compare.json'))
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
print('pin script live match',sha(P+'/'+pin['script'])==pin['script_sha256'])
print('pin inputs live match',{k:sha(P+'/'+k)==v for k,v in pin['inputs_sha256'].items()})
fc=json.load(open(P+'/draft/u3/c06/film-checks.json'))
print('film checks',{k:v['verdict'] for k,v in fc['checks'].items()},'blend',fc['checks']['draft-frames']['blend_sha256'][:8])
print('blend live sha',sha(P+'/unit3-build/Picture-03-GEN-c06.blend')[:8])
pngs=sorted(int(os.path.basename(p)[2:-4]) for p in glob.glob(P+'/draft/u3/c06/f_*.png'))
print('draft pngs',len(pngs),'first',pngs[0],'last',pngs[-1],'step3 grid ok',all((f-1)%3==0 or f==3462 for f in pngs),'empty',[f for f in pngs if os.path.getsize(P+'/draft/u3/c06/f_%d.png'%f)==0])
print('PROBE DONE')
