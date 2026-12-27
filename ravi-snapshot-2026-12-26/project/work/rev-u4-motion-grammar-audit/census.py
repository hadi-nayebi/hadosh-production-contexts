import sys, os, numpy as np
sys.path.insert(0,os.path.expanduser('~/workspace/projects/section-zero-blender/work/u4-motion-grammar-audit'))
import audit
from collections import Counter

for label,path,stem in [('U4','unit4-build/dump','v3'),('U3ref','unit3-build/dump-gen','gen')]:
    meta,events,judged,never,from_f1,nonfinite=audit.census(os.path.join(audit.PROJ,path),stem)
    arc=[e for e in events if e['verdict']=='GROW-ARC']
    print(label,'keys',len(meta['keys']),'events',len(events),'judged',len(judged),'never',len(never),'from_f1',len(from_f1),'sum',len(judged)+len(never)+len(from_f1))
    print(label,'apex/tf median %.3f'%np.median([e['apex']/max(e['tf'],1) for e in arc]),
          'apex_ratio median %.3f'%np.median([e['apex_ratio'] for e in arc]),
          'apex_ratio p25 %.3f p75 %.3f'%(np.percentile([e['apex_ratio'] for e in arc],25),np.percentile([e['apex_ratio'] for e in arc],75)))
    ratios=[e['ratio'] for e in events if 'ratio' in e]
    print(label,'ratio min %.4f max %.4f over1 %d'%(min(ratios),max(ratios),sum(r>1.001 for r in ratios)))
    grow=[e for e in events if e['verdict'].startswith('GROW')]
    only_z=sum(1 for e in grow if audit.bounce(e) and not(e['overshoot']>1.01 or e['dip']<0.98))
    print(label,'grow',len(grow),'bounce',sum(audit.bounce(e) for e in grow),'bounce solely zrange',only_z)
    print(label,'nonfinite keys',int((nonfinite>0).sum()),'nonfinite frames',int(nonfinite.sum()))

# unseen plants through classify+judge
def plant(name,basis_fn,pos_fn):
    nf=90; drawn=np.zeros((nf,1),bool); drawn[10:,0]=True
    basis=np.ones((nf,1)); pos=np.zeros((nf,3)); t=np.arange(nf)
    basis_fn(basis,t); pos_fn(pos,t)
    ev=audit.classify([name],drawn,basis,lambda k,s,e:pos[s:e])[0]
    print('plant',name,'verdict',ev['verdict'],'ratio %.3f'%ev.get('ratio',-1),'travel %.3f'%ev.get('travel',-1),'bounce',audit.bounce(ev))
    return ev
# lowercase verdict-spelling name, slide behaviour: name must not classify
plant('grow_arc | lowercase.001',lambda b,t:None,lambda p,t:p.__setitem__((slice(None),0),np.clip((t-10)/16,0,1)))
# boundary ratio just above grow threshold, arc travel
plant('Boundary | ratio021',lambda b,t:b.__setitem__((slice(None),0),np.clip(0.21+(t-10)/16*0.79,0.21,1)),
      lambda p,t:(p.__setitem__((slice(None),0),np.clip((t-10)/16,0,1)),p.__setitem__((slice(None),2),0.25*4*np.clip((t-10)/16,0,1)*(1-np.clip((t-10)/16,0,1)))))
# grow-arc then steady post-landing z drift (no bounce) - bounce flag?
def drift_pos(p,t):
    u=np.clip((t-10)/16,0,1); p[:,0]=u; p[:,2]=0.25*4*u*(1-u)+np.clip((t-26)/40,0,1)*0.05
plant('Drift | after landing',lambda b,t:b.__setitem__((slice(None),0),np.clip((t-9)/16,0.03,1)),drift_pos)
# verdict census over entrances.csv
import csv
rows=list(csv.DictReader(open(os.path.expanduser('~/workspace/projects/section-zero-blender/work/u4-motion-grammar-audit/entrances.csv'))))
claimed={'GROW-ARC','GROW-SLIDE','GROW-IN-PLACE','PARTIAL-GROW','POP-IN-PLACE','POP-SLIDE','SHORT','NONFINITE'}
outside=[r for r in rows if r['verdict'] not in claimed]
print('entrances.csv rows',len(rows),'verdicts',dict(Counter(r['verdict'] for r in rows)),'count_outside',len(outside))
