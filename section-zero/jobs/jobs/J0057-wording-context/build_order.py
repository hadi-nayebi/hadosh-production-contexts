import json,sys
sys.path.insert(0,'/home/hatch/workspace/section-zero/polish/plans/plan/arc-v4')
from changes import CH
import beats as AB
D={b['id']:b for b in json.load(open('doc_beats.json'))}
T={}
for sid,tp,bs in AB.S:
    for b,s,t,l in bs: T[b]=t
order=[]
for i in range(1,108):
    bid='B%03d'%i; order.append(bid)
    for k,v in CH.items():
        pass
# insert new beats after their anchors (chains)
def ins(after,new):
    order.insert(order.index(after)+1,new)
news=[k for k,v in CH.items() if v['kind']=='new']
pending=list(news)
while pending:
    for k in list(pending):
        a=CH[k]['after']
        if a in order: ins(a,k); pending.remove(k)
rows=[];t=0.0
for bid in order:
    d=D.get(bid); c=CH.get(bid,{}); kind=c.get('kind','same')
    if bid in ('B069','B070'): kind='archived'
    olddur=(d['e']-d['s']) if d and d['s'] is not None else 0
    if kind in('removed','archived'): dur=0
    elif bid in T: dur=T[bid]
    elif kind=='new': dur=4.0
    else:
        dur=olddur+(2.145 if bid=='B007' else 0)+(3.53 if bid=='B027' else 0)
    rows.append(dict(id=bid,kind=kind,old_s=d['s'] if d else None,old=d['narr'] if d else '',title=d['title'] if d else '',new=c.get('new',''),status=c.get('status',''),why=c.get('why',''),new_s=round(t,2),dur=round(dur,2)))
    t+=dur
json.dump(rows,open('order.json','w'),indent=0)
print(len(rows),'total',round(t,1),'=%d:%04.1f'%(t//60,t%60))
for r in rows:
    if r['kind']!='same': print(r['id'],r['kind'],r['old_s'],r['new_s'])
