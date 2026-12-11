exec(open('audit.py').read().split("out=[]")[0])
import collections
tags=[n for n in labs if 'tag' in n['id']]; chips=[n for n in labs if 'tag' not in n['id']]
print('labels',[n['id'] for n in labs])
viol=collections.Counter(); maxw=0
G=A-0.5
while G<=Dend+0.6:
    w=[n['id'] for n in chips if samp(n['tracks']['opacity'],G)>=0.9]
    t=[n['id'] for n in tags if samp(n['tracks']['opacity'],G)>=0.9]
    maxw=max(maxw,len(w))
    if len(w)>2 or len(t)>1: viol[(tuple(w),tuple(t))]+=1
    G+=1/15
print('max full word labels',maxw)
for k,v in viol.most_common(10): print(v,'frames',k)
# key monotonic
bad=0
def walk(o,path=''):
    global bad
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='tracks' and isinstance(v,dict):
                for tn,tr in v.items():
                    if isinstance(tr,list) and tr and isinstance(tr[0],list):
                        ts=[tv(x[0]) for x in tr]
                        if any(b<a for a,b in zip(ts,ts[1:])): bad+=1; print('NONMONO',path,tn)
            else: walk(v,path+'/'+str(k))
    elif isinstance(o,list):
        for i,x in enumerate(o): walk(x,path+'/'+str(i))
walk(d); print('nonmono',bad)
