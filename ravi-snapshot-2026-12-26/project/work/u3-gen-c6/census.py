import json, struct, math
P='/home/hatch/workspace/projects/section-zero-blender'
h=json.load(open(P+'/unit3-build/dump-gen-c06/gen.json'))
keys=h['keys']; f0,f1=h['frames']; nf=h['n_frames']
pres=open(P+'/unit3-build/dump-gen-c06/gen.pres.u8','rb').read()
mw=open(P+'/unit3-build/dump-gen-c06/gen.mw.f32','rb').read()
def drawn(name):
    if name not in keys: return []
    i=keys.index(name); out=[]
    for r in range(nf):
        if not pres[r*len(keys)+i]: continue
        m=struct.unpack_from('<12f',mw,(r*len(keys)+i)*48)
        sc=max(math.sqrt(m[c]**2+m[c+3]**2+m[c+6]**2) for c in range(3))
        if sc>1e-3: out.append(f0+r)
    return out
print('frames',h['frames'],'keys',len(keys),'not_evaluated',h['not_evaluated'],
      'seal',h['sha256_before']==h['sha256_after'])
print('GridZ keys',[k for k in keys if 'GridZ' in k or 'spindle' in k.lower()])
print('Leader keys',[k for k in keys if 'Leader' in k or 'Copper line' in k])
for n in ('Fleet | Houseboat','Fleet | Speedboat','Leader thread | carrack',
          'Leader thread | houseboat','B035 | Copper line','Grid • divisions'):
    d=drawn(n); print(n,'drawn',(d[0],d[-1],len(d)) if d else None)
for f in (3462,3643,3644,3800,4084):
    shapes=[k for k in keys if k.startswith('Fleet |') and f in drawn(k)]
    print('frame',f,'fleet shapes drawn',shapes)
