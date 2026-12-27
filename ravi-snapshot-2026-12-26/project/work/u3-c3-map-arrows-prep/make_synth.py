"""Synthetic GEN dump for C3 compare proof: v6 frames 1303-2188 with boat shafts/heads replaced by
GEN rig geometry (tail at hub seat, axis = story angle, drawn fraction + head pop from v6 dump),
galleon leader + Z spindle hidden (lines fix). Everything else byte-copied from v6."""
import json, math, os, shutil, sys
import numpy as np
ROOT=os.getcwd(); OUT='work/u3-c3-map-arrows-prep/synth'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
h=json.load(open('unit3-build/dump/v6.json')); keys=h['keys']; idx={k:i for i,k in enumerate(keys)}
NF,NO=h['n_frames'],len(keys); A,B=1303,2188
mw=np.memmap('unit3-build/dump/v6.mw.f32',dtype='<f4',mode='r').reshape(NF,NO,3,4)
col=np.memmap('unit3-build/dump/v6.col.f32',dtype='<f4',mode='r').reshape(NF,NO,4)
pres=np.memmap('unit3-build/dump/v6.pres.u8',dtype='u1',mode='r').reshape(NF,NO)
M=np.array(mw[A-1:B],dtype=np.float32); C=np.array(col[A-1:B],dtype=np.float32); P=np.array(pres[A-1:B],dtype=np.uint8)
boats=['galleon','yacht','runabout','canoe','kayak','coracle','longship','trireme','carrack','hovercraft','houseboat','speedboat']
rename={'Arrowhead.%03d'%(i+2):'Arrowhead | '+b for i,b in enumerate(boats)}
gkeys=[rename.get(k,k) for k in keys]; gidx={k:i for i,k in enumerate(gkeys)}
ar={e['id']:e for e in json.load(open('unit3-build/spec/arrows.json'))['map_arrows']['items']}
bm={b['boat']:b for b in json.load(open('unit3-build/spec/boats_map.json'))['boats']}
hub=json.load(open('unit3-build/spec/sets.json'))['grid']['instance']['origin']
for b in boats:
    e=ar[b]; ov=e.get('overlap'); fac=ov['factor'] if ov and ov.get('timing')=='static' else 1.0
    hl=min(8.5*e['shaft_d'],0.35*e['length'])*fac; hb=0.8*min(8.5*e['shaft_d'],0.35*e['length'])*fac
    ang=math.radians(bm[b]['angle_deg']); axis=np.array([math.cos(ang),math.sin(ang),0.0])
    perp=np.array([-math.sin(ang),math.cos(ang),0.0]); up=np.array([0.0,0.0,1.0])
    tail=np.array([hub[0],hub[1],e['surface_z']+hb/2+e.get('clearance',0.0)])
    vs=np.asarray(mw[A-1:B,idx['Shaft | '+b]],float); vh=np.asarray(mw[A-1:B,idx['Arrowhead.%03d'%(boats.index(b)+2)]],float)
    q=np.linalg.norm(vs[:,:,2],axis=1)/e['length']; drawn=q*(e['length']-hl)
    vv=np.asarray(mw[A-1:B,idx['Vector | '+b]],float); rootpop=np.linalg.norm(vv[:,:,0],axis=1)
    p=np.linalg.norm(vh[:,:,0],axis=1)
    si,hi=gidx['Shaft | '+b],gidx['Arrowhead | '+b]
    for i in range(B-A+1):
        M[i,si]=np.column_stack([axis*drawn[i],perp*rootpop[i],up*rootpop[i],tail]).astype(np.float32)
        M[i,hi]=np.column_stack([axis*p[i],perp*p[i],up*p[i],tail+axis*drawn[i]]).astype(np.float32)
# dummy undrawn keys for kit replacements the real GEN build carries (existence-judged)
decl=json.load(open('unit3-build/spec/intended-differences.json'))
extra=sorted({g for k,v in decl.get('replaced_by',{}).items() if not k.startswith('_') for g in v if g not in gidx})
if extra:
    M=np.concatenate([M,np.zeros((B-A+1,len(extra),3,4),np.float32)],axis=1)
    C=np.concatenate([C,np.zeros((B-A+1,len(extra),4),np.float32)],axis=1)
    P=np.concatenate([P,np.zeros((B-A+1,len(extra)),np.uint8)],axis=1)
    gkeys=gkeys+extra; gidx={k:i for i,k in enumerate(gkeys)}; NO=len(gkeys)
    print('dummy replacement keys',extra)
for nm in ('Leader | galleon','GridZ | spindle'):
    if nm in gidx: P[:,gidx[nm]]=0
gh=dict(h); gh.update(frames=[A,B],n_frames=B-A+1,keys=gkeys,
    types=dict({rename.get(k,k):v for k,v in h['types'].items()}, **{k:'MESH' for k in gkeys if k not in h['types']}),
    sha256_before='synthetic-c3-proof',sha256_after='synthetic-c3-proof',
    shapes={'mw.f32':[B-A+1,NO,12],'col.f32':[B-A+1,NO,4],'pres.u8':[B-A+1,NO],'ch.f32':[B-A+1,0]})
json.dump(gh,open(OUT+'/gen.json','w'))
M.tofile(OUT+'/gen.mw.f32'); C.tofile(OUT+'/gen.col.f32'); P.tofile(OUT+'/gen.pres.u8')
np.zeros((B-A+1,0),dtype='<f4').tofile(OUT+'/gen.ch.f32')
print('synth',A,B,'keys',NO)
