import sys,hashlib
from PIL import Image, ImageChops
import numpy as np, os
a,b=sys.argv[1],sys.argv[2]
for f in sorted(os.listdir(a)):
    pa,pb=os.path.join(a,f),os.path.join(b,f)
    if not os.path.exists(pb): print(f,'MISSING'); continue
    if open(pa,'rb').read()==open(pb,'rb').read(): print(f,'md5-equal'); continue
    A=np.asarray(Image.open(pa).convert('RGB'),dtype=int);B=np.asarray(Image.open(pb).convert('RGB'),dtype=int)
    d=np.abs(A-B).max(axis=2); ys,xs=np.nonzero(d)
    print(f,'pixel-equal' if d.max()==0 else f'DIFF px={len(ys)} max={d.max()} box=({xs.min()},{ys.min()})-({xs.max()},{ys.max()})')
