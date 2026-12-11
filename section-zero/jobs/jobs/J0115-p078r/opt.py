exec(open('audit.py').read().split("out=[]")[0])
import sys,itertools
lid=sys.argv[1]
node=[n for n in labs if n['id']==lid][0]
arrows=[p for p in world['prims'] if p['kind']=='arrow']
def times():
    G=A-0.5
    while G<=Dend+0.6:
        if samp(node['tracks']['opacity'],G)>=0.05: yield G
        G+=1/15
TS=list(times())
cache={}
for G in TS:
    C=camat(G); x,y,dd=proj(C,pt(node['anchor']['point'],G))
    others=[]
    for n in labs:
        if n is node: continue
        op=samp(n['tracks']['opacity'],G)
        if op<0.05: continue
        X,Y,_=proj(C,pt(n['anchor']['point'],G)); ox,oy=n['anchor']['offset']; w,h=n['box'][2],n['box'][3]
        others.append((X+ox-w/2,Y+oy-h/2,X+ox+w/2,Y+oy+h/2))
    segs=[]
    for p in arrows:
        tr=p.get('tracks',{});op=samp(tr['opacity'],G) if 'opacity' in tr else 1;dr=samp(tr['draw'],G) if 'draw' in tr else 1
        if op<0.3 or dr<0.3: continue
        a=proj(C,pt(p['from'],G)); b=proj(C,pt(p['to'],G))
        if a[2]<=0 or b[2]<=0: continue
        segs.append((a[0],a[1],a[0]+(b[0]-a[0])*dr,a[1]+(b[1]-a[1])*dr))
    # also own anchor dot neighbourhood: keep box off the anchor point itself
    cache[G]=(x,y,others,segs)
w,h=node['box'][2],node['box'][3]
def cost(ox,oy):
    bad=0
    for G,(x,y,others,segs) in cache.items():
        b=(x+ox-w/2,y+oy-h/2,x+ox+w/2,y+oy+h/2)
        if b[0]<8 or b[1]<8 or b[2]>W-8 or b[3]>H-8: bad+=1;continue
        if any(min(b[2],o[2])-max(b[0],o[0])>0 and min(b[3],o[3])-max(b[1],o[1])>0 for o in others): bad+=1;continue
        hit=False
        for s in segs:
            for k in range(21):
                X=s[0]+(s[2]-s[0])*k/20;Y=s[1]+(s[3]-s[1])*k/20
                if b[0]-4<X<b[2]+4 and b[1]-4<Y<b[3]+4: hit=True;break
            if hit:break
        bad+=hit
    return bad
cur=node['anchor']['offset']; print(lid,'current',cur,'bad',cost(*cur),'of',len(TS))
import os
if os.environ.get("CANDS"):
    for c in json.loads(os.environ["CANDS"]): print(c, cost(*c))
    sys.exit()
best=[]
for ox in range(-400,401,20):
    for oy in range(-300,301,20):
        c=cost(ox,oy); best.append((c,abs(ox)+abs(oy),ox,oy))
best.sort(); print(best[:6])
