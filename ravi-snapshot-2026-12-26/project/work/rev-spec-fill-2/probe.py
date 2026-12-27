import json,hashlib,math,os
import numpy as np
R=os.path.expanduser('~/workspace/projects/section-zero-blender')
def L(p): return json.load(open(os.path.join(R,p)))
inv=L('unit3-build/dump/dump-v6.json'); keys=L('unit3-build/dump/keys-v6.json')
geom=L('unit3-build/dump/geom-v6.json'); ev=L('unit3-build/dump/v6.json')
objs={o['name']:o for o in inv['objects']}; F1=4084
kidx={n:i for i,n in enumerate(ev['keys'])}; NK=len(ev['keys'])
mw=np.memmap(os.path.join(R,'unit3-build/dump/v6.mw.f32'),dtype=np.float32,mode='r').reshape(F1,NK,12)
pres=np.memmap(os.path.join(R,'unit3-build/dump/v6.pres.u8'),dtype=np.uint8,mode='r').reshape(F1,NK)
def M(n,f): return np.asarray(mw[f-1,kidx[n]],dtype=np.float64).reshape(3,4)
def ws(n,f): return float(np.linalg.norm(M(n,f)[:,:3],axis=0).max())
def vis(n,f): return pres[f-1,kidx[n]]>0 and ws(n,f)>1e-3
def runs(n):
 out=[];s=None
 for f in range(1,F1+2):
  v=f<=F1 and vis(n,f)
  if v and s is None:s=f
  if not v and s is not None:out.append([s,f-1]);s=None
 return out

# 1 fade: dumped Crossfade keys+handles, own cubic bezier eval
comp=[a for a,fcs in keys['actions'].items() if any('Crossfade' in fc['path'] for fc in fcs)]
print('comp actions',comp)
for a in comp:
 for fc in keys['actions'][a]: print(a,fc['path'],fc['keys'])
fac=[fc for a in comp for fc in keys['actions'][a] if 'Crossfade' in fc['path']][0]
k0,k1=fac['keys']
def bez(p0,p1,p2,p3,t):
 u=1-t; return u**3*p0+3*u*u*t*p1+3*u*t*t*p2+t**3*p3
def dumped(f):
 # solve x(u)=f
 lo,hi=0.,1.
 for _ in range(80):
  u=(lo+hi)/2
  if bez(k0['co'][0],k0['hr'][0],k1['hl'][0],k1['co'][0],u)<f:lo=u
  else:hi=u
 return bez(k0['co'][1],k0['hr'][1],k1['hl'][1],k1['co'][1],(lo+hi)/2)
def flat(t,h): # 2-key flat handles ratio h: solve x
 lo,hi=0.,1.
 for _ in range(80):
  u=(lo+hi)/2
  if bez(0,h,1-h,1,u)<t:lo=u
  else:hi=u
 return bez(0,0,1,1,(lo+hi)/2)
spec_f=L('unit3-build/spec/fades.json')
hs={g['handle'] for g in spec_f['groups']}; print('spec handles',hs,'groups',len(spec_f['groups']))
for h in hs|{0.02}:
 err=max(abs(flat((f-126)/20,h)-dumped(f)) for f in range(126,147))
 print(f'handle {h} max opacity err vs dumped curve {err:.3e}')
print('handle ratios',(k0['hr'][0]-126)/20,(146-k1['hl'][0])/20,'hl/hr y',k0['hr'],k1['hl'])

