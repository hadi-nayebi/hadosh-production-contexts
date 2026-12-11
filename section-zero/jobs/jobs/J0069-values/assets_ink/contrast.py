import json,glob,os,numpy as np
from PIL import Image
B={b['id']:b for b in json.load(open('ink_boxes_J0069.json'))}
def lum(a):
    a=a/255.0; a=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4); return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
rows=[]
for f in sorted(glob.glob('after*/*.png')):
    im=np.asarray(Image.open(f).convert('RGB')).astype(float)
    out=[os.path.basename(os.path.dirname(f))+'/'+os.path.basename(f)]
    for k,b in B.items():
        x,y,w,h=b['box']; A=Image.open(b['file']).resize((int(round(w)),int(round(h))),Image.LANCZOS)
        al=np.asarray(A)[...,3]/255.0
        x0,y0=int(round(x)),int(round(y)); reg=im[y0:y0+al.shape[0],x0:x0+al.shape[1]]
        L=lum(reg); ink=L[al>0.85]; bg=L[al<0.02]
        if ink.size<20: out.append(f'{k}:-'); continue
        li=np.percentile(ink,50); lb=np.median(bg)
        # visible? ink must be darker than bg
        cr=(lb+0.05)/(li+0.05)
        out.append(f'{k}:{cr:.2f}')
    rows.append(' '.join(out))
print('\n'.join(rows))
