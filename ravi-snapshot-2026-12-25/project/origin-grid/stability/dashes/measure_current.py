import json, numpy as np, sys
sys.path.insert(0, '.'); from dashmath import *
B='/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/'
d=json.load(open(B+'checks-baseline/fd-u5.json')); w=json.load(open(B+'u5-windows-v7fixed.json'))
f0,f1=w['DASH_IN'][0],w['DASH_OUT'][1]
fr=[k for k in sorted(d['camera'],key=int) if f0<=int(k)<=f1]
rows=[]
for k in fr:
    M=d['camera'][k]; ds=[];gs=[]
    for boat,a in d['arrows'].items():
        e=a.get(k)
        if not e: continue
        s,S,z,t=screen_arc(e['tail'],e['tip'],M)
        for kind,L,cl,end in runs(mask_fixed(t,14,.55),s,S,z):
            if cl or end: continue
            (ds if kind=='dash' else gs).append(L)
    if ds: rows.append((int(k),np.median(ds),max(ds),np.median(gs),max(gs)))
rows=np.array(rows)
print('frames',len(rows),'range',rows[0,0],rows[-1,0])
print('current dash px: median-of-medians %.1f  min med %.1f  max med %.1f  max single %.1f'%(np.median(rows[:,1]),rows[:,1].min(),rows[:,1].max(),rows[:,2].max()))
print('current gap  px: median-of-medians %.1f  max single %.1f'%(np.median(rows[:,3]),rows[:,4].max()))
for r in rows[::4]: print(' f%d dash med %.1f max %.1f gap med %.1f max %.1f'%tuple(r))
