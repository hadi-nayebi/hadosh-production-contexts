import sys,glob,os,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, binary_opening
BOX={'size':(1073.75,443.0,85.0,36.75),'lh':(306.25,256.0,251.25,47.0),'mrd':(233.75,570.0,374.25,46.25)}
ASSET={'size':'J0065-ink-size.webp','lh':'J0065-ink-longer-history.webp','mrd':'J0065-ink-more-recent-designs.webp'}
AD='/home/hatch/workspace/section-zero/polish/pipeline/jobs/p048-wt/system/scenes/assets/opening/muse/b021-025/'
al={}
for k,(x,y,w,h) in BOX.items():
    A=Image.open(AD+ASSET[k]).resize((int(round(w)),int(round(h))),Image.LANCZOS); al[k]=np.asarray(A)[...,3]/255.0>0.3
files=sorted(set(sum([glob.glob(d+'/*.png') for d in ['/home/hatch/workspace/section-zero/polish/plans/jobs/J0065-traylabels/after4']],[])),key=lambda f:int(os.path.basename(f)[:-4]))
for f in files:
    n=int(os.path.basename(f)[:-4])
    if n<4005: continue
    x=np.asarray(Image.open(f).convert('RGB')).astype(int); R,G,B=x[...,0],x[...,1],x[...,2]; s=x.sum(-1); sat=x.max(-1)-x.min(-1)
    inkall=np.zeros(s.shape,bool)
    for k,(bx,by,bw,bh) in BOX.items():
        x0,y0=int(round(bx)),int(round(by)); a=al[k]; inkall[y0:y0+a.shape[0],x0:x0+a.shape[1]]|=a
    obj=((s>600)|(sat>70))&~inkall
    obj=binary_opening(obj,iterations=1)  # drop isolated pixels
    rim=((G-R)>12)&(s>200)&~inkall
    row=[f'{n} {n/30:6.2f}']
    for k,(bx,by,bw,bh) in BOX.items():
        x0,y0=int(round(bx)),int(round(by)); a=al[k]
        m=np.zeros(s.shape,bool); m[y0:y0+a.shape[0],x0:x0+a.shape[1]]=a
        m&=(s<300)  # actually-drawn ink
        if m.sum()<50: row.append(f'{k}:-'); continue
        win=(slice(y0-60,y0+a.shape[0]+60),slice(max(x0-60,0),min(x0+a.shape[1]+60,1280)))
        do=distance_transform_edt(~obj[win])[m[win]].min(); dr=distance_transform_edt(~rim[win])[m[win]].min()
        row.append(f'{k}: obj {do:.1f} rim {dr:.1f}')
    print(' | '.join(row))
