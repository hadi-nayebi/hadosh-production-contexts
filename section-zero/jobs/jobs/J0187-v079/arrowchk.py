"""V079: label boxes vs arrow shafts (projected), per 1/15 s, reusing J0171 audit projection."""
import os,math,sys
os.environ.setdefault('WT',os.path.dirname(os.path.abspath(__file__))+'/wt')
src=open(os.path.dirname(os.path.abspath(__file__))+'/../J0171-b083-build/audit.py').read().split("seen = set()")[0]
g={'__file__':os.path.dirname(os.path.abspath(__file__))+'/../J0171-b083-build/audit.py'}
exec(compile(src,'audit','exec'),g)
film=g['film'];FILM=g['FILM'];samp=g['samp'];proj=g['proj'];pt=g['pt'];ct=g['ct'];cues=g['cues'];labs=g['labs']
world=[c for c in film['children'] if c.get('id')=='b083-world'][0]['prims']
arrows=[p for p in world if p.get('kind')=='arrow']
def segrect(a,b,r):
    for k in range(41):
        x=a[0]+(b[0]-a[0])*k/40;y=a[1]+(b[1]-a[1])*k/40
        if r[0]<x<r[2] and r[1]<y<r[3]: return True
def val(tr,key,t,d=1):
    v=tr.get(key,d)
    s=samp(v,t-FILM) if isinstance(v,list) else v
    return d if s is None else s
t0=ct(cues['b083-in'])+FILM;t1=ct(cues['b083-out'])+FILM
hits={};t=t0
while t<=t1:
    for n in labs:
        op=samp(n['tracks']['opacity'],t-FILM)
        if op is None or op<0.3: continue
        x,y,d=proj(t,pt(n['anchor']['point'],t));ox,oy=n['anchor']['offset'];w,h=n['box'][2],n['box'][3]
        r=(x+ox-w/2+4,y+oy-h/2+4,x+ox+w/2-4,y+oy+h/2-4)
        for a in arrows:
            tr=a.get('tracks',{})
            if val(tr,'opacity',t)<0.3 or val(tr,'draw',t)<0.5: continue
            if a['from'] not in g['P'] or a['to'] not in g['P']: continue
            A=proj(t,pt(a['from'],t));B=proj(t,pt(a['to'],t))
            if segrect(A,B,r): hits.setdefault((n['id'],a['id']),[]).append(round(t,2))
    t+=1/15
for k,v in hits.items(): print(k,round(len(v)/15,2),'s',v[0],'-',v[-1])
print('arrows checked',len(arrows))
