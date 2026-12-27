import json, numpy as np, collections, os, sys
os.chdir(os.path.expanduser('~/workspace/projects/section-zero-blender/unit4-build/dump'))
inv=json.load(open('dump-v3.json')); ev=json.load(open('v3.json'))
objs={o['name']:o for o in inv['objects']}
F1=1962; kidx={n:i for i,n in enumerate(ev['keys'])}; NK=len(ev['keys'])
mw=np.memmap('v3.mw.f32',dtype=np.float32,mode='r').reshape(F1,NK,12)
pres=np.memmap('v3.pres.u8',dtype=np.uint8,mode='r').reshape(F1,NK)
def coll(n):
    c=objs[n]['collections']; return c[0][0] if c else 'Scene Collection'
VIS={}
for n in objs:
    if n not in kidx: VIS[n]=np.zeros(F1,bool); continue
    i=kidx[n]; m=np.asarray(mw[:,i,:],dtype=np.float64).reshape(F1,3,4)
    VIS[n]=(np.asarray(pres[:,i])>0)&(np.linalg.norm(m[:,:,:3],axis=1).max(1)>1e-3)
print('keys',NK,'objs',len(objs),'not in keys',[n for n in objs if n not in kidx][:10])
st=collections.defaultdict(lambda:[0,0,0,0])
for n in objs:
    c=coll(n); v=VIS[n]; s=st[c]; s[0]+=1; s[1]+=v.any(); s[2]+=v[:680].any(); s[3]+=v.all()
for c,s in sorted(st.items()): print(s,c)
for pat in sys.argv[1:]:
    for n in objs:
        if pat in n:
            r=np.flatnonzero(VIS[n]); print(n,'|',coll(n),'|',objs[n]['type'],'| vis',(r[0]+1,r[-1]+1,len(r)) if len(r) else None,'| parent',objs[n]['parent'])
def T(n,f): return np.asarray(mw[f-1,kidx[n]],dtype=np.float64).reshape(3,4)[:,3]
for n in ['Spindle | inlay','B036 | Speed axis','Arrowhead','Grid • size and history','Origin','03.02   /   Size and history • origin']:
    print(n, T(n,100), T(n,600))
print([ (n,coll(n)) for n in objs if coll(n)=='Scene Collection'])
