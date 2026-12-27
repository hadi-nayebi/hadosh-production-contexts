import importlib.util,json,os,sys,numpy as np
R0=os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0,R0+'/kit')
import spec_eval as N
s=importlib.util.spec_from_file_location('o',R0+'/work/spec-eval-delta/spec_eval.before.py'); O=importlib.util.module_from_spec(s); s.loader.exec_module(O)
for u,n in (('unit1-build',1356),('unit2-build',2748)):
    L=json.load(open(R0+'/'+u+'/spec/layout.json')); A=json.load(open(R0+'/'+u+'/spec/anim.json'))
    frs=sorted(set(range(1,n+1,37))|{n}); bad=0; m=0
    for f in frs:
        a=N.composition_expected(L,A,f); b=O.composition_expected(L,A,f)
        for k in a: m+=1; bad+=a[k].tobytes()!=b[k].tobytes()
    print(u,'frames',len(frs),'matrices',m,'byte-diff',bad)
