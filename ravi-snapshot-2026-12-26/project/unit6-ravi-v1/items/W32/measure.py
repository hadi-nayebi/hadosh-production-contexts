import numpy as np, json
from PIL import Image
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(float)
b=L('png_before/f1545.png'); a=L('png_after/f1545.png'); r=L('png_after/f1530.png')
dif=np.abs(a-b).sum(2); m=dif>6
ys,xs=np.nonzero(m); print('changed px',m.sum())
def lum(img):
    c=img/255; c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4); return c@[0.2126,0.7152,0.0722]
x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
box=(slice(y0,y1+1),slice(x0,x1+1))
lb=lum(b)[box]; la=lum(a)[box]
core=lb>np.percentile(lb,90)
pad=40; Y0,Y1,X0,X1=max(0,y0-pad),y1+pad,max(0,x0-pad),x1+pad
ring=lum(b)[Y0:Y1,X0:X1].copy(); ring[y0-Y0:y1-Y0+1,x0-X0:x1-X0+1]=np.nan
bg=float(np.nanmedian(ring))
cr=lambda L1,L2:(max(L1,L2)+.05)/(min(L1,L2)+.05)
res={'image':list(b.shape),'changed_px':int(m.sum()),'bbox':[int(x0),int(x1),int(y0),int(y1)],'bg_lum':bg,'core_rest_lum':float(lb[core].mean()),'core_peak_lum':float(la[core].mean()),
 'contrast_rest':cr(lb[core].mean(),bg),'contrast_peak':cr(la[core].mean(),bg),
 'halo_mean_lum_rest':float(lb[~core].mean()),'halo_mean_lum_peak':float(la[~core].mean()),
 'mean_rgb_core_rest':b[box][core].mean(0).round(1).tolist(),'mean_rgb_core_peak':a[box][core].mean(0).round(1).tolist(),
 'clipped_white_px_rest':int((b[box]>=254.5).all(2).sum()),'clipped_white_px_peak':int((a[box]>=254.5).all(2).sum()),
 'F1530_after_vs_before_maxdiff':float(np.abs(r-L('png_before/f1530.png')).max())}
for f in [1538,1539,1545,1551,1559,1560]:
    im=L('png_after/f%d.png'%f)
    res['box_mean_8bit_F%d'%f]=round(float(im[box].mean()),2)
print(json.dumps(res,indent=1)); json.dump(res,open('contrast.json','w'),indent=1)
pad=120; cb=Image.open('png_before/f1545.png').crop((x0-pad,y0-pad,x1+pad,y1+pad)); ca=Image.open('png_after/f1545.png').crop((x0-pad,y0-pad,x1+pad,y1+pad))
W=Image.new('RGB',(cb.width*2+10,cb.height)); W.paste(cb,(0,0)); W.paste(ca,(cb.width+10,0)); W.save('compare_F1545_rest_vs_peak.png')
for n,p in [('rest','png_before/f1545.png'),('peak','png_after/f1545.png')]:
    im=Image.open(p); im.resize((640,int(640*im.height/im.width)),Image.LANCZOS).save('view640_%s.png'%n)
