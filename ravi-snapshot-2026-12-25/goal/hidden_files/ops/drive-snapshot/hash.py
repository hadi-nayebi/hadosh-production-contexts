import json,hashlib,os
c=json.load(open('candidates.json'))
for s in c:
    h=hashlib.sha256(); m=hashlib.md5()
    with open(s['path'],'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b); m.update(b)
    s['sha256']=h.hexdigest(); s['md5']=m.hexdigest()
json.dump(c,open('candidates.json','w'),indent=1)
u={}
for s in c: u.setdefault(s['sha256'],s)
print(len(c),'paths',len(u),'unique',round(sum(x['size'] for x in u.values())/1e9,2),'GB unique')
import collections; t=collections.defaultdict(lambda:[0,0])
for s in u.values(): t[s['tier']][0]+=1; t[s['tier']][1]+=s['size']
for k in sorted(t): print('tier',k,t[k][0],round(t[k][1]/1e9,2))
