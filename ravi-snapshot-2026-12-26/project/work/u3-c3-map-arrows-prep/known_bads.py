"""Known-bads for U3-C3-MAP-ARROWS-PREP compare boat branch. Each plant on a copy of the synthetic
GEN dump (or a copy of compare/spec in a temp root); live files untouched."""
import json, os, shutil, subprocess, sys
import numpy as np
W='work/u3-c3-map-arrows-prep'; SYN=W+'/synth'
def run(dumpdir, script='unit3-build/compare_gen_u3.py', tag='kb'):
    out=f'{W}/{tag}-proof.json'
    r=subprocess.run([sys.executable,script,dumpdir,'--gen','gen','--ref','unit3-build/dump/v6','--out',out],
                     capture_output=True,text=True)
    p=json.load(open(out)) if os.path.exists(out) else {}
    return r.returncode,p
def copy_synth(tag):
    d=f'{W}/{tag}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(SYN,d); return d
def edit_mw(d,fn):
    h=json.load(open(d+'/gen.json')); idx={k:i for i,k in enumerate(h['keys'])}
    M=np.fromfile(d+'/gen.mw.f32',dtype='<f4').reshape(h['n_frames'],len(h['keys']),3,4).copy()
    fn(M,idx,h); M.tofile(d+'/gen.mw.f32')
results=[]
# 1 honest
rc,p=run(SYN,tag='kb-honest'); results.append(('honest PASS',rc==0 and p['n_fails']==0,p.get('n_fails')))
# 2 head shifted 1cm at f1600
d=copy_synth('kb-headshift')
edit_mw(d,lambda M,i,h: M.__setitem__((1600-1303,i['Arrowhead | galleon'],0,3),M[1600-1303,i['Arrowhead | galleon'],0,3]+0.01))
rc,p=run(d,tag='kb-headshift'); results.append(('head +1cm FAIL by name',rc==1 and any(f[1]=='Arrowhead.002' and f[2]=='head-geometry' for f in p['fails']),p['fails'][:1]))
# 3 shaft tail shifted 1cm settled
d=copy_synth('kb-tailshift')
edit_mw(d,lambda M,i,h: M.__setitem__((1600-1303,i['Shaft | yacht'],1,3),M[1600-1303,i['Shaft | yacht'],1,3]+0.01))
rc,p=run(d,tag='kb-tailshift'); results.append(('shaft tail +1cm FAIL by name',rc==1 and any(f[2]=='boat-shaft-geometry' for f in p['fails']),p['fails'][:1]))
# 4 NaN head
d=copy_synth('kb-nan')
edit_mw(d,lambda M,i,h: M.__setitem__((2000-1303,i['Arrowhead | canoe'],2,3),np.float32('nan')))
rc,p=run(d,tag='kb-nan'); results.append(('NaN boat head FAIL non-finite',rc==1 and any(f[2]=='non-finite' for f in p['fails']),p['fails'][:1]))
# 5 mapping deleted in a copy of compare (temp root, spec symlinked)
root=f'{W}/kb-nomap-root'; shutil.rmtree(root,ignore_errors=True)
os.makedirs(root+'/unit3-build'); shutil.copy('unit3-build/compare_gen_u3.py',root+'/unit3-build/compare_gen_u3.py')
os.symlink(os.path.abspath('unit3-build/spec'),root+'/unit3-build/spec')
s=open(root+'/unit3-build/compare_gen_u3.py').read()
assert "'Arrowhead.005': 'Arrowhead | canoe'," in s
s=s.replace("'Arrowhead.005': 'Arrowhead | canoe',","")
open(root+'/unit3-build/compare_gen_u3.py','w').write(s)
rc,p=run(SYN,script=root+'/unit3-build/compare_gen_u3.py',tag='kb-nomap')
results.append(('canoe mapping deleted FAIL by name',rc==1 and any(f[2] in ('boat-no-built-name','boat-arrowhead-no-built-name') for f in p['fails']),p['fails'][:2]))
# 6 canoe static overlap nulled in a temp spec copy
root2=f'{W}/kb-nooverlap-root'; shutil.rmtree(root2,ignore_errors=True)
os.makedirs(root2+'/unit3-build'); shutil.copy('unit3-build/compare_gen_u3.py',root2+'/unit3-build/compare_gen_u3.py')
shutil.copytree('unit3-build/spec',root2+'/unit3-build/spec',ignore=shutil.ignore_patterns('__pycache__'))
ar=json.load(open(root2+'/unit3-build/spec/arrows.json'))
for e in ar['map_arrows']['items']:
    if e['id']=='canoe': e['overlap']=None
json.dump(ar,open(root2+'/unit3-build/spec/arrows.json','w'),indent=1)
rc,p=run(SYN,script=root2+'/unit3-build/compare_gen_u3.py',tag='kb-nooverlap')
results.append(('canoe overlap null FAIL (static shrink is real in C3)',rc==1 and any('canoe' in f[1] for f in p['fails']),p['fails'][:1]))
for name,ok,detail in results: print(('PASS' if ok else 'FAIL'),name,detail)
print('ALL PASS' if all(r[1] for r in results) else 'FAILURES PRESENT')
