#!/usr/bin/env python3
"""Offsets for UPDF-APPLY-U01-2 listed nodes: parent-time of first key = inverse of clocks on path
(root film clock is identity at these first keys, all <29.4 s parent time); offset = parent - JSON."""
import json, sys
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/UPDF-APPLY-U01-2')
from fold_clocks import inv, tau_of
ITEMS = ['writing-angle','junction-ring','option-upper','option-lower']
def keytimes(n):
    ts=[]
    for v in (n.get('tracks') or {}).values():
        if isinstance(v,dict): v=v.get('base',v.get('keys'))
        if isinstance(v,list) and v and isinstance(v[0],list): ts+=[tau_of(k[0]) for k in v]
    return ts
def walk(n,clocks,out):
    cl=clocks+([n['clock']] if 'clock' in n else [])
    if n.get('id') in ITEMS:
        ts=keytimes(n)
        if ts:
            t=min(ts)
            s=t
            for C in reversed(cl): s=inv(C,s)
            out[n['id']]=(t,s)
    for c in n.get('children',[]): walk(c,cl,out)
def ext(path):
    d=json.load(open(path)); out={}
    for lst in d['nodes'].values():
        for g in lst: walk(g,[],out)
    return out
o=ext(sys.argv[1]); nw=ext(sys.argv[2])
print('| node | old JSON first key | old parent | old offset | new JSON first key | new parent | new offset | ok |')
print('|---|---|---|---|---|---|---|---|')
for it in ITEMS:
    a,b=o[it],nw[it]; off=b[1]-b[0]
    print('| %s | %.4f | %.4f | %+.3f | %.4f | %.4f | %+.4f | %s |'%(it,a[0],a[1],a[1]-a[0],b[0],b[1],off,'yes' if abs(off)<=0.02 else 'NO'))
