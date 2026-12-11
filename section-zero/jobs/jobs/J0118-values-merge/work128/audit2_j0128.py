import json,math,sys
F='/home/hatch/workspace/section-zero/polish/plans/jobs/J0118-values-merge/wt5/system/scenes/section-zero/b082a-082d.json'
d=json.load(open(F)); cues=d['cues']; LAG=2.133333
for _k in [k for k in cues if k.startswith('v-')]: cues[_k]+=10.49   # J0128: v- cues held on film clock by time_insert; scene = +10.49
def cue(c):
    v=cues[c]; 
    if isinstance(v,list): return cue(v[0])+v[1]
    return v
def tv(x):  # time ref -> scene time G
    if isinstance(x,(int,float)): return x
    c,o=x; t=cue(c)+o
    return t+LAG if c.startswith('f-') else t   # f- keys evaluated on film clock = G-LAG
def samp(tr,G,default=None):
    ks=[(tv(k[0]),k[1]) for k in tr]
    if G<=ks[0][0]: return ks[0][1]
    if G>=ks[-1][0]: return ks[-1][1]
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if a<=G<=b:
            u=(G-a)/(b-a) if b>a else 1
            if isinstance(va,list): return [va[i]+(vb[i]-va[i])*u for i in range(len(va))]
            return va+(vb-va)*u
sp=d['spaces']['s082']; cam=sp['camera']; pts=sp['points']
W,H=1280,720
def sub(a,b):return [a[i]-b[i] for i in range(3)]
def dot(a,b):return sum(a[i]*b[i] for i in range(3))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(a):l=math.sqrt(dot(a,a));return [x/l for x in a]
def camat(G):
    e=samp(cam['tracks']['eye'],G); t=samp(cam['tracks']['target'],G)
    v=norm(sub(t,e)); r=norm(cross(v,[0,0,1])); u=cross(r,v); f=(H/2)/math.tan(math.radians(cam.get('fovY',40))/2)
    return e,v,r,u,f
def proj(C,P):
    e,v,r,u,f=C; q=sub(P,e); dd=dot(q,v); return (W/2+f*dot(q,r)/dd,H/2-f*dot(q,u)/dd,dd)
def pt(n,G):
    p=pts[n]
    if isinstance(p[0],list): return samp(p,G)
    return p
film=d['nodes']['in-film-b082a'][0]; kids=film['children']
world=kids[1]; labs=kids[2:]
prims={p['id']:p for p in world['prims']}
A=cue('v-B082a');Dend=cue('v-B082d')+4.849
print('cues',{k:round(cue(k),3) for k in cues})
out=[]
issues=[]
G=A-0.5
while G<=Dend+0.6:
    C=camat(G); boxes=[]
    for n in labs:
        op=samp(n['tracks']['opacity'],G)
        if op<0.05: continue
        x,y,dd=proj(C,pt(n['anchor']['point'],G)); ox,oy=n['anchor']['offset']; w,h=n['box'][2],n['box'][3]
        cx,cy=x+ox,y+oy; b=(cx-w/2,cy-h/2,cx+w/2,cy+h/2); boxes.append((n['id'],b,op))
        if dd<=0.05 or b[0]<0 or b[1]<0 or b[2]>W or b[3]>H:
            issues.append((round(G,2),'OUT',n['id'],[round(v) for v in b],round(op,2)))
    # label-label overlap
    for i in range(len(boxes)):
        for j in range(i+1,len(boxes)):
            a=boxes[i][1];b=boxes[j][1]
            ix=min(a[2],b[2])-max(a[0],b[0]); iy=min(a[3],b[3])-max(a[1],b[1])
            if ix>4 and iy>4: issues.append((round(G,2),'LAB-OVERLAP',boxes[i][0],boxes[j][0],round(ix),round(iy)))
    # label vs visible arrow segment
    for p in world['prims']:
        if p['kind']!='arrow': continue
        tr=p.get('tracks',{})
        op=samp(tr['opacity'],G) if 'opacity' in tr else 1
        dr=samp(tr['draw'],G) if 'draw' in tr else 1
        if op<0.3 or dr<0.3: continue
        a=proj(C,pt(p['from'],G)); b=proj(C,pt(p['to'],G))
        if a[2]<=0 or b[2]<=0: continue
        bb=(a[0]+(b[0]-a[0])*dr,a[1]+(b[1]-a[1])*dr)
        for nid,bx,lop in boxes:
            for s in [i/20 for i in range(21)]:
                X=a[0]+(bb[0]-a[0])*s;Y=a[1]+(bb[1]-a[1])*s
                if bx[0]+3<X<bx[2]-3 and bx[1]+3<Y<bx[3]-3:
                    issues.append((round(G,2),'LAB-ON-ARROW',nid,p['id'],round(lop,2),round(op,2))); break
    out.append((round(G,3),len(boxes)))
    G+=1/15
# collapse
from collections import OrderedDict
agg=OrderedDict()
for it in issues:
    k=it[1:3]+((it[3],) if it[1]!='OUT' else ())
    agg.setdefault(k,[]).append(it[0])
for k,ts in agg.items(): print(k, f'{min(ts):.2f}-{max(ts):.2f}', len(ts), 'frames@15fps')
# camera speed (eye+target px motion proxy): angular speed of view
prev=None;slow=[];t=A-0.5
while t<Dend+0.6:
    C=camat(t)
    if prev:
        ang=math.degrees(math.acos(max(-1,min(1,dot(C[1],prev[1])))))*30; mv=math.sqrt(dot(sub(C[0],prev[0]),sub(C[0],prev[0])))*30
        slow.append((round(t,2),round(ang,2),round(mv,3)))
    prev=C;t+=1/30
print('min view deg/s',min(s[1] for s in slow),'min eye u/s',min(s[2] for s in slow))
st=[s for s in slow if s[1]<1.0 and s[2]<0.05]; print('near-still frames',len(st), st[:5])
print('max view deg/s',max(s[1] for s in slow))
