import json,math
d=json.load(open('wt/system/scenes/section-zero/b078-082.json')); cam=d['spaces']['s078']['camera']['tracks']
def samp(ks,G):
    if G<=ks[0][0]: return ks[0][1]
    if G>=ks[-1][0]: return ks[-1][1]
    for x,y in zip(ks,ks[1:]):
        if x[0]<=G<=y[0]:
            u=(G-x[0])/(y[0]-x[0]) if y[0]>x[0] else 1; return [x[1][i]+(y[1][i]-x[1][i])*u for i in range(3)]
def C(G):
    e=samp(cam['eye'],G); t=samp(cam['target'],G); v=[t[i]-e[i] for i in range(3)]; l=math.sqrt(sum(x*x for x in v)); return e,[x/l for x in v]
order=all(a[0]<b[0] for tr in cam.values() for a,b in zip(tr,tr[1:]))
prev=None; out=[]; t=514.3
while t<558.35:
    c=C(t)
    if prev:
        ang=math.degrees(math.acos(max(-1,min(1,sum(c[1][i]*prev[1][i] for i in range(3))))))*30; mv=math.dist(c[0],prev[0])*30
        out.append((round(t,2),ang,mv))
    prev=c; t+=1/30
st=[o for o in out if o[1]<1 and o[2]<0.05]
# acceleration (jerk proxy): change in eye speed per frame
acc=max(abs(out[i][2]-out[i-1][2])*30 for i in range(1,len(out)))
print('keys ordered',order,'max deg/s',round(max(o[1] for o in out),1),'near-still',len(st),'max eye u/s',round(max(o[2] for o in out),2),'max eye accel u/s2',round(acc,2))
runs=[];cur=[]
for o in st:
    if cur and o[0]-cur[-1][0]>0.05: runs.append(cur);cur=[]
    cur.append(o)
if cur:runs.append(cur)
print('still runs',[(r[0][0],r[-1][0]) for r in runs][:10])
for G in [556.0,556.5,557.0,557.5,558.0]: 
    i=min(range(len(out)),key=lambda k:abs(out[k][0]-G)); print(G,round(out[i][1],1),round(out[i][2],3))
