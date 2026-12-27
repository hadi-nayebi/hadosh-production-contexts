import json, struct, math, os
P='/home/hatch/workspace/projects/section-zero-blender'
h=json.load(open(P+'/unit3-build/dump-gen-c05/gen.json'))
keys=h['keys']; f0,f1=h['frames']; nf=h['n_frames']
pres=open(P+'/unit3-build/dump-gen-c05/gen.pres.u8','rb').read()
mw=open(P+'/unit3-build/dump-gen-c05/gen.mw.f32','rb').read()
def drawn(name):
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
print('Leader keys',[k for k in keys if 'Leader thread' in k or 'Copper line' in k])
for n in ('B033','Flash','Photo | Full frame','Fleet | Houseboat','Fleet | Speedboat',
          'Leader thread | carrack','Leader thread | houseboat','B035 | Copper line'):
    d=drawn(n); print(n,'drawn', (d[0],d[-1],len(d)) if d else None)
# shapes vs labels on fleet-return frames
for f in (3246,3274,3400,3461):
    shapes=[k for k in keys if k.startswith('Fleet |') and f in drawn(k)]
    print('frame',f,'fleet shapes drawn',shapes)
