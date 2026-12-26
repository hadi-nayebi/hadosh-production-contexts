import sys; from PIL import Image; import numpy as np
def lum(a):
    a=a/255.0; a=np.where(a<=0.03928,a/12.92,((a+0.055)/1.055)**2.4); return a@[0.2126,0.7152,0.0722]
box=(300,85,470,135)  # 'house' label
bg=(500,80,600,140)
for p in sys.argv[1:]:
    im=np.asarray(Image.open(p).convert('RGB')).astype(float)
    L=lum(im[box[1]:box[3],box[0]:box[2]].reshape(-1,3)); B=lum(im[bg[1]:bg[3],bg[0]:bg[2]].reshape(-1,3)).mean()
    txt=np.sort(L)[-int(len(L)*0.15):].mean()
    print(p, 'text L %.3f bg %.4f contrast %.2f:1'%(txt,B,(txt+0.05)/(B+0.05)), 'meanRGB', im[box[1]:box[3],box[0]:box[2]].reshape(-1,3)[np.argsort(L)[-int(len(L)*0.15):]].mean(0).round())
