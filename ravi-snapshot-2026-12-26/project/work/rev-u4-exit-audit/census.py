import csv, json, sys
sys.path.insert(0,'work/rev-u4-exit-audit')
import audit, numpy as np
rows=list(csv.DictReader(open('work/u4-exit-audit/exits.csv')))
syn=('highlight','axis','heading','notch','ring','slot','underline','pin','marker','scale','measure','spindle','pivot','focus','echo','filament','drop')
out=[r for r in rows if r['type'] in ('other','near-miss') and any(s in r['name'].lower() for s in syn)]
print('count_outside',len(out))
meta,mw,pres,col=audit.load_dump('unit4-build/dump','v3')
drawn,basis,alp,nonfinite=audit.drawn_basis_alpha(mw,pres,col)
kidx={n:i for i,n in enumerate(meta['keys'])}
audio=json.load(open('unit4-ravi-v2/work/audio/u4-v2.json'))
bounds=sorted(((t['id'],t['v2_frame']) for t in audio['takes']),key=lambda kv:kv[1])
true_durs=[]; capped=0; over=[]
for r in rows:
  k=kidx[r['name']]; s=int(r['span_start'])-1; e=int(r['last'])-1
  seg_b=basis[s:e+1,k]; seg_a=alp[s:e+1,k]
  pos=np.asarray(mw[s:e+1,k],dtype=np.float64)[:, :, 3]
  settled=float(np.percentile(seg_b,95)); a_set=float(np.percentile(seg_a,95))
  rr=seg_b/settled; aa=seg_a/a_set if a_set>1e-3 else np.ones_like(seg_a)
  steps=np.linalg.norm(np.diff(pos,axis=0),axis=1)
  still=np.ones(len(seg_b),bool)
  if len(steps): still[:-1]=steps<=1e-4; still[-1]=still[-2]
  full=np.where((rr>=0.99)&(aa>=0.99)&still)[0]
  xstart=int(full[-1]) if len(full) else 0
  td=int(len(seg_b)-1-xstart); true_durs.append(td)
  if td>int(r['duration'] or 0): capped+=1
  for (b,f0),(_,f1) in zip(bounds,bounds[1:]):
    if f0<=s+xstart+1<f1 and e+1>=f1: over.append((b,r['name'],s+xstart+1,e+1))
print('true duration max',max(true_durs),'capped-understated events',capped)
print('beat-overruns uncapped',len(over),over[:3])
print('alpha dump min %.4f max %.4f nonfinite %d'%(np.nanmin(alp),np.nanmax(alp),int((~np.isfinite(alp)).sum())))
