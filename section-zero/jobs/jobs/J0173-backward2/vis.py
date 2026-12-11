import sys,os
WT=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt')
sys.path.insert(0,WT+'/tools'); sys.path.insert(0,WT+'/system/capture')
import scene_motion as sm, scene_include
spec=scene_include.load(WT+'/system/scenes/section-zero-b001-035.final.json')
sc=sm.Scene(spec)
ts=[float(x) for x in sys.argv[1:]]
from collections import defaultdict
for t in ts:
    f=round(t*30); tops=defaultdict(int)
    for path,n,tr,ckp,cks,vis in sc.nodes():
        if f in vis:
            p=path.split('/'); tops['/'.join(p[:4])]+=1
    print(t, dict(tops))
