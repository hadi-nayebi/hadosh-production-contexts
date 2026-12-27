from PIL import Image;import numpy as np,json
from scipy import ndimage
R='origin-grid/build-final/review-B040/'
L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(int)
old=L('unit5-ravi-v2/photos/B040-exposure-v2.png');new=L('origin-grid/build-final/B040-exposure-v3.png');film=L(R+'u4v3-f697.png')
cards=json.load(open(R+'cards.json'))
def regions(d,thr,name):
  m=d>thr; m2=ndimage.binary_dilation(m,iterations=4); lab,n=ndimage.label(m2)
  res=[]
  for i,s in enumerate(ndimage.find_objects(lab)):
    cnt=int(m[s].sum())
    if cnt<15: continue
    res.append(dict(x=s[1].start,y=s[0].start,w=s[1].stop-s[1].start,h=s[0].stop-s[0].start,px=cnt,maxd=int(d[s].max())))
  res.sort(key=lambda r:-r['px'])
  vis=np.zeros_like(old,dtype=np.uint8); vis[...]=(new*0.35).astype(np.uint8); vis[m]=[255,0,255]
  Image.fromarray(vis).save(R+name+'.png')
  return res,int(m.sum())
d1=abs(new-old).max(2); r1,c1=regions(d1,24,'diffmap-old-vs-new')
print('old vs new changed px',c1,'regions',len(r1));[print(r) for r in r1[:40]]
d2=abs(new-film).max(2); d2[:22]=0; d2[698:]=0
r2,c2=regions(d2,40,'diffmap-new-vs-film697')
print('new vs film changed px',c2,'regions',len(r2));[print(r) for r in r2[:40]]
# median diff in background
print('film-new mean diff bg (rows 30-690)',np.median(abs(new-film)[30:690].mean(2)), 'flash rows', [int(film[y].mean()) for y in (0,10,19,20,21,22,25,697,699,700,710)])