# 2 leaders reconstruction all life
leaders=L('unit3-build/spec/leaders.json')
for rec in leaders['items']+leaders['more_items']:
 lid=rec['id']; rr=runs(lid); life=[f for a,b in rr for f in range(a,b+1)]
 def ends(f):
  bb=geom['meshes'][lid]['evaluated']; m=M(lid,f)
  return [m[:,:3]@np.array([0,0,bb[k][2]])+m[:,3] for k in ('bbox_min','bbox_max')]
 errs=[]; anch_vis=[]
 for f in life:
  pa=M(rec['from']['obj'],f)[:,:3]@np.array(rec['from']['local'])+M(rec['from']['obj'],f)[:,3]
  pb=M(rec['to']['obj'],f)[:,:3]@np.array(rec['to']['local'])+M(rec['to']['obj'],f)[:,3]
  e0,e1=ends(f)
  errs.append(min(max(np.linalg.norm(pa-e0),np.linalg.norm(pb-e1)),max(np.linalg.norm(pa-e1),np.linalg.norm(pb-e0))))
  anch_vis.append((vis(rec['from']['obj'],f),vis(rec['to']['obj'],f),ws(rec['from']['obj'],f),ws(rec['to']['obj'],f)))
 errs=np.array(errs)
 print(lid,'life',life[0],life[-1],'from',rec['from']['obj'],'to',rec['to']['obj'],
  'norms %.3f/%.3f'%(np.linalg.norm(rec['from']['local']),np.linalg.norm(rec['to']['local'])),
  'recon median %.2e p95 %.2e max %.2e at f%d'%(np.median(errs),np.percentile(errs,95),errs.max(),life[int(errs.argmax())]),
  'frames>1e-3',int((errs>1e-3).sum()),'>0.01',int((errs>0.01).sum()),
  'anchor invisible frames',sum(1 for a in anch_vis if not a[0]),sum(1 for a in anch_vis if not a[1]),
  'anchor ws range %.4g-%.4g / %.4g-%.4g'%(min(a[2] for a in anch_vis),max(a[2] for a in anch_vis),min(a[3] for a in anch_vis),max(a[3] for a in anch_vis)),
  'material',rec['material'],'dump mat',objs[lid]['materials'])
 # settled span: middle 50%
 mid=errs[len(errs)//4:3*len(errs)//4]; print('  mid-life max recon %.2e'%mid.max())

# dead-era known-bad check present in checker?
# 3 materials arrows vs dump
ar=L('unit3-build/spec/arrows.json')
allmats=set(inv['materials'])
for it in ar['map_arrows']['items']:
 b=it['id']; shaft=objs['Shaft | '+b]['materials']
 head=[n for n in objs if objs[n]['parent']=='Head | '+b][0]
 hm=objs[head]['materials'] or [o['materials'][0] for o in objs.values() if o['parent']==head and o['materials']]
 ok = (it['material']['shaft']==(shaft[0] if len(shaft)==1 else shaft) and it['material']['head']==hm[0]
       and all(m in allmats for m in ([it['material']['shaft']] if isinstance(it['material']['shaft'],str) else it['material']['shaft'])+[it['material']['head']]))
 print('arrow mat',b,ok,'shaft n=',len(shaft) if isinstance(it['material']['shaft'],list) else 1,it['material'])
for h in ar['history_axis']: print('hist mat',h['material'],objs['Major axis.001']['materials'],objs['Arrowhead']['materials'])

# 4 grid pulses/leave, origin keys, divisions visibility end
sets=L('unit3-build/spec/sets.json'); print('grid',sets['grid']['instance'])
for fc in keys['actions'].get('OriginAction',[]):
 if fc['path']=='scale' and fc['index']==0: print('Origin scale keys',[(k['co']) for k in fc['keys']])
print('divisions runs',runs('Grid • divisions')[:3],'... last',runs('Grid • divisions')[-1])
# origin pin peak: object? find Origin pin scale max frame
for n in objs:
 if 'Origin' in n: print(n,runs(n)[:2],'ws@1372 %.4f max %.4f at %d'%(ws(n,1372),max(ws(n,f) for f in range(1300,1450)),1300+int(np.argmax([ws(n,f) for f in range(1300,1450)]))))

# 5 print hold
pr=runs('B033 | Photograph'); print('photo runs',pr,'spec hold',leaders['print']['hold_frame'])
w={f:ws('B033 | Photograph',f) for f in range(pr[0][0],pr[0][1]+1)}
full=[f for f,v in w.items() if v>=0.99*max(w.values())]; print('full scale',full[0],full[-1],'mid',(full[0]+full[-1])//2,'ws hold',w[leaders['print']['hold_frame']],'max',max(w.values()))

# 6 INDEX hashes
idx=L('unit3-build/spec/INDEX.json')
for p,h in idx['inputs'].items():
 hh=hashlib.sha256(open(os.path.join(R,p),'rb').read()).hexdigest()
 print('INDEX',p,'len',len(h),'match now',hh==h)
print('reference match',hashlib.sha256(open(os.path.join(R,idx['reference']['blend']),'rb').read()).hexdigest()==idx['reference']['sha256'])
