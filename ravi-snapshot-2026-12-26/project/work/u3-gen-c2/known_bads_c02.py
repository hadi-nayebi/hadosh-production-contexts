#!/usr/bin/env python3
"""Known-bad plants for compare on c02 GEN dump copy; honest PASS, plants FAIL. Live dump untouched."""
import json, os, shutil, subprocess, sys
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.join(ROOT,'unit3-build','dump-gen-c02'); DST=os.path.join(ROOT,'work','u3-gen-c2','kb-dump')
os.makedirs(DST,exist_ok=True)
for fn in os.listdir(SRC):
    s,d=os.path.join(SRC,fn),os.path.join(DST,fn)
    if os.path.lexists(d): os.remove(d)
    shutil.copyfile(s,d) if fn.startswith('gen.') else os.symlink(s,d)
h=json.load(open(os.path.join(SRC,'gen.json'))); NF,NO=h['n_frames'],len(h['keys']); f0=h['frames'][0]
K={k:i for i,k in enumerate(h['keys'])}
orig=np.fromfile(os.path.join(SRC,'gen.mw.f32'),dtype='<f4').reshape(NF,NO,3,4)
def run(tag):
    out=os.path.join(DST,'proof.json')
    r=subprocess.run([sys.executable,os.path.join(ROOT,'unit3-build','compare_gen_u3.py'),DST,'--gen','gen','--ref','v6','--out',out],capture_output=True,text=True)
    p=json.load(open(out)); print(tag,'rc',r.returncode,p['verdict'],'fails',p['n_fails'],p['fails'][0] if p['fails'] else '')
    return r.returncode,p
def plant(tag,fn):
    mw=orig.copy(); fn(mw); mw.tofile(os.path.join(DST,'gen.mw.f32'))
    rc,p=run(tag); assert rc==1 and p['verdict']=='FAIL' and p['n_fails']>0,tag
orig.tofile(os.path.join(DST,'gen.mw.f32')); rc,p=run('honest'); assert rc==0 and p['n_fails']==0
i=1000-f0
plant('visible-1mm-f1000',lambda mw: mw.__setitem__((i,K['Ink | GALLEON'],0,3),mw[i,K['Ink | GALLEON'],0,3]+0.001))
plant('leader-shift-1cm-f1000',lambda mw: mw.__setitem__((i,K['Leader | galleon'],0,3),mw[i,K['Leader | galleon'],0,3]+0.01))
print('ALL KNOWN-BADS CAUGHT')
