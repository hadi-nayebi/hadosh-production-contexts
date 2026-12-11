import os,math,itertools
os.environ.setdefault('WT',os.path.dirname(os.path.abspath(__file__))+'/wt')
src=open(os.path.dirname(os.path.abspath(__file__))+'/../J0171-b083-build/audit.py').read().split("seen = set()")[0]
g={'__file__':'x'}
exec(compile(src,'audit','exec'),g)
film=g['film'];FILM=g['FILM'];samp=g['samp'];proj=g['proj'];pt=g['pt'];ct=g['ct'];cues=g['cues'];labs=g['labs'];P=g['P']
world=[c for c in film['children'] if c.get('id')=='b083-world'][0]['prims']
arrows=[p for p in world if p.get('kind')=='arrow' and p['from'] in P and p['to'] in P]
def val(tr,key,t,d=1):
    v=tr.get(key,d); s=samp(v,t-FILM) if isinstance(v,list) else v
    return d if s is None else s
def segrect(a,b,r):
    for k in range(41):
        x=a[0]+(b[0]-a[0])*k/40;y=a[1]+(b[1]-a[1])*k/40
        if r[0]<x<r[2] and r[1]<y<r[3]: return True
ts=[ct(cues['v-B086a'])+i/15 for i in range(int(5.4*15))]
cache={}
for t in ts:
    A=[(a['id'],proj(t,pt(a['from'],t))[:2],proj(t,pt(a['to'],t))[:2]) for a in arrows if val(a.get('tracks',{}),'opacity',t)>=0.3 and val(a.get('tracks',{}),'draw',t)>=0.5]
    L={}
    for n in labs:
        op=samp(n['tracks']['opacity'],t-FILM)
        if op is None or op<0.3: continue
        x,y,d=proj(t,pt(n['anchor']['point'],t)); L[n['id']]=(x,y,n['box'][2],n['box'][3])
    cache[t]=(A,L)
def cost(offs):
    c=0
    for t,(A,L) in cache.items():
        R={}
        for k,(x,y,w,h) in L.items():
            ox,oy=offs.get(k,[n for n in labs if n['id']==k][0]['anchor']['offset'])
            R[k]=(x+ox-w/2+4,y+oy-h/2+4,x+ox+w/2-4,y+oy+h/2-4)
        for k in offs:
            if k not in R: continue
            r=R[k]
            if r[0]<8 or r[1]<8 or r[2]>1272 or r[3]>712: c+=3
            for _,a,b in A:
                if segrect(a,b,r): c+=1
            for k2,r2 in R.items():
                if k2!=k and r[0]<r2[2] and r2[0]<r[2] and r[1]<r2[3] and r2[1]<r[3]: c+=2
    return c
if __name__=='__main__':
    print('current tr',cost({'b083-tag-translation':[0,50]}),'barco',cost({'b083-lab-barco':[110,50]}),'casa',cost({'b083-lab-casa':[100,-30]}))
    best=[]
    for ox in range(-300,301,25):
        for oy in range(-200,201,25):
            best.append((cost({'b083-tag-translation':[ox,oy]})+abs(ox)/400+abs(oy)/400,ox,oy))
    best.sort();print('tr',best[:6])
    best=[]
    for ox in range(60,221,20):
        for oy in range(-100,121,20):
            best.append((cost({'b083-lab-barco':[ox,oy]})+abs(ox-110)/400+abs(oy-50)/400,ox,oy))
    best.sort();print('barco',best[:6])
