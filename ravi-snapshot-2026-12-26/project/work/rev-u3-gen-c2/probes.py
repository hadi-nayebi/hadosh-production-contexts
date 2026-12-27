#!/usr/bin/env python3
"""REV-U3-GEN-C2 independent probes: hashes, draft grid, dump drawn-state."""
import hashlib, json, os, struct
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
def J(p): return json.load(open(os.path.join(ROOT,p)))

blend='unit3-build/Picture-03-GEN-c02.blend'; bsha=sha(os.path.join(ROOT,blend))
man=J('draft/u3/c02/manifest.json'); fc=J('draft/u3/c02/film-checks.json')
print('blend sha',bsha[:12],'manifest match',man['blend_sha256']==bsha,
      'range',man['start'],man['end'],'step/percent/samples',man['step'],man['percent'],man['samples'])
print('manifest inputs live-match',all(sha(i['path'])==i['sha256'] for i in man['inputs']),len(man['inputs']))
msha=sha(os.path.join(ROOT,'draft/u3/c02/manifest.json'))
print('film-checks manifest_sha match',all(c['manifest_sha256']==msha and c['blend_sha256']==bsha for c in fc['checks'].values()),
      {k:v['verdict'] for k,v in fc['checks'].items()})

pin=J('work/u3-gen-c2/compare-pin-c02.json'); live=J('draft/u3/compare.json')
print('pin script live-match',sha(os.path.join(ROOT,pin['script']))==pin['script_sha256'],
      'inputs live-match',all(sha(os.path.join(ROOT,k))==v for k,v in pin['inputs_sha256'].items()),
      'dump_dir',pin['dump_dir'],'ref_source',pin['ref_source_sha256'][:8])
print('pin ref files live-match',all(sha(os.path.join(ROOT,'unit3-build/dump-gen-c02',k))==v for k,v in pin['ref_files_sha256'].items()))
print('live C1 pin untouched by c02 (dump_dir, pinned_by)',live['dump_dir'],live['pinned_by'],
      'same script+inputs as c02 pin',live['script_sha256']==pin['script_sha256'] and live['inputs_sha256']==pin['inputs_sha256'])

# draft frame grid + PNG structure
expect=[843]+list(range(844,1301,3))
have=sorted(int(f[2:6]) for f in os.listdir(os.path.join(ROOT,'draft/u3/c02')) if f.startswith('f_'))
print('draft frames',len(have),'exact grid',have==expect,have[0],have[-1])
bad=[]
for fr in have:
    p=os.path.join(ROOT,'draft/u3/c02/f_%04d.png'%fr); data=open(p,'rb').read()
    if data[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',data[16:24])!=(512,288) or b'IEND' not in data[-12:]: bad.append(fr)
print('png 512x288+IEND bad',bad)

def load(label,dd='unit3-build/dump-gen-c02'):
    h=J(f'{dd}/{label}.json'); nf,no=h['n_frames'],len(h['keys'])
    mw=np.memmap(os.path.join(ROOT,dd,label+'.mw.f32'),dtype='<f4',mode='r').reshape(nf,no,3,4)
    pres=np.memmap(os.path.join(ROOT,dd,label+'.pres.u8'),dtype='u1',mode='r').reshape(nf,no)
    return h,mw,pres
def drawn(h,mw,pres,name,lo,hi):
    i=h['keys'].index(name); f0=h['frames'][0]; sl=slice(lo-f0,hi-f0+1)
    scale=np.linalg.norm(np.asarray(mw[sl,i,:,:3],dtype=np.float64),axis=1)  # per-axis col? rows: norm over row entries
    # world scale per basis column:
    basis=np.asarray(mw[sl,i,:,:3],dtype=np.float64)
    colscale=np.linalg.norm(basis,axis=1) if False else np.sqrt((basis**2).sum(axis=1))
    return (np.asarray(pres[sl,i])>0)&(colscale.max(axis=1)>1e-3), i, sl

gh,gmw,gpres=load('gen'); vh,vmw,vpres=load('v6')
print('gen seal files live-match',all(sha(os.path.join(ROOT,'unit3-build/dump-gen-c02',k))==v for k,v in gh['files_sha256'].items()),
      'header blend',gh['sha256_before']==bsha==gh['sha256_after'],'frames',gh['frames'],'keys',len(gh['keys']),'not_eval',gh['not_evaluated'])
hub=np.array([0.1,-0.58,0.1442])
for tag,h,mw,pres,grid in [('GEN',gh,gmw,gpres,'Origin grid | Grid • size and history'),
                            ('v6',vh,vmw,vpres,'Grid • size and history')]:
    d,i,sl=drawn(h,mw,pres,grid,843,1300)
    orig=np.asarray(mw[sl,i,:,3],dtype=np.float64)
    off=np.linalg.norm(orig[d]-hub,axis=1) if d.any() else np.array([np.nan])
    print(tag,'grid drawn 843-1300',int(d.sum()),'origin off hub max %.2e'%off.max())
    arrows=[k for k in h['keys'] if k.startswith(('Shaft |','Rod |','Arrowhead','Head |'))]
    tot={k:int(drawn(h,mw,pres,k,843,1300)[0].sum()) for k in arrows}
    print(tag,'arrow keys',len(arrows),'drawn in 843-1300 total',sum(tot.values()),
          {k:v for k,v in tot.items() if v})
    # when do arrows first/last draw (full available range)
    lo,hi=h['frames']
    spans={}
    for k in arrows:
        d,_,_=drawn(h,mw,pres,k,lo,hi)
        if d.any(): spans[k]=(lo+int(np.argmax(d)),lo+len(d)-1-int(np.argmax(d[::-1])))
    print(tag,'arrow drawn spans sample',{k:spans[k] for k in list(spans)[:4]},
          ('min start %d max end %d'%(min(v[0] for v in spans.values()),max(v[1] for v in spans.values()))) if spans else 'no arrow drawn in dump range')
for name in ['Leader | galleon','B033 | Photograph','B007 | LANGUAGE MODELS']:
    for tag,h,mw,pres in [('GEN',gh,gmw,gpres),('v6',vh,vmw,vpres)]:
        if name in h['keys']:
            print(tag,name,'drawn 843-1300',int(drawn(h,mw,pres,name,843,1300)[0].sum()),
                  'drawn 813-1330',int(drawn(h,mw,pres,name,813,1330)[0].sum()) if tag=='GEN' else '')
# photograph world matrix GEN vs v6 in range (parent=None claim: identical world)
gi=gh['keys'].index('B033 | Photograph'); vi=vh['keys'].index('B033 | Photograph')
g=np.asarray(gmw[843-813:1300-813+1,gi],dtype=np.float64); v=np.asarray(vmw[843-1:1300,vi],dtype=np.float64)
print('Photograph GEN-vs-v6 world matrix max err 843-1300 %.3e'%np.abs(g-v).max())
