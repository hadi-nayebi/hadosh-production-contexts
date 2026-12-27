import json, numpy as np, os, shutil
src='unit3-build/dump-gen-c03'; dst='work/rev-u3-gen-c3/dump-plant'
os.makedirs(dst,exist_ok=True)
for f in os.listdir(src):
    shutil.copyfile(f'{src}/{f}',f'{dst}/{f}')
    assert os.stat(f'{src}/{f}').st_ino != os.stat(f'{dst}/{f}').st_ino, f
h=json.load(open(f'{dst}/gen.json')); K=len(h['keys']); n=h['n_frames']
i=h['keys'].index('Shaft | galleon')
mw=np.memmap(f'{dst}/gen.mw.f32',dtype='<f4',mode='r+').reshape(n,K,3,4)
mw[:,i,0,3]+=0.05; mw.flush()
print('planted Shaft | galleon tail +0.05 x on copy, inodes differ')
