import json,sys,math
sys.path.insert(0,'system/capture')
import scene_include as si
d=si.load('system/scenes/section-zero-b001-035.final.json')
T=d['tracks']
def ev(k,t):
    ks=T[k]
    for a,b in zip(ks,ks[1:]):
        if a[0]<=t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*u
    return None
print('track span',T['slate-drift-x'][0][0],T['slate-drift-x'][-1][0])
minmh=minmv=1e9;minv=1e9;still=0;worst=None
dt=1/30;t=240.145;prev=None;maxstill=0;run=0
while t<=825.768:
    x,y,s=ev('slate-drift-x',t),ev('slate-drift-y',t),ev('slate-drift-scale',t)
    mh=(s-1)*640-abs(x); mv=(s-1)*360-abs(y)
    if mh<minmh: minmh=mh; wh=t
    if mv<minmv: minmv=mv; wv=t
    if prev:
        # max corner displacement in px per frame
        px,py,ps=prev
        disp=max(abs((x-px)+(s-ps)*sx*640)+0 for sx in (-1,1)) 
        disp=max(disp,max(abs((y-py)+(s-ps)*sy*360) for sy in (-1,1)))
        if disp<minv: minv=disp; wvel=t
        if disp<0.05: run+=dt; maxstill=max(maxstill,run)
        else: run=0
    prev=(x,y,s); t+=dt
print('min horiz edge margin px %.2f at %.2f; min vert %.2f at %.2f'%(minmh,wh,minmv,wv))
print('min per-frame max-corner motion px %.3f at %.2f; longest run <0.05px/frame %.2fs'%(minv,wvel,maxstill))
s=[k[1] for k in T['slate-drift-scale']]; print('scale range',min(s),max(s), 'x range',min(k[1] for k in T['slate-drift-x']),max(k[1] for k in T['slate-drift-x']))
