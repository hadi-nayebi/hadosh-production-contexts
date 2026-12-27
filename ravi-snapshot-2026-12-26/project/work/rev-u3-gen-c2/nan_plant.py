import json, os, shutil, subprocess, sys
import numpy as np
ROOT=os.getcwd(); SRC='unit3-build/dump-gen-c02'; DST='work/u3-gen-c2/kb-dump'
shutil.copyfile(os.path.join(SRC,'gen.mw.f32'),os.path.join(DST,'gen.mw.f32'))  # restore honest
h=json.load(open(os.path.join(SRC,'gen.json'))); NF,NO=h['n_frames'],len(h['keys']); f0=h['frames'][0]
K={k:i for i,k in enumerate(h['keys'])}
col=np.fromfile(os.path.join(SRC,'gen.col.f32'),dtype='<f4').reshape(NF,NO,4).copy()
col[1000-f0,K['Ink | GALLEON'],0]=np.nan
col.tofile(os.path.join(DST,'gen.col.f32'))
r=subprocess.run([sys.executable,'unit3-build/compare_gen_u3.py',DST,'--gen','gen','--ref','v6','--out',os.path.join(DST,'proof.json')],capture_output=True,text=True)
p=json.load(open(os.path.join(DST,'proof.json')))
print('nan-colour-f1000 rc',r.returncode,p['verdict'],'fails',p['n_fails'],p['fails'][:1])
shutil.copyfile(os.path.join(SRC,'gen.col.f32'),os.path.join(DST,'gen.col.f32'))  # restore scratch
