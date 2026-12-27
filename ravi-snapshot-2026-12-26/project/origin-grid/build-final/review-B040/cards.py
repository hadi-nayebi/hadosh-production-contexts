from PIL import Image;import numpy as np,json,sys
from scipy import ndimage
P={'old':'unit5-ravi-v2/photos/B040-exposure-v2.png','new':'origin-grid/build-final/B040-exposure-v3.png','film':'origin-grid/build-final/review-B040/u4v3-f697.png'}
out={}
for k,p in P.items():
  I=np.asarray(Image.open(p).convert('RGB')).astype(int)
  m=(abs(I-[209,194,165]).max(2)<=14)
  m=ndimage.binary_closing(m,iterations=3)
  lab,n=ndimage.label(m)
  boxes=[]
  for s in ndimage.find_objects(lab):
    h=s[0].stop-s[0].start;w=s[1].stop-s[1].start
    if 20<=h<=60 and 50<=w<=260: boxes.append((s[1].start,s[0].start,w,h))
  boxes.sort(key=lambda b:(b[1],b[0]));out[k]=boxes
  print(k,len(boxes),boxes)
json.dump(out,open('origin-grid/build-final/review-B040/cards.json','w'))
